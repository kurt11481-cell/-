---
id: groom-cn-report
title: "groom-cn Builder 보고 (수동 경로, 띄우기 고정 환경에 COMPUTERNAME)"
date: 2026-12-15
source: "docs/claude/groom-cn-builder-prompt.md, 승인 카드 2026-12-15 07:49:08 KST (active-decisions.md gemini-collab-1214 덧붙임)"
---

## (a) 기준
- 기준 커밋: 5601403e53b0729e65e7e70b3ec9423091c367c1 (`git rev-parse HEAD` 확인)
- 브랜치: worktree-groom-cn (`git switch -C worktree-groom-cn 5601403…`)
- worktree: E:\사업\##금동한\코덱스저장소\.claude\worktrees\groom-cn
- 패치 스크립트: 본 저장소 docs/claude/groom-cn-patch.py, sha256 6db8cdfeee108045ec747a07796a8f14e212a2c550749f2ffe0b1df9ac7bd77d (지시값과 일치), `python -I -B <본 저장소>\docs\claude\groom-cn-patch.py .` 1회 실행, rc=0, STOP 없음
- 파이썬: C:\Python315\python.exe 3.15.2

## (b) 차이
`git diff --ignore-cr-at-eol --numstat` (기대 up.py 32 2, test 32 4 — 일치)

```
32	2	manage-us-stock-strategy/scripts/gemini_room_up.py
32	4	manage-us-stock-strategy/tests/test_gemini_room_up.py
```

`git diff --ignore-cr-at-eol` 전문

