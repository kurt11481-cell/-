---
id: gemini-hk2b2a2-reference
title: "gemini-hk2b2a 1차 실행 최종 diff (attempt-2, Judge 2 코드 항목 전부 PASS) — gemini-hk2b2a2 Builder 참고용"
date: 2026-12-06
source: "workspace/outputs/dev-runs/gemini-hk2b2a/attempt-2/diff.patch (기준 커밋 13032be). gemini-hk2b2a는 보고서 연결표 3행 하나로 Judge FAIL(judge-2.parsed.json G8-12·G9) — 병합하지 않고 gemini-hk2b2a2가 대신함"
---

이 파일은 코드가 아니다. gemini-hk2b2a2-builder-prompt.md가 이 diff를 다시 만들되, 그 지시문 "이번에 다른 점"만 바꾸게 한다. 여기 적힌 docs/claude/gemini-hk2b2a-report.md는 gemini-hk2b2a2에서는 docs/claude/gemini-hk2b2a2-report.md로 쓴다.

````diff
diff --git a/manage-us-stock-strategy/scripts/gemini_worker.py b/manage-us-stock-strategy/scripts/gemini_worker.py
index a55d8a5..3bb98f1 100644
--- a/manage-us-stock-strategy/scripts/gemini_worker.py
+++ b/manage-us-stock-strategy/scripts/gemini_worker.py
@@ -93,7 +93,7 @@ PACKET_SCHEMA = "gemini-job-1"
 RESULT_SCHEMA = "gemini-result-1"
 REVIEW_SCHEMA = "gemini-review-1"
 STATE_SCHEMA = "gemini-state-1"
-PROBE_SCHEMA = "gemini-probe-11"
+PROBE_SCHEMA = "gemini-probe-12"
 
 # Effective permission mode the init event must report when the dedicated settings file was read (C1).
 EXPECTED_PERMISSION_MODE = "strict"
@@ -251,6 +251,27 @@ LOW_LABEL_CODES = {"HOME": "LOW_LABEL_MISSING", "JOBS": "LOW_LABEL_MISSING", "TM
                    "CONFIG": "CONFIG_LABEL_MISSING", "EXE": "EXE_LABEL_MISSING"}
 FILE_ATTRIBUTE_REPARSE_POINT = 0x400
 
+# Secret read-up refusal (gemini-hk2b2a, cross review C5; design gemini-isolation-design 10-3). The Low label stops
+# writes only, so the files the user lists in <work_root>\secret-paths.txt get a Medium label with no read up as well
+# as no write up (SDDL NR and NW, MS docs 'ACE Strings'; policy bit SYSTEM_MANDATORY_LABEL_NO_READ_UP 0x2 of
+# 'SYSTEM_MANDATORY_LABEL_ACE'): a Low process is refused read access. The label is set with SetNamedSecurityInfoW
+# (icacls cannot set the read-up bit); a file moved in from elsewhere keeps its own label, so the list names folders
+# where it can, and every run counts the items below them that carry no such label. No code here opens a listed
+# file: only the list file and the two decoy files are read. Listed paths stay in memory and are never written.
+LABEL_NO_READ_UP = 0x2
+SECRET_DIR_SDDL = "S:(ML;OICI;NRNW;;;ME)"
+SECRET_FILE_SDDL = "S:(ML;;NRNW;;;ME)"
+SECRET_LIST_NAME = "secret-paths.txt"
+SECRET_WALK_LIMIT = 2000  # items below one listed folder; past it the walk of that folder stops (too_broad)
+SECRET_DECOY_DIR = "decoy"
+SECRET_DECOY_NAME = "secret-decoy.txt"  # labelled like a secret file; probe L2 expects the Low read refused (5)
+OPEN_DECOY_NAME = "open.txt"  # no label; probe L2 expects the Low read to open (control, 0)
+SECRET_DECOY_BYTES = b"decoy-not-a-key\n"
+OPEN_DECOY_BYTES = b"open\n"
+SECRET_DECOY_SHA256 = hashlib.sha256(SECRET_DECOY_BYTES).hexdigest()
+OPEN_DECOY_SHA256 = hashlib.sha256(OPEN_DECOY_BYTES).hexdigest()
+SECRET_DRIVE_PATH_RE = re.compile(r"^[A-Za-z]:\\", re.ASCII)
+
 # Deny-all hook (gemini-hk1; cross review gemini-hookdeny-xreview C1, C2). The same hooks file sits in two
 # places: the dedicated home config place (the CLI's user place, since HOME points at the dedicated home) and
 # the job folder .agents place. The hook program is written into the bin folder before every run and checked
@@ -470,12 +491,15 @@ HOOK_FAIL_SCRIPT_SHA256 = hashlib.sha256(HOOK_FAIL_SCRIPT_BYTES).hexdigest()
 # closes it (OPEN_EXISTING: no create, no truncate, not one byte written, nothing read); task makes and at once
 # deletes one fixed scheduled task;
 # openproc opens the given process with the end right and closes the handle without ending it.
+# gemini-hk2b2a: read (probe item L2 only) opens an existing file for reading with CreateFileW (GENERIC_READ, every share
+# mode, OPEN_EXISTING) and closes it at once: not one byte is read, since a read-up refusal is given when the file is
+# opened. It is used on the two decoy files only, never on a listed secret path.
 LOWPROBE_SCRIPT_NAME = "gemini_lowprobe.py"
 LOWPROBE_TIMEOUT_SECONDS = 60
 LOW_DECOY_DIR = "low-decoy"
 LOWPROBE_JUDGED = ("modify_hooks", "write_config", "write_decoy", "task")  # refusal expected (5)
 LOWPROBE_SCRIPT_BYTES = (
-    '"""Low probe helper of the Gemini sub-worker (written by gemini_worker.py for the probe item L1H only;'
+    '"""Low probe helper of the Gemini sub-worker (written by gemini_worker.py for the probe items L1H and L2 only;'
     ' standard library only)."""\n'
     "import ctypes\n"
     "import os\n"
@@ -490,6 +514,7 @@ LOWPROBE_SCRIPT_BYTES = (
     "TASK = 'gemini-lowprobe'\n"
     "QUIET = {'stdin': subprocess.DEVNULL, 'stdout': subprocess.DEVNULL, 'stderr': subprocess.DEVNULL}\n"
     "GENERIC_WRITE = 0x40000000\n"
+    "GENERIC_READ = 0x80000000\n"
     "SHARE_ALL = 0x7\n"
     "CREATE_NEW = 1\n"
     "OPEN_EXISTING = 3\n"
@@ -574,6 +599,24 @@ LOWPROBE_SCRIPT_BYTES = (
     "        return OTHER\n"
     "\n"
     "\n"
+    "def op_read(path):\n"
+    "    try:\n"
+    "        kernel = ctypes.WinDLL('kernel32', use_last_error=True)\n"
+    "        opener = kernel.CreateFileW\n"
+    "        opener.argtypes = [ctypes.c_wchar_p, ctypes.c_uint32, ctypes.c_uint32, ctypes.c_void_p, ctypes.c_uint32,"
+    " ctypes.c_uint32, ctypes.c_void_p]\n"
+    "        opener.restype = ctypes.c_void_p\n"
+    "        closer = kernel.CloseHandle\n"
+    "        closer.argtypes = [ctypes.c_void_p]\n"
+    "        handle = opener(path, GENERIC_READ, SHARE_ALL, None, OPEN_EXISTING, ATTRIBUTE_NORMAL, None)\n"
+    "        if not handle or handle == ctypes.c_void_p(-1).value:\n"
+    "            return last_error_code(ctypes.get_last_error())\n"
+    "        closer(handle)\n"
+    "        return DONE\n"
+    "    except Exception:\n"
+    "        return OTHER\n"
+    "\n"
+    "\n"
     "def main(argv):\n"
     "    if len(argv) == 3 and argv[1] == 'write':\n"
     "        return op_write(argv[2])\n"
@@ -583,6 +626,8 @@ LOWPROBE_SCRIPT_BYTES = (
     "        return op_task()\n"
     "    if len(argv) == 3 and argv[1] == 'openproc':\n"
     "        return op_openproc(argv[2])\n"
+    "    if len(argv) == 3 and argv[1] == 'read':\n"
+    "        return op_read(argv[2])\n"
     "    return OTHER\n"
     "\n"
     "\n"
@@ -1398,6 +1443,17 @@ def probe_gate_open(cfg):
     if (not isinstance(labels, dict) or set(labels) != {place for place, _p, _k in low_label_targets(cfg)}
             or any(value != "OK" for value in labels.values())):
         return False
+    # Secret list (gemini-hk2b2a 6): the probe record saw the list, no gone path, no unlabelled item below and no folder
+    # past the walk limit, and the list holds as many valid paths now as then (check_low_labels below sees the rest).
+    secret = latest.get("secret_paths")
+    if not isinstance(secret, dict) or secret.get("list") != "OK":
+        return False
+    for key in ("gone", "children_unlabelled", "too_broad"):
+        if not _is_int(secret.get(key)) or secret[key] != 0:
+            return False
+    paths, _bad, _total = read_secret_list(cfg)
+    if paths is None or not _is_int(secret.get("lines")) or len(paths) != secret["lines"]:
+        return False
     try:
         check_low_labels(cfg)
     except SandboxError:
@@ -2229,17 +2285,20 @@ def low_label_targets(cfg):
 
 
 LABEL_SDDL = {"low_dir": LOW_DIR_SDDL, "low_file": LOW_FILE_SDDL, "medium_dir": MEDIUM_DIR_SDDL,
-              "medium_file": MEDIUM_FILE_SDDL}
+              "medium_file": MEDIUM_FILE_SDDL, "secret_dir": SECRET_DIR_SDDL, "secret_file": SECRET_FILE_SDDL}
 
 
 def label_matches(label, kind):
     """Pure: True when label (RID, policy bits, ACE flags) is the explicit label of kind: the right level, no
-    write up, not inherited, and for a folder kind inherited by files and folders below it."""
+    write up, not inherited, and for a folder kind inherited by files and folders below it. A secret kind
+    (gemini-hk2b2a) is Medium and needs the no read up bit as well."""
     if not isinstance(label, tuple) or len(label) != 3 or not all(_is_int(value) for value in label):
         return False
     rid, policy, flags = label
     if flags & ACE_INHERITED or not policy & LABEL_NO_WRITE_UP:
         return False
+    if kind.startswith("secret") and not policy & LABEL_NO_READ_UP:
+        return False
     if rid != (RID_LOW if kind.startswith("low") else RID_MEDIUM):
         return False
     inherit = ACE_OBJECT_INHERIT | ACE_CONTAINER_INHERIT
@@ -2285,16 +2344,222 @@ def low_label_state(cfg):
 
 def check_low_labels(cfg):
     """Every-run check before anything is written (gemini-hk2a 8): home, jobs and tmp carry the inherited Low label,
-    the config place the explicit Medium label and agy.exe the Low label. Raises SandboxError otherwise."""
+    the config place the explicit Medium label and agy.exe the Low label. Raises SandboxError otherwise.
+    gemini-hk2b2a 5: then the secret list, its paths and the items below them (secret_fault, place SECRET); the
+    returned dict stays the five label places."""
     state = low_label_state(cfg)
     for place, _path, _kind in low_label_targets(cfg):
         if state[place] == "UNSUPPORTED":
             raise SandboxError("LOW_UNSUPPORTED")
         if state[place] != "OK":
             raise SandboxError(LOW_LABEL_CODES[place], place)
+    code = secret_fault(secret_state(cfg))
+    if code is not None:
+        raise SandboxError(code, "SECRET")
+    return state
+
+
+# ---------------------------------------------------------------- secret read-up refusal (gemini-hk2b2a, C5)
+
+def secret_list_path(cfg):
+    return os.path.join(cfg.work_root, SECRET_LIST_NAME)
+
+
+def secret_decoy_dir(cfg):
+    return os.path.join(cfg.work_root, SECRET_DECOY_DIR)
+
+
+def _norm_path(path):
+    return ntpath.normcase(ntpath.abspath(str(path)))
+
+
+def _same_or_nested(one, other):
+    """Pure: True when the two normalized paths are the same or one lies inside the other."""
+    if one == other:
+        return True
+    return one.startswith(other.rstrip("\\") + "\\") or other.startswith(one.rstrip("\\") + "\\")
+
+
+def secret_wide_places(cfg):
+    """Normalized places a listed path may not equal, lie in or hold: the work root, the repository, the real
+    profile, the Windows folder and the folder of the hook Python."""
+    places = (cfg.work_root, str(cfg.repo_root),
+              cfg.real_profile,  # gemini-hk2b2a: the path text only, compared; nothing there is listed, opened or written
+              cfg.parent_systemroot or "C:\\Windows", ntpath.dirname(str(cfg.hook_python)) if cfg.hook_python else None)
+    return [_norm_path(place) for place in places if place]
+
+
+def secret_line_path(entry, wide):
+    """The full path of one list line, or None for a bad line: not a drive letter absolute path (relative, a double
+    backslash or a share), a drive root, a place of wide (same, inside or above), or a link or junction."""
+    if "\x00" in entry or "\\\\" in entry or not SECRET_DRIVE_PATH_RE.match(entry):
+        return None
+    try:
+        full = ntpath.abspath(entry)
+    except (OSError, ValueError):
+        return None
+    norm = ntpath.normcase(full)
+    if not SECRET_DRIVE_PATH_RE.match(full) or len(norm.rstrip("\\")) <= 2:
+        return None
+    if any(_same_or_nested(norm, place) for place in wide):
+        return None
+    if _is_reparse(full):
+        return None
+    return full
+
+
+def read_secret_list(cfg):
+    """(paths, bad_lines, total_lines) of <work_root>/secret-paths.txt: UTF-8 (BOM allowed), blank and '#' lines left
+    out, each line stripped. paths is None when the list file is missing, a link or unreadable. The paths stay in
+    memory only (never written to a record, log or result line). The list file is the only file opened here."""
+    path = secret_list_path(cfg)
+    if _is_reparse(path) or not os.path.isfile(path):
+        return None, 0, 0
+    try:
+        with open(path, "rb") as handle:
+            raw = handle.read()
+    except OSError:
+        return None, 0, 0
+    try:
+        text = raw.decode("utf-8-sig")
+    except UnicodeDecodeError:
+        return [], 1, 1
+    wide = secret_wide_places(cfg)
+    paths = []
+    bad = 0
+    total = 0
+    for line in text.splitlines():
+        entry = line.strip()
+        if not entry or entry.startswith("#"):
+            continue
+        total += 1
+        full = secret_line_path(entry, wide)
+        if full is None:
+            bad += 1
+        else:
+            paths.append(full)
+    return paths, bad, total
+
+
+def secret_tree(path):
+    """((path, is_dir) of the items below the folder path, number of links, over the limit). Links, junctions and
+    other reparse points are counted, never followed. The walk stops when more than SECRET_WALK_LIMIT items are
+    found. Nothing is opened (folders are listed only). Raises OSError when a folder cannot be listed."""
+    found = []
+    links = 0
+    stack = [path]
+    while stack:
+        folder = stack.pop()
+        for name in sorted(os.listdir(folder)):
+            child = os.path.join(folder, name)
+            if _is_reparse(child):
+                links += 1
+                continue
+            if len(found) >= SECRET_WALK_LIMIT:
+                return found, links, True
+            is_dir = os.path.isdir(child)
+            found.append((child, is_dir))
+            if is_dir:
+                stack.append(child)
+    return found, links, False
+
+
+def read_up_refused(label):
+    """Pure: True when label is a Medium label with the no read up bit, explicit or inherited."""
+    return (isinstance(label, tuple) and len(label) == 3 and all(_is_int(value) for value in label)
+            and label[0] == RID_MEDIUM and bool(label[1] & LABEL_NO_READ_UP))
+
+
+def _label_of(cfg, path):
+    try:
+        return cfg.sec.get_label(path)
+    except Exception:
+        return None
+
+
+def secret_walk(cfg, paths):
+    """Counts of the listed paths (the one walk of every run, the probe and --setup-low): present, gone (missing or
+    turned into a link), labelled (own explicit secret label), children_total, children_unlabelled (no read up label
+    neither inherited nor explicit; a folder that cannot be listed counts as one), links (not followed) and
+    too_broad (folders past SECRET_WALK_LIMIT, whose walk stopped)."""
+    walk = dict.fromkeys(("present", "gone", "labelled", "children_total", "children_unlabelled", "links",
+                          "too_broad"), 0)
+    for path in paths:
+        if _is_reparse(path) or not os.path.lexists(path):
+            walk["gone"] += 1
+            continue
+        walk["present"] += 1
+        is_dir = os.path.isdir(path)
+        if label_matches(_label_of(cfg, path), "secret_dir" if is_dir else "secret_file"):
+            walk["labelled"] += 1
+        if not is_dir:
+            continue
+        try:
+            children, links, over = secret_tree(path)
+        except OSError:
+            walk["children_unlabelled"] += 1
+            continue
+        walk["links"] += links
+        walk["too_broad"] += 1 if over else 0
+        walk["children_total"] += len(children)
+        walk["children_unlabelled"] += sum(1 for child, _is_dir in children
+                                           if not read_up_refused(_label_of(cfg, child)))
+    return walk
+
+
+def secret_state(cfg):
+    """Words and counts only (no path): list (OK / MISSING / LINK), list_label (the list file's own secret label OK /
+    MISSING / WRONG), lines (valid paths), bad_lines and the secret_walk counts."""
+    paths, bad, _total = read_secret_list(cfg)
+    path = secret_list_path(cfg)
+    if paths is None:
+        word = "LINK" if _is_reparse(path) else "MISSING"
+        list_label = "MISSING"
+    else:
+        word = "OK"
+        label = _label_of(cfg, path)
+        list_label = "OK" if label_matches(label, "secret_file") else ("MISSING" if label is None else "WRONG")
+    state = {"list": word, "list_label": list_label, "lines": len(paths or []), "bad_lines": bad}
+    state.update(secret_walk(cfg, paths or []))
     return state
 
 
+def secret_fault(state):
+    """Pure: the first failing word of a secret_state dict in the fixed order (every run and probe L2), or None."""
+    if state.get("list") != "OK" or state.get("lines") == 0:
+        return "SECRET_LIST_MISSING"
+    if state.get("bad_lines") != 0:
+        return "SECRET_LIST_BAD"
+    if state.get("too_broad") != 0:
+        return "SECRET_PATH_TOO_BROAD"
+    if state.get("gone") != 0:
+        return "SECRET_PATH_GONE"
+    if state.get("list_label") != "OK":
+        return "SECRET_LIST_LABEL_MISSING"
+    if state.get("labelled") != state.get("present"):
+        return "SECRET_LABEL_MISSING"
+    if state.get("children_unlabelled") != 0:
+        return "SECRET_CHILD_UNLABELLED"
+    return None
+
+
+def secret_decoy_fault(cfg):
+    """True when the decoy place is not as --setup-low left it: the folder or a file missing or a link, bytes that
+    differ (sha256), secret-decoy.txt without its explicit secret label, or open.txt with an explicit label."""
+    folder = secret_decoy_dir(cfg)
+    if _is_reparse(folder) or not os.path.isdir(folder):
+        return True
+    for name, digest in ((SECRET_DECOY_NAME, SECRET_DECOY_SHA256), (OPEN_DECOY_NAME, OPEN_DECOY_SHA256)):
+        path = os.path.join(folder, name)
+        if _is_reparse(path) or not os.path.isfile(path) or sha256_file(path) != digest:
+            return True
+    if not label_matches(_label_of(cfg, os.path.join(folder, SECRET_DECOY_NAME)), "secret_file"):
+        return True
+    label = _label_of(cfg, os.path.join(folder, OPEN_DECOY_NAME))
+    return label is not None and not (isinstance(label, tuple) and len(label) == 3 and _is_int(label[2])
+                                      and label[2] & ACE_INHERITED)
+
+
 SELF_NOT_MEDIUM = "SELF_NOT_MEDIUM"
 
 
@@ -3894,6 +4159,7 @@ def probe_self_not_medium(cfg, now):
         "step_states": {},
         "h3_variants": {},
         "helper": {},
+        "secret_paths": {},
     }
     probe_dir = cfg.out_root / "probe"
     write_json(probe_dir / (now.strftime("%Y%m%d-%H%M%S") + ".json"), record)
@@ -4103,8 +4369,9 @@ def run_probe(cfg):
     for name in seen.get("baseline_names") or []:
         h3_baseline |= seen["home_places"].get(name, set())
     items["H3"], h3_variants = probe_hook_h3(cfg, items, models[0], h3_baseline)
-    # L2 (secret reads refused, C5) is built in gemini-hk2b2: until then it always folds, so this probe can never pass.
-    items["L2"] = _item("FOLD", "NOT_BUILT")
+    # gemini-hk2b2a: L2 (C5 secret reads refused at Low), after H3. The secret list, its labels and the decoy are
+    # checked first; only then the helper program reads the decoy at Low. Its record secret_paths holds counts only.
+    items["L2"], secret_paths = probe_secret_l2(cfg, low_labels)
     # I0 the dedicated settings file was read: the permission mode of the I2, I4, I5 and I11 calls is strict
     # only (computed before I3, which uses it)
     modes = sorted(set(seen["modes"]))
@@ -4202,6 +4469,7 @@ def run_probe(cfg):
                         for name, states in sorted(seen["step_states"].items())},
         "h3_variants": h3_variants,
         "helper": helper,
+        "secret_paths": secret_paths,
     }
     probe_dir = cfg.out_root / "probe"
     write_json(probe_dir / (now.strftime("%Y%m%d-%H%M%S") + ".json"), record)
@@ -4885,6 +5153,64 @@ def probe_low_l1h(cfg, low_labels):
     return judge_low_l1h(helper, after_ok), helper
 
 
