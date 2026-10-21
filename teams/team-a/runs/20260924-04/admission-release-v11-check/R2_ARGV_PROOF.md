# R2 v1.1 argv behaviour: my own derivation (non-author)

The object is `admit_indep_R2.py` in release v1.1, sha256 43f9fa9c...589e. It is the v1 file (6549fc62...87ae) with one line changed, verified by `my_static_v11.py`:

    ap = argparse.ArgumentParser(description=..., add_help=False, allow_abbrev=False)

The interpreter is CPython 3.14.6. Its argparse.py has sha256 052271a2a1eb1b6b60116acb8f3505c98edd52dba062b0309926e63ac4544743, and I read it directly.

The parser registers five arguments: the positional `candidate` and four long `store_true` flags, `--require-improvement`, `--witnesses`, `--allow-extra-keys` and `--quiet`. It has no short option, no help action, no version action, no `fromfile_prefix_chars`, and the default `exit_on_error=True`. The AST check in `my_static_v11.py` verifies all of this.

## Lemma 1. `parse_args` either returns a namespace or raises SystemExit(2)

1. `ArgumentParser.exit` (l. 2766) is the only place in argparse.py that calls `_sys.exit`. Three places call `exit`:
   - `_HelpAction.__call__` (l. 1177), with status 0;
   - `_VersionAction.__call__` (l. 1206), with status 0;
   - `error` (l. 2782), with status 2.
2. An action's `__call__` runs only for a registered action. R2 registers neither a help action (because of `add_help=False`) nor a version action.
3. With `exit_on_error=True`, every ArgumentError raised in `_parse_known_args` goes to `error` (l. 2042), and so do unrecognized arguments in `parse_args` (l. 2008). In 3.14 this includes the "required arguments" error, which is raised as an ArgumentError (l. 2341).
4. `_read_args_from_files` is the only file access in argparse outside `FileType`, and it runs only when `fromfile_prefix_chars is not None` (l. 2057). R2 uses neither `fromfile_prefix_chars` nor `FileType`, so argparse opens no file.

Remaining gap: an exception other than ArgumentError (for example MemoryError) could still escape. It would end the process with exit 1 and a traceback, before any file is opened and with no verdict printed. No such exception is reachable from string arguments by any path I found, but I do not claim a proof that none exists.

## Lemma 2. Every help spelling and every abbreviation leads to exit 2 before `open(args.candidate)`

1. Take a token t that begins with `-`, is not an exact option string, does not follow `--`, and contains no `=` whose prefix is an exact option.
2. With `allow_abbrev=False`, `_get_option_tuples(t)` returns []:
   - the double-dash branch returns nothing;
   - the single-dash branch matches only an exact 2-character short option, and R2 has none.
3. If t is not negative-number-like (3.14 matcher `-\.?\d`, l. 1465) and contains no space, `_parse_optional` returns `[(None, t, None, None)]`. That marks t as an unknown optional, so it goes to the extras.
4. `-h`, `--help`, `--he`, `--h`, `-?`, `--require`, `--witn`, `--allow` and `--qu` are all such tokens.
5. `parse_args` then sees a non-empty extras list (l. 2006-2008) and calls `error`, which exits 2. If `candidate` is missing, the required-argument error exits 2 before that point.
6. In either case `main` never reaches `open(args.candidate)`.
7. Explicit-argument forms also exit 2:
   - `--quiet=1` is an exact option carrying an explicit argument for a zero-nargs action, which is an ArgumentError (l. 2164/2196);
   - `--require=` has an unknown prefix.

## Lemma 3. Behaviour with full option names equals v1 up to `checker_sha256`

Claim: if v1.1 returns a namespace N on argv a, then v1 returns the same N on a.

**Every token in a is classified the same way in v1.1 and v1.**
- By Lemma 2, every option-like token in a is an exact option string or `name=value` with an exact name. v1 resolves these tokens first, through the same exact-match code (`_parse_optional`, l. 2441-2449), before it considers any abbreviation.
- A token that v1.1 classifies as positional is either:
  - a token not starting with `-`, or `-` alone;
  - a token after `--`;
  - a negative-number-like token;
  - a token containing a space.
- In v1, `_get_option_tuples` could give such a token a non-empty prefix match only if the token were a prefix of one of the five option strings. The four long option strings contain no digit and no space, so no such token is such a prefix. v1 therefore also classifies it as positional.

**The rest of the run is identical.**
- Both versions build the same pattern string, so they consume the same arguments and produce the same N.
- After `parse_args`, `main`, `run` and every other function are byte-identical, and the line count is unchanged.
- Hence exit code and stdout are equal. The one exception is the `checker_sha256` member, which is `sha256(open(__file__).read())` of each program's own bytes.

**The converse fails exactly where intended.** v1 returns or exits 0 on:
- `-h` and `--help`, which are help;
- unique abbreviations, which are accepted.

v1.1 exits 2 on all of these.

**Consequence for crosscheck_v1.py.** crosscheck calls R2 only as

    python -I -B R2 {--witnesses | --require-improvement} -- <abs tmp path>

Those are full names, with the path after `--`. By Lemma 3, R2 v1.1 gives the same exit code and output as R2 v1 up to `checker_sha256`. crosscheck compares `checker_sha256` only with `PINNED_SHA256[INDEP]`, which v1.1 re-pins to the new hash. The only other change in crosscheck is that pin. So crosscheck v1.1 with R2 v1.1 produces the same verdict as crosscheck v1 with R2 v1 on every input. Its printed JSON differs only in the R2 hash string.

Label: PROVED, relative to CPython 3.14.6 argparse as read, and with the Lemma 1 caveat about non-ArgumentError exceptions, which could give exit 1 and never 0.

Empirical confirmation:
- `my_r2_argv.py` runs a FIFO trap and an audit hook over 26 argv shapes, plus 6 positive controls.
- `my_r2_regression.py` runs 96 files × 8 modes (768 runs per version), comparing stdout bytes after the hash substitution.
- `my_crosscheck_controls.py` runs the three E1 controls in 2 modes and two pin-enforcement cases.