```diff
diff --git a/manage-us-stock-strategy/scripts/gemini_room_up.py b/manage-us-stock-strategy/scripts/gemini_room_up.py
index 131ad7f..f69d30d 100644
--- a/manage-us-stock-strategy/scripts/gemini_room_up.py
+++ b/manage-us-stock-strategy/scripts/gemini_room_up.py
@@ -58,6 +58,7 @@ HHMM_RE = re.compile(r"^([01][0-9]|2[0-3]):[0-5][0-9]$")
 RUN_ID_RE = re.compile(r"^[0-9a-f]{32}$")
 UTC_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
 PRIVATE_NETS = tuple(ipaddress.ip_network(net) for net in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
+COMPUTER_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,15}$")
 
 UP_INT_KEYS = ("min_free_mb", "vm_max_memory_mb", "poll_seconds", "window_margin_minutes", "stale_extra_minutes",
                "pack_max_age_minutes", "pack_json_max_bytes")
@@ -217,10 +218,35 @@ def check_admin_root(path, roots=ADMIN_ROOTS) -> bool:
     return False
 
 
+def _api_computer_name():
+    import ctypes
+    buf = ctypes.create_unicode_buffer(32)
+    size = ctypes.c_ulong(len(buf))
+    # 4 = ComputerNamePhysicalNetBIOS: the local name, not a cluster name from _CLUSTER_NETWORK_NAME_.
+    if not ctypes.windll.kernel32.GetComputerNameExW(4, buf, ctypes.byref(size)):
+        return None
+    return buf.value
+
+
+def computer_name(api=_api_computer_name):
+    """NetBIOS name of this computer from the Windows API (GetComputerNameExW), never from the parent environment.
+    None when the API is missing or fails, or when the name is outside COMPUTER_NAME_RE."""
+    try:
+        name = api()
+    except Exception:
+        return None
+    if isinstance(name, str) and COMPUTER_NAME_RE.fullmatch(name):
+        return name
+    return None
+
+
 def child_env(admin_dir) -> dict:
-    """Fixed environment of the PowerShell child. Nothing is copied from the parent environment."""
+    """Fixed environment of the PowerShell child. Nothing is copied from the parent environment.
+    COMPUTERNAME comes from computer_name(): without it the Hyper-V cmdlets stop with "Value cannot be null.
+    Parameter name: name" (preflight 2026-12-14 23:31 KST). With no valid name the key is left out and the
+    Hyper-V reads fail closed (PS_OUTPUT)."""
     tmp = os.path.join(str(admin_dir), "tmp")
-    return {
+    env = {
         "SystemRoot": "C:\\Windows",
         "windir": "C:\\Windows",
         "SystemDrive": "C:",
@@ -239,6 +265,10 @@ def child_env(admin_dir) -> dict:
         "APPDATA": tmp,
         "USERPROFILE": tmp,
     }
+    name = computer_name()
+    if name is not None:
+        env["COMPUTERNAME"] = name
+    return env
 
 
 def decode_output(data):
diff --git a/manage-us-stock-strategy/tests/test_gemini_room_up.py b/manage-us-stock-strategy/tests/test_gemini_room_up.py
index bb8370e..8101a62 100644
--- a/manage-us-stock-strategy/tests/test_gemini_room_up.py
+++ b/manage-us-stock-strategy/tests/test_gemini_room_up.py
@@ -61,7 +61,7 @@ EXPECTED_UP_CONFIG = {
 }
 CHILD_ENV_KEYS = {"SystemRoot", "windir", "SystemDrive", "ComSpec", "PATH", "PATHEXT", "PSModulePath", "ProgramData",
                   "ALLUSERSPROFILE", "ProgramFiles", "ProgramFiles(x86)", "PROCESSOR_ARCHITECTURE", "TEMP", "TMP",
-                  "LOCALAPPDATA", "APPDATA", "USERPROFILE"}
+                  "LOCALAPPDATA", "APPDATA", "USERPROFILE", "COMPUTERNAME"}
 HEX64 = re.compile(r"[0-9a-f]{64}")
 UTC = timezone.utc
 # 2026-12-15 01:30 UTC = 10:30 KST, the start of the first window
@@ -1026,14 +1026,16 @@ class RunnerTests(Base):
     def test_child_env_is_a_fixed_table(self):
         admin = str(self.env.admin)
         hostile = {"COR_ENABLE_PROFILING": "1", "COR_PROFILER_PATH": "C:\\x\\p.dll",
-                   "PSModulePath": "C:\\Users\\someone\\Documents\\WindowsPowerShell\\Modules"}
+                   "PSModulePath": "C:\\Users\\someone\\Documents\\WindowsPowerShell\\Modules",
+                   "COMPUTERNAME": "ATTACKER"}
         seen = []
 
         def fake_run(args, **kwargs):
             seen.append((args, kwargs))
             return subprocess.CompletedProcess(args, 0, stdout=b"\xef\xbb\xbf{\"a\": 1}", stderr=b"")
 
-        with mock.patch.dict(os.environ, hostile), mock.patch.object(upmod.subprocess, "run", side_effect=fake_run):
+        with mock.patch.dict(os.environ, hostile), mock.patch.object(upmod.subprocess, "run", side_effect=fake_run), \
+                mock.patch.object(upmod, "computer_name", return_value="TESTPC"):
             rc, text = upmod.run_ps("state", "x", upmod.child_env(admin))
         self.assertEqual((rc, text), (0, "{\"a\": 1}"))
         args, kwargs = seen[0]
@@ -1045,6 +1047,7 @@ class RunnerTests(Base):
         self.assertNotIn("COR_PROFILER_PATH", env)
         self.assertEqual(env["PSModulePath"], "C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\Modules")
         self.assertEqual(env["TEMP"], os.path.join(admin, "tmp"))
+        self.assertEqual(env["COMPUTERNAME"], "TESTPC")
         self.assertEqual(kwargs["cwd"], "C:\\Windows\\System32")
         self.assertEqual(kwargs["creationflags"], 0x08000000)
         self.assertEqual(kwargs["timeout"], 120)
@@ -1060,12 +1063,37 @@ class RunnerTests(Base):
             seen.append(kwargs["env"])
             return subprocess.CompletedProcess(args, 0, stdout="\ub124".encode("cp949"), stderr=b"")
 
-        with mock.patch.dict(os.environ, hostile), mock.patch.object(upmod.subprocess, "run", side_effect=fake_run):
+        with mock.patch.dict(os.environ, hostile), mock.patch.object(upmod.subprocess, "run", side_effect=fake_run), \
+                mock.patch.object(upmod, "computer_name", return_value="TESTPC"):
             result = upmod.up(env.repo, env.admin, env.cfg, env.ucfg, JOB, ps=None, now=env.clock.now,
                               sleep=env.clock.sleep, is_admin=lambda: True, roots=env.roots)
         self.assertEqual(result["outcome"], "ABORT:PS_OUTPUT")
         self.assertEqual(len(seen), 1)
         self.assertEqual(set(seen[0]), CHILD_ENV_KEYS)
+        self.assertEqual(seen[0]["COMPUTERNAME"], "TESTPC")
+
+    def test_child_env_without_computer_name(self):
+        with mock.patch.dict(os.environ, {"COMPUTERNAME": "ATTACKER"}), \
+                mock.patch.object(upmod, "computer_name", return_value=None):
+            env = upmod.child_env(str(self.env.admin))
+        self.assertEqual(set(env), CHILD_ENV_KEYS - {"COMPUTERNAME"})
+
+    def test_computer_name_shape(self):
+        self.assertEqual(upmod.computer_name(api=lambda: "DONGHAN"), "DONGHAN")
+        self.assertEqual(upmod.computer_name(api=lambda: "PC_01-a"), "PC_01-a")
+        for bad in ("", "A" * 16, "a b", "a\nb", "A\n", "a.b", "a'b", None, 1):
+            self.assertIsNone(upmod.computer_name(api=lambda bad=bad: bad), repr(bad))
+
+        def broken():
+            raise OSError("no api")
+        self.assertIsNone(upmod.computer_name(api=broken))
+
+    @unittest.skipUnless(sys.platform == "win32", "Windows API")
+    def test_computer_name_from_windows_api(self):
+        with mock.patch.dict(os.environ, {"COMPUTERNAME": "ATTACKER", "_CLUSTER_NETWORK_NAME_": "ATTACKER"}):
+            name = upmod.computer_name()
+        self.assertIsNotNone(name)
+        self.assertNotEqual(name, "ATTACKER")
 
     def test_runner_failure_and_decode(self):
         with mock.patch.object(upmod.subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 1)):
```

