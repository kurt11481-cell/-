#!/usr/bin/env python3
"""groom-cn-1215 patch (v2): add COMPUTERNAME (Windows API) to the fixed PowerShell child environment of the Gemini room
launcher, plus tests. Usage (inside the Builder worktree root): python -I -B <this file> .
Edits manage-us-stock-strategy/scripts/gemini_room_up.py and manage-us-stock-strategy/tests/test_gemini_room_up.py
in place, keeping each file's line ending (all CRLF or all LF; mixed stops). Each old text must occur exactly once,
else nothing is written. Prints byte count, line count, CR count and sha256 of each result. ASCII only.
"""
import hashlib
import os
import sys

root = sys.argv[1]
UP = os.path.join(root, "manage-us-stock-strategy", "scripts", "gemini_room_up.py")
TEST = os.path.join(root, "manage-us-stock-strategy", "tests", "test_gemini_room_up.py")


def load(path):
    raw = open(path, "rb").read()
    cr, lf = raw.count(b"\r"), raw.count(b"\n")
    if cr not in (0, lf):
        sys.exit("STOP mixed line endings: " + path)
    return raw.decode("ascii").replace("\r\n", "\n"), cr == lf and cr > 0


def rep(text, old, new):
    if text.count(old) != 1:
        sys.exit("STOP old text count %d: %r" % (text.count(old), old[:60]))
    return text.replace(old, new)

# ---- gemini_room_up.py
t, up_crlf = load(UP)
t = rep(t, 'PRIVATE_NETS = tuple(ipaddress.ip_network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))\n',
 'PRIVATE_NETS = tuple(ipaddress.ip_network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))\n'
 'COMPUTER_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,15}$")\n')
t = rep(t, '''def child_env(admin_dir) -> dict:
    """Fixed environment of the PowerShell child. Nothing is copied from the parent environment."""
    tmp = os.path.join(str(admin_dir), "tmp")
    return {
''', '''def _api_computer_name():
    import ctypes
    buf = ctypes.create_unicode_buffer(32)
    size = ctypes.c_ulong(len(buf))
    # 4 = ComputerNamePhysicalNetBIOS: the local name, not a cluster name from _CLUSTER_NETWORK_NAME_.
    if not ctypes.windll.kernel32.GetComputerNameExW(4, buf, ctypes.byref(size)):
        return None
    return buf.value


def computer_name(api=_api_computer_name):
    """NetBIOS name of this computer from the Windows API (GetComputerNameExW), never from the parent environment.
    None when the API is missing or fails, or when the name is outside COMPUTER_NAME_RE."""
    try:
        name = api()
    except Exception:
        return None
    if isinstance(name, str) and COMPUTER_NAME_RE.fullmatch(name):
        return name
    return None


def child_env(admin_dir) -> dict:
    """Fixed environment of the PowerShell child. Nothing is copied from the parent environment.
    COMPUTERNAME comes from computer_name(): without it the Hyper-V cmdlets stop with "Value cannot be null.
    Parameter name: name" (preflight 2026-12-14 23:31 KST). With no valid name the key is left out and the
    Hyper-V reads fail closed (PS_OUTPUT)."""
    tmp = os.path.join(str(admin_dir), "tmp")
    env = {
''')
t = rep(t, '''        "USERPROFILE": tmp,
    }


def decode_output''', '''        "USERPROFILE": tmp,
    }
    name = computer_name()
    if name is not None:
        env["COMPUTERNAME"] = name
    return env


def decode_output''')
up_lf = t

