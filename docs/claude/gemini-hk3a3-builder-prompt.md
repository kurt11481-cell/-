# gemini-hk3a3 — R1 제한 토큰의 기본 DACL을 로그온 SID·SYSTEM으로(훅 pipe 거부 고침, 측정 명령 전용, 판정·운영 불변)

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(226행)·`gemini-sub-1202-procrisk`(228행) — **하지 않음** 그대로(켜지 않고, 점검 판정·관문·작업 실행 길을 바꾸지 않는다). 키움 자격 증명·토큰·`.env`, agy 로그인 파일 내용은 어떤 코드도 읽지 않는다.

- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-07 19시대 KST. 사장 결정 카드 '제한 토큰에선 훅이 안 돕니다…'에서 **'원인 한 번 더 진단'**(18:44 KST) → 진단 결과 고칠 수 있는 원인. 기준 커밋 = gemini-hk3a2 병합 `155dcae`(행 번호는 이 기준).
- 왜: `-R1Hook` 측정(`workspace/outputs/gemini/r1-trial/20261207-183235-hook.json`, 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 29절)에서 Low agy는 훅 표지를 남겼고 제한 토큰 agy는 0이었다. 사장이 붙여 준 agy 기록(전용 홈 `log/cli-20261207_183421.log`, 2026-12-07 18:47 KST)에 제한 회차는 `hooks_manager.go:54] loaded 1 named hooks from 2 hooks.json file(s)`(훅 설정은 읽음) 뒤 `provider.go:80] session start hook "jsonhook__gemini-worker-deny_SessionStart_0_0" failed: … command failed: pipe: Access is denied.`(SessionStart·PreInvocation 4건 모두)가 있다. 곧 agy가 훅 자식과 이을 **pipe를 만들다 거부**됐다. `pipe:`는 Go `os.Pipe`가 붙이는 이름이라 훅 자식을 띄우기 전 CreatePipe 단계의 거부다. CreatePipe는 보안 인자가 없으면 만든 토큰의 **기본 DACL(TokenDefaultDacl)** 을 쓴다(MS 'CreatePipe'). 제한 토큰은 사용자 SID를 거부 전용으로 바꾸지만 기본 DACL은 원래 것 그대로라(보통 사용자 GA·SYSTEM GA·로그온 SID 읽기·실행 — 확인 필요), 실제로 듣는 허용이 로그온 SID 읽기·실행뿐이 되어 쓰기 쪽 끝을 여는 단계에서 거부된다. 같은 원인이 detached 보조의 python 자식 0xC0000142(hk3a M7, hk3a2 h1_det)일 수 있다(확인 필요).
- 고침: 제한 토큰을 만든 직후, 그 토큰의 기본 DACL을 **로그온 SID GENERIC_ALL + SYSTEM GENERIC_ALL** 로 바꾼다. **소유자(TokenOwner)는 바꾸지 않는다**(설계 `docs/claude/gemini-keyring-close-design-2026-12-07.md` 4-1: 로그온 SID는 소유자 후보가 아님). 보통 Low 길(`duplicate_primary`)·기본 길은 바꾸지 않는다.

## 확인된 사실 (`155dcae`)