## (c) 시험
| 묶음 | 전 (끝 3줄) | 전 실패 이름 | 후 (끝 3줄) | 후 실패 이름 |
|---|---|---|---|---|
| test_gemini_room* | Ran 180 tests in 27.661s  OK | 없음 | Ran 183 tests in 26.202s  OK | 없음 |
| test_dev_pipeline* | Ran 221 tests in 359.224s  FAILED (failures=1) | FAIL: test_repository_switch_is_off (test_dev_pipeline_api_route.PickRouteTests.test_repository_switch_is_off) | Ran 221 tests in 348.538s  FAILED (failures=1) | FAIL: test_repository_switch_is_off (test_dev_pipeline_api_route.PickRouteTests.test_repository_switch_is_off) |

- 새 FAIL/ERROR: 0 (dev_pipeline의 test_repository_switch_is_off 실패는 패치 전 기준선에 이미 있던 것, 이 변경과 무관한 파일)
- 새 시험 3개 (-v 출력, 건너뛰기 아님):
```
test_child_env_without_computer_name (test_gemini_room_up.RunnerTests.test_child_env_without_computer_name) ... ok
test_computer_name_from_windows_api (test_gemini_room_up.RunnerTests.test_computer_name_from_windows_api) ... ok
test_computer_name_shape (test_gemini_room_up.RunnerTests.test_computer_name_shape) ... ok
```
- 시험 수: gemini_room 180 → 183 (+3)

## (d) 결과 파일 (python hashlib, 파일 바이트)
| 파일 | 바이트 | CR 수 | LF 수 | sha256 |
|---|---|---|---|---|
| manage-us-stock-strategy/scripts/gemini_room_up.py | 48368 | 1132 | 1132 | ba93a5c974ba60cf67de35338cb6218554e1a885e8ffdb5e402818fd627f6dc6 |
| manage-us-stock-strategy/tests/test_gemini_room_up.py | 62249 | 1353 | 1353 | f8d2cd3667e17673284c7a544b9ae12158ef2cfbc5cc554337b7daecd12063b9 |

둘 다 지시문 4번의 CRLF 기대값과 일치(48,368 / 62,249바이트).

## (e) 하지 않은 것
- 손으로 코드 고치기, 패치 재실행 없음 (스크립트 1회만)
- 커밋·푸시·병합·dev-run·dev-merge·dev-queue·예약·설정 변경 없음
- 관리자 폴더·Hyper-V·PowerShell로 VM 다루기, 설치 한 줄·켜기·첫 실제 작업·큐 등록 없음
- 주문·키움 도구 없음, 비밀 읽기 없음
- 본 저장소 작업 트리 쓰기 없음 (패치 스크립트·지시문은 읽기만)
- 바꾼 파일: 위 두 코드 파일 + 이 보고 파일, 3개뿐
- 기존 실패 test_repository_switch_is_off는 범위 밖이라 손대지 않음
