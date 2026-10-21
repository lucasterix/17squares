# shadow module used only by test_repair.py L3 (NOT a kernel)
class SInst:
    pass

def check_record(*a, **k):
    return {'leaves': 1}