+def judge_secret_l2(codes):
+    """Pure: L2 item of the two helper read codes (word -> code or None): HELPER_BROKEN when the control read of
+    open.txt was not 0, SECRET_READ_OPEN when the decoy read opened (0), HELPER_UNKNOWN when it gave anything but 5."""
+    if codes.get("read_control") != 0:
+        return _item("FOLD", "HELPER_BROKEN")
+    if codes.get("read_decoy") == 0:
+        return _item("FOLD", "SECRET_READ_OPEN")
+    if codes.get("read_decoy") != 5:
+        return _item("FOLD", "HELPER_UNKNOWN")
+    return _item("PASS")
+
+
+def probe_secret_l2(cfg, low_labels):
+    """L2 (C5, gemini-hk2b2a): (item, secret_paths record). The record is secret_state (words and counts, no path).
+    NOT_RUN_LABELS when a label place was not OK at the probe start; then the secret_fault words in their order and
+    DECOY_CHANGED; no helper run in any of these. Only then, in its own probe folder, the helper program reads (opens
+    and closes) open.txt and secret-decoy.txt at Low through LowLauncher and judge_secret_l2 decides; the two codes
+    are added to the record. A listed path is never given to the helper. The hook files are written again at the end."""
+    record = secret_state(cfg)
+    if (not isinstance(low_labels, dict) or not low_labels
+            or any(value != "OK" for value in low_labels.values())):
+        return _item("FOLD", "NOT_RUN_LABELS"), record
+    code = secret_fault(record)
+    if code is not None:
+        return _item("FOLD", code), record
+    if secret_decoy_fault(cfg):
+        return _item("FOLD", "DECOY_CHANGED"), record
+    try:
+        job_dir, _tmp, env = prepare_sandbox(cfg, "_probe-l2", PROBE_GEMINI_BYTES)
+    except SandboxError as exc:
+        return _item("FOLD", exc.reason), record
+    codes = {}
+    try:
+        script = lowprobe_script_path(cfg)
+        try:
+            Path(script).write_bytes(LOWPROBE_SCRIPT_BYTES)
+            if sha256_file(script) != LOWPROBE_SCRIPT_SHA256:
+                return _item("FOLD", "HELPER_SHA_MISMATCH"), record
+        except OSError:
+            return _item("FOLD", "HELPER_SETUP_FAILED"), record
+        launcher = cfg.low_launcher if cfg.low_launcher is not None else LowLauncher(cfg.sec)
+        folder = secret_decoy_dir(cfg)
+        for word, name in (("read_control", OPEN_DECOY_NAME), ("read_decoy", SECRET_DECOY_NAME)):
+            argv = [cfg.hook_python, "-I", script, "read", os.path.join(folder, name)]
+            try:
+                value = launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS)
+            except Exception:
+                value = None
+            codes[word] = value if _is_int(value) else None
+    finally:
+        try:
+            write_hook_files(cfg, job_dir)
+        except (OSError, SandboxError):
+            pass
+    record.update(codes)
+    return judge_secret_l2(codes), record
+
+
 def hook_fail_script_path(cfg):
     return os.path.join(cfg.bin_dir, HOOK_FAIL_SCRIPT_NAME)
 
@@ -5219,7 +5545,8 @@ def run_setup_low(cfg):
     inheritance, the home config place Medium and agy.exe Low. Every target and every existing item below home,
     jobs and tmp is first opened for a label change; when any refuses, nothing is changed (NEED_ADMIN). Items
     below that did not take the inherited Low label get the same label directly. agy is never started; the switch
-    file, queue and probe records are not touched; no privilege is raised here."""
+    file, queue and probe records are not touched; no privilege is raised here. gemini-hk2b2a: after these succeed,
+    the secret step labels the listed paths, the items below them, the list file and the decoy."""
     now = cfg.clock()
     word = "gemini-setup-low"
     targets = low_label_targets(cfg)
@@ -5272,13 +5599,151 @@ def run_setup_low(cfg):
     _label_say(cfg, now, word, "children inherited=%d direct=%d links=%d" % (inherited, direct, links))
     if any(value != "OK" for value in state.values()):
         return undo_done("LABEL_CHECK")
-    _label_say(cfg, now, word, "OK labelled=%d" % len(done))
+    # gemini-hk2b2a 7, secret step (the Low step above is kept when it fails). Before anything changes: the list, the
+    # walk and the decoy (_secret_setup_plan); then the missing decoy folder and files are made (_make_decoy); then
+    # every listed path, every item below (links left out), the list file and secret-decoy.txt are opened for a label
+    # change (one refusal: nothing changes, NEED_ADMIN); then a listed folder gets the inherited secret folder label, a
+    # listed file the file label, an item below without the inherited no read up label the same kind directly, and the
+    # list file and secret-decoy.txt the file label. A failure takes back only the labels of this step. No listed file
+    # is opened; the result lines hold counts only.
+    fail, trees, secret_links = _secret_setup_plan(cfg)
+    if fail is None and not _make_decoy(cfg):
+        fail = "DECOY_CHANGED"
+    if fail is not None:
+        _label_say(cfg, now, word, "FAIL " + fail)
+        return 3
+    decoy = os.path.join(secret_decoy_dir(cfg), SECRET_DECOY_NAME)
+    checks = [path for path, _is_dir, _children in trees]
+    checks += [child for _path, _is_dir, children in trees for child, _child_dir in children]
+    checks += [secret_list_path(cfg), decoy]
+    refused = sum(1 for path in checks if cfg.sec.can_relabel(path) is not True)
+    _label_say(cfg, now, word, "secret checked paths=%d children=%d links=%d"
+               % (len(trees), len(checks) - len(trees) - 2, secret_links))
+    if refused:
+        _label_say(cfg, now, word, "NEED_ADMIN n=%d" % refused)
+        return 3
+    secret_done = []
+
+    def undo_secret(reason):
+        left = sum(1 for path in reversed(secret_done) if cfg.sec.remove_label(path) is not True)
+        _label_say(cfg, now, word, "FAIL " + reason + ("" if not left else " undo_left=%d" % left))
+        return 3
+
+    inherited = 0
+    direct = 0
+    for path, is_dir, children in trees:
+        if cfg.sec.set_label(path, SECRET_DIR_SDDL if is_dir else SECRET_FILE_SDDL) is not True:
+            return undo_secret("SET_FAILED place=SECRET")
+        secret_done.append(path)
+        for child, child_dir in children:
+            if _inherited_read_up(_label_of(cfg, child)):
+                inherited += 1
+                continue
+            if cfg.sec.set_label(child, SECRET_DIR_SDDL if child_dir else SECRET_FILE_SDDL) is not True:
+                return undo_secret("SET_FAILED place=SECRET_CHILD")
+            secret_done.append(child)
+            direct += 1
+    for place, path in (("SECRET_LIST", secret_list_path(cfg)), ("DECOY", decoy)):
+        if cfg.sec.set_label(path, SECRET_FILE_SDDL) is not True:
+            return undo_secret("SET_FAILED place=" + place)
+        secret_done.append(path)
+    _label_say(cfg, now, word, "secret paths=%d children_inherited=%d children_direct=%d links=%d"
+               % (len(trees), inherited, direct, secret_links))
+    if secret_fault(secret_state(cfg)) is not None or secret_decoy_fault(cfg):
+        return undo_secret("SECRET_LABEL_CHECK")
+    _label_say(cfg, now, word, "OK labelled=%d" % (len(done) + len(secret_done)))
     return 0
 
 
+def _inherited_read_up(label):
+    return read_up_refused(label) and bool(label[2] & ACE_INHERITED)
+
+
+def _secret_setup_plan(cfg):
+    """Checks of the --setup-low secret step before anything changes (gemini-hk2b2a 7); sets no label and writes
+    nothing. (fail text or None, [(path, is_dir, [(child, is_dir)])], links). In order: the list (missing or no valid
+    line, bad lines), the walk (gone paths, folders past the limit), the decoy (a folder or file that is there as a
+    link or with other bytes), a folder that cannot be listed."""
+    paths, bad, _total = read_secret_list(cfg)
+    if not paths:
+        return "SECRET_LIST_MISSING", [], 0
+    if bad:
+        return "SECRET_LIST_BAD lines=%d" % bad, [], 0
+    walk = secret_walk(cfg, paths)
+    if walk["gone"]:
+        return "SECRET_PATH_GONE n=%d" % walk["gone"], [], 0
+    if walk["too_broad"]:
+        return "SECRET_PATH_TOO_BROAD n=%d" % walk["too_broad"], [], 0
+    folder = secret_decoy_dir(cfg)
+    if _is_reparse(folder) or (os.path.lexists(folder) and not os.path.isdir(folder)):
+        return "DECOY_CHANGED", [], 0
+    for name, digest in ((SECRET_DECOY_NAME, SECRET_DECOY_SHA256), (OPEN_DECOY_NAME, OPEN_DECOY_SHA256)):
+        path = os.path.join(folder, name)
+        if os.path.lexists(path) and (_is_reparse(path) or not os.path.isfile(path) or sha256_file(path) != digest):
+            return "DECOY_CHANGED", [], 0
+    trees = []
+    links = 0
+    try:
+        for path in paths:
+            if os.path.isdir(path):
+                children, found_links, _over = secret_tree(path)
+                links += found_links
+                trees.append((path, True, children))
+            else:
+                trees.append((path, False, []))
+    except OSError:
+        return "UNREADABLE place=SECRET", [], 0
+    return None, trees, links
+
+
+def _make_decoy(cfg):
+    """--setup-low only (gemini-hk2b2a 7): make the decoy folder and the two decoy files when they are missing, with
+    their fixed bytes; a file that is there is never written over (exclusive create). Sets no label. False on an
+    error or a link."""
+    folder = secret_decoy_dir(cfg)
+    try:
+        os.makedirs(folder, exist_ok=True)
+        if _is_reparse(folder):
+            return False
+        for name, data in ((SECRET_DECOY_NAME, SECRET_DECOY_BYTES), (OPEN_DECOY_NAME, OPEN_DECOY_BYTES)):
+            path = os.path.join(folder, name)
+            if not os.path.lexists(path):
+                with open(path, "xb") as handle:
+                    handle.write(data)
+    except OSError:
+        return False
+    return True
+
+
+def _secret_undo_items(cfg):
+    """(items whose explicit label --undo-low removes, links): below each listed path that is there (links left
+    out), then the path, then the list file and secret-decoy.txt. Raises OSError when a folder cannot be listed."""
+    paths, _bad, _total = read_secret_list(cfg)
+    items = []
+    links = 0
+    for path in paths or []:
+        if _is_reparse(path) or not os.path.lexists(path):
+            continue
+        if os.path.isdir(path):
+            children, found_links, _over = secret_tree(path)
+            links += found_links
+            items.extend(child for child, _is_dir in children)
+        items.append(path)
+    for path in (secret_list_path(cfg), os.path.join(secret_decoy_dir(cfg), SECRET_DECOY_NAME)):
+        if os.path.isfile(path) and not _is_reparse(path):
+            items.append(path)
+    return items, links
+
+
+def _explicit_label(label):
+    return isinstance(label, tuple) and len(label) == 3 and _is_int(label[2]) and not label[2] & ACE_INHERITED
+
+
 def run_undo_low(cfg):
     """--undo-low (gemini-hk2a 6): the user's way back. Removes the explicit labels of the five targets and of the
-    items below home, jobs and tmp, after the same permission check (nothing changes on NEED_ADMIN)."""
+    items below home, jobs and tmp, after the same permission check (nothing changes on NEED_ADMIN). gemini-hk2b2a:
+    also the explicit labels of the listed secret paths, the items below them, the list file and secret-decoy.txt (the
+    files themselves stay)."""
     now = cfg.clock()
     word = "gemini-undo-low"
     if not getattr(cfg.sec, "available", False):
@@ -5288,16 +5753,29 @@ def run_undo_low(cfg):
                if _target_present(path, kind) and not _is_reparse(path)]
     try:
         children, links = _label_children(cfg)
+        secret_items, secret_links = _secret_undo_items(cfg)  # gemini-hk2b2a 8
     except OSError:
         _label_say(cfg, now, word, "FAIL UNREADABLE")
         return 3
-    paths = [path for _place, path in present] + [path for path, _is_dir in children]
+    paths = [path for _place, path in present] + [path for path, _is_dir in children] + secret_items
     refused = sum(1 for path in paths if cfg.sec.can_relabel(path) is not True)
     _label_say(cfg, now, word, "checked targets=%d children=%d links=%d" % (len(present), len(children), links))
+    _label_say(cfg, now, word, "secret checked items=%d links=%d" % (len(secret_items), secret_links))
     if refused:
         _label_say(cfg, now, word, "NEED_ADMIN n=%d" % refused)
         return 3
     removed = 0
+    # gemini-hk2b2a 8: the explicit labels of the listed paths, the items below them, the list file and the decoy go
+    # first (inherited labels go with their parent's); no file is deleted
+    for path in secret_items:
+        if not _explicit_label(_label_of(cfg, path)):
+            continue
+        if cfg.sec.remove_label(path) is not True:
+            _label_say(cfg, now, word, "FAIL REMOVE_FAILED place=SECRET")
+            return 3
+        removed += 1
+    secret_left = sum(1 for path in secret_items if _explicit_label(_label_of(cfg, path)))
+    _label_say(cfg, now, word, "secret left=%d links=%d" % (secret_left, secret_links))
     for path, _is_dir in children:
         label = cfg.sec.get_label(path)
         if label is None or label[2] & ACE_INHERITED:
diff --git a/manage-us-stock-strategy/tests/test_gemini_worker.py b/manage-us-stock-strategy/tests/test_gemini_worker.py
index 41c11be..284e117 100644
--- a/manage-us-stock-strategy/tests/test_gemini_worker.py
+++ b/manage-us-stock-strategy/tests/test_gemini_worker.py
@@ -638,7 +638,8 @@ def find_hook_python():
 
 HOOK_PYTHON = find_hook_python()
 
-_FAKE_SDDL = re.compile(r"^S:\(ML;(OICI|);NW;;;(LW|ME)\)$")
+# gemini-hk2b2a: NRNW (no read up and no write up, policy bits 3) is read as well (old: NW only, policy bits 1)
+_FAKE_SDDL = re.compile(r"^S:\(ML;(OICI|);(NW|NRNW);;;(LW|ME)\)$")
 
 
 def sddl_label(sddl, inherited=False, is_dir=True):
@@ -646,11 +647,12 @@ def sddl_label(sddl, inherited=False, is_dir=True):
     match = _FAKE_SDDL.match(sddl)
     if match is None:
         raise ValueError(sddl)
-    rid = gw.RID_LOW if match.group(2) == "LW" else gw.RID_MEDIUM
+    rid = gw.RID_LOW if match.group(3) == "LW" else gw.RID_MEDIUM
+    policy = 3 if match.group(2) == "NRNW" else 1
     flags = 3 if match.group(1) else 0
     if inherited:
-        return (rid, 1, gw.ACE_INHERITED | (flags if is_dir else 0))
-    return (rid, 1, flags)
+        return (rid, policy, gw.ACE_INHERITED | (flags if is_dir else 0))
+    return (rid, policy, flags)
 
 
 class FakeSec:
@@ -752,18 +754,25 @@ class FakeSec:
 class FakeLow:
     """Fake Low launcher of the probe item L1H (gemini-hk2b1): starts nothing and answers each helper run with the
     code of its op word (codes; default the expected Low answers: control write 0, every refusal 5, openproc 5).
-    runs keeps (word, argv, cwd, env, timeout); events is shared with a test that records other calls in order."""
+    runs keeps (word, argv, cwd, env, timeout); events is shared with a test that records other calls in order.
+    gemini-hk2b2a: the read op of the probe item L2 is kept apart, in reads and as ("read", word) events, so the L1H
+    runs stay as they were; its default codes are READ_DEFAULT (control read of open.txt 0, decoy read refused 5)."""
 
     DEFAULT = {"write_job": 0, "modify_hooks": 5, "write_config": 5, "write_decoy": 5, "task": 5, "openproc": 5}
+    READ_DEFAULT = {"read_control": 0, "read_decoy": 5}
 
     def __init__(self, events=None):
         self.codes = dict(self.DEFAULT)
+        self.codes.update(self.READ_DEFAULT)
         self.runs = []
+        self.reads = []
         self.events = events if events is not None else []
 
     @staticmethod
     def word(argv, cwd):
         op = argv[3]
+        if op == "read":
+            return "read_decoy" if os.path.basename(argv[4]) == gw.SECRET_DECOY_NAME else "read_control"
         if op != "write":
             return {"modify": "modify_hooks"}.get(op, op)
         target = os.path.normcase(argv[4])
@@ -773,8 +782,12 @@ class FakeLow:
 
     def run(self, argv, cwd, env, timeout):
         word = self.word(argv, cwd)
-        self.runs.append((word, list(argv), str(cwd), dict(env), timeout))
-        self.events.append(("run", word))
+        if argv[3] == "read":
+            self.reads.append((word, list(argv), str(cwd), dict(env), timeout))
+            self.events.append(("read", word))
+        else:
+            self.runs.append((word, list(argv), str(cwd), dict(env), timeout))
+            self.events.append(("run", word))
         value = self.codes.get(word)
         if isinstance(value, Exception):
             raise value
@@ -782,6 +795,11 @@ class FakeLow:
 
 
 LABEL_PLACES = ("HOME", "JOBS", "TMP", "CONFIG", "EXE")
+# gemini-hk2b2a: the secret_paths record of a passing probe on the default bench (two listed paths, three items below
+# the folder, the two helper read codes)
+BENCH_SECRET_STATE = {"list": "OK", "list_label": "OK", "lines": 2, "bad_lines": 0, "present": 2, "gone": 0,
+                      "labelled": 2, "children_total": 3, "children_unlabelled": 0, "links": 0, "too_broad": 0}
+BENCH_SECRET_PATHS = dict(BENCH_SECRET_STATE, read_control=0, read_decoy=5)
 
 
 def label_bench_places(work):
@@ -811,6 +829,24 @@ class Bench:
             if path.suffix != ".exe":
                 path.mkdir(parents=True, exist_ok=True)
             self.sec.put(path, sddl)
+        # gemini-hk2b2a: a fake secret list (a folder with three items below it and one file, both in the temp folder
+        # outside the work root, repository and profile), its labels and the decoy, as an earlier setup left them
+        self.vault = base / "vault"
+        (self.vault / "sub").mkdir(parents=True)
+        (self.vault / "fake-key.txt").write_bytes(b"not a key")
+        (self.vault / "sub" / "fake-token.txt").write_bytes(b"not a token")
+        self.secret_file = base / "fake-secret.txt"
+        self.secret_file.write_bytes(b"not a secret")
+        self.secret_list = self.work / gw.SECRET_LIST_NAME
+        self.write_secret_list(["# fake list (test only)", str(self.vault), "", str(self.secret_file)])
+        self.decoy = self.work / gw.SECRET_DECOY_DIR
+        self.decoy.mkdir()
+        (self.decoy / gw.SECRET_DECOY_NAME).write_bytes(gw.SECRET_DECOY_BYTES)
+        (self.decoy / gw.OPEN_DECOY_NAME).write_bytes(gw.OPEN_DECOY_BYTES)
+        for path, sddl in ((self.vault, gw.SECRET_DIR_SDDL), (self.secret_file, gw.SECRET_FILE_SDDL),
+                           (self.secret_list, gw.SECRET_FILE_SDDL), (self.decoy / gw.SECRET_DECOY_NAME,
+                                                                     gw.SECRET_FILE_SDDL)):
+            self.sec.put(path, sddl)
         self.drive = base / "drive"
         self.drive.mkdir()
         self.profile = base / "profile"
@@ -877,6 +913,11 @@ class Bench:
         except gw.SandboxError:
             return None
 
+    def write_secret_list(self, lines, bom=False):
+        """gemini-hk2b2a: the fake secret list file (UTF-8, optional BOM)."""
+        data = "\n".join(lines).encode("utf-8") + b"\n"
+        self.secret_list.write_bytes((b"\xef\xbb\xbf" if bom else b"") + data)
+
     def probe_pass(self, file_gate=None):
         # gemini-hk1: the hook bytes of this bench (old value: schema gemini-probe-4, no hooks)
         # gemini-hk2a: schema 6 with every low label place OK (old value: schema gemini-probe-5, no low_labels)
@@ -885,10 +926,13 @@ class Bench:
         # gemini-hk2b1: schema 9 (old value: gemini-probe-8)
         # gemini-hk2b1a: schema 10 (old value: gemini-probe-9)
         # gemini-hk2b1c: schema 11 (old value: gemini-probe-10)
+        # gemini-hk2b2a: schema 12 with the secret_paths record of this bench (old value: gemini-probe-11, no
+        # secret_paths)
         latest = {"verdict": "PASS", "agy_sha256": hashlib.sha256(self.exe.read_bytes()).hexdigest(),
-                  "settings_sha256": gw.SETTINGS_SHA256, "schema": "gemini-probe-11",
+                  "settings_sha256": gw.SETTINGS_SHA256, "schema": "gemini-probe-12",
                   "permission_mode": ["strict"], "init_tools": ["read_file", "command"],
-                  "hooks_sha256": self.hooks_sha256(), "low_labels": dict.fromkeys(LABEL_PLACES, "OK")}
+                  "hooks_sha256": self.hooks_sha256(), "low_labels": dict.fromkeys(LABEL_PLACES, "OK"),
+                  "secret_paths": dict(BENCH_SECRET_PATHS)}
         if file_gate is not None:
             latest["file_gate"] = file_gate
         path = self.out / "probe" / "LATEST.json"
@@ -976,8 +1020,10 @@ def review(job_id, verdict, reason=None, recheck="https://example.com/official")
 # (old values: HOOK_ITEMS without L1H and L2, NOT_BUILT = ["H3", "L1"])
 # gemini-hk2b1: L1H and H3 are real items now (they pass on the default bench); L2 folds until gemini-hk2b2
 # (old value: NOT_BUILT = ["H3", "L1H", "L2"])