# ---- tests
u, test_crlf = load(TEST)
u = rep(u, '''                  "LOCALAPPDATA", "APPDATA", "USERPROFILE"}
''', '''                  "LOCALAPPDATA", "APPDATA", "USERPROFILE", "COMPUTERNAME"}
''')
u = rep(u, '''        hostile = {"COR_ENABLE_PROFILING": "1", "COR_PROFILER_PATH": "C:\\\\x\\\\p.dll",
                   "PSModulePath": "C:\\\\Users\\\\someone\\\\Documents\\\\WindowsPowerShell\\\\Modules"}
        seen = []

        def fake_run(args, **kwargs):
            seen.append((args, kwargs))
            return subprocess.CompletedProcess(args, 0, stdout=b"\\xef\\xbb\\xbf{\\"a\\": 1}", stderr=b"")

        with mock.patch.dict(os.environ, hostile), mock.patch.object(upmod.subprocess, "run", side_effect=fake_run):
            rc, text = upmod.run_ps("state", "x", upmod.child_env(admin))
''', '''        hostile = {"COR_ENABLE_PROFILING": "1", "COR_PROFILER_PATH": "C:\\\\x\\\\p.dll",
                   "PSModulePath": "C:\\\\Users\\\\someone\\\\Documents\\\\WindowsPowerShell\\\\Modules",
                   "COMPUTERNAME": "ATTACKER"}
        seen = []

        def fake_run(args, **kwargs):
            seen.append((args, kwargs))
            return subprocess.CompletedProcess(args, 0, stdout=b"\\xef\\xbb\\xbf{\\"a\\": 1}", stderr=b"")

        with mock.patch.dict(os.environ, hostile), mock.patch.object(upmod.subprocess, "run", side_effect=fake_run), \\
                mock.patch.object(upmod, "computer_name", return_value="TESTPC"):
            rc, text = upmod.run_ps("state", "x", upmod.child_env(admin))
''')
u = rep(u, '''        self.assertEqual(env["TEMP"], os.path.join(admin, "tmp"))
        self.assertEqual(kwargs["cwd"], "C:\\\\Windows\\\\System32")
''', '''        self.assertEqual(env["TEMP"], os.path.join(admin, "tmp"))
        self.assertEqual(env["COMPUTERNAME"], "TESTPC")
        self.assertEqual(kwargs["cwd"], "C:\\\\Windows\\\\System32")
''')
u = rep(u, '''        with mock.patch.dict(os.environ, hostile), mock.patch.object(upmod.subprocess, "run", side_effect=fake_run):
            result = upmod.up(env.repo, env.admin, env.cfg, env.ucfg, JOB, ps=None, now=env.clock.now,
                              sleep=env.clock.sleep, is_admin=lambda: True, roots=env.roots)
        self.assertEqual(result["outcome"], "ABORT:PS_OUTPUT")
        self.assertEqual(len(seen), 1)
        self.assertEqual(set(seen[0]), CHILD_ENV_KEYS)
''', '''        with mock.patch.dict(os.environ, hostile), mock.patch.object(upmod.subprocess, "run", side_effect=fake_run), \\
                mock.patch.object(upmod, "computer_name", return_value="TESTPC"):
            result = upmod.up(env.repo, env.admin, env.cfg, env.ucfg, JOB, ps=None, now=env.clock.now,
                              sleep=env.clock.sleep, is_admin=lambda: True, roots=env.roots)
        self.assertEqual(result["outcome"], "ABORT:PS_OUTPUT")
        self.assertEqual(len(seen), 1)
        self.assertEqual(set(seen[0]), CHILD_ENV_KEYS)
        self.assertEqual(seen[0]["COMPUTERNAME"], "TESTPC")

    def test_child_env_without_computer_name(self):
        with mock.patch.dict(os.environ, {"COMPUTERNAME": "ATTACKER"}), \\
                mock.patch.object(upmod, "computer_name", return_value=None):
            env = upmod.child_env(str(self.env.admin))
        self.assertEqual(set(env), CHILD_ENV_KEYS - {"COMPUTERNAME"})

    def test_computer_name_shape(self):
        self.assertEqual(upmod.computer_name(api=lambda: "DONGHAN"), "DONGHAN")
        self.assertEqual(upmod.computer_name(api=lambda: "PC_01-a"), "PC_01-a")
        for bad in ("", "A" * 16, "a b", "a\\nb", "A\\n", "a.b", "a'b", None, 1):
            self.assertIsNone(upmod.computer_name(api=lambda bad=bad: bad), repr(bad))

        def broken():
            raise OSError("no api")
        self.assertIsNone(upmod.computer_name(api=broken))

    @unittest.skipUnless(sys.platform == "win32", "Windows API")
    def test_computer_name_from_windows_api(self):
        with mock.patch.dict(os.environ, {"COMPUTERNAME": "ATTACKER", "_CLUSTER_NETWORK_NAME_": "ATTACKER"}):
            name = upmod.computer_name()
        self.assertIsNotNone(name)
        self.assertNotEqual(name, "ATTACKER")
''')
test_lf = u
out = []
for path, lf, crlf in ((UP, up_lf, up_crlf), (TEST, test_lf, test_crlf)):
    if not lf.isascii():
        sys.exit("STOP not ascii: " + path)
    for n, line in enumerate(lf.split("\n"), 1):
        if len(line) > 120:
            sys.exit("STOP line over 120: %s:%d" % (path, n))
    data = (lf.replace("\n", "\r\n") if crlf else lf).encode("ascii")
    out.append((path, data))
for path, data in out:
    with open(path, "wb") as handle:
        handle.write(data)
    print(os.path.basename(path), len(data), data.count(b"\n"), data.count(b"\r"), hashlib.sha256(data).hexdigest())
