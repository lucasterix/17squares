"""Windows Job Object helper, version winjob_v1 (Python 3 standard library: ctypes; Windows only).

Why: the pilot caps are AGGREGATE CPU caps across every subprocess, including grandchildren (the admission wrapper
runs verifier subprocesses).  On Windows os.times() reports no child CPU, so the controller puts every task it
launches into a Job Object and reads the job's accounting: TotalUserTime + TotalKernelTime of ALL processes that
were ever in the job (terminated ones included; descendants join the job automatically).
Limits set on every job:
  JOB_OBJECT_LIMIT_ACTIVE_PROCESS (ActiveProcessLimit = active_limit): with the controller outside the job and
      active_limit = 2, at most 3 processes of the pilot are alive at any moment;
  JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE: if the controller dies, the OS closes its job handle and kills every task
      process (no orphan keeps consuming CPU);
  optional JOB_OBJECT_LIMIT_JOB_TIME (user-mode time backstop, in seconds) in case polling stalls.
Race-free assignment: a task is created with CREATE_SUSPENDED, assigned to the job, then resumed
(ntdll.NtResumeProcess), so it cannot start a child before it is in the job.
"""
import ctypes
import ctypes.wintypes as wt
import subprocess
import sys

if sys.platform != 'win32':
    raise ImportError('winjob_v1 requires Windows; the controller refuses to run without its CPU meter')

CREATE_SUSPENDED = 0x00000004
JOB_OBJECT_LIMIT_JOB_TIME = 0x00000004
JOB_OBJECT_LIMIT_ACTIVE_PROCESS = 0x00000008
JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x00002000
JobObjectBasicAccountingInformation = 1
JobObjectExtendedLimitInformation = 9

k32 = ctypes.WinDLL('kernel32', use_last_error=True)
ntdll = ctypes.WinDLL('ntdll')


class IO_COUNTERS(ctypes.Structure):
    _fields_ = [(n, ctypes.c_ulonglong) for n in ('ReadOperationCount', 'WriteOperationCount', 'OtherOperationCount',
                                                  'ReadTransferCount', 'WriteTransferCount', 'OtherTransferCount')]


class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [('PerProcessUserTimeLimit', ctypes.c_int64), ('PerJobUserTimeLimit', ctypes.c_int64),
                ('LimitFlags', wt.DWORD), ('MinimumWorkingSetSize', ctypes.c_size_t),
                ('MaximumWorkingSetSize', ctypes.c_size_t), ('ActiveProcessLimit', wt.DWORD),
                ('Affinity', ctypes.c_size_t), ('PriorityClass', wt.DWORD), ('SchedulingClass', wt.DWORD)]


class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
    _fields_ = [('BasicLimitInformation', JOBOBJECT_BASIC_LIMIT_INFORMATION), ('IoInfo', IO_COUNTERS),
                ('ProcessMemoryLimit', ctypes.c_size_t), ('JobMemoryLimit', ctypes.c_size_t),
                ('PeakProcessMemoryUsed', ctypes.c_size_t), ('PeakJobMemoryUsed', ctypes.c_size_t)]


class JOBOBJECT_BASIC_ACCOUNTING_INFORMATION(ctypes.Structure):
    _fields_ = [('TotalUserTime', ctypes.c_int64), ('TotalKernelTime', ctypes.c_int64),
                ('ThisPeriodTotalUserTime', ctypes.c_int64), ('ThisPeriodTotalKernelTime', ctypes.c_int64),
                ('TotalPageFaultCount', wt.DWORD), ('TotalProcesses', wt.DWORD), ('ActiveProcesses', wt.DWORD),
                ('TotalTerminatedProcesses', wt.DWORD)]