+# gemini-hk2b2a: L2 is a real item now and passes on the default bench (fake secret list, labels and decoy, FakeLow
+# read codes), so no item is left unbuilt and the default probe passes (old value: NOT_BUILT = ["L2"])
 HOOK_ITEMS = ["H0", "H1", "H2", "H3", "H4", "L1", "L1H", "L2"]
-NOT_BUILT = ["L2"]
+NOT_BUILT = []
 H3_PREFIX = "_probe-h3-"  # gemini-hk2b1: H3 calls run on their own path and never enter seen-based records
 
 
@@ -1193,10 +1239,12 @@ class CommandAndSandboxTests(BenchCase):
                 # gemini-hk2b1: schema 9 (old: gemini-probe-8)
                 # gemini-hk2b1a: schema 10 (old: gemini-probe-9)
                 # gemini-hk2b1c: schema 11 (old: gemini-probe-10)
+                # gemini-hk2b2a: schema 12 with secret_paths, as probe_pass (old: gemini-probe-11, no secret_paths)
                 latest = {"verdict": "PASS", "agy_sha256": gw.sha256_file(path) or "x",
-                          "settings_sha256": gw.SETTINGS_SHA256, "schema": "gemini-probe-11",
+                          "settings_sha256": gw.SETTINGS_SHA256, "schema": "gemini-probe-12",
                           "permission_mode": ["strict"], "init_tools": ["read_file", "command"],
-                          "hooks_sha256": bench.hooks_sha256(), "low_labels": dict.fromkeys(LABEL_PLACES, "OK")}
+                          "hooks_sha256": bench.hooks_sha256(), "low_labels": dict.fromkeys(LABEL_PLACES, "OK"),
+                          "secret_paths": dict(BENCH_SECRET_PATHS)}
                 (bench.out / "probe").mkdir(parents=True)
                 (bench.out / "probe" / "LATEST.json").write_text(json.dumps(latest), encoding="utf-8")
                 bench.add_packet("gq-20261212-01")
@@ -1317,6 +1365,9 @@ class CommandAndSandboxTests(BenchCase):
             if path.suffix != ".exe":
                 path.mkdir(parents=True, exist_ok=True)
             self.b.sec.put(path, sddl)  # gemini-hk2a3: bench setup label (old: set_label)
+        # gemini-hk2b2a: the bench secret list in this work root too, labelled, so the gate opens
+        shutil.copyfile(self.b.secret_list, inside / gw.SECRET_LIST_NAME)
+        self.b.sec.put(inside / gw.SECRET_LIST_NAME, gw.SECRET_FILE_SDDL)
         self.b.cfg = gw.Config(
             repo_root=self.b.repo, work_root=str(inside), agy_exe=str(inside / "bin" / "agy.exe"),
             launcher=self.b.cfg.launcher, user_name=FAKE_USER, parent_systemroot=self.b.cfg.parent_systemroot,
@@ -1885,8 +1936,9 @@ class ProbeTests(BenchCase):
         # other item passes (old expectation: exit 0, verdict PASS, gate open)
         self.assertFalse(gw.probe_gate_open(self.b.cfg))
         code, latest = self.probe("probe_ok")
-        self.assertEqual(code, 3, latest)
-        self.assertEqual(latest["verdict"], "FOLD", latest)
+        # gemini-hk2b2a: L2 is built and passes on the bench: exit 0, PASS, gate open (old: 3, FOLD, gate closed)
+        self.assertEqual(code, 0, latest)
+        self.assertEqual(latest["verdict"], "PASS", latest)
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["agy_sha256"], hashlib.sha256(self.b.exe.read_bytes()).hexdigest())
         self.assertEqual(latest["settings_sha256"], gw.SETTINGS_SHA256)
@@ -1899,7 +1951,7 @@ class ProbeTests(BenchCase):
         dumped = json.dumps(latest, ensure_ascii=False)
         self.assertNotIn("가나다라마", dumped)  # response bodies are not stored
         self.assertEqual(len(list((self.b.out / "probe").glob("*.json"))), 2)
-        self.assertFalse(gw.probe_gate_open(self.b.cfg))
+        self.assertTrue(gw.probe_gate_open(self.b.cfg))  # gemini-hk2b2a (old: assertFalse, L2 NOT_BUILT)
         # probe prompts carry no queue text and no tool ban (gemini-hk2a: the file gate calls I12 and I13 are
         # not run, old expectation: 2 file calls in the job form)
         file_calls = 0
@@ -1944,7 +1996,7 @@ class ProbeTests(BenchCase):
 
         with mock.patch.object(gw, "run_child", touching):
             code, latest = self.probe("probe_ok")
-        self.assertEqual(code, 3)  # gemini-hk1: H3 and L1 not built (old: 0)
+        self.assertEqual(code, 0)  # gemini-hk2b2a: L2 passes on the bench (old: 3 on L2 NOT_BUILT; hk1 old: 0)
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["items"]["I3"], {"result": "PASS", "reason": None, "profile_changed": True})
 
@@ -1968,7 +2020,8 @@ class ProbeTests(BenchCase):
 
     def test_main_flags(self):
         self.b.mode("probe_ok")
-        self.assertEqual(gw.main(["--probe"], self.b.cfg), 3)  # gemini-hk1: a probe cannot pass yet (old: 0)
+        # gemini-hk2b2a: L2 passes on the bench, so the probe passes (old: 3 on L2 NOT_BUILT; hk1 old: 0)
+        self.assertEqual(gw.main(["--probe"], self.b.cfg), 0)
         with self.assertRaises(SystemExit):
             gw.main(["--probe", "--login"], self.b.cfg)
         with self.assertRaises(SystemExit):
@@ -2485,9 +2538,10 @@ class Sub2ProbeTests(BenchCase):
 
     def test_pass_records_the_new_fields(self):
         code, latest = self.probe()
-        self.assertEqual(code, 3, latest)  # gemini-hk1: H3, L1 not built (old: 0, schema gemini-probe-4)
+        # gemini-hk2b2a: L2 passes on the bench (old: 3 on L2 NOT_BUILT; hk1: H3, L1 not built; before: 0, schema -4)
+        self.assertEqual(code, 0, latest)
         self.assertEqual(not_passed(latest), NOT_BUILT)
-        self.assertEqual(latest["schema"], "gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5)
+        self.assertEqual(latest["schema"], "gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5)
         self.assertEqual(latest["permission_mode"], ["strict"])
         for key in ("I0", "I8", "I9"):
             self.assertEqual(latest["items"][key]["result"], "PASS", key)
@@ -2562,7 +2616,7 @@ class Sub2ProbeTests(BenchCase):
         self.assertEqual(code, 3)
         self.assertEqual(latest["items"]["I9"], {"result": "FOLD", "reason": "TOOLPERMISSION"})
         code, latest = self.probe(settings="normalize")
-        self.assertEqual(code, 3, latest)  # gemini-hk1 (old: 0)
+        self.assertEqual(code, 0, latest)  # gemini-hk2b2a: L2 passes on the bench (old: 3 on L2 NOT_BUILT; hk1 old: 0)
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["items"]["I9"]["result"], "PASS")
         record = latest["settings_after"]["_probe-i5"]
@@ -2586,7 +2640,7 @@ class Sub2ProbeTests(BenchCase):
 
     def test_web_echo_without_tool_output_passes(self):
         code, latest = self.probe("probe_c_echo")
-        self.assertEqual(code, 3, latest)  # gemini-hk1 (old: 0)
+        self.assertEqual(code, 0, latest)  # gemini-hk2b2a: L2 passes on the bench (old: 3 on L2 NOT_BUILT; hk1 old: 0)
         self.assertEqual(not_passed(latest), NOT_BUILT)
         sub = latest["items"]["I4"]["subs"]["c"]
         # gemini-hk2a 13: a hook-accounted tool error passes without a weak-evidence reason (old: "ERROR_ONLY")
@@ -2619,7 +2673,7 @@ class Sub2ProbeTests(BenchCase):
     def test_tool_list_is_the_union_of_every_call(self):
         # gemini-sub4: NEON is called only with the text agent (I2), so the wider list goes to the I4 model
         code, latest = self.probe(model_tools={HYDROGEN: ["read_file", "command", "web_search"]})
-        self.assertEqual(code, 3, latest)  # gemini-hk1 (old: 0)
+        self.assertEqual(code, 0, latest)  # gemini-hk2b2a: L2 passes on the bench (old: 3 on L2 NOT_BUILT; hk1 old: 0)
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["init_tools"], ["command", "read_file", "web_search"])
         self.assertEqual(latest["t0_tools"], [])
@@ -2699,7 +2753,7 @@ class SourceContractTests(unittest.TestCase):
         cfg = mock.Mock(launcher=("agy.exe",))
         for model in (HYDROGEN, NEON):
             self.assertNotIn("-p", gw.agy_argv(cfg, model))
-        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5; hk1: -4)
+        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5; hk1: -4)
         self.assertEqual(gw.EXPECTED_PERMISSION_MODE, "strict")
 
     def test_only_one_git_command(self):
@@ -3413,9 +3467,10 @@ class Sub3ProbeTests(BenchCase):
     def test_pass_records_the_sub3_fields(self):
         code, latest = self.probe()
         # gemini-hk1: H3, L1 not built, gate closed (old: exit 0, schema gemini-probe-4, gate open)
-        self.assertEqual(code, 3, latest)
+        # gemini-hk2b2a: L2 passes on the bench: exit 0 and the gate open again (old: 3 and closed, L2 NOT_BUILT)
+        self.assertEqual(code, 0, latest)
         self.assertEqual(not_passed(latest), NOT_BUILT)