- `LowLauncher.run` 1446행~: 제한 길 = `api.own_token()` → `api.restrict_user(own)` → `api.set_low(low)` → `api.create_suspended(…)` → 수준 확인 → `api.child_token_facts` → 재개 전 확인. `own_token`(1691행~)·`duplicate_primary`가 `TOKEN_ADJUST_DEFAULT`(1388행)를 요청하고, `CreateRestrictedToken`의 새 핸들은 기존 핸들의 권한을 갖는다(문서 문자열 1371~1373행, 그래서 `set_low`의 `SetTokenInformation`이 된다).
- `_Api.restrict_user` 1634~1650행(`CreateRestrictedToken(token, 0, 1, [user SID, 0], 0, NULL, 0, NULL)`), `_token_user` 1619~1632행(`GetTokenInformation` 두 번, `TOKEN_INFO_MAX` 4096 1399행), `set_low` 1708~1720행(`ConvertStringSidToSidW` → `SetTokenInformation` → `LocalFree`), 바인딩 `_set_info` 1580행·`_string_sid` 1574행·`_sid_length`·`_local_free`.
- 시험 계약: `HK3ALauncherTests.test_restrict_user_arguments` 11105~11130행(`object.__new__(gw.LowLauncher._Api)`에 `_ct`·`_wt`·`_sid_and_attributes`·`_token_user`·`_restrict`만 넣고 `restrict_user(11) == 77`, `_token_user` None → None), `test_launcher_source_words` 11186~11200행(`advapi.CreateRestrictedToken`·`advapi.CheckTokenMembership` 각 1번, `self._restrict(token, 0, 1, ct.byref(entry), 0, None, 0, None, ct.byref(new))` 글자 그대로, `entry.Attributes = 0`, 금지 낱말 `DISABLE_MAX_PRIVILEGE`·`LUA_TOKEN`·`WRITE_RESTRICTED`·`SANDBOX_INERT`·`Privilege`·`ImpersonateLoggedOnUser`·`SetThreadToken`·`bInheritHandles=True`, `run` 안 순서), `test_restricted_order_and_facts` 11013행~(`api.names()[:9]`), `FakeLowApi` 7970행~, `advapi.CreateProcessAsUserW` 1번 9072행, `LowLauncher` flags 줄 2개 9086~9090행 근처, `LowLauncher` 소스 금지 낱말 9077~9080행(`AdjustTokenPrivileges`·`LookupPrivilege`·`ShellExecute`·`runas`·`RunAs`·`Popen`·`os.system`·`subprocess.run`·`SeRelabel`·`SeDebug`·`SeTcb`·`SeImpersonate`)과 `Cred`·`KeyringProbe` 금지(`HK2B2BSourceContractTests`), `WinSec`이 이미 `ACL_REVISION`(1136행)·`advapi.InitializeAcl`(1180행)을 가짐, `CreateProcess` 낱말은 `LowLauncher` 안에서만, `Popen(` 수 2 단언(6886·7428·7911·9142·9469·10287행), ASCII·`kiwoom` 금지 2771~2778행.

## 바꿀 파일 (이 3개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`
- `docs/claude/gemini-hk3a3-report.md` (새 보고서)

## 구현 요구

1. `_Api.restrict_user(token)`: 지금처럼 `CreateRestrictedToken`으로 새 토큰을 만든 뒤, 같은 메서드 안에서 새 private 메서드 `_logon_default_dacl(new)`를 부른다. 그 값이 `True`가 아니면 새 핸들을 닫고(`self._close`) `None`을 돌려준다(아무것도 띄우지 않음 — `run`의 기존 '토큰이 안 만들어지면 None' 길). `run`의 호출·순서·인자는 바꾸지 않는다(`FakeLowApi`·`api.names()` 단언 그대로 통과).
2. `_logon_default_dacl(token)`(ctypes, Windows만):
   - 로그온 SID = `GetTokenInformation(token, TokenLogonSid=28, …)`(기존 `_token_info` 바인딩, 크기 질의 뒤 `0 < size <= TOKEN_INFO_MAX`)로 읽은 `TOKEN_GROUPS`의 `GroupCount == 1`이고 `Groups[0].Sid`가 비어 있지 않을 때만. 아니면 False.
   - SYSTEM SID = `ConvertStringSidToSidW("S-1-5-18")`(기존 `_string_sid`), 끝에 `LocalFree`.
   - ACL = `InitializeAcl(buffer, size, ACL_REVISION=2)` 뒤 `AddAccessAllowedAce(buffer, 2, GENERIC_ALL=0x10000000, sid)`를 로그온 SID, SYSTEM 차례로 2번. size = 8 + 2×8 + 두 SID 길이(`GetLengthSid`), 4바이트 맞춤. 새 바인딩은 `advapi.InitializeAcl`·`advapi.AddAccessAllowedAce` 각 1번(LowLauncher `_Api` 안; `WinSec`의 같은 바인딩·상수는 재사용·수정하지 않는다).
   - `SetTokenInformation(token, TokenDefaultDacl=6, &TOKEN_DEFAULT_DACL{DefaultDacl=buffer}, sizeof)`(기존 `_set_info`). 성공이면 True, 어느 단계든 실패·예외면 False.
   - ctypes 주의: `TOKEN_GROUPS`는 `DWORD GroupCount` 뒤 `SID_AND_ATTRIBUTES`(64비트에서 Sid 8바이트 자리, 맞춤 포함)로 만들고, 로그온 SID는 그 버퍼 안에 있으므로 토큰 정보 버퍼와 ACL 버퍼는 `_set_info` 뒤까지 살려 둔다. 구조체 이름은 상수 이름(`TOKEN_DEFAULT_DACL`)과 겹치지 않게 한다.
   - 상수는 `LowLauncher` 클래스 상수로(`TOKEN_LOGON_SID = 28`, `TOKEN_DEFAULT_DACL = 6`, `ACL_REVISION = 2`, `GENERIC_ALL = 0x10000000`, `SYSTEM_SID = "S-1-5-18"`). 로그온 SID 문자열·사용자 이름·SID 값은 어디에도 기록·출력하지 않는다.
   - 바꾸지 않는 것: TokenOwner·TokenPrimaryGroup·특권·그룹 속성·제한 SID 목록(`CreateRestrictedToken` 인자 글자 그대로), `duplicate_primary`·`set_low`·`create_suspended`·`child_token_facts`·재개 전 확인, `facts_record`·`FACT_KEYS`(기록 필드를 늘리지 않는다).