k32.CreateJobObjectW.restype = wt.HANDLE
k32.CreateJobObjectW.argtypes = [ctypes.c_void_p, wt.LPCWSTR]
k32.SetInformationJobObject.restype = wt.BOOL
k32.SetInformationJobObject.argtypes = [wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.DWORD]
k32.QueryInformationJobObject.restype = wt.BOOL
k32.QueryInformationJobObject.argtypes = [wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.DWORD, ctypes.c_void_p]
k32.AssignProcessToJobObject.restype = wt.BOOL
k32.AssignProcessToJobObject.argtypes = [wt.HANDLE, wt.HANDLE]
k32.TerminateJobObject.restype = wt.BOOL
k32.TerminateJobObject.argtypes = [wt.HANDLE, wt.UINT]
k32.CloseHandle.restype = wt.BOOL
k32.CloseHandle.argtypes = [wt.HANDLE]
k32.OpenProcess.restype = wt.HANDLE
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.GetExitCodeProcess.restype = wt.BOOL
k32.GetExitCodeProcess.argtypes = [wt.HANDLE, ctypes.POINTER(wt.DWORD)]
ntdll.NtResumeProcess.restype = ctypes.c_long
ntdll.NtResumeProcess.argtypes = [wt.HANDLE]


class Job:
    def __init__(self, active_limit=2, user_time_backstop_s=None):
        h = k32.CreateJobObjectW(None, None)
        if not h:
            raise OSError(ctypes.get_last_error(), 'CreateJobObjectW failed')
        self.h = h
        info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
        flags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | JOB_OBJECT_LIMIT_ACTIVE_PROCESS
        info.BasicLimitInformation.ActiveProcessLimit = int(active_limit)
        if user_time_backstop_s is not None:
            flags |= JOB_OBJECT_LIMIT_JOB_TIME
            info.BasicLimitInformation.PerJobUserTimeLimit = int(max(1.0, user_time_backstop_s) * 1e7)
        info.BasicLimitInformation.LimitFlags = flags
        if not k32.SetInformationJobObject(h, JobObjectExtendedLimitInformation, ctypes.byref(info), ctypes.sizeof(info)):
            raise OSError(ctypes.get_last_error(), 'SetInformationJobObject failed')
        self.active_limit = int(active_limit)
        self.backstop_s = user_time_backstop_s

    def spawn(self, args, **kw):
        """Popen suspended -> assign to this job -> resume.  On any failure the process is killed and OSError raised."""
        kw['creationflags'] = kw.get('creationflags', 0) | CREATE_SUSPENDED
        p = subprocess.Popen(args, **kw)
        hp = wt.HANDLE(int(p._handle))
        if not k32.AssignProcessToJobObject(self.h, hp):
            err = ctypes.get_last_error()
            p.kill()
            p.wait()
            raise OSError(err, 'AssignProcessToJobObject failed')
        st = ntdll.NtResumeProcess(hp)
        if st != 0:
            p.kill()
            p.wait()
            raise OSError(st, 'NtResumeProcess failed')
        return p

    final = None

    def accounting(self):
        if self.h is None:
            return self.final
        a = JOBOBJECT_BASIC_ACCOUNTING_INFORMATION()
        if not k32.QueryInformationJobObject(self.h, JobObjectBasicAccountingInformation, ctypes.byref(a), ctypes.sizeof(a), None):
            raise OSError(ctypes.get_last_error(), 'QueryInformationJobObject failed')
        return {'cpu_s': (a.TotalUserTime + a.TotalKernelTime) / 1e7, 'user_s': a.TotalUserTime / 1e7,
                'kernel_s': a.TotalKernelTime / 1e7, 'total_processes': a.TotalProcesses,
                'active_processes': a.ActiveProcesses, 'terminated_processes': a.TotalTerminatedProcesses}

    def cpu_seconds(self):
        return self.accounting()['cpu_s']

    def terminate(self, code=0xC0DE):
        return bool(k32.TerminateJobObject(self.h, code))

    def close(self):
        """Closes the handle (KILL_ON_JOB_CLOSE then ends any remaining task); the final accounting is kept."""
        if self.h:
            self.final = self.accounting()
            k32.CloseHandle(self.h)
            self.h = None


def pid_alive(pid):
    """True iff a process with this pid exists and has not exited (STILL_ACTIVE = 259)."""
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    h = k32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
    if not h:
        return False
    try:
        code = wt.DWORD()
        if not k32.GetExitCodeProcess(h, ctypes.byref(code)):
            return False
        return code.value == 259
    finally:
        k32.CloseHandle(h)