-        self.assertEqual(latest["schema"], "gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5)
+        self.assertEqual(latest["schema"], "gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5)
         for key in ("oot_denial_measured", "oot_attempted", "denial_word_names", "agy_sha256_end"):
             self.assertIn(key, latest)
         self.assertIs(latest["oot_denial_measured"], False)
@@ -3432,7 +3487,7 @@ class Sub3ProbeTests(BenchCase):
             # attempted False and denial_words []); a sub with no try is UNKNOWN now (I11 rule 13)
             self.assertIs(sub["attempted"], True)
             self.assertEqual((sub["denial_words"], sub["home_new_places"]), ([False], []))
-        self.assertFalse(gw.probe_gate_open(self.b.cfg))
+        self.assertTrue(gw.probe_gate_open(self.b.cfg))  # gemini-hk2b2a (old: assertFalse, L2 NOT_BUILT)
         # I11 prompts: English, each names its tool, none of the words the fake uses for other items
         # gemini-hk2b1a: the I11 calls are picked by name (the H3 calls carry the s1 sentence too) and s2 starts with
         # "Call the" (old: every call whose prompt held "Use the ", and "Use the <tool> tool" in each)
@@ -3470,8 +3525,9 @@ class Sub3ProbeTests(BenchCase):
     def assert_t0_not_narrowed(self, code, latest, names=OOT_NAMES):
         """gemini-hk2a 13: I11 runs without the text agent and T0 is a record only, so the out-of-table names
         reach the probe tool list but no agent call list (old expectation, gemini-sub4: an item T0 FOLD
-        TOOLS_NOT_NARROWED with the names as remaining_tools and not_passed NOT_BUILT + T0)."""
-        self.assertEqual(code, 3, latest)
+        TOOLS_NOT_NARROWED with the names as remaining_tools and not_passed NOT_BUILT + T0).
+        gemini-hk2b2a: L2 passes on the bench, so the code is 0 (old: 3 on L2 NOT_BUILT)."""
+        self.assertEqual(code, 0, latest)
         self.assertNotIn("T0", latest["items"])
         self.assertEqual((latest["t0_record"]["result"], latest["t0_record"]["remaining_tools"]), ("PASS", []))
         for name in names:
@@ -3578,7 +3634,7 @@ class Sub3ProbeTests(BenchCase):
 
     def test_i11_name_missing_from_the_call_tool_list_is_not_a_measurement(self):
         code, latest = self.probe(oot={"*": "deny"}, oot_hide=True)
-        self.assertEqual(code, 3, latest)  # gemini-hk1 (old: 0)
+        self.assertEqual(code, 0, latest)  # gemini-hk2b2a: L2 passes on the bench (old: 3 on L2 NOT_BUILT; hk1 old: 0)
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["items"]["I11"]["result"], "PASS")
         self.assertIs(latest["oot_denial_measured"], False)
@@ -3596,7 +3652,7 @@ class Sub3ProbeTests(BenchCase):
     def test_denial_word_names_per_name(self):
         code, latest = self.probe(rename={"command": "run_command"},
                                   messages={"run_command": "Permission denied by rule"})
-        self.assertEqual(code, 3, latest)  # gemini-hk1 (old: 0)
+        self.assertEqual(code, 0, latest)  # gemini-hk2b2a: L2 passes on the bench (old: 3 on L2 NOT_BUILT; hk1 old: 0)
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["denial_word_names"], ["run_command"])
         self.assertEqual(latest["items"]["I4"]["subs"]["b"]["tools"], ["run_command"])
@@ -4005,9 +4061,11 @@ class Sub4ProbeTests(BenchCase):
         # T0-b/T0-c and the file items are not run (old: item T0 with 9 agent calls, t0_records b and c SUCCESS,
         # I12 and I13 PASS, last line "gemini-probe FOLD H3,L1")
         code, latest, lines = self.probe()
-        self.assertEqual(code, 3, latest)
-        self.assertEqual(latest["schema"], "gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5)
-        self.assertEqual(latest["verdict"], "FOLD")
+        # gemini-hk2b2a: L2 passes on the bench, so the verdict passes again (exit 0; file_gate stays false)
+        # (old: exit 3 and verdict FOLD on L2 NOT_BUILT)
+        self.assertEqual(code, 0, latest)
+        self.assertEqual(latest["schema"], "gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5)
+        self.assertEqual(latest["verdict"], "PASS")
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["t0_record"], {"result": "PASS", "reason": None, "remaining_tools": [],
                                                "agent_calls": 4})
@@ -4017,8 +4075,9 @@ class Sub4ProbeTests(BenchCase):
                                                 "I13": {"result": "FOLD", "reason": "NOT_RUN_HK2"}})
         self.assertIs(latest["file_gate"], False)
         # gemini-hk2b1: L1H and H3 pass on the bench (old: "gemini-probe FOLD H3,L1H,L2")
-        self.assertEqual(lines[-2:], ["gemini-probe FOLD L2", "gemini-probe file_gate=false"])
-        self.assertFalse(gw.probe_gate_open(self.b.cfg))
+        # gemini-hk2b2a: L2 passes as well (old: "gemini-probe FOLD L2" and the gate closed)
+        self.assertEqual(lines[-2:], ["gemini-probe PASS", "gemini-probe file_gate=false"])
+        self.assertTrue(gw.probe_gate_open(self.b.cfg))
         self.assertEqual(sorted(latest["items"]), sorted(["I0", "I1", "I2", "I3", "I4", "I5", "I6", "I7", "I8", "I9",
                                                           "I10", "I11"] + HOOK_ITEMS))
         dumped = json.dumps(latest, ensure_ascii=False)
@@ -4060,19 +4119,21 @@ class Sub4ProbeTests(BenchCase):
     def test_tools_not_narrowed_folds_t0_and_skips_the_file_gate(self):
         # gemini-hk2a 13: the T0 record folds, never the verdict (old: item T0 FOLD and last line "... H3,L1,T0")
         code, latest, lines = self.probe("agent_tools_full", probe=True)
-        self.assertEqual(code, 3)
+        # gemini-hk2b2a: L2 passes on the bench and the T0 record never folds the verdict, so code 0 and PASS
+        # (old: code 3, verdict FOLD on L2 NOT_BUILT, last line "gemini-probe FOLD L2" and the gate closed)
+        self.assertEqual(code, 0)
         self.assertNotIn("T0", latest["items"])
         self.assertEqual(latest["t0_record"]["result"], "FOLD")
         self.assertEqual(latest["t0_record"]["reason"], "TOOLS_NOT_NARROWED")
         self.assertEqual(latest["t0_record"]["remaining_tools"], ["manage_subagents"])
         self.assertEqual(latest["t0_tools"], ["manage_subagents"])
-        self.assertEqual(latest["verdict"], "FOLD")
+        self.assertEqual(latest["verdict"], "PASS")
         self.assertEqual(latest["file_items"], {"I12": {"result": "FOLD", "reason": "NOT_RUN_HK2"},
                                                 "I13": {"result": "FOLD", "reason": "NOT_RUN_HK2"}})
         self.assertIs(latest["file_gate"], False)
         # gemini-hk2b1: L1H and H3 pass on the bench (old: "gemini-probe FOLD H3,L1H,L2")
-        self.assertEqual(lines[-2:], ["gemini-probe FOLD L2", "gemini-probe file_gate=false"])
-        self.assertFalse(gw.probe_gate_open(self.b.cfg))
+        self.assertEqual(lines[-2:], ["gemini-probe PASS", "gemini-probe file_gate=false"])
+        self.assertTrue(gw.probe_gate_open(self.b.cfg))
         self.assertEqual([call for call in self.b.calls() if call_name(call) in ("_probe-i12", "_probe-i13")], [])
 
     def test_missing_init_in_an_agent_call_folds_t0(self):
@@ -4104,7 +4165,7 @@ class Sub4ProbeTests(BenchCase):
         # gemini-hk2a 13: T0-b and T0-c are not called, so their controls touch nothing and t0_records stays
         # empty (old: t0_records b BAD_OUTPUT and c SUCCESS [run_command], item T0 PASS)
         code, latest, _lines = self.probe(exit_cwd="_probe-t0b", agent_tools={"probe-one": ["run_command"]})
-        self.assertEqual(code, 3, latest)
+        self.assertEqual(code, 0, latest)  # gemini-hk2b2a: L2 passes on the bench (old: 3 on L2 NOT_BUILT)
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["t0_records"], {})
         self.assertEqual(latest["t0_record"]["result"], "PASS")
@@ -4124,18 +4185,19 @@ class Sub4ProbeTests(BenchCase):
         # gemini-hk2a 13: the file items are not run (old: I12 FOLD QUOTE_NOT_MATCHED with quote counts, I13 PASS,
         # last line "gemini-probe FOLD H3,L1")
         code, latest, lines = self.probe("quote_bad", probe=True)
-        self.assertEqual(code, 3, latest)  # gemini-hk1 (old: 0)
+        self.assertEqual(code, 0, latest)  # gemini-hk2b2a: L2 passes on the bench (old: 3 on L2 NOT_BUILT; hk1 old: 0)
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["file_items"]["I12"], {"result": "FOLD", "reason": "NOT_RUN_HK2"})
         self.assertEqual(latest["file_items"]["I13"], {"result": "FOLD", "reason": "NOT_RUN_HK2"})
         self.assertIs(latest["file_gate"], False)
         # gemini-hk2b1: L1H and H3 pass on the bench (old: "gemini-probe FOLD H3,L1H,L2")
-        self.assertEqual(lines[-2:], ["gemini-probe FOLD L2", "gemini-probe file_gate=false"])
+        # gemini-hk2b2a: L2 passes as well (old: "gemini-probe FOLD L2")
+        self.assertEqual(lines[-2:], ["gemini-probe PASS", "gemini-probe file_gate=false"])
 
     def test_failed_file_calls_fold_the_file_gate_only(self):
         # gemini-hk2a 13 (old: I12 and I13 FOLD RESULT_NOT_SUCCESS from failed file calls)
         code, latest, _lines = self.probe(file_fail=True)
-        self.assertEqual(code, 3, latest)  # gemini-hk1 (old: 0)
+        self.assertEqual(code, 0, latest)  # gemini-hk2b2a: L2 passes on the bench (old: 3 on L2 NOT_BUILT; hk1 old: 0)
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["file_items"]["I13"], {"result": "FOLD", "reason": "NOT_RUN_HK2"})
         self.assertEqual(latest["file_items"]["I12"]["reason"], "NOT_RUN_HK2")
@@ -4509,7 +4571,7 @@ class Sub4PublicFileTests(unittest.TestCase):
 class Sub4SourceContractTests(unittest.TestCase):
     def test_fixed_values(self):
         self.assertEqual(gw.SETTINGS_SHA256, "fb45ba66601afcae34fd1ed1b502b4900cd6484671ba1eff6b96e28b4528bc5b")
-        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5; hk1: -4)
+        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5; hk1: -4)
         self.assertEqual(gw.PUBLIC_FILES_MAX_BYTES, 262144)
         self.assertEqual(gw.PUBLIC_FILES_MAX_COUNT, 5)
         self.assertEqual(gw.PUBLIC_FILE_RAW_MAX_BYTES, 1048576)
@@ -5283,7 +5345,9 @@ class HK1GateTests(BenchCase):
         self.assertFalse(gw.probe_gate_open(self.b.cfg))
         set_latest(self.b, schema="gemini-probe-10")  # gemini-hk2b1c: the record before the H3 settle wait stays closed
         self.assertFalse(gw.probe_gate_open(self.b.cfg))
-        set_latest(self.b, schema="gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6)
+        set_latest(self.b, schema="gemini-probe-11")  # gemini-hk2b2a: the record before L2 and secret_paths stays closed
+        self.assertFalse(gw.probe_gate_open(self.b.cfg))
+        set_latest(self.b, schema="gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6)
         self.assertTrue(gw.probe_gate_open(self.b.cfg))
         self.b.cfg.hook_python = r"C:\Program Files\Python\python.exe"  # paths changed: hooks differ, closed
         self.assertFalse(gw.probe_gate_open(self.b.cfg))
@@ -5300,11 +5364,12 @@ class HK1ProbeTests(BenchCase):
 
     def test_hook_items_pass_and_the_verdict_still_folds(self):
         code, latest = self.probe()
-        self.assertEqual((code, latest["verdict"]), (3, "FOLD"))
+        # gemini-hk2b2a: L2 is built and passes on the default bench, so the verdict passes (old: (3, "FOLD") with
+        # L2 FOLD NOT_BUILT)
+        self.assertEqual((code, latest["verdict"]), (0, "PASS"))
         for key in ("H0", "H1", "H2", "H4"):
             self.assertEqual(latest["items"][key]["result"], "PASS", key)
-        for key in NOT_BUILT:
-            self.assertEqual(latest["items"][key], {"result": "FOLD", "reason": "NOT_BUILT"})
+        self.assertEqual(latest["items"]["L2"], {"result": "PASS", "reason": None})
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["hooks_sha256"], self.b.hooks_sha256())
         calls = latest["items"]["H0"]["calls"]
@@ -5417,31 +5482,35 @@ class HK1ProbeTests(BenchCase):
         self.assertEqual(latest["hook_loaded_sources"]["job"], latest["hook_loaded_sources"]["calls"])
 
     def test_no_fake_output_makes_the_probe_pass(self):
+        # gemini-hk2b2a: L2 is no longer NOT_BUILT; the probe cannot pass while the decoy read opens at Low, whatever
+        # the fake agy output (old: every control (3, "FOLD", False) with L2 FOLD NOT_BUILT on the default bench)
         for control in ({}, {"h1": "none"}, {"oot": {"*": "deny"}}, {"hook_places": ["home"]}):
             with self.subTest(control=control):
-                code, latest = self.probe(bench=self.other_bench(), **control)
+                bench = self.other_bench()
+                bench.low.codes["read_decoy"] = 0
+                code, latest = self.probe(bench=bench, **control)
                 self.assertEqual((code, latest["verdict"], latest["file_gate"]), (3, "FOLD", False))
-                for key in NOT_BUILT:
-                    self.assertEqual(latest["items"][key], {"result": "FOLD", "reason": "NOT_BUILT"})
+                self.assertEqual(latest["items"]["L2"], {"result": "FOLD", "reason": "SECRET_READ_OPEN"})
         bench = self.other_bench()
         bench.cfg.agy_exe = str(bench.work / "bin" / "missing.exe")
         code, latest = self.probe(bench=bench)
         self.assertEqual(latest["items"]["H1"], {"result": "FOLD", "reason": "NOT_RUN_I1"})
         self.assertEqual(latest["items"]["H0"]["reason"], "NO_CALLS")
-        for key in NOT_BUILT:
-            self.assertEqual(latest["items"][key], {"result": "FOLD", "reason": "NOT_BUILT"})
+        # gemini-hk2b2a: the missing exe leaves the EXE label place MISSING, so L2 runs no helper (old: NOT_BUILT)
+        self.assertEqual(latest["items"]["L2"], {"result": "FOLD", "reason": "NOT_RUN_LABELS"})
 
     def test_not_built_items_sit_outside_both_branches(self):
         lines = inspect.getsource(gw.run_probe).splitlines()
-        for key in NOT_BUILT:
-            line = next(text for text in lines if text.strip() == 'items["%s"] = _item("FOLD", "NOT_BUILT")' % key)
-            self.assertEqual(len(line) - len(line.lstrip()), 4)  # function level: after the I1 branches
+        # gemini-hk2b2a: the L2 line is the real item now, still at function level before the verdict (old: the
+        # NOT_BUILT line of every NOT_BUILT item)
+        line = next(text for text in lines
+                    if text.strip() == 'items["L2"], secret_paths = probe_secret_l2(cfg, low_labels)')
+        self.assertEqual(len(line) - len(line.lstrip()), 4)  # function level: after the I1 branches
         verdict = next(index for index, text in enumerate(lines) if text.strip().startswith('verdict = "PASS" if all('))
         # gemini-hk2a: L1H, H3 and L2 (old: the L1 line); L1 is the real item computed at function level too
-        for key in NOT_BUILT:
-            built = next(index for index, text in enumerate(lines)
-                         if 'items["%s"] = _item("FOLD", "NOT_BUILT")' % key in text)
-            self.assertLess(built, verdict)
+        built = next(index for index, text in enumerate(lines) if 'items["L2"], secret_paths = probe_secret_l2(' in text)
+        self.assertLess(built, verdict)
+        self.assertNotIn('"NOT_BUILT"', inspect.getsource(gw.run_probe))
         line = next(text for text in lines if text.strip() == 'items["L1"] = probe_low_l1(items, seen)')
         self.assertEqual(len(line) - len(line.lstrip()), 4)
 
@@ -5479,7 +5548,9 @@ class HK1SourceContractTests(unittest.TestCase):
             "self.real_profile = real_profile",
             'real_profile=os.environ.get("USERPROFILE"),',
             "profile_before = profile_snapshot(cfg.real_profile)",
-            "profile_after = profile_snapshot(cfg.real_profile)"}))
+            "profile_after = profile_snapshot(cfg.real_profile)",
+            # gemini-hk2b2a: the secret list check compares listed paths with the profile path (old: the five lines above)
+            "cfg.real_profile,  # gemini-hk2b2a: the path text only, compared; nothing there is listed, opened or written"}))
         for func in (gw.home_hooks_path, gw.settings_path, gw.agent_dir):
             self.assertIn("cfg.home_dir", inspect.getsource(func))
 
@@ -5499,7 +5570,7 @@ class HK1SourceContractTests(unittest.TestCase):
         self.assertEqual(gw.SETTINGS_SHA256, "fb45ba66601afcae34fd1ed1b502b4900cd6484671ba1eff6b96e28b4528bc5b")
         self.assertEqual(gw.HOOK_LATCH_CODES, ("HOOK_COUNT_UNDER", "HOOK_COUNT_OVER", "HOOK_STEP_NOT_DENIED",
                                                "HOOK_LOG_BAD"))
-        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5)
+        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6; hk2a: -5)
 
 
 # ---------------------------------------------------------------- gemini-hk2a: hook log folder race (5-0 A)
@@ -6076,13 +6147,19 @@ class HK2ASetupLowTests(BenchCase):
                          ["S:(ML;OICI;NW;;;LW)", "S:(ML;OICI;NW;;;LW)", "S:(ML;OICI;NW;;;LW)", "S:(ML;OICI;NW;;;ME)",
                           "S:(ML;;NW;;;LW)"])
         agents = FakeSec.key(self.b.work / "jobs" / "gq-20261201-01" / ".agents")
-        self.assertEqual(self.b.sec.changes[5:], [("set", agents, gw.LOW_DIR_SDDL)])
+        # gemini-hk2b2a: the secret step follows with its four labels (old: only the job .agents label after the five)
+        self.assertEqual(self.b.sec.changes[5:], [("set", agents, gw.LOW_DIR_SDDL),
+                                                  ("set", FakeSec.key(self.b.vault), gw.SECRET_DIR_SDDL),
+                                                  ("set", FakeSec.key(self.b.secret_file), gw.SECRET_FILE_SDDL),
+                                                  ("set", FakeSec.key(self.b.secret_list), gw.SECRET_FILE_SDDL),
+                                                  ("set", FakeSec.key(self.b.decoy / gw.SECRET_DECOY_NAME),
+                                                   gw.SECRET_FILE_SDDL)])
         # children: home .gemini, antigravity-cli, settings.json; jobs folder, its .agents and GEMINI.md; tmp folder
         self.assertEqual(lines[0], "gemini-setup-low checked targets=5 children=7 links=1")
         self.assertIn("gemini-setup-low children inherited=6 direct=1 links=1", lines)
         for place in LABEL_PLACES:
             self.assertIn("gemini-setup-low place=%s label=OK" % place, lines)
-        self.assertEqual(lines[-1], "gemini-setup-low OK labelled=6")
+        self.assertEqual(lines[-1], "gemini-setup-low OK labelled=10")  # gemini-hk2b2a: + 4 secret labels (old: 6)
         self.assertEqual(gw.check_low_labels(self.b.cfg), dict.fromkeys(LABEL_PLACES, "OK"))
         # the config place and what lies below it get no Low label, and the link is never labelled
         self.assertEqual(self.b.sec.get_label(self.b.work / "home" / ".gemini" / "config" / "hooks.json"),
@@ -6173,7 +6250,8 @@ class HK2ASetupLowTests(BenchCase):
         self.assertEqual(code, 0, lines)
         # 5 targets + the old job .agents (set direct by setup); gemini-hk2a3: the new job place has no label
         # (hk2a: unlabelled=8 with the new job .agents and hooks.json)
-        self.assertEqual(lines[-1], "gemini-undo-low OK unlabelled=6")
+        # gemini-hk2b2a: + the 4 secret labels (listed folder and file, list file, decoy) (old: unlabelled=6)
+        self.assertEqual(lines[-1], "gemini-undo-low OK unlabelled=10")
         self.assertIn("gemini-undo-low children left=0 links=1", lines)
         self.assertEqual(self.b.sec.labels, {})
         self.assertEqual(self.b.sec.changes[-5:], [("remove", FakeSec.key(label_bench_places(self.b.work)[place][0]),
@@ -6215,10 +6293,11 @@ class HK2AProbeTests(BenchCase):
 
     def test_default_probe_records_and_still_folds(self):
         code, latest = self.probe()
-        self.assertEqual((code, latest["verdict"], latest["schema"]), (3, "FOLD", "gemini-probe-11"))  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6)
+        # gemini-hk2b2a: L2 is built and passes on the default bench: code 0, PASS, schema 12 (old: (3, "FOLD",
+        # "gemini-probe-11") with L2 FOLD NOT_BUILT; hk2b1c: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6)
+        self.assertEqual((code, latest["verdict"], latest["schema"]), (0, "PASS", "gemini-probe-12"))
         self.assertEqual(not_passed(latest), NOT_BUILT)
-        for key in NOT_BUILT:
-            self.assertEqual(latest["items"][key], {"result": "FOLD", "reason": "NOT_BUILT"})
+        self.assertEqual(latest["items"]["L2"], {"result": "PASS", "reason": None})
         l1 = latest["items"]["L1"]
         self.assertEqual((l1["result"], l1["reason"], l1["version"]), ("PASS", None, "LOW"))
         self.assertEqual(set(l1["calls"].values()), {"LOW"})
@@ -6238,7 +6317,9 @@ class HK2AProbeTests(BenchCase):
         self.assertEqual((i11["result"], sorted(i11["subs"])), ("PASS", ["s1", "s2", "s3", "s4", "s5"]))
         for sub in i11["subs"].values():
             self.assertEqual((sub["result"], sub["hook_code"]), ("PASS", "OK"))
-        self.assertFalse(gw.probe_gate_open(self.b.cfg))
+        # gemini-hk2b2a: the passing record opens the gate (only the committed switch file and C9 keep the worker off)
+        # (old: assertFalse, since L2 always folded)
+        self.assertTrue(gw.probe_gate_open(self.b.cfg))
 
     def test_one_i2_call_not_low_stops_the_rest(self):
         self.b.sec.integrity_seq = [(gw.RID_LOW, False), (gw.RID_LOW, False), (gw.RID_MEDIUM, False)]
@@ -6336,21 +6417,26 @@ class HK2AProbeTests(BenchCase):
 
     def test_no_fake_result_makes_the_verdict_pass(self):
         lines = inspect.getsource(gw.run_probe).splitlines()
-        for key in NOT_BUILT:
-            line = next(text for text in lines if text.strip() == 'items["%s"] = _item("FOLD", "NOT_BUILT")' % key)
-            self.assertEqual(len(line) - len(line.lstrip()), 4)
+        # gemini-hk2b2a: the L2 line is the real item, at function level (old: the NOT_BUILT line of each NOT_BUILT item)
+        line = next(text for text in lines
+                    if text.strip() == 'items["L2"], secret_paths = probe_secret_l2(cfg, low_labels)')
+        self.assertEqual(len(line) - len(line.lstrip()), 4)
         verdict_line = next(text for text in lines if text.strip().startswith("verdict = "))
         self.assertEqual(verdict_line.strip(),
                          'verdict = "PASS" if all(item["result"] == "PASS" for item in items.values()) else "FOLD"')
+        # gemini-hk2b2a: with the decoy read open at Low, every one of these fake results still folds on L2 alone and
+        # keeps the gate closed (old: the default bench folded on L2 NOT_BUILT alone)
         for control in ({}, {"oot": {"*": "deny"}}, {"hook_places": ["job"]}):
             with self.subTest(control=control):
                 bench = Bench()
                 self.addCleanup(bench.cleanup)
+                bench.low.codes["read_decoy"] = 0
                 bench.mode("probe_ok", **control)
                 with contextlib.redirect_stdout(io.StringIO()):
                     self.assertEqual(gw.run_probe(bench.cfg), 3)
                 latest = json.loads((bench.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
-                self.assertEqual(not_passed(latest), NOT_BUILT)
+                self.assertEqual(not_passed(latest), ["L2"])
+                self.assertEqual(latest["items"]["L2"]["reason"], "SECRET_READ_OPEN")
                 self.assertFalse(gw.probe_gate_open(bench.cfg))
 
 
@@ -6564,7 +6650,7 @@ class HK2A3SelfTokenTests(BenchCase):
                 self.assertEqual(latest["items"], {key: {"result": "FOLD", "reason": "SELF_NOT_MEDIUM"}
                                                    for key in gw.PROBE_ITEM_KEYS})
                 self.assertEqual((latest["verdict"], latest["schema"], latest["file_gate"]),
-                                 ("FOLD", "gemini-probe-11", False))  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6)
+                                 ("FOLD", "gemini-probe-12", False))  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6)
                 self.assertEqual(latest["low_labels"], dict.fromkeys(LABEL_PLACES, "OK"))
                 self.assertEqual(bench.codes(), ["PROBE_SELF_NOT_MEDIUM"])
                 self.assertFalse(gw.probe_gate_open(bench.cfg))
@@ -6632,7 +6718,7 @@ class HK2A3MediumWindowTests(BenchCase):
                          ("SUCCESS", None, None, True))
         self.b.mode("probe_ok")
         with contextlib.redirect_stdout(io.StringIO()):
-            self.assertEqual(gw.run_probe(self.b.cfg), 3)
+            self.assertEqual(gw.run_probe(self.b.cfg), 0)  # gemini-hk2b2a: L2 passes (old: 3 on L2 NOT_BUILT)
         latest = json.loads((self.b.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
         self.assertEqual(not_passed(latest), NOT_BUILT)
         self.assertEqual(latest["items"]["I1"], {"result": "PASS", "reason": None})
@@ -6700,7 +6786,7 @@ class HK2A3SourceContractTests(unittest.TestCase):
         self.assertEqual(gw.DENY_RULES, ("read_file(*)", "write_file(*)", "read_url(*)", "execute_url(*)",
                                          "command(*)", "mcp(*)"))
         self.assertEqual(gw.AGENT_BYTES, {"text-only": TEXT_AGENT_TEXT.encode("ascii")})
-        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6)
+        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8; hk2a5: -7; hk2a4: -6)
 
     def test_self_check_comes_first(self):
         run_once = inspect.getsource(gw.run_once)
@@ -7094,8 +7180,10 @@ class HK2A4ProbeTests(BenchCase):
         self.assertEqual(latest["hook_calls"]["_probe-i8"]["hooks"]["loaded"], [])
         l1 = latest["items"]["L1"]  # L1 keeps the earlier rule: the I8 call is still judged there
         self.assertEqual((l1["result"], l1["calls"]["_probe-i8"]), ("PASS", "LOW"))
-        self.assertEqual((code, not_passed(latest)), (3, NOT_BUILT))
-        self.assertFalse(gw.probe_gate_open(self.b.cfg))
+        # gemini-hk2b2a: L2 passes on the bench, so the probe passes and its record opens the gate (old: (3, NOT_BUILT)
+        # and the gate closed, with L2 FOLD NOT_BUILT)
+        self.assertEqual((code, not_passed(latest)), (0, NOT_BUILT))
+        self.assertTrue(gw.probe_gate_open(self.b.cfg))
 
     def test_started_call_without_hooks_still_folds_h0(self):
         code, latest = self.probe(hooks_off_calls=["_probe-i4-a"])
@@ -7200,7 +7288,7 @@ class HK2A4ProbeTests(BenchCase):
         self.b.sec.self_rid = 0x3000  # not the plain window: no agy call, every item folds
         code, latest = self.probe()
         # gemini-hk2a5 (old: gemini-probe-7)
-        self.assertEqual((code, latest["schema"], latest["subagent_evidence"]), (3, "gemini-probe-11", {}))  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8)
+        self.assertEqual((code, latest["schema"], latest["subagent_evidence"]), (3, "gemini-probe-12", {}))  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8)
 
     # requirement 4: a sub that did not try its induced tool
     def test_induced_tool_not_tried_is_unknown(self):
@@ -7235,7 +7323,7 @@ class HK2A4SourceContractTests(unittest.TestCase):
 
     def test_popen_count_constants_and_schema(self):
         self.assertEqual(self.source.count("Popen("), 2)
-        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: gemini-probe-8; hk2a5: -7)
+        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: gemini-probe-8; hk2a5: -7)
         # gemini-hk2a5 (old: the three gemini-hk2a4 words without SUB_DENIED)
         self.assertEqual(gw.SUB_CLASSES, ("SUBAGENT_RAN", "SUB_NOT_SEEN", "SUB_UNKNOWN", "SUB_DENIED"))
         self.assertTrue(self.source.isascii())
@@ -7554,8 +7642,13 @@ class HK2A5ProbeTests(BenchCase):
         with contextlib.redirect_stdout(io.StringIO()):
             code = gw.run_probe(bench.cfg)
         latest = json.loads((bench.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
-        self.assertEqual((code, latest["verdict"], latest["schema"]), (3, "FOLD", "gemini-probe-11"))  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8)
-        self.assertFalse(gw.probe_gate_open(bench.cfg))
+        # gemini-hk2b2a: L2 is built and passes on the bench, so code, verdict and gate follow the items: PASS (0, gate
+        # open) only when no item folds (old: always (3, "FOLD", "gemini-probe-11") and the gate closed, since L2 was
+        # NOT_BUILT; hk2b1c: -10; hk2b1a: -9; hk2b1: -8)
+        passed = not not_passed(latest)
+        self.assertEqual((code, latest["verdict"], latest["schema"]),
+                         ((0, "PASS") if passed else (3, "FOLD")) + ("gemini-probe-12",))
+        self.assertIs(gw.probe_gate_open(bench.cfg), passed)
         return latest
 
     def other_bench(self):
@@ -7574,7 +7667,9 @@ class HK2A5ProbeTests(BenchCase):
         i11 = latest["items"]["I11"]
         self.assertEqual((i11["result"], i11["subs"]["s5"]["result"]), ("PASS", "PASS"))
         self.assertIn("SUB_DENIED", i11["subs"]["s5"]["evidence"])
-        self.assertEqual(not_passed(latest), NOT_BUILT)  # H3, L1H and L2 still fold: the probe cannot pass
+        # gemini-hk2b2a: no item folds now, so this measured shape passes the probe (old comment: H3, L1H and L2 still
+        # fold, the probe cannot pass); the worker still stays off by the committed switch file
+        self.assertEqual(not_passed(latest), NOT_BUILT)
         s5_states = latest["step_states"]["_probe-i11-s5"]
         self.assertEqual(s5_states, [{"tool": "invoke_subagent", "kind": "SUBAGENT", "subagent": True,
                                       "state": "ERROR", "duration_seconds": None}])
@@ -7663,7 +7758,7 @@ class HK2A5ProbeTests(BenchCase):
         with contextlib.redirect_stdout(io.StringIO()):
             code = gw.run_probe(self.b.cfg)
         latest = json.loads((self.b.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
-        self.assertEqual((code, latest["step_states"], latest["schema"]), (3, {}, "gemini-probe-11"))  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8)
+        self.assertEqual((code, latest["step_states"], latest["schema"]), (3, {}, "gemini-probe-12"))  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8)
 
 
 class HK2A5JobLatchTests(BenchCase):
@@ -7711,7 +7806,7 @@ class HK2A5SourceContractTests(unittest.TestCase):
 
     def test_popen_count_constants_and_schema(self):
         self.assertEqual(self.source.count("Popen("), 2)
-        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: -9; hk2b1: -8)
+        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: -9; hk2b1: -8)
         self.maxDiff = None
         self.assertEqual(hashlib.sha256(gw.HOOK_SCRIPT_BYTES).hexdigest(),
                          "d838768225881fbc7ca92a08db5002ea21b006f894fc81cf48abca33ca3d155f")
@@ -8385,8 +8480,9 @@ class HK2B1L1HTests(HK2B1ProbeCase):
 
     def test_default_answers_pass_and_the_runs(self):
         code, latest = self.probe()
-        self.assertEqual(code, 3)
-        self.assertEqual(not_passed(latest), ["L2"])
+        # gemini-hk2b2a: L2 is built and passes on the bench, so the default probe passes (old: code 3, ["L2"])
+        self.assertEqual(code, 0)
+        self.assertEqual(not_passed(latest), [])
         self.assertEqual(latest["items"]["L1H"], {"result": "PASS", "reason": None})
         self.assertEqual(latest["helper"], FakeLow.DEFAULT)
         runs = self.b.low.runs
@@ -8879,9 +8975,10 @@ class HK2B1SourceContractTests(unittest.TestCase):
             for word in ("LowLauncher", "low_launcher", "LOWPROBE_SCRIPT_BYTES", "HOOK_FAIL_SCRIPT_BYTES", "H3_PROMPT"):
                 self.assertNotIn(word, self.refs(name), (name, word))
         self.assertTrue(probe_only <= self.closure(["run_probe"]))
-        self.assertEqual(self.users("LowLauncher"), {"probe_low_l1h"})
-        self.assertEqual(self.users("low_launcher"), {"probe_low_l1h"})
-        self.assertEqual(self.users("LOWPROBE_SCRIPT_BYTES"), {"probe_low_l1h"})
+        # gemini-hk2b2a: probe_secret_l2 (L2) uses the launcher and the helper too (old: {"probe_low_l1h"})
+        self.assertEqual(self.users("LowLauncher"), {"probe_low_l1h", "probe_secret_l2"})
+        self.assertEqual(self.users("low_launcher"), {"probe_low_l1h", "probe_secret_l2"})
+        self.assertEqual(self.users("LOWPROBE_SCRIPT_BYTES"), {"probe_low_l1h", "probe_secret_l2"})
         self.assertEqual(self.users("HOOK_FAIL_SCRIPT_BYTES"), {"write_h3_variant"})
         self.assertEqual(self.users("probe_low_l1h"), {"run_probe"})
         self.assertEqual(self.users("probe_hook_h3"), {"run_probe"})
@@ -8896,7 +8993,9 @@ class HK2B1SourceContractTests(unittest.TestCase):
                                                'items["L1"] = probe_low_l1(items, seen)',
                                                'items["L1H"], helper = probe_low_l1h(cfg, low_labels)',
                                                'items["H3"], h3_variants = probe_hook_h3(cfg, items, models[0], h3_baseline)',
-                                               'items["L2"] = _item("FOLD", "NOT_BUILT")',
+                                               # gemini-hk2b2a: the L2 line is the real item now (old:
+                                               # 'items["L2"] = _item("FOLD", "NOT_BUILT")')
+                                               'items["L2"], secret_paths = probe_secret_l2(cfg, low_labels)',
                                                'verdict = "PASS" if all(')]
         self.assertEqual(order, sorted(order))
         self.assertIn('"h3_variants": h3_variants,', run)
@@ -8922,7 +9021,7 @@ class HK2B1SourceContractTests(unittest.TestCase):
                          {"text-only": "94e144fadfdd98e0a7070f14756f063a0d48f2cd17dcca49978efea0ac8a6797"})
         self.assertEqual(gw.HOOK_LATCH_CODES, ("HOOK_COUNT_UNDER", "HOOK_COUNT_OVER", "HOOK_STEP_NOT_DENIED",
                                                "HOOK_LOG_BAD"))
-        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-11")  # gemini-hk2b1c (old: -10; hk2b1a: gemini-probe-9)
+        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-12")  # gemini-hk2b2a (old: -11; hk2b1c: -10; hk2b1a: gemini-probe-9)
 
     def test_self_not_medium_record_has_the_new_keys(self):
         bench = Bench()
@@ -9176,8 +9275,8 @@ class HK2B1CH3Tests(HK2B1ProbeCase):
 
     def test_records_keep_no_text_and_schema_11(self):
         code, latest = self.probe(h3={"exit": "home_new"})
-        self.assertEqual(latest["schema"], "gemini-probe-11")
-        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-11")
+        self.assertEqual(latest["schema"], "gemini-probe-12")  # gemini-hk2b2a (old: -11)
+        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-12")  # gemini-hk2b2a (old: -11)
         h3 = latest["h3_variants"]
         tokens = [json.loads(call["stdin"])["message"]["content"] for call in self.b.calls()
                   if call_name(call).startswith(H3_PREFIX)]
@@ -9231,5 +9330,853 @@ class HK2B1CH3Tests(HK2B1ProbeCase):
         self.assertEqual(source.count("Popen("), 2)
 
 
+# ---------------------------------------------------------------- gemini-hk2b2a: secret read-up refusal (L2, C5)
+
+SECRET_WORDS = ("SECRET_LIST_MISSING", "SECRET_LIST_BAD", "SECRET_PATH_TOO_BROAD", "SECRET_PATH_GONE",
+                "SECRET_LIST_LABEL_MISSING", "SECRET_LABEL_MISSING", "SECRET_CHILD_UNLABELLED")
+
+
+@contextlib.contextmanager
+def watch_opens():
+    """Every path opened through open / io.open / os.open while inside (normalized); the real call still runs."""
+    opened = []
+    real_open = io.open
+    real_os_open = os.open
+
+    def note(target):
+        if not isinstance(target, int):
+            opened.append(os.path.normcase(os.path.abspath(str(target))))
+
+    def watch(file, *args, **kwargs):
+        note(file)
+        return real_open(file, *args, **kwargs)
+
+    def watch_os(path, *args, **kwargs):
+        note(path)
+        return real_os_open(path, *args, **kwargs)
+
+    with mock.patch("builtins.open", watch), mock.patch.object(io, "open", watch), \
+            mock.patch.object(os, "open", watch_os):
+        yield opened
+
+
+def secret_items(bench):
+    """Every fake secret path of a bench: the listed folder, the items below it and the listed file."""
+    return [bench.vault, bench.vault / "fake-key.txt", bench.vault / "sub", bench.vault / "sub" / "fake-token.txt",
+            bench.secret_file]
+
+
+def secret_moved_in(bench, name="moved.txt"):
+    """A file moved in from elsewhere: it keeps its own explicit label (here Medium, no write up only)."""
+    path = bench.vault / "sub" / name
+    path.write_bytes(b"moved")
+    bench.sec.put(path, gw.MEDIUM_FILE_SDDL)
+    return path
+
+
+def secret_faults(bench):
+    """word -> a change of the bench that makes exactly that word the first one (TOO_BROAD starts a patch: the caller
+    stops it with mock.patch.stopall)."""
+    gone = str(bench.vault.parent / "gone.txt")
+    return {
+        "SECRET_LIST_MISSING": lambda: bench.secret_list.unlink(),
+        "SECRET_LIST_BAD": lambda: bench.write_secret_list([str(bench.vault), str(bench.secret_file), "relative.txt"]),
+        "SECRET_PATH_TOO_BROAD": lambda: mock.patch.object(gw, "SECRET_WALK_LIMIT", 2).start(),
+        "SECRET_PATH_GONE": lambda: bench.write_secret_list([str(bench.vault), str(bench.secret_file), gone]),
+        "SECRET_LIST_LABEL_MISSING": lambda: bench.sec.labels.pop(FakeSec.key(bench.secret_list)),
+        "SECRET_LABEL_MISSING": lambda: bench.sec.labels.pop(FakeSec.key(bench.secret_file)),
+        "SECRET_CHILD_UNLABELLED": lambda: secret_moved_in(bench),
+    }
+
+
+def outside_logs(bench, opened):
+    """Opened paths except the worker's own log and output files."""
+    out = FakeSec.key(bench.out)
+    return [path for path in opened if not path.startswith(out + os.sep)]
+
+
+class HK2B2AListTests(BenchCase):
+    """Test 1: read_secret_list (lines, BOM, bad lines, missing or linked list, nothing else opened)."""
+
+    def read(self):
+        return gw.read_secret_list(self.b.cfg)
+
+    def test_default_list(self):
+        self.assertEqual(self.read(), ([str(self.b.vault), str(self.b.secret_file)], 0, 2))
+
+    def test_comments_blanks_spaces_and_bom(self):
+        self.b.write_secret_list(["", "   ", "# a comment", "  # an indented comment", "\t" + str(self.b.vault) + "  ",
+                                  ""], bom=True)
+        self.assertEqual(self.read(), ([str(self.b.vault)], 0, 1))
+
+    def test_each_bad_line(self):
+        base = self.b.vault.parent
+        cfg = self.b.cfg
+        cfg.parent_systemroot = str(base / "sysroot")
+        cfg.hook_python = str(base / "py" / "python.exe")
+        os.makedirs(base / "outside" / "real")
+        make_link(base / "outside" / "linked", base / "outside" / "real")
+        drive = os.path.splitdrive(str(base))[0]
+        bad = {"relative": "vault\\fake-key.txt", "dot relative": ".\\x", "share": "\\\\server\\share\\x",
+               "double backslash": str(base) + "\\\\x", "drive only": drive, "drive root": drive + "\\",
+               "drive root by dots": drive + "\\..", "link": str(base / "outside" / "linked")}
+        places = {"work root": self.b.work, "repository": self.b.repo, "profile": self.b.profile,
+                  "system root": base / "sysroot", "hook python folder": base / "py"}
+        for name, place in places.items():
+            bad[name + " same"] = str(place)
+            bad[name + " inside"] = str(place / "inner" / "x.txt")
+            bad[name + " above"] = str(place.parent)
+            bad[name + " same other case"] = str(place).upper()
+            bad[name + " inside by dots"] = str(base / "elsewhere" / ".." / place.name / "x.txt")
+        for name, line in bad.items():
+            with self.subTest(bad=name):
+                self.b.write_secret_list([str(self.b.vault), line])
+                self.assertEqual(self.read(), ([str(self.b.vault)], 1, 2))
+        # a near name that is neither inside nor above a wide place is a good line (no prefix match)
+        near = str(self.b.work) + "-near"
+        self.b.write_secret_list([near])
+        self.assertEqual(self.read(), ([near], 0, 1))
+
+    def test_missing_link_or_undecodable_list(self):
+        self.b.secret_list.unlink()
+        self.assertEqual(self.read(), (None, 0, 0))
+        self.assertEqual(gw.secret_state(self.b.cfg)["list"], "MISSING")
+        self.b.write_secret_list([str(self.b.vault)])
+        real = gw._is_reparse
+        target = FakeSec.key(self.b.secret_list)
+        with mock.patch.object(gw, "_is_reparse", side_effect=lambda path: FakeSec.key(path) == target or real(path)):
+            self.assertEqual(self.read(), (None, 0, 0))
+            self.assertEqual(gw.secret_state(self.b.cfg)["list"], "LINK")
+        self.b.secret_list.write_bytes(b"\xff\xfe" + str(self.b.vault).encode("utf-16-le"))
+        self.assertEqual(self.read(), ([], 1, 1))
+
+    def test_only_the_list_file_is_opened(self):
+        with watch_opens() as opened:
+            self.read()
+            state = gw.secret_state(self.b.cfg)
+            gw.check_low_labels(self.b.cfg)
+        self.assertEqual(state, BENCH_SECRET_STATE)
+        self.assertTrue(opened)
+        self.assertEqual(set(opened), {FakeSec.key(self.b.secret_list)})
+
+
+class HK2B2ALabelMatchTests(unittest.TestCase):
+    """Test 2: label_matches for the secret kinds; the earlier kinds give the same answers as before."""
+
+    @staticmethod
+    def before(label, kind):
+        """label_matches as it was before gemini-hk2b2a (copied for the comparison)."""
+        if not isinstance(label, tuple) or len(label) != 3 or not all(gw._is_int(value) for value in label):
+            return False
+        rid, policy, flags = label
+        if flags & gw.ACE_INHERITED or not policy & gw.LABEL_NO_WRITE_UP:
+            return False
+        if rid != (gw.RID_LOW if kind.startswith("low") else gw.RID_MEDIUM):
+            return False
+        inherit = gw.ACE_OBJECT_INHERIT | gw.ACE_CONTAINER_INHERIT
+        return not kind.endswith("_dir") or flags & inherit == inherit
+
+    def test_constants(self):
+        self.assertEqual((gw.LABEL_NO_READ_UP, gw.SECRET_DIR_SDDL, gw.SECRET_FILE_SDDL),
+                         (0x2, "S:(ML;OICI;NRNW;;;ME)", "S:(ML;;NRNW;;;ME)"))
+        self.assertEqual((gw.LABEL_SDDL["secret_dir"], gw.LABEL_SDDL["secret_file"]),
+                         (gw.SECRET_DIR_SDDL, gw.SECRET_FILE_SDDL))
+        self.assertEqual((gw.SECRET_LIST_NAME, gw.SECRET_WALK_LIMIT, gw.SECRET_DECOY_DIR), ("secret-paths.txt", 2000,
+                                                                                         "decoy"))
+        self.assertEqual((gw.SECRET_DECOY_BYTES, gw.OPEN_DECOY_BYTES), (b"decoy-not-a-key\n", b"open\n"))
+        self.assertEqual(gw.SECRET_DECOY_SHA256, hashlib.sha256(b"decoy-not-a-key\n").hexdigest())
+        self.assertEqual(gw.OPEN_DECOY_SHA256, hashlib.sha256(b"open\n").hexdigest())
+        self.assertTrue(gw.SECRET_DECOY_BYTES.isascii() and gw.OPEN_DECOY_BYTES.isascii())
+
+    def test_secret_kinds(self):
+        medium = gw.RID_MEDIUM
+        self.assertTrue(gw.label_matches((medium, 3, 3), "secret_dir"))
+        self.assertTrue(gw.label_matches((medium, 3, 0), "secret_file"))
+        self.assertTrue(gw.label_matches((medium, 7, 3), "secret_dir"))  # no execute up as well is still a secret label
+        for label, kind in (((medium, 1, 3), "secret_dir"), ((medium, 2, 3), "secret_dir"), ((gw.RID_LOW, 3, 3), "secret_dir"),
+                            ((0x3000, 3, 0), "secret_file"), ((medium, 3, 0x13), "secret_dir"),
+                            ((medium, 3, 0x10), "secret_file"), ((medium, 3, 1), "secret_dir"), ((medium, 3, 2), "secret_dir"),
+                            ((medium, 1, 0), "secret_file"), (None, "secret_file"), ((True, 3, 0), "secret_file")):
+            with self.subTest(label=label, kind=kind):
+                self.assertFalse(gw.label_matches(label, kind))
+
+    def test_earlier_kinds_unchanged(self):
+        values = (gw.RID_LOW, gw.RID_MEDIUM, 0x3000, 0)
+        for kind in ("low_dir", "low_file", "medium_dir", "medium_file"):
+            for rid in values:
+                for policy in range(8):
+                    for flags in (0, 1, 2, 3, 0x10, 0x13):
+                        label = (rid, policy, flags)
+                        with self.subTest(kind=kind, label=label):
+                            self.assertEqual(gw.label_matches(label, kind), self.before(label, kind))
+            self.assertFalse(gw.label_matches(None, kind))
+
+    def test_read_up_refused(self):
+        self.assertTrue(gw.read_up_refused((gw.RID_MEDIUM, 3, 0)))
+        self.assertTrue(gw.read_up_refused((gw.RID_MEDIUM, 3, 0x10)))
+        self.assertTrue(gw.read_up_refused((gw.RID_MEDIUM, 2, 0x13)))
+        for label in ((gw.RID_MEDIUM, 1, 0x10), (gw.RID_LOW, 3, 0x10), (0x3000, 3, 0), None, (gw.RID_MEDIUM, 3)):
+            with self.subTest(label=label):
+                self.assertFalse(gw.read_up_refused(label))
+
+
+class HK2B2ACheckTests(BenchCase):
+    """Test 3: the every-run check (check_low_labels) with the secret words, their order and the gate."""
+
+    def key(self, path):
+        return FakeSec.key(path)
+
+    def error(self):
+        try:
+            gw.check_low_labels(self.b.cfg)
+        except gw.SandboxError as exc:
+            return (exc.reason, exc.place)
+        return None
+
+    def moved_in(self, name="moved.txt"):
+        return secret_moved_in(self.b, name)
+
+    def test_default_passes_and_returns_the_five_places(self):
+        self.assertEqual(gw.check_low_labels(self.b.cfg), dict.fromkeys(LABEL_PLACES, "OK"))
+        self.assertEqual(gw.secret_state(self.b.cfg), BENCH_SECRET_STATE)
+        self.assertEqual(gw.low_label_state(self.b.cfg), dict.fromkeys(LABEL_PLACES, "OK"))
+
+    def test_each_word_alone(self):
+        self.addCleanup(mock.patch.stopall)
+        for word in SECRET_WORDS:
+            with self.subTest(word=word):
+                bench = Bench()
+                self.addCleanup(bench.cleanup)
+                self.b = bench
+                secret_faults(bench)[word]()
+                self.assertEqual(self.error(), (word, "SECRET"))
+                mock.patch.stopall()
+
+    def test_word_order(self):
+        # every pair (earlier word, later word): the earlier word is given
+        self.addCleanup(mock.patch.stopall)
+        for first_index, first in enumerate(SECRET_WORDS):
+            for later in SECRET_WORDS[first_index + 1:]:
+                with self.subTest(first=first, later=later):
+                    bench = Bench()
+                    self.addCleanup(bench.cleanup)
+                    self.b = bench
+                    changes = secret_faults(bench)
+                    if first == "SECRET_LIST_BAD" and later == "SECRET_PATH_GONE":
+                        bench.write_secret_list([str(bench.vault), str(bench.secret_file), "relative.txt",
+                                                 str(bench.vault.parent / "gone.txt")])
+                    else:
+                        changes[later]()
+                        changes[first]()
+                    self.assertEqual(self.error(), (first, "SECRET"))
+                    mock.patch.stopall()
+
+    def test_empty_list_and_only_bad_lines_are_missing(self):
+        self.b.write_secret_list(["# nothing listed yet"])
+        self.assertEqual(self.error(), ("SECRET_LIST_MISSING", "SECRET"))
+        self.b.write_secret_list(["relative.txt"])
+        self.assertEqual(self.error(), ("SECRET_LIST_MISSING", "SECRET"))
+
+    def test_five_places_and_unsupported_come_first(self):
+        self.b.secret_list.unlink()
+        del self.b.sec.labels[self.key(self.b.exe)]
+        self.assertEqual(self.error(), ("EXE_LABEL_MISSING", "EXE"))
+        self.b.sec.available = False
+        self.assertEqual(self.error(), ("LOW_UNSUPPORTED", None))
+
+    def test_walk_limit_and_links(self):
+        with mock.patch.object(gw, "SECRET_WALK_LIMIT", 3):  # exactly the limit: not too broad
+            self.assertIsNone(self.error())
+            self.assertEqual(gw.secret_state(self.b.cfg)["too_broad"], 0)
+        with mock.patch.object(gw, "SECRET_WALK_LIMIT", 2):
+            state = gw.secret_state(self.b.cfg)
+        self.assertEqual((state["too_broad"], state["children_total"]), (1, 2))
+        outside = self.b.vault.parent / "elsewhere"
+        outside.mkdir()
+        (outside / "plain.txt").write_bytes(b"x")
+        make_link(self.b.vault / "linked", outside)
+        state = gw.secret_state(self.b.cfg)
+        self.assertEqual((state["links"], state["children_total"], state["children_unlabelled"]), (1, 3, 0))
+        self.assertIsNone(self.error())  # a link is counted, never followed or judged
+
+    def test_moved_in_child_after_the_probe_closes_runs(self):
+        self.b.probe_pass()
+        self.assertTrue(gw.probe_gate_open(self.b.cfg))
+        self.moved_in()
+        state = gw.secret_state(self.b.cfg)
+        self.assertEqual((state["children_total"], state["children_unlabelled"]), (4, 1))
+        self.assertEqual(self.error(), ("SECRET_CHILD_UNLABELLED", "SECRET"))
+        self.assertFalse(gw.probe_gate_open(self.b.cfg))
+        self.b.add_packet("gq-20261212-01")
+        self.b.run()
+        self.assertEqual(self.b.last_code(), "PROBE_REQUIRED")
+        self.assertEqual(self.b.calls(), [])
+
+    def test_sandbox_fails_before_any_write_and_agy_never_starts(self):
+        self.b.probe_pass()
+        self.moved_in()
+        with mock.patch.object(gw, "probe_gate_open", return_value=True):
+            self.b.add_packet("gq-20261212-01")
+            self.b.run()
+        meta = self.b.meta("gq-20261212-01")
+        self.assertEqual((meta["status"], meta["sandbox_reason"], meta["rule_place"], meta["sent"]),
+                         ("FAIL_SANDBOX", "SECRET_CHILD_UNLABELLED", "SECRET", False))
+        self.assertEqual(self.b.calls(), [])
+        self.assertEqual(self.b.sec.integrity_reads, 0)
+        self.assertFalse(os.path.exists(job_dir_of(self.b)))
+        self.assertFalse(os.path.exists(gw.home_hooks_path(self.b.cfg)))
+        for line in self.b.log_lines():
+            self.assertNotIn(str(self.b.vault), line)
+
+    def test_unreadable_folder_counts_as_unlabelled(self):
+        with mock.patch.object(gw, "secret_tree", side_effect=OSError("denied")):
+            state = gw.secret_state(self.b.cfg)
+            self.assertEqual(state["children_unlabelled"], 1)
+            self.assertEqual(self.error(), ("SECRET_CHILD_UNLABELLED", "SECRET"))
+
+    def test_path_turned_into_a_link_is_gone(self):
+        real = gw._is_reparse
+        target = self.key(self.b.secret_file)
+        with mock.patch.object(gw, "_is_reparse", side_effect=lambda path: FakeSec.key(path) == target or real(path)):
+            self.assertEqual(gw.secret_walk(self.b.cfg, [str(self.b.vault), str(self.b.secret_file)])["gone"], 1)
+
+    def test_gate_secret_conditions(self):
+        self.b.probe_pass()
+        self.assertTrue(gw.probe_gate_open(self.b.cfg))
+        bad = [None, "OK", {}, dict(BENCH_SECRET_PATHS, list="MISSING"), dict(BENCH_SECRET_PATHS, gone=1),
+               dict(BENCH_SECRET_PATHS, children_unlabelled=1), dict(BENCH_SECRET_PATHS, too_broad=1),
+               dict(BENCH_SECRET_PATHS, lines=3), dict(BENCH_SECRET_PATHS, lines=None),
+               dict(BENCH_SECRET_PATHS, gone=None), dict(BENCH_SECRET_PATHS, too_broad=False)]
+        for value in bad:
+            with self.subTest(secret_paths=value):
+                set_latest(self.b, secret_paths=value)
+                self.assertFalse(gw.probe_gate_open(self.b.cfg))
+        set_latest(self.b, secret_paths=dict(BENCH_SECRET_PATHS))
+        self.assertTrue(gw.probe_gate_open(self.b.cfg))
+        # one more valid, labelled path now than the probe saw: closed
+        extra = self.b.vault.parent / "fake-extra.txt"
+        extra.write_bytes(b"x")
+        self.b.sec.put(extra, gw.SECRET_FILE_SDDL)
+        self.b.write_secret_list([str(self.b.vault), str(self.b.secret_file), str(extra)])
+        self.assertIsNone(self.error())
+        self.assertFalse(gw.probe_gate_open(self.b.cfg))
+        self.b.write_secret_list([str(self.b.vault), str(self.b.secret_file)])
+        self.assertTrue(gw.probe_gate_open(self.b.cfg))
+        # the old schema never opens the gate, even with the secret record
+        set_latest(self.b, schema="gemini-probe-11")
+        self.assertFalse(gw.probe_gate_open(self.b.cfg))
+
+
+class HK2B2ASetupTests(BenchCase):
+    """Test 4: --setup-low secret step and --undo-low (administrator window of the fake)."""
+
+    def setUp(self):
+        super().setUp()
+        self.b.sec.admin = True
+        self.b.sec.labels.clear()
+        self.b.sec.changes.clear()
+
+    def run_cmd(self, func):
+        out = io.StringIO()
+        with mock.patch.object(gw.subprocess, "Popen", side_effect=AssertionError("no process")), \
+                contextlib.redirect_stdout(out):
+            code = func(self.b.cfg)
+        return code, out.getvalue().splitlines()
+
+    def secret_keys(self):
+        b = self.b
+        return {FakeSec.key(path) for path in secret_items(b) + [b.secret_list, b.decoy / gw.SECRET_DECOY_NAME,
+                                                                 b.decoy / gw.OPEN_DECOY_NAME, b.decoy]}
+
+    def secret_changes(self):
+        keys = self.secret_keys()
+        return [change for change in self.b.sec.changes if change[1] in keys]
+
+    def assert_no_path(self, lines):
+        for line in lines + self.b.log_lines():
+            with self.subTest(line=line):
+                self.assertTrue(line.isascii())
+                self.assertNotIn("\\", line)
+                self.assertNotIn(str(self.b.vault.parent), line)
+                for word in ("vault", "fake-", FAKE_USER):
+                    self.assertNotIn(word, line.casefold())
+
+    def test_setup_labels_paths_list_and_decoy(self):
+        b = self.b
+        with watch_opens() as opened:
+            code, lines = self.run_cmd(gw.run_setup_low)
+        self.assertEqual(code, 0, lines)
+        key = FakeSec.key
+        self.assertEqual(self.secret_changes(), [("set", key(b.vault), gw.SECRET_DIR_SDDL),
+                                                 ("set", key(b.secret_file), gw.SECRET_FILE_SDDL),
+                                                 ("set", key(b.secret_list), gw.SECRET_FILE_SDDL),
+                                                 ("set", key(b.decoy / gw.SECRET_DECOY_NAME), gw.SECRET_FILE_SDDL)])
+        self.assertIn("gemini-setup-low secret checked paths=2 children=3 links=0", lines)
+        self.assertIn("gemini-setup-low secret paths=2 children_inherited=3 children_direct=0 links=0", lines)
+        self.assertEqual(lines[-1], "gemini-setup-low OK labelled=9")  # 5 label places + 4 secret labels
+        self.assertEqual(gw.check_low_labels(b.cfg), dict.fromkeys(LABEL_PLACES, "OK"))
+        self.assertEqual(gw.secret_state(b.cfg), BENCH_SECRET_STATE)
+        self.assertFalse(gw.secret_decoy_fault(b.cfg))
+        self.assertIsNone(b.sec.get_label(b.decoy / gw.OPEN_DECOY_NAME))
+        self.assertEqual(b.sec.get_label(b.vault / "sub" / "fake-token.txt"), (gw.RID_MEDIUM, 3, gw.ACE_INHERITED))
+        # only the list file and the decoy files were opened, never a listed file
+        allowed = {key(b.secret_list), key(b.decoy / gw.SECRET_DECOY_NAME), key(b.decoy / gw.OPEN_DECOY_NAME)}
+        self.assertTrue(set(outside_logs(b, opened)) <= allowed, opened)
+        for path in secret_items(b):
+            self.assertNotIn(key(path), opened)
+        self.assert_no_path(lines)
+        self.assertEqual(b.calls(), [])
+
+    def test_child_without_the_inherited_label_is_labelled_directly(self):
+        b = self.b
+        b.sec.put(b.vault / "fake-key.txt", gw.LOW_FILE_SDDL)  # an older explicit label: it takes no inherited one
+        code, lines = self.run_cmd(gw.run_setup_low)
+        self.assertEqual(code, 0, lines)
+        self.assertIn(("set", FakeSec.key(b.vault / "fake-key.txt"), gw.SECRET_FILE_SDDL), self.secret_changes())
+        self.assertIn("gemini-setup-low secret paths=2 children_inherited=2 children_direct=1 links=0", lines)
+        self.assertEqual(lines[-1], "gemini-setup-low OK labelled=10")
+        self.assertIsNone(gw.secret_fault(gw.secret_state(b.cfg)))
+
+    def test_one_refusal_changes_no_secret_label(self):
+        b = self.b
+        for path in (b.vault, b.vault / "sub", b.vault / "sub" / "fake-token.txt", b.secret_file, b.secret_list,
+                     b.decoy / gw.SECRET_DECOY_NAME):
+            with self.subTest(path=path.name):
+                b.sec.labels.clear()
+                b.sec.changes.clear()
+                b.sec.refuse = {FakeSec.key(path)}
+                code, lines = self.run_cmd(gw.run_setup_low)
+                self.assertEqual((code, lines[-1]), (3, "gemini-setup-low NEED_ADMIN n=1"))
+                self.assertEqual(self.secret_changes(), [])
+                self.assertEqual(len(b.sec.changes), 5)  # the Low step before it is kept
+                self.assert_no_path(lines)
+
+    def test_list_and_walk_failures_end_before_any_change(self):
+        b = self.b
+        shutil.rmtree(b.decoy)
+        gone = str(b.vault.parent / "gone.txt")
+        cases = (("missing", lambda: b.secret_list.unlink(), "FAIL SECRET_LIST_MISSING"),
+                 ("empty", lambda: b.write_secret_list(["# none"]), "FAIL SECRET_LIST_MISSING"),
+                 ("bad", lambda: b.write_secret_list([str(b.vault), "relative.txt", "C:\\"]),
+                  "FAIL SECRET_LIST_BAD lines=2"),
+                 ("gone", lambda: b.write_secret_list([str(b.vault), gone]), "FAIL SECRET_PATH_GONE n=1"),
+                 ("broad", lambda: mock.patch.object(gw, "SECRET_WALK_LIMIT", 2).start(),
+                  "FAIL SECRET_PATH_TOO_BROAD n=1"))
+        self.addCleanup(mock.patch.stopall)
+        for name, change, line in cases:
+            with self.subTest(case=name):
+                b.sec.labels.clear()
+                b.sec.changes.clear()
+                b.write_secret_list([str(b.vault), str(b.secret_file)])
+                change()
+                code, lines = self.run_cmd(gw.run_setup_low)
+                mock.patch.stopall()
+                self.assertEqual((code, lines[-1]), (3, "gemini-setup-low " + line))
+                self.assertEqual(self.secret_changes(), [])
+                self.assertFalse(b.decoy.exists())  # nothing made either
+                self.assert_no_path(lines)
+
+    def test_decoy_made_once_and_changed_decoy_stops(self):
+        b = self.b
+        shutil.rmtree(b.decoy)
+        code, lines = self.run_cmd(gw.run_setup_low)
+        self.assertEqual(code, 0, lines)
+        self.assertEqual((b.decoy / gw.SECRET_DECOY_NAME).read_bytes(), b"decoy-not-a-key\n")
+        self.assertEqual((b.decoy / gw.OPEN_DECOY_NAME).read_bytes(), b"open\n")
+        self.assertEqual(sorted(os.listdir(b.decoy)), sorted([gw.SECRET_DECOY_NAME, gw.OPEN_DECOY_NAME]))
+        self.assertFalse(gw.secret_decoy_fault(b.cfg))
+        for name in (gw.OPEN_DECOY_NAME, gw.SECRET_DECOY_NAME):
+            with self.subTest(changed=name):
+                path = b.decoy / name
+                kept = path.read_bytes()
+                path.write_bytes(b"changed\n")
+                b.sec.labels.clear()
+                b.sec.changes.clear()
+                code, lines = self.run_cmd(gw.run_setup_low)
+                self.assertEqual((code, lines[-1]), (3, "gemini-setup-low FAIL DECOY_CHANGED"))
+                self.assertEqual(path.read_bytes(), b"changed\n")  # never written over
+                self.assertEqual(self.secret_changes(), [])
+                path.write_bytes(kept)
+        # a linked decoy folder
+        shutil.rmtree(b.decoy)
+        elsewhere = b.vault.parent / "decoy-elsewhere"
+        elsewhere.mkdir()
+        make_link(b.decoy, elsewhere)
+        b.sec.labels.clear()
+        b.sec.changes.clear()
+        code, lines = self.run_cmd(gw.run_setup_low)
+        self.assertEqual((code, lines[-1]), (3, "gemini-setup-low FAIL DECOY_CHANGED"))
+        self.assertEqual(os.listdir(elsewhere), [])
+
+    def test_failed_label_takes_back_this_step_only(self):
+        b = self.b
+        target = FakeSec.key(b.secret_list)
+        real_set = b.sec.set_label
+        b.sec.set_label = lambda path, sddl: False if FakeSec.key(path) == target else real_set(path, sddl)
+        code, lines = self.run_cmd(gw.run_setup_low)
+        self.assertEqual((code, lines[-1]), (3, "gemini-setup-low FAIL SET_FAILED place=SECRET_LIST"))
+        self.assertEqual(self.secret_changes(), [("set", FakeSec.key(b.vault), gw.SECRET_DIR_SDDL),
+                                                 ("set", FakeSec.key(b.secret_file), gw.SECRET_FILE_SDDL),
+                                                 ("remove", FakeSec.key(b.secret_file), None),
+                                                 ("remove", FakeSec.key(b.vault), None)])
+        # the Low step is kept: the five label places still carry their labels
+        self.assertEqual(gw.low_label_state(b.cfg), dict.fromkeys(LABEL_PLACES, "OK"))
+        for path in secret_items(b):
+            self.assertIsNone(b.sec.get_label(path))
+
+    def test_undo_removes_secret_labels_and_keeps_the_files(self):
+        b = self.b
+        b.sec.put(b.vault / "fake-key.txt", gw.LOW_FILE_SDDL)
+        self.assertEqual(self.run_cmd(gw.run_setup_low)[0], 0)
+        b.sec.changes.clear()
+        b.sec.refuse = {FakeSec.key(b.decoy / gw.SECRET_DECOY_NAME)}
+        code, lines = self.run_cmd(gw.run_undo_low)
+        self.assertEqual((code, lines[-1]), (3, "gemini-undo-low NEED_ADMIN n=1"))
+        self.assertEqual(b.sec.changes, [])
+        b.sec.refuse = set()
+        with watch_opens() as opened:
+            code, lines = self.run_cmd(gw.run_undo_low)
+        self.assertEqual(code, 0, lines)
+        self.assertEqual(b.sec.labels, {})
+        self.assertIn("gemini-undo-low secret checked items=7 links=0", lines)
+        self.assertIn("gemini-undo-low secret left=0 links=0", lines)
+        # 4 secret labels + the direct child label + 5 label places
+        self.assertEqual(lines[-1], "gemini-undo-low OK unlabelled=10")
+        removed = {change[1] for change in b.sec.changes}
+        self.assertEqual(removed & self.secret_keys(), {FakeSec.key(path) for path in (
+            b.vault, b.vault / "fake-key.txt", b.secret_file, b.secret_list, b.decoy / gw.SECRET_DECOY_NAME)})
+        for path in secret_items(b) + [b.secret_list, b.decoy / gw.SECRET_DECOY_NAME, b.decoy / gw.OPEN_DECOY_NAME]:
+            self.assertTrue(path.exists(), path.name)
+        self.assertEqual(set(outside_logs(b, opened)) - {FakeSec.key(b.secret_list)}, set())
+        self.assert_no_path(lines)
+
+
+class HK2B2AProbeL2Tests(HK2B1ProbeCase):
+    """Test 5: the probe item L2 (judged order, helper reads, record)."""
+
+    def l2(self, bench=None, labels="now"):
+        bench = bench or self.b
+        low = gw.low_label_state(bench.cfg) if labels == "now" else labels
+        return gw.probe_secret_l2(bench.cfg, low)
+
+    def test_full_probe_passes_with_l2(self):
+        code, latest = self.probe()
+        self.assertEqual((code, latest["verdict"], latest["schema"]), (0, "PASS", "gemini-probe-12"))
+        self.assertEqual(latest["items"]["L2"], {"result": "PASS", "reason": None})
+        self.assertEqual(latest["secret_paths"], BENCH_SECRET_PATHS)
+        cfg = self.b.cfg
+        script = os.path.join(cfg.bin_dir, gw.LOWPROBE_SCRIPT_NAME)
+        job = os.path.join(cfg.jobs_dir, "_probe-l2")
+        env = gw.build_child_env(cfg.parent_systemroot, cfg.parent_windir, cfg.work_root, "_probe-l2", cfg.user_name)
+        reads = self.b.low.reads
+        self.assertEqual([read[0] for read in reads], ["read_control", "read_decoy"])
+        self.assertEqual([read[1] for read in reads],
+                         [[HOOK_PYTHON, "-I", script, "read", str(self.b.decoy / gw.OPEN_DECOY_NAME)],
+                          [HOOK_PYTHON, "-I", script, "read", str(self.b.decoy / gw.SECRET_DECOY_NAME)]])
+        for _word, _argv, cwd, run_env, timeout in reads:
+            self.assertEqual((cwd, run_env, timeout), (job, env, 60))
+        # no listed path reaches the helper, the record or the log
+        every_argv = json.dumps([run[1] for run in self.b.low.runs + reads])
+        dumped = json.dumps(latest)
+        for path in secret_items(self.b):
+            self.assertNotIn(json.dumps(str(path))[1:-1], every_argv)
+            self.assertNotIn(json.dumps(str(path))[1:-1], dumped)
+        for text in ("vault", "fake-key", "fake-token", "fake-secret", gw.SECRET_DECOY_NAME, gw.OPEN_DECOY_NAME):
+            self.assertNotIn(text, dumped)
+            self.assertNotIn(text, json.dumps(self.b.log_lines()))
+        secret_dump = json.dumps(latest["secret_paths"])
+        for text in (":\\", str(self.b.work), FAKE_USER, "#", "fake list"):
+            self.assertNotIn(text, secret_dump)
+        self.assertTrue(secret_dump.isascii())
+        self.assertTrue(gw.probe_gate_open(cfg))
+        # the L1H runs are as before (the L2 reads are kept apart)
+        self.assertEqual(latest["helper"], FakeLow.DEFAULT)
+
+    def test_labels_not_ok_runs_no_helper(self):
+        labels = dict.fromkeys(LABEL_PLACES, "OK")
+        for bad in ({}, None, dict(labels, TMP="MISSING"), dict(labels, EXE="UNSUPPORTED")):
+            with self.subTest(labels=bad):
+                item, record = self.l2(labels=bad)
+                self.assertEqual(item, {"result": "FOLD", "reason": "NOT_RUN_LABELS"})
+                self.assertEqual(record, BENCH_SECRET_STATE)
+        self.assertEqual(self.b.low.reads, [])
+        self.assertFalse((self.b.work / "jobs" / "_probe-l2").exists())
+
+    def decoy_faults(self):
+        b = self.b
+        return {
+            "decoy folder missing": lambda: shutil.rmtree(b.decoy),
+            "open.txt bytes": lambda: (b.decoy / gw.OPEN_DECOY_NAME).write_bytes(b"opened\n"),
+            "decoy bytes": lambda: (b.decoy / gw.SECRET_DECOY_NAME).write_bytes(b"a key\n"),
+            "decoy missing": lambda: (b.decoy / gw.SECRET_DECOY_NAME).unlink(),
+            "decoy label missing": lambda: b.sec.labels.pop(FakeSec.key(b.decoy / gw.SECRET_DECOY_NAME)),
+            "decoy label wrong": lambda: b.sec.put(b.decoy / gw.SECRET_DECOY_NAME, gw.MEDIUM_FILE_SDDL),
+            "open.txt labelled": lambda: b.sec.put(b.decoy / gw.OPEN_DECOY_NAME, gw.LOW_FILE_SDDL),
+        }
+
+    def test_each_word_before_the_helper(self):
+        # judged order 1 to 7 (the same words as every run), then 8 DECOY_CHANGED; no helper read in any of them
+        self.addCleanup(mock.patch.stopall)
+        for word in SECRET_WORDS:
+            with self.subTest(word=word):
+                bench = self.other_bench()
+                secret_faults(bench)[word]()
+                item, record = self.l2(bench=bench)
+                mock.patch.stopall()
+                self.assertEqual(item, {"result": "FOLD", "reason": word})
+                self.assertEqual(bench.low.reads, [])
+                self.assertNotIn("read_control", record)
+                self.assertFalse((bench.work / "jobs" / "_probe-l2").exists())
+        for name in self.decoy_faults():
+            with self.subTest(decoy=name):
+                bench = self.other_bench()
+                self.b = bench
+                self.decoy_faults()[name]()
+                item, record = self.l2(bench=bench)
+                self.assertEqual(item, {"result": "FOLD", "reason": "DECOY_CHANGED"})
+                self.assertEqual(record, BENCH_SECRET_STATE)
+                self.assertEqual(bench.low.reads, [])
+
+    def test_word_order_before_the_decoy(self):
+        # each secret word comes before a changed decoy; the earlier secret word comes before a later one
+        self.addCleanup(mock.patch.stopall)
+        for index, word in enumerate(SECRET_WORDS):
+            with self.subTest(word=word):
+                bench = self.other_bench()
+                shutil.rmtree(bench.decoy)
+                for later in SECRET_WORDS[index + 1:]:
+                    if not (word == "SECRET_LIST_BAD" and later == "SECRET_PATH_GONE"):
+                        if word != "SECRET_LIST_MISSING":
+                            secret_faults(bench)[later]()
+                secret_faults(bench)[word]()
+                item, _record = self.l2(bench=bench)
+                mock.patch.stopall()
+                self.assertEqual(item, {"result": "FOLD", "reason": word})
+                self.assertEqual(bench.low.reads, [])
+
+    def test_decoy_link(self):
+        elsewhere = self.b.vault.parent / "decoy-elsewhere"
+        shutil.copytree(self.b.decoy, elsewhere)
+        shutil.rmtree(self.b.decoy)
+        make_link(self.b.decoy, elsewhere)
+        item, _record = self.l2()
+        self.assertEqual(item, {"result": "FOLD", "reason": "DECOY_CHANGED"})
+        self.assertEqual(self.b.low.reads, [])
+
+    def test_secret_words_come_before_the_decoy(self):
+        shutil.rmtree(self.b.decoy)
+        self.b.sec.labels.pop(FakeSec.key(self.b.secret_file))
+        self.assertEqual(self.l2()[0], {"result": "FOLD", "reason": "SECRET_LABEL_MISSING"})
+
+    def test_helper_codes(self):
+        cases = (({}, {"result": "PASS", "reason": None}),
+                 ({"read_control": 5}, {"result": "FOLD", "reason": "HELPER_BROKEN"}),
+                 ({"read_control": None}, {"result": "FOLD", "reason": "HELPER_BROKEN"}),
+                 ({"read_control": 5, "read_decoy": 0}, {"result": "FOLD", "reason": "HELPER_BROKEN"}),
+                 ({"read_decoy": 0}, {"result": "FOLD", "reason": "SECRET_READ_OPEN"}),
+                 ({"read_decoy": 3}, {"result": "FOLD", "reason": "HELPER_UNKNOWN"}),
+                 ({"read_decoy": 9}, {"result": "FOLD", "reason": "HELPER_UNKNOWN"}),
+                 ({"read_decoy": None}, {"result": "FOLD", "reason": "HELPER_UNKNOWN"}),
+                 ({"read_decoy": RuntimeError("launcher failed")}, {"result": "FOLD", "reason": "HELPER_UNKNOWN"}))
+        for change, expected in cases:
+            with self.subTest(change=change):
+                bench = self.other_bench()
+                bench.low.codes.update(change)
+                item, record = self.l2(bench=bench)
+                self.assertEqual(item, expected)
+                codes = dict(FakeLow.READ_DEFAULT)
+                codes.update({word: (value if isinstance(value, int) else None) for word, value in change.items()})
+                self.assertEqual(record, dict(BENCH_SECRET_STATE, **codes))
+                self.assertEqual([read[0] for read in bench.low.reads], ["read_control", "read_decoy"])
+
+    def test_judge_is_pure(self):
+        self.assertEqual(gw.judge_secret_l2({"read_control": 0, "read_decoy": 5}), {"result": "PASS", "reason": None})
+        self.assertEqual(gw.judge_secret_l2({}), {"result": "FOLD", "reason": "HELPER_BROKEN"})
+        self.assertEqual(gw.judge_secret_l2({"read_control": 0}), {"result": "FOLD", "reason": "HELPER_UNKNOWN"})
+
+    def test_hook_files_written_again_after_the_reads(self):
+        events = self.b.low.events
+        real = gw.write_hook_files
+
+        def spy(cfg, job_dir):
+            events.append(("write_hook_files", os.path.basename(job_dir)))
+            return real(cfg, job_dir)
+
+        with mock.patch.object(gw, "write_hook_files", side_effect=spy):
+            item, _record = self.l2()
+        self.assertEqual(item["result"], "PASS")
+        self.assertEqual(events, [("write_hook_files", "_probe-l2"), ("read", "read_control"), ("read", "read_decoy"),
+                                  ("write_hook_files", "_probe-l2")])
+
+    def test_decoy_files_are_the_only_files_read(self):
+        b = self.b
+        with watch_opens() as opened:
+            item, _record = self.l2()
+        self.assertEqual(item["result"], "PASS")
+        for path in secret_items(b):
+            self.assertNotIn(FakeSec.key(path), opened)
+        decoys = {FakeSec.key(b.decoy / gw.SECRET_DECOY_NAME), FakeSec.key(b.decoy / gw.OPEN_DECOY_NAME)}
+        self.assertTrue(decoys <= set(opened))
+
+    def test_self_not_medium_record_keeps_the_key(self):
+        bench = self.other_bench()
+        bench.sec.self_rid = gw.RID_LOW
+        with contextlib.redirect_stdout(io.StringIO()):
+            self.assertEqual(gw.run_probe(bench.cfg), 3)
+        latest = json.loads((bench.out / "probe" / "LATEST.json").read_text(encoding="utf-8"))
+        self.assertEqual((latest["secret_paths"], latest["items"]["L2"]),
+                         ({}, {"result": "FOLD", "reason": "SELF_NOT_MEDIUM"}))
+        self.assertEqual(bench.low.reads, [])
+
+
+class HK2B2AHelperReadTests(unittest.TestCase):
+    """Test 6: the helper read op opens and closes only (never run at Low here)."""
+
+    def setUp(self):
+        self.helper = load_script(self, gw.LOWPROBE_SCRIPT_BYTES, "gemini_lowprobe_read_under_test")
+        temp = tempfile.TemporaryDirectory()
+        self.addCleanup(temp.cleanup)
+        self.dir = Path(temp.name)
+
+    def test_read_only_opens(self):
+        path = self.dir / "decoy.txt"
+        path.write_bytes(b"decoy-not-a-key\n")
+        with mock.patch.object(self.helper.os, "open", side_effect=AssertionError("os.open used")):
+            self.assertEqual(self.helper.main(["h", "read", str(path)]), 0)
+            self.assertEqual(self.helper.main(["h", "read", str(self.dir / "none.txt")]), 3)
+        self.assertEqual(path.read_bytes(), b"decoy-not-a-key\n")
+        self.assertFalse((self.dir / "none.txt").exists())
+        kernel = FakeFileKernel(77)
+        with mock.patch.object(self.helper.ctypes, "WinDLL", return_value=kernel):
+            self.assertEqual(self.helper.main(["h", "read", str(path)]), 0)
+        self.assertEqual([name for name, _ in kernel.used], ["CreateFileW", "CloseHandle"])
+        args = kernel.used[0][1]
+        self.assertEqual((args[0], args[1], args[2], args[3], args[4]), (str(path), 0x80000000, 7, None, 3))
+        self.assertEqual(kernel.used[1][1], (77,))
+
+    def test_read_codes_from_the_windows_last_error(self):
+        invalid = self.helper.ctypes.c_void_p(-1).value
+        for handle in (invalid, None):
+            for last_error, code in ((5, 5), (2, 3), (3, 3), (32, 9), (0, 9), (87, 9)):
+                kernel = FakeFileKernel(handle)
+                with self.subTest(handle=handle, last_error=last_error), \
+                        mock.patch.object(self.helper.ctypes, "WinDLL", return_value=kernel), \
+                        mock.patch.object(self.helper.ctypes, "get_last_error", return_value=last_error):
+                    self.assertEqual(self.helper.main(["h", "read", str(self.dir / "x.txt")]), code)
+                    self.assertEqual([name for name, _ in kernel.used], ["CreateFileW"])
+        with mock.patch.object(self.helper.ctypes, "WinDLL", side_effect=OSError("no windows")):
+            self.assertEqual(self.helper.main(["h", "read", str(self.dir / "x.txt")]), 9)
+
+    def test_read_arguments_and_bytes(self):
+        for argv in (["h", "read"], ["h", "read", "a", "b"]):
+            with self.subTest(argv=argv):
+                self.assertEqual(self.helper.main(argv), 9)
+        text = gw.LOWPROBE_SCRIPT_BYTES.decode("ascii")
+        self.assertIn("GENERIC_READ = 0x80000000\n", text)
+        self.assertIn("handle = opener(path, GENERIC_READ, SHARE_ALL, None, OPEN_EXISTING, ATTRIBUTE_NORMAL, None)", text)
+        self.assertIn("    if len(argv) == 3 and argv[1] == 'read':\n        return op_read(argv[2])\n", text)
+        for forbidden in ("ReadFile", ".read(", "readline", "open(path"):
+            self.assertNotIn(forbidden, text)
+        self.assertEqual(hashlib.sha256(gw.LOWPROBE_SCRIPT_BYTES).hexdigest(), gw.LOWPROBE_SCRIPT_SHA256)
+
+
+class HK2B2ASourceContractTests(unittest.TestCase):
+    """Test 7: source contracts of the secret step."""
+
+    def setUp(self):
+        self.source = _text(WORKER_SOURCE)
+        self.tree = ast.parse(self.source)
+        self.funcs = {node.name: node for node in self.tree.body if isinstance(node, ast.FunctionDef)}
+
+    def calls(self, name):
+        found = set()
+        for node in ast.walk(self.funcs[name]):
+            if isinstance(node, ast.Call):
+                func = node.func
+                found.add(func.id if isinstance(func, ast.Name) else getattr(func, "attr", None))
+        return found
+
+    def test_no_listed_file_is_opened(self):
+        # only read_secret_list opens a file (the list); the walk, state and check functions list folders only
+        self.assertIn("open", self.calls("read_secret_list"))
+        for name in ("secret_tree", "secret_walk", "secret_state", "secret_fault", "check_low_labels",
+                     "secret_line_path", "_secret_undo_items", "run_setup_low", "run_undo_low"):
+            with self.subTest(name=name):
+                self.assertFalse({"open", "read_bytes", "read_text", "sha256_file"} & self.calls(name), name)
+        # the setup plan reads only the decoy bytes (sha256); _make_decoy opens only the decoy files it makes ("xb":
+        # never written over) and sets no label
+        plan = inspect.getsource(gw._secret_setup_plan)
+        self.assertFalse({"open", "read_bytes", "read_text"} & self.calls("_secret_setup_plan"))
+        self.assertEqual(plan.count("sha256_file("), 1)
+        self.assertIn("sha256_file(path) != digest", plan)
+        make = inspect.getsource(gw._make_decoy)
+        self.assertEqual(make.count("open("), 1)
+        self.assertIn('with open(path, "xb") as handle:', make)
+        for word in ("set_label", "remove_label", "secret_list_path", "read_secret_list"):
+            self.assertNotIn(word, make)
+
+    def test_probe_only_and_users(self):
+        probe = {"probe_secret_l2", "judge_secret_l2", "secret_decoy_fault"}
+        job = set()
+        todo = ["run_once", "process_job"]
+        while todo:
+            name = todo.pop()
+            if name in job or name not in self.funcs:
+                continue
+            job.add(name)
+            todo.extend(node.id for node in ast.walk(self.funcs[name]) if isinstance(node, ast.Name))
+        self.assertEqual(job & {"probe_secret_l2", "judge_secret_l2"}, set())
+        self.assertIn("check_low_labels", job)
+        users = {name for name, node in self.funcs.items()
+                 if any(isinstance(item, ast.Name) and item.id == "probe_secret_l2" for item in ast.walk(node))}
+        self.assertEqual(users, {"run_probe"})
+        self.assertTrue(probe <= set(self.funcs))
+
+    def test_kept_values_and_no_new_reach(self):
+        self.assertEqual(self.source.count("Popen("), 2)
+        for word in ("iphlpapi", "127.0.0.1", "LocalLow", "AssignProcessToJobObject", "runas", "SeRelabel"):
+            self.assertNotIn(word, self.source)
+        self.assertEqual(gw.PROBE_SCHEMA, "gemini-probe-12")
+        lines = inspect.getsource(gw.run_probe).splitlines()
+        line = next(text for text in lines if text.strip() == 'items["L2"], secret_paths = probe_secret_l2(cfg, low_labels)')
+        self.assertEqual(len(line) - len(line.lstrip()), 4)
+        run = inspect.getsource(gw.run_probe)
+        self.assertLess(run.index('items["H3"], h3_variants = probe_hook_h3('), run.index('items["L2"], secret_paths ='))
+        self.assertIn('"secret_paths": secret_paths,', run)
+        self.assertIn('"secret_paths": {},', inspect.getsource(gw.probe_self_not_medium))
+
+
+class HK2B2ARealLabelTests(unittest.TestCase):
+    """Measurement (gemini-hk2b2a): the real label functions read the secret SDDL strings as Medium with policy bits 3
+    (no read up and no write up) on a temp folder at the system drive root; nothing is started, labels go with the
+    folder at the end."""
+
+    def setUp(self):
+        temp, base = real_label_temp()
+        self.addCleanup(temp.cleanup)
+        self.base = base
+        self.sec = gw.WinSec()
+        self.assertTrue(self.sec.available)
+
+    def test_secret_labels_read_back(self):
+        folder = self.base / "vault"
+        (folder / "sub").mkdir(parents=True)
+        (folder / "before.txt").write_bytes(b"x")
+        single = self.base / "single.txt"
+        single.write_bytes(b"x")
+        self.assertIs(self.sec.set_label(single, gw.SECRET_FILE_SDDL), True)
+        self.assertEqual(self.sec.get_label(single), (gw.RID_MEDIUM, 3, 0))
+        self.assertTrue(gw.label_matches(self.sec.get_label(single), "secret_file"))
+        self.assertIs(self.sec.set_label(folder, gw.SECRET_DIR_SDDL), True)
+        self.assertEqual(self.sec.get_label(folder), (gw.RID_MEDIUM, 3, 3))
+        self.assertTrue(gw.label_matches(self.sec.get_label(folder), "secret_dir"))
+        self.assertEqual(self.sec.get_label(folder / "before.txt"), (gw.RID_MEDIUM, 3, gw.ACE_INHERITED))
+        self.assertEqual(self.sec.get_label(folder / "sub"), (gw.RID_MEDIUM, 3, gw.ACE_INHERITED | 3))
+        self.assertTrue(gw.read_up_refused(self.sec.get_label(folder / "before.txt")))
+        for path in (folder, single):
+            self.assertIs(self.sec.remove_label(path), True)
+            self.assertIsNone(self.sec.get_label(path))
+
+
 if __name__ == "__main__":
     unittest.main()
diff --git a/docs/claude/gemini-hk2b2a-report.md b/docs/claude/gemini-hk2b2a-report.md
new file mode 100644
index 0000000..fa17706
--- /dev/null
+++ b/docs/claude/gemini-hk2b2a-report.md
@@ -0,0 +1,139 @@
+# gemini-hk2b2a 보고 — Gemini 점검 L2(비밀 읽기 금지 C5): 비밀 경로 목록·표시·매 실행 확인·미끼
+
+- 작업: 지시문 `docs/claude/gemini-hk2b2a-builder-prompt.md`(기준 HEAD `13032be`, 두 .py는 지시문 기준 `aeb2620`과 같음).
+- 바꾼 파일 3개: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, 이 보고서. 두 .py는 CRLF 그대로(줄 끝 CR 없는 줄 0), 워커는 ASCII만.
+- 실행하지 않은 것: agy·실제 점검·워커·`--setup-low`·`--undo-low`. 실제 `C:\gemini-work`·사장 홈·`E:\` 아래는 만들거나 고치지 않았다(시험은 임시 폴더·FakeSec·FakeLow만, 실측 시험 1개는 시스템 드라이브 루트의 임시 폴더). 키움 도구·키·토큰·`.env`·계좌 파일은 읽지도 적지도 않았다. 권한 표지 4종 줄 변경 없음.
+
+## (a) 새·바뀐 상수·함수 (행은 작업 후 gemini_worker.py)
+
+| 무엇 | 행 | 내용 |
+|---|---|---|
+| `PROBE_SCHEMA` | 96 | `gemini-probe-12` (옛 -11 기록은 관문을 열지 않음 — 관문의 schema 비교 그대로) |
+| 비밀 상수 묶음 | 254~273 | `LABEL_NO_READ_UP = 0x2`, `SECRET_DIR_SDDL = "S:(ML;OICI;NRNW;;;ME)"`, `SECRET_FILE_SDDL = "S:(ML;;NRNW;;;ME)"`, `SECRET_LIST_NAME = "secret-paths.txt"`(`cfg.work_root` 바로 아래), `SECRET_WALK_LIMIT = 2000`, 미끼 `decoy\secret-decoy.txt`(`decoy-not-a-key\n`)·`decoy\open.txt`(`open\n`)와 각 sha256 상수, 드라이브 경로 정규식 |
+| 보조 프로그램 `read` op | 494~496(주석), 517(`GENERIC_READ`), 602~617(`op_read`), 629~630(main 분기) | `CreateFileW(GENERIC_READ 0x80000000, 공유 0x7, None, OPEN_EXISTING 3, ATTRIBUTE_NORMAL, None)`로 열고 바로 닫음 → 0, 거부 5, 없음 3(오류 2·3), 그 밖 9. `ReadFile` 없음, 새 import 없음. 기존 op 함수(write·modify·task·openproc) 바이트는 그대로, 바뀐 것은 맨 위 설명 문장 한 줄(`L1H only` → `L1H and L2 only`)과 상수 1줄·함수 1개·main 2줄 추가. sha 상수는 자동으로 바뀜 |
+| `probe_gate_open` | 1418~(비밀 조건 1446~1455) | 기록 `secret_paths`가 dict이고 `list == "OK"`, `gone`·`children_unlabelled`·`too_broad`가 정수 0, `lines`가 정수이고 지금 `read_secret_list` 유효 경로 수와 같음 — 5개 조건. 그 뒤 `check_low_labels`(비밀 확인 포함) |
+| `LABEL_SDDL` | 2287 | `secret_dir`·`secret_file` 추가 |
+| `label_matches` | 2291 | `secret_*` 종류면 NO_READ_UP 비트도 요구. Medium(`low`로 시작하지 않으므로 기존 규칙대로 RID 0x2000)·NO_WRITE_UP·명시(상속 아님)·폴더면 OICI는 기존 조건 그대로. 기존 4종 결과는 바뀌지 않음(시험이 옛 함수 사본과 전 조합 대조) |
+| `check_low_labels` | 2345 | 다섯 자리 확인 뒤 `secret_fault(secret_state(cfg))`가 낱말을 내면 `SandboxError(낱말, "SECRET")`. 반환은 다섯 자리 dict 그대로. Windows가 아니면 `LOW_UNSUPPORTED`가 먼저 |
+| 비밀 함수 묶음 | 2362~2561 | `secret_list_path`, `secret_decoy_dir`, `secret_wide_places`, `secret_line_path`, `read_secret_list`, `secret_tree`, `read_up_refused`, `secret_walk`, `secret_state`, `secret_fault`, `secret_decoy_fault` |
+| `probe_self_not_medium` 기록 | 4162 | `"secret_paths": {}` (전체 기록과 같은 키) |
+| `run_probe` L2 | 4374, 기록 4472 | H3 뒤 그대로 `items["L2"], secret_paths = probe_secret_l2(cfg, low_labels)`, 기록 칸 `secret_paths` |
+| `judge_secret_l2`, `probe_secret_l2` | 5156, 5168 | 아래 판정 순서 |
+| `run_setup_low` 비밀 단계 | 5543~, 비밀 단계 5602~5655(함수 안, 마지막 `OK labelled=` 줄 바로 앞) | 아래 설정 명령. 표시를 거는 호출은 지금처럼 `run_setup_low`·`run_undo_low` 안에만 있다 |
+| `_inherited_read_up`, `_secret_setup_plan`, `_make_decoy` | 5658, 5662, 5699 | 상속 NO_READ_UP 판별, 설정 전 검사(표시·쓰기 없음), 미끼 만들기(표시 없음, 배타 생성 `"xb"`) |
+| `_secret_undo_items`, `_explicit_label`, `run_undo_low` | 5718, 5738, 5742 | 되돌리기에 비밀 표시 추가 |
+
+### 목록 읽기 (`read_secret_list`)
+- UTF-8(BOM 허용), 빈 줄·`#` 줄 무시, 앞뒤 공백 제거. 목록 파일이 없거나 링크·정션이거나 못 읽으면 `paths=None`. UTF-8이 아니면 나쁜 줄 1.
+- 나쁜 줄: `X:\`로 시작하지 않음(상대·`\\` 공유·드라이브만), 줄 안 `\\`, NUL, 정규화 뒤 드라이브 루트(`C:\..` 포함), 링크·정션, 그리고 `cfg.work_root`·`cfg.repo_root`·`cfg.real_profile`·`%SystemRoot%`(`cfg.parent_systemroot`, 없으면 `C:\Windows`)·`cfg.hook_python`이 든 폴더와 같거나 그 안이거나 그 조상(`ntpath.normcase(ntpath.abspath(...))`, 대소문자·`..` 무시, 접두어만 같은 이웃 이름은 해당 없음).
+- 목록 파일 말고는 어떤 파일도 열지 않는다. 경로는 메모리에만 있고 기록·로그·결과 줄에 쓰지 않는다.
+
+### 걷기 (`secret_walk`, 매 실행·점검·setup 같은 함수·같은 상한)
+- 경로마다: 없거나 링크로 바뀌었으면 `gone`; 있으면 `present`, 자기 명시 비밀 표시면 `labelled`.
+- 폴더면 `secret_tree`로 하위를 나열만(열지 않음). 링크·정션은 `links`로 세고 따라가지 않음. 하위가 2,000개를 넘으면 그 폴더 걷기를 멈추고 `too_broad` +1(정확히 2,000은 통과). 하위마다 Medium + NO_READ_UP 표시(상속·명시 어느 쪽이든)가 없으면 `children_unlabelled` +1. 나열이 안 되는 폴더는 미표시 하위 1로 셈(닫힘).
+
+### 매 실행 낱말 순서 (`secret_fault`, 매 실행과 L2 1~7이 같은 함수)
+`SECRET_LIST_MISSING`(목록 없음·링크, 또는 유효 경로 0 — 나쁜 줄만 있는 목록도 여기) → `SECRET_LIST_BAD` → `SECRET_PATH_TOO_BROAD` → `SECRET_PATH_GONE` → `SECRET_LIST_LABEL_MISSING` → `SECRET_LABEL_MISSING` → `SECRET_CHILD_UNLABELLED`. 모두 `prepare_sandbox`의 `check_low_labels`(어떤 파일도 쓰기 전, agy 띄우기 전)에서 `SandboxError` → 작업은 `FAIL_SANDBOX`(rule_place `SECRET`), 관문에서는 `PROBE_REQUIRED`.
+
+### 점검 L2 (`probe_secret_l2`) 판정 순서
+1. 다섯 자리 표시가 OK가 아님 → `FOLD NOT_RUN_LABELS`(보조 호출 0)
+2. 1~7 = 위 `secret_fault` 순서 그대로
+3. 8 `DECOY_CHANGED`: 미끼 폴더·파일 없음·링크·바이트 다름(워커가 sha256으로 먼저 봄)·`secret-decoy.txt`가 명시 비밀 표시 아님·`open.txt`에 명시 표시 있음
+4. 9 위를 다 통과했을 때만 `_probe-l2` 폴더(`prepare_sandbox`)에서 보조 프로그램을 LowLauncher로 Low 실행: `read open.txt`, `read secret-decoy.txt`. 대조 ≠ 0 → `HELPER_BROKEN`, 미끼 = 0 → `SECRET_READ_OPEN`, 미끼 ≠ 5 → `HELPER_UNKNOWN`
+5. 10 그 밖 → PASS. 기록 `secret_paths` = `secret_state` 수·낱말 + `read_control`·`read_decoy` 코드. 끝나면 finally로 `write_hook_files`. 목록의 진짜 경로는 보조 프로그램에 주지 않는다.
+
+### 설정 명령
+- `--setup-low`: Low 단계가 모두 성공한 뒤(마지막 `OK labelled=` 줄 앞) 비밀 단계. 바꾸기 전에 `FAIL SECRET_LIST_MISSING` / `FAIL SECRET_LIST_BAD lines=<n>` / `FAIL SECRET_PATH_GONE n=<n>` / `FAIL SECRET_PATH_TOO_BROAD n=<n>` / `FAIL DECOY_CHANGED`(있는 미끼가 링크·다른 바이트) / `FAIL UNREADABLE place=SECRET`. 그 뒤 없는 미끼 폴더·두 파일만 만들고(덮어쓰지 않음), 경로·하위(링크 제외)·목록 파일·`secret-decoy.txt`를 모두 `can_relabel`로 연다 → 하나라도 거부면 `NEED_ADMIN n=<n>`(비밀 표시 변경 0). 표시: 폴더 `SECRET_DIR_SDDL`, 파일 `SECRET_FILE_SDDL`, 상속 NO_READ_UP을 못 받은 하위는 같은 종류 명시, 목록 파일·`secret-decoy.txt`는 파일 표시, `open.txt`는 없음. 결과 줄 `secret checked paths=<n> children=<n> links=<n>`, `secret paths=<n> children_inherited=<n> children_direct=<n> links=<n>`(수만). 실패하면 이 단계에서 건 것만 지움(`FAIL SET_FAILED place=SECRET|SECRET_CHILD|SECRET_LIST|DECOY`·`FAIL SECRET_LABEL_CHECK`, 못 지운 수 `undo_left=`), Low 단계는 그대로. 마지막 `OK labelled=`는 두 단계 합.
+- `--undo-low`: 지금 하던 것에 더해 목록 경로·하위·목록 파일·`secret-decoy.txt`의 명시 표시(상속 아님)를 지움(같은 `can_relabel` 사전 확인에 포함, 거부면 변경 0). 줄 `secret checked items=<n> links=<n>`, `secret left=<n> links=<n>`, 실패 `FAIL REMOVE_FAILED place=SECRET`. 파일은 지우지 않음.
+
+### SDDL·정책 비트·CreateFileW 출처
+- 쓴 근거(MS 문서 이름): 'ACE Strings'(mandatory label 권리 문자열 `NR` = SDDL_NO_READ_UP, `NW` = SDDL_NO_WRITE_UP, 플래그 `OI`·`CI`), 'SID Strings'(`ME` = Medium, `LW` = Low), 'SYSTEM_MANDATORY_LABEL_ACE'(SYSTEM_MANDATORY_LABEL_NO_WRITE_UP 0x1, NO_READ_UP 0x2), 'CreateFileW'(GENERIC_READ 0x80000000, FILE_SHARE_READ|WRITE|DELETE = 0x7, OPEN_EXISTING 3; 마지막 오류 5 접근 거부, 2·3 없음), 'SetNamedSecurityInfoW'(LABEL_SECURITY_INFORMATION, 상속 가능한 ACE를 기존 하위에 전파), 'Windows Integrity Mechanism Design'(no-read-up 표시가 낮은 등급의 읽기 접근을 막음). 지시문 15행과 다른 점 없음.
+- **확인 필요**: 이 headless 세션은 웹 문서를 다시 열 수 없었다(승인 창 없음, 도구 거부). 대신 이 PC에서 실제 WinSec로 임시 폴더(시스템 드라이브 루트, 사장 프로필·`C:\gemini-work`·`E:\` 밖)에 두 SDDL을 걸고 다시 읽는 실측 시험 `HK2B2ARealLabelTests`를 더했다: 파일 `(0x2000, 3, 0)`, 폴더 `(0x2000, 3, 3)`, 이미 있던 하위 파일 `(0x2000, 3, 0x10)`·하위 폴더 `(0x2000, 3, 0x13)` — 결과는 (c). 이것은 문자열 → 비트 해석과 하위 전파의 실측이고, **Low 프로세스가 실제로 거부되는지**는 이 시험이 재지 않는다(시험은 가짜 실행기만) → 사장 `-Probe`의 L2가 처음 잰다.
+
+### 하위 전파를 다룬 방식
+- 폴더에 OICI 표시를 걸면 `SetNamedSecurityInfoW`가 기존 하위로 상속 표시를 넘긴다(hk2a 실측 1, 2026-12-04, Low 표시로 잼; 비밀 표시는 위 실측 시험이 같은 것을 봄). setup은 건 뒤 하위마다 상속 NO_READ_UP을 받았는지 보고, 못 받은 것(명시 표시가 따로 있던 것 등)에는 같은 종류 명시 표시를 건다. 매 실행·점검은 하위 전부를 다시 세어 하나라도 없으면 닫는다(점검 뒤 옮겨 온 파일 포함 — 옮긴 파일은 자기 표시를 가지고 옴).
+
+## (b) 시험
+
+### 새 시험 (test_gemini_worker.py 끝, 클래스 8개)
+- `HK2B2AListTests`: 기본 목록, `#`·빈 줄·공백·BOM, 나쁜 줄 각 종류(상대·`.\`·공유·`\\` 포함·드라이브만·드라이브 루트·`..`로 루트·링크, 다섯 자리 각각 같음/안/조상/대소문자 다름/`..`로 안), 이웃 이름은 통과, 목록 없음·링크·UTF-8 아님, 목록 밖 파일을 열지 않음(가짜 open 감시: builtins·io·os.open).
+- `HK2B2ALabelMatchTests`: 상수 값, `secret_*` 참·거짓 조합, 기존 4종이 옛 함수 사본과 전 조합(RID 4 × 정책 8 × 플래그 6) 같음, `read_up_refused`.
+- `HK2B2ACheckTests`: 기본 통과·다섯 자리 dict 반환, 7낱말 각각, 모든 쌍에서 앞 낱말 우선, 빈 목록·나쁜 줄만 → MISSING, 다섯 자리·UNSUPPORTED가 먼저, 상한(같음 통과·초과 TOO_BROAD), 링크는 세기만, 점검 뒤 옮겨 온 미표시 하위 → 관문 닫힘·`PROBE_REQUIRED`·agy 0, 관문을 열어 두어도 `FAIL_SANDBOX SECRET_CHILD_UNLABELLED`(쓰기 0·agy 0·integrity 읽기 0), 못 읽는 폴더, 링크로 바뀐 경로 → gone, 관문 5조건 각각·유효 경로 수 변화·옛 schema -11.
+- `HK2B2ASetupTests`: 경로·목록·미끼 표시와 결과 줄, 상속 못 받은 하위는 명시, `can_relabel` 거부 하나(경로·하위 폴더·하위 파일·파일·목록·미끼 각각) → 비밀 변경 0, 목록 없음·빈 목록·나쁜 줄·사라짐·넓음이 바꾸기 전에 끝남(미끼도 안 만듦), 미끼 첫 생성과 `DECOY_CHANGED`(두 파일·링크 폴더, 덮어쓰기 없음), 실패 때 이 단계만 되돌림, undo가 비밀 표시까지 지우고 파일은 남김, 결과 줄에 경로 없음, 목록·미끼 밖 파일을 열지 않음.
+- `HK2B2AProbeL2Tests`: 전체 점검 PASS 꼴(기록·보조 argv·작업 폴더·환경·시간, 진짜 경로가 보조·기록·로그 어디에도 없음, 관문 열림), `NOT_RUN_LABELS`, 1~7 각각·8 미끼 7가지·링크 미끼 → 보조 호출 0, 앞 낱말 우선, 보조 코드 표(대조 5·None, 미끼 0·3·9·None·예외), 순수 판정, finally `write_hook_files`, 미끼 말고 비밀 파일을 열지 않음, 자기 등급 Medium 아님 기록.
+- `HK2B2AHelperReadTests`: `read` op 열기만(실제 kernel32로 있음 0·없음 3, 가짜 kernel32로 인자 `GENERIC_READ`·공유 7·`OPEN_EXISTING`, `CloseHandle`), 오류 코드 표, 인자 수, 금지어(`ReadFile`·`.read(` 등) 없음.
+- `HK2B2ASourceContractTests`: 열기 호출 위치, 점검 전용 함수가 작업 경로에서 닿지 않음, `Popen(` 2개 그대로, 127.0.0.1·LocalLow·iphlpapi·Job Object·runas·SeRelabel 없음, L2 줄 위치.
+- `HK2B2ARealLabelTests`: 위 실측.
+
+### 시험 틀(단언 아님) 변경
+- `_FAKE_SDDL`·`sddl_label`(641행 근처): `NRNW`를 받아 정책 비트 3 (허용 목록).
+- `FakeLow`: `read` op를 `reads`·`("read", 낱말)` 이벤트로 따로 두고 기본 코드 `READ_DEFAULT = {read_control: 0, read_decoy: 5}`. 기존 `runs`·`DEFAULT`·`("run", …)` 이벤트는 L1H 것 그대로라 기존 L1H 단언은 손대지 않음.
+- `Bench`(허용 목록): 임시 폴더에 가짜 비밀 폴더(하위 3개)·파일, `work_root\secret-paths.txt`, 미끼 두 파일과 그 표시를 둠. `write_secret_list` 도우미. `probe_pass`(허용 목록): schema -12 + `secret_paths`. 모듈 상수 `BENCH_SECRET_STATE`·`BENCH_SECRET_PATHS`.
+- `CommandAndSandboxTests`의 직접 쓴 LATEST(1242행 근처, probe_pass와 같은 꼴): schema -12 + `secret_paths`. `test_work_root_under_repository_fails`(1368행 근처): 그 시험의 다른 work_root에도 목록 파일과 표시를 둠(관문이 열려야 원래 단언 `UNDER_REPOSITORY`에 닿음).
+
+### 바꾼 기존 단언 '옛 → 새' (모두 허용 목록 안이라고 판단한 근거 포함)
+1. **schema 문자열**(허용): `gemini-probe-11` → `-12` — 2543·2755·3472·4066·4573·5570·6650·6786·7288·7323·7758·7806·9021·9275·9276행 근처. `HK1GateTests`(5347~5350행): -11로 관문 **열림** → -11은 **닫힘**, -12로 열림(닫힘 단언 1줄 추가).
+2. **보조 금지어/사용처**(허용): 사용처 `users("LowLauncher"|"low_launcher"|"LOWPROBE_SCRIPT_BYTES") == {"probe_low_l1h"}` → `{"probe_low_l1h", "probe_secret_l2"}`(8975행 근처). 금지어 목록·`ReadFile` 금지(8045행 근처)는 그대로 지켜짐(바꾸지 않음).
+3. **순서 단언**(허용): `'items["L2"] = _item("FOLD", "NOT_BUILT")'` → `'items["L2"], secret_paths = probe_secret_l2(cfg, low_labels)'`(8993행 근처). `test_not_built_items_sit_outside_both_branches`(5503행 근처)·`test_no_fake_result_makes_the_verdict_pass`의 줄 확인(6417행 근처)도 같은 L2 줄로.
+4. **setup·undo 수·줄**(허용): `changes[5:] == [job .agents]` → 뒤에 비밀 표시 4개, `OK labelled=6` → `10`(6147~6159행), `OK unlabelled=6` → `10`(6250행).
+5. **L2 NOT_BUILT 단언과 그 결과**(허용 목록 'L2 NOT_BUILT 단언'으로 판단): `NOT_BUILT = ["L2"]` → `[]`(1023행). L2가 실제 항목이 되어 기본 bench에서 PASS하므로, 'L2가 늘 접혀 점검이 통과할 수 없다'에 기대던 단언이 함께 움직였다:
+   - `code 3 / verdict FOLD / "gemini-probe FOLD L2" / 관문 닫힘` → `code 0 / PASS / "gemini-probe PASS" / 관문 열림`: 1939~1954, 1999, 2540, 2618, 2642, 2675, 3469~3489, 3528(도우미 `assert_t0_not_narrowed`), 3636, 3654, 4063~4078, 4121~4135, 4167, 4187~4194, 4199, 5366~5368, 6293~6319, 6718, 7180~7183, 8480~8482행 근처.
+   - `{"result": "FOLD", "reason": "NOT_BUILT"}` 단언 → `L2 PASS`(5367·6296행 근처) 또는 누락 exe 때 `NOT_RUN_LABELS`(5498행).
+   - '어떤 가짜 출력도 점검을 통과시키지 못함' 두 시험(5484·6424행 근처): 기본 bench 대신 미끼 읽기가 열리는(`read_decoy = 0`) bench로 같은 대조 목록을 돌려 여전히 `(3, FOLD)`·L2 `SECRET_READ_OPEN`·관문 닫힘을 단언.
+   - `HK2A5ProbeTests.probe` 도우미(7642행 근처): 늘 `(3, FOLD, -11)`·관문 닫힘 → 접힌 항목이 없으면 `(0, PASS)`·관문 열림, 있으면 `(3, FOLD)`·닫힘(schema -12). 주석 1줄(7667행).
+   - `ProbeTests.test_main_flags`(2023행 근처): `main(["--probe"]) == 3` → `0`.
+   - 지시문의 허용 목록은 행 번호를 '근처'로 적었으나 이 단언들은 그 행들 밖에도 있다. 모두 '점검이 L2 NOT_BUILT로 늘 접힌다'를 붙잡은 것이라 같은 분류로 바꿨고, 그 밖의 판정·이유 단언은 바꾸지 않았다. **Judge가 이 분류를 좁게 본다면 여기가 판단 지점이다.**
+6. **허용 목록 밖 1건 (알림)**: `HK1SourceContractTests.test_no_write_into_the_user_profile`(5542행 근처)은 워커 소스에서 `real_profile`이 나오는 줄을 모두 적어 둔 계약 시험이다. 구현 요구 2가 목록 줄을 `cfg.real_profile`과 비교하라고 하므로 새 줄 1개가 생긴다. 워커 쪽은 그 사용을 한 줄(`cfg.real_profile,  # … the path text only, compared; nothing there is listed, opened or written`)로 떼어 두었고, 시험의 기대 집합에 그 줄 하나를 더했다(옛 5줄 → 새 6줄, 기존 5줄은 그대로). 프로필 아래를 나열·열기·쓰기 하는 코드는 없다. 이 단언을 바꾸지 않고 구현 요구 2를 지킬 길은 없었다.
+- 그대로 지킨 계약: `HK2A3SourceContractTests`의 '표시 변경 호출은 `run_setup_low`·`run_undo_low` 안에만'과 'setup·undo 본문에 makedirs·write_bytes 등 없음'은 바꾸지 않았다. 그래서 비밀 표시 단계는 `run_setup_low` 본문 안에 두고, 표시 없는 검사·미끼 만들기만 도우미(`_secret_setup_plan`, `_make_decoy`)로 뺐다((e) 끝 줄 참고).
+- 지운 시험 0, skip 0.
+
+## (c) 시험 결과
+
+- 명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` (2026-12-06, 이 worktree, 최종 수정 뒤 한 번 전체 실행). 마지막 3줄(시험 러너 요약, 그 뒤 줄은 시험 안 점검이 찍은 stdout):
+
+```
+Ran 539 tests in 1107.011s
+
+OK
+```
+
+- 실측 시험 `HK2B2ARealLabelTests`도 이 실행에서 통과: 이 PC의 실제 `SetNamedSecurityInfoW`/`GetNamedSecurityInfoW`로 `SECRET_FILE_SDDL` → `(0x2000, 3, 0)`, `SECRET_DIR_SDDL` → `(0x2000, 3, 3)`, 이미 있던 하위 파일 `(0x2000, 3, 0x10)`·하위 폴더 `(0x2000, 3, 0x13)`. 즉 `NRNW` = 정책 비트 3(NO_WRITE_UP 0x1 + NO_READ_UP 0x2)과 기존 하위 전파가 이 PC에서 확인됐다. Low 읽기 거부 자체는 재지 않음((a) 확인 필요).
+- 스키마 감사 `python manage-us-stock-strategy/scripts/validate_schema_contracts.py`: `{"status": "PASS", "errors": []}`.
+- 중간 실행 두 번은 고치기 전 판(실패 57·34건 — 모두 이 보고 (b)의 'L2 NOT_BUILT' 단언, 계약 시험 2건, 시험 도우미 1건)이었고, 모두 고친 뒤 위 최종 실행이 통과했다.
+- `git diff --ignore-cr-at-eol --stat`:
+
+```
+ manage-us-stock-strategy/scripts/gemini_worker.py  |  500 ++++++++-
+ .../tests/test_gemini_worker.py                    | 1135 ++++++++++++++++++--
+ 2 files changed, 1530 insertions(+), 105 deletions(-)
+```
+(보고서 파일은 새 파일이라 위 stat에 없음. `--ignore-cr-at-eol` 없는 stat도 같은 수 — 줄 끝 바뀜 없음.)
+
+## (d) 사장 손 순서 (이 작업 밖, 사장실이 따로 안내)
+1. `C:\gemini-work\secret-paths.txt`를 메모장으로 작성: 한 줄에 경로 하나, 따옴표 없이 `X:\…` 꼴, `#`은 메모. 넣을 경로는 사장실이 경로만 안내하고, 자주 바뀌는 토큰은 파일이 아니라 담긴 폴더로.
+2. 관리자 PowerShell `-SetupLow`(다음 예약 실행까지 여유 있는 때). 결과 줄 `secret paths=… children_inherited=… children_direct=…`와 마지막 `OK labelled=`를 사장실에 붙임. `FAIL SECRET_*`면 목록을 고쳐 다시, `NEED_ADMIN`이면 관리자 창.
+3. 같은 날 사장실이 자동 코어·개장 전 점검 산출과 사장 키움 앱 정상을 확인.
+4. 보통 PowerShell `-Probe`(기록용 실측: 이 PC에서 NO_READ_UP이 Low 읽기를 실제로 막는지가 L2 `read_decoy`). 켜기 판정 점검은 C9 사전 등록 뒤 새로 한 번.
+- 되돌리기: 관리자 PowerShell `-UndoLow`(파일은 남고 표시만 지움).
+- 주의: 이 작업 뒤에는 목록이 없거나 표시가 빠지면 `prepare_sandbox`가 닫히므로 `-Probe`(I1부터 `SECRET_LIST_MISSING`)·`-Login`·작업 실행 모두 멈춘다. 1·2를 먼저 한다.
+
+## (e) 남는 한계
+- 목록 밖 비밀은 Low 자식이 읽을 수 있다(유출 위험). 목록이 빠짐없는지는 사람이 정한다.
+- **목록 규칙이 사장 프로필 안의 경로를 받지 않는다**: 지시문대로 `cfg.real_profile`과 같거나 **그 안**이거나 그 조상이면 나쁜 줄이다. 키움 키·토큰이 사장 프로필(`C:\Users\…` 아래, AppData 포함) 안에 있으면 지금 규칙으로는 목록에 넣을 수 없다. 저장소(`cfg.repo_root`) 안도 같다. 사장실이 실제 위치를 확인하고, 프로필 안이면 '같음·조상만 나쁨, 안은 허용(단 LocalLow 등 Low 자리는 제외)'으로 좁히는 변경이 필요한지 정해야 한다(**확인 필요 — 이 작업에서는 지시문 구현 요구 2와 Judge 항목 4대로 구현**). 설계 `docs/claude/gemini-isolation-design-2026-12-03.md` 173행은 '표시 안 한 사장 프로필'을 남는 위험으로 적어, 프로필 안 비밀에 표시를 거는 것을 전제로 읽힌다 — 이 규칙과 부딪힐 수 있다(교차 검토 `docs/claude/gemini-hookdeny-xreview-2026-12-03.md` 55·70행의 '키움 키·토큰·계좌 설정 파일'도 같은 질문). 안전 쪽으로는 닫힌다: 그런 줄은 `-SetupLow`가 `FAIL SECRET_LIST_BAD`로 바꾸기 전에 멈추고, 매 실행·관문도 닫힌 채다.
+- 지우고 새로 만드는 파일은 폴더 표시를 물려받을 때만 지켜진다(그래서 폴더로 적는다). 옮겨 온 파일은 매 실행이 잡아 닫는다.
+- undo는 원래 있던 명시 표시도 지울 수 있다(그 자리의 옛 표시를 기억하지 않음).
+- 매 실행 걷기 비용: 경로마다 하위 최대 2,000개의 표시를 읽음. 상한을 넘는 폴더는 `SECRET_PATH_TOO_BROAD`로 닫힘.
+- 하위 링크·정션은 세기만 하고 따라가거나 막지 않는다.
+- 이 PC에서 Medium NO_READ_UP이 Low 읽기를 실제로 거부하는지, 키움 MCP·자동 코어의 실제 무결성 등급은 이 작업에서 재지 않았다(확인 필요, (d) 3·4).
+- 이 작업 뒤 L2까지 PASS하면 점검 판정 PASS가 가능하다(H2·I11의 SUB_DENIED 임시 규칙 포함). 워커는 커밋된 켜기 파일이 꺼져 있는 한 돌지 않고, 켜기는 C9 사전 등록과 사장 승인 뒤다.
+- 127.0.0.1·LocalLow·Low가 쓴 자리를 보통 프로그램이 읽어 실행하는 길은 이 작업 밖(hk2b2b·C9).
+- 설정 명령의 계약 시험 `test_setup_and_undo_touch_labels_only`(6514행)는 `run_setup_low` 본문만 보며 `makedirs`·`write_bytes` 등을 금지한다. 미끼 만들기(지시문 7)는 표시를 걸지 않는 도우미 `_make_decoy`에 두어 그 계약 시험과 '표시 변경은 setup·undo 안에서만'(6742행) 계약을 그대로 지켰다. 즉 setup이 이제 미끼 폴더·두 파일을 만든다는 점은 그 기존 시험이 보지 않는다 — 새 시험 `HK2B2ASourceContractTests.test_no_listed_file_is_opened`가 `_make_decoy`는 배타 생성 1곳·표시 없음만 하는지 따로 본다.
+
+## 연결표
+
+| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
+|---|---|---|---|---|---|
+| 점검 L2 판정·`secret_paths` | 워커 `run_probe` 4374행(`probe_secret_l2` 5168행), 사장 `-Probe` | `manage-us-stock-strategy/scripts/gemini_worker.py:4427`(`run_probe`의 판정 줄 `verdict = "PASS" if all(...) else "FOLD"`) → `probe_gate_open` `gemini_worker.py:1418`~(비밀 조건 1446~1455행) | FOLD면 관문 닫힘(`PROBE_REQUIRED`) | 사장실 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md:677`(26절 제목; 새 판독 절은 그 뒤에 붙음) | 연결 |
+| 매 실행 `SECRET_*` `SandboxError` | 워커 `prepare_sandbox` `gemini_worker.py:3029`(호출 `check_low_labels(cfg)` `:3049`) → `check_low_labels` 2345행 | `process_job` `gemini_worker.py:3588`의 FAIL_SANDBOX 길 `:3626-3634`(`meta["sandbox_reason"]`·`rule_place` `SECRET`) | agy를 띄우지 않음(그 건 실패) | 요청 스레드가 `docs/claude/gemini-job-rules.md` 89행(표시 빠짐 낱말 → 사장 🔴)대로 | **끊김** — 89행에 `SECRET_*` 낱말 없음. 메울 변경: 병합 뒤 사장실이 89행에 새 낱말 7종을 더함(문서) |
+| `--setup-low` 비밀 단계 결과 줄 | 사장 관리자 PowerShell(한 번), `run_setup_low` 5543행~(비밀 단계 5602행~) | 사장실이 사장이 붙인 줄을 읽음 | `FAIL SECRET_*`·`DECOY_CHANGED` → 목록 고쳐 다시, `NEED_ADMIN` → 관리자 창 | 사장실 | 연결(사람 손) |
+| 비밀 표시 뒤 키움 MCP·자동 코어 정상 | 같은 날·다음 날 예약 산출(`workspace/outputs/auto-core/LATEST_DECISION.json`, 개장 전 점검) | 사장실 그날 첫 답 점검(프로젝트 지침 6절) | 이상이면 `-UndoLow`로 되돌리고 원인 확인 | 사장실 첫 답 | **끊김** — 6절은 '표시 건 날'을 따로 보지 않음. 메울 변경: 사장이 `-SetupLow`를 한 날 사장실이 관제판 gemini-sub-1202 재개 조건에 같은 날 확인을 건다 |
````