3. 문서 문자열: `LowLauncher` 클래스 문서의 gemini-hk3a 단락 끝에 한두 문장 — "gemini-hk3a3: the restricted token's default DACL is set to the logon SID and SYSTEM (GENERIC_ALL) right after it is made, so objects the child makes (pipes for its own children) are open to its own token; the owner is unchanged; when this fails nothing is started." 금지 낱말(`Privilege` 등)을 쓰지 않는다.
4. 워커의 다른 곳(`run_r1_trial`·`run_r1_hook`·점검·운영 길·명령·ps1)은 바꾸지 않는다. 측정은 병합 뒤 기존 `-R1Hook`·`-R1Trial`로 한다.

## 시험 (가짜만 — 실제 토큰·프로세스·agy 호출 0)

- `_logon_default_dacl`: 가짜 ctypes 바인딩으로(가짜 `_token_info`는 실제 ctypes 구조 — DWORD + SidAndAttributes — 로 만든 버퍼를 채우고, `AddAccessAllowedAce`가 받은 SID 주소가 그 버퍼 안 로그온 SID인지, `_set_info` 넷째 값이 포인터 크기인지, 넘긴 구조체가 ACL 버퍼를 가리키는지 단언) — 호출 차례(`_token_info` 크기 질의·읽기 → `_string_sid("S-1-5-18")` → `InitializeAcl` → `AddAccessAllowedAce` 2번(로그온 SID, SYSTEM 차례, 권한 0x10000000, 개정 2) → `_set_info(token, 6, …)` → `LocalFree`), `GroupCount != 1`·Sid 비어 있음·크기 0·크기 초과·각 단계 실패·예외 → False이고 그 뒤 단계 안 부름, `_string_sid` 성공 뒤 실패에도 `LocalFree` 부름.
- `restrict_user`: `_logon_default_dacl`가 True면 새 핸들, False·예외면 새 핸들을 닫고 None, `_token_user` None이면 `_logon_default_dacl` 안 부름.
- 소스 계약(새 단언): `LowLauncher` 소스(`inspect.getsource(gw.LowLauncher)` 안에서만 센다 — 파일 전체로는 `advapi.InitializeAcl`이 2)에 `advapi.InitializeAcl`·`advapi.AddAccessAllowedAce` 각 1번, `TokenOwner`·`TOKEN_OWNER`·`SetSecurityInfo`·`SetKernelObjectSecurity` 없음, `restrict_user` 안에서 `self._restrict(` 다음에 `self._logon_default_dacl(` 순서, `duplicate_primary` 소스에 `_logon_default_dacl` 없음.
- **바꿔도 되는 기존 단언(이것뿐, 보고 (b)에 '옛 → 새')**: `test_restrict_user_arguments`(11105~11130행)에 `api._logon_default_dacl`(True 가짜)·`api._close`(가짜) 주입만 — 기존 `seen` 인자 단언(`(11, 0, 1, 0x1234, 0, 0, None, 0, None)`)·`_token_user` None 단언·끝의 `len(seen) == 1`(11130행)은 그대로. False·예외 갈래는 새 시험 메서드로 따로 쓴다. 그 밖 0(`test_launcher_source_words`·`test_restricted_order_and_facts`·`FakeLowApi`·`Popen(` 수·flags 줄·금지 낱말·`INTERNAL_NAME_RE`·R1 trial/hook 단언 불변).

## 지켜야 할 것

- 워커 소스(주석 포함)는 ASCII만, `kiwoom` 낱말 없음. `LowLauncher` 클래스 소스에는 주석까지 `Cred`·`KeyringProbe`·`Popen`·`subprocess.run`·`AdjustTokenPrivileges`·`Privilege` 낱말을 쓰지 않는다. `CreateProcess` 낱말은 `LowLauncher` 밖에 쓰지 않는다. 권한 표지 문자열은 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- 시간: 대상 시험 한 번이 약 21분이다. 다 만든 뒤 대상 시험을 한 번 돌리고, 실패한 때만 고쳐 다시 돌린다. 시험 명령은 `tools/dev_pipeline/builder-rules.md` 6행 글자 그대로.
- agy·실제 점검·워커·`--r1-hook`·`--r1-trial`·`--login`·`--setup-low`·`--undo-low` 실행 금지. 실제 `C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다.
- 운영 길(`run_once`·`process_job`·`run_child`·`call()`), `run_probe`·판정·관문, `run_r1_trial`·`run_r1_hook`의 측정 값·기록 꼴, 훅·설정 바이트, 두 보조 바이트, ps1 두 개는 바꾸지 않는다. 소켓·포트·Job Object 없음.
- `gemini-job-rules.md`·설계·검수·사전 등록·켜기 파일·큐는 고치지 않는다.
- 판단이 필요하면 BLOCKED.md.

## 보고 docs/claude/gemini-hk3a3-report.md

- 보고 연결표는 아래 연결표를 이번 결과 행 번호로 맞춰 옮긴다. ②③⑤ 칸에 파일:줄도 끊김도 아닌 말만 쓰지 않는다.
- (a) 바뀐 함수·행, 보통 Low 길·기본 길·`run` 순서 불변 증거, 소유자 불변 증거.
- (b) 시험 요약·'옛 → 새'(허용 목록 안인지).
- (c) 시험 마지막 3줄, `git diff --ignore-cr-at-eol --stat` — 직접 돌린 출력 그대로('예상'·'미실행' 문장 금지). 파일 해시 값은 넣지 않는다.
- (d) 사장 손: 병합 뒤 **보통** PowerShell에서 ① `-R1Hook` 1번(agy 두 번: 매번 `hi` → 답 → `/quit`) ② `-R1Trial` 1번(토큰 구성이 바뀌었으니 같은 토큰으로 다시 잰다. 기본 DACL은 자식이 만드는 객체의 보안만 정하므로 M1 키링·M2 프로필·M3 NPKI는 불변이 기대값이고, 하나라도 달라지면 hk3b로 가지 않고 판독한다. 달라질 수 있는 것은 M7(0xC0000142)과 자식이 만든 객체 관련 값. M9은 이미 로그인돼 있으면 `/quit`, 다시 묻느냐에 y/n).
- (e) 한계: 판정 없는 기록, 원인 판단은 측정값으로 — `h2_restricted`가 Low와 같으면 고침 확인, 여전히 0이면 agy 기록의 같은 줄을 다시 본다 · h1 둘째 값(제한·콘솔 없음)이 0이 되면 0xC0000142도 같은 원인, 그대로 3221225794면 콘솔 쪽 별개 원인이라 콘솔 없는 운영 길(hk3b)에서 훅 자식이 안 뜰 수 있다 · 이 고침은 토큰 기본 DACL을 쓰는 객체에만 닿는다 — agy 아래 프로그램이 이름 있는 pipe를 기본 보안으로 만들면(기본 ACL이 소유자 기준, MS 'CreateNamedPipe') 소유자가 거부 전용이라 안 풀릴 수 있다; 고친 뒤에도 0이고 agy 기록 줄이 달라졌으면 소유자 원인으로 보고 설계 6절로 간다 · 상속 ACL이 있는 파일·폴더는 불변이나, 워커가 띄우는 제한 자식 자신의 프로세스·스레드 객체도 새 DACL을 받는다(MS 'CreateProcessAsUserW' lpProcessAttributes) — 사용자 SID가 거부 전용이면서 로그온 SID를 가진 프로세스(제한 자식끼리, 같은 세션의 다른 앱 샌드박스 프로세스)가 여는 권한이 읽기·실행에서 전체로 넓어진다(procrisk 범위, 기록만); 워커는 만든 핸들로 계속 열고 끈다 · hk3b(운영 전환) 전에는 운영에 닿지 않는다.

## 연결표

새 예약·새 명령 없음. 새 산출 없음(병합 뒤 기존 `-R1Hook`·`-R1Trial` 기록이 다시 생김).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| r1-hook·r1-trial 기록(고친 뒤) | 워커 `run_r1_hook`·`run_r1_trial`(`manage-us-stock-strategy/scripts/gemini_worker.py` `main` 7123행에서 부름), 사장 `-R1Hook`·`-R1Trial`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1:38`·`:64~69`) | 끊김(메울 변경: 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: `docs/claude/gemini-keyring-close-design-2026-12-07.md` 6절 갈림, 안 B면 사장 결정 카드) | hk3b 지시문으로 가거나 안 B 카드 | 끊김(메울 변경: 사장이 '완료'를 친 뒤 판독 절이 없으면 사장실 다음 답 첫 줄에 🟡 · 승인 경로: 같은 판독 절) | **끊김** — 판정 없는 기록이라 사람 판독 단계 |
| 기본 DACL 설정 실패(아무것도 안 띄움) | `LowLauncher._Api.restrict_user`(`manage-us-stock-strategy/scripts/gemini_worker.py:1634`~) → `run`이 None → 측정 값 `-` | 끊김(메울 변경: 사장실이 결과 줄의 `-`를 판독 절에 적음 · 승인 경로: 없음, 읽기만) | 실패면 사장실이 agy 기록·원인 확인 안내 | 끊김(메울 변경: 사장실이 붙여넣은 결과 줄을 판독 절에 적음 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 손 |

## Judge 확인 항목

1. 허용 파일 3개, 무관한 서식 변경 0.
2. 제한 길에만 기본 DACL 설정(로그온 SID·SYSTEM, GENERIC_ALL, ACL 개정 2), 소유자·특권·그룹·제한 SID 불변, 보통 Low 길·기본 길·`run` 순서 불변, 실패면 아무것도 안 띄움, `CreateProcessAsUserW` 바인딩 1곳.
3. SID 문자열·사용자 이름·로그온 SID 값을 기록·출력하지 않음, `FACT_KEYS`·기록 꼴 불변.
4. `run_r1_trial`·`run_r1_hook`·운영 길·점검·관문·ps1 불변, 두 보조 바이트·훅 바이트 불변, `Popen(` 수 2.
5. 바꾼 기존 단언이 허용 목록 안, 그 밖 0, skip 0, 새 실패 0.
6. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경 · 승인 경로)'(사람 손 행 포함). 보고 (a)~(e), 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-hk3a3", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 200, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gemini-hk3a3-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "fix(gemini-hk3a3): restricted r1 token gets a default DACL of the logon SID and SYSTEM so its children can open their own pipes; owner and plain Low path unchanged"}
```

조언 기록: 조언(Fable high) 8건 — 결론 바뀜 0 · 정정 8(원인 문장의 기본 DACL 구성, 이름 있는 pipe 갈래, 프로세스 객체 범위, -R1Trial 기대값, h1 둘째 값 판독, 시험 len(seen) 충돌, 금지 낱말 행·WinSec 바인딩, ctypes 구조 단언) · 미반영 0 (167k 토큰, 7분). 선택 사항(사용자 SID ACE 유지)은 측정·운영(Interactive)에서 차이 없어 넣지 않음.
