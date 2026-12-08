# gemini-hk3a5 — (재실행 gemini-hk3a4 → gemini-hk3a5) R1 제한 토큰 기본 DACL 고침(hk3a3 그대로) + 측정 두 명령을 손 입력 없이(`agy -p`), 판정·운영 불변

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(226행)·`gemini-sub-1202-procrisk`(228행) — **하지 않음** 그대로(켜지 않고, 점검 판정·관문·작업 실행 길을 바꾸지 않는다). 키움 자격 증명·토큰·`.env`, agy 로그인 파일 내용은 어떤 코드도 읽지 않는다.

- 재실행 사유 2(2026-12-08 12시대 KST): gemini-hk3a4(`workspace/outputs/dev-runs/gemini-hk3a4`)는 Judge PASS·새 실패 0으로 READY_TO_MERGE였으나, 기준 `16fbb7f` 뒤에 docs/claude 밖 커밋 `2a6367a`(CLAUDE.md 문구, 09:01 KST)가 들어와 dev-merge가 `STOP_BASE_MOVED reason=non_docs_commits`로 멈췄다(`tools/dev_pipeline/devpipe.py` 2313행, 설계대로 — 선례 event-ctx4). 내용·범위는 hk3a4와 같고, 기준 커밋 = 큐에 올릴 때의 머리(busdt-fix가 병합 또는 종료된 것을 확인한 뒤에만 큐에 올리고, hk3a5 병합 전에는 docs/claude 밖 커밋을 넣지 않는다). 워커·시험·ps1 바이트는 `155dcae`와 같아 아래 행 번호 그대로(큐 직전 재확인). 다른 것 두 가지: ① 새 시험은 작은 새 파일 `manage-us-stock-strategy/tests/test_gemini_hk3a5.py`에 쓰고 대상 시험은 그 파일만(`docs/claude/ops-fixes.md` D04 — 큰 파일은 전체 시험이 돌림) ② hk3a3·hk3a4 모두 1회차 Judge가 같은 서식 두 곳으로 FAIL했다 — `FACT_KEYS` 줄 서식을 건드림, 문서 문자열에 142자 줄. 아래 '지켜야 할 것'에 미리 적었다. 앞선 worktree·브랜치(worktree-gemini-hk3a3·worktree-gemini-hk3a4)는 건드리지 않는다.
- 다시 올림(2026-12-08 08시대 KST): 같은 내용의 gemini-hk3a3(Judge PASS)이 병합 중 멈춰(`STOP_WORKTREE head_moved` 뒤 `STOP_DIFF_CHANGED diff_hash`) 새 id로 다시 짓는다. 기준 커밋 = 큐에 올릴 때의 `codex/master-recovery-expansion` 머리(`0acf12b` 이후; 워커·시험·ps1은 `155dcae`와 바이트 같음 — 행 번호는 그 기준). hk3a3 지시문의 1~4번 요구는 **그대로** 하고, 사장 지시(2026-12-08 08:36 KST '다음 측정부터 agy 입력 없이 붙여넣고 기다리기만 하는 방식으로 바꿔')로 5~7번을 더한다.
- 처음 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-07 19시대 KST. 사장 결정 카드 '제한 토큰에선 훅이 안 돕니다…'에서 **'원인 한 번 더 진단'**(18:44 KST) → 진단 결과 고칠 수 있는 원인. 기준 커밋 = gemini-hk3a2 병합 `155dcae`(행 번호는 이 기준).
- 왜: `-R1Hook` 측정(`workspace/outputs/gemini/r1-trial/20261207-183235-hook.json`, 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 29절)에서 Low agy는 훅 표지를 남겼고 제한 토큰 agy는 0이었다. 사장이 붙여 준 agy 기록(전용 홈 `log/cli-20261207_183421.log`, 2026-12-07 18:47 KST)에 제한 회차는 `hooks_manager.go:54] loaded 1 named hooks from 2 hooks.json file(s)`(훅 설정은 읽음) 뒤 `provider.go:80] session start hook "jsonhook__gemini-worker-deny_SessionStart_0_0" failed: … command failed: pipe: Access is denied.`(SessionStart·PreInvocation 4건 모두)가 있다. 곧 agy가 훅 자식과 이을 **pipe를 만들다 거부**됐다. `pipe:`는 Go `os.Pipe`가 붙이는 이름이라 훅 자식을 띄우기 전 CreatePipe 단계의 거부다. CreatePipe는 보안 인자가 없으면 만든 토큰의 **기본 DACL(TokenDefaultDacl)** 을 쓴다(MS 'CreatePipe'). 제한 토큰은 사용자 SID를 거부 전용으로 바꾸지만 기본 DACL은 원래 것 그대로라(보통 사용자 GA·SYSTEM GA·로그온 SID 읽기·실행 — 확인 필요), 실제로 듣는 허용이 로그온 SID 읽기·실행뿐이 되어 쓰기 쪽 끝을 여는 단계에서 거부된다. 같은 원인이 detached 보조의 python 자식 0xC0000142(hk3a M7, hk3a2 h1_det)일 수 있다(확인 필요).
- 고침: 제한 토큰을 만든 직후, 그 토큰의 기본 DACL을 **로그온 SID GENERIC_ALL + SYSTEM GENERIC_ALL** 로 바꾼다. **소유자(TokenOwner)는 바꾸지 않는다**(설계 `docs/claude/gemini-keyring-close-design-2026-12-07.md` 4-1: 로그온 SID는 소유자 후보가 아님). 보통 Low 길(`duplicate_primary`)·기본 길은 바꾸지 않는다.

## 확인된 사실 (`155dcae`, 워커·시험 바이트는 지금 머리와 같음)

- `LowLauncher.run` 1446행~: 제한 길 = `api.own_token()` → `api.restrict_user(own)` → `api.set_low(low)` → `api.create_suspended(…)` → 수준 확인 → `api.child_token_facts` → 재개 전 확인. `own_token`(1691행~)·`duplicate_primary`가 `TOKEN_ADJUST_DEFAULT`(1388행)를 요청하고, `CreateRestrictedToken`의 새 핸들은 기존 핸들의 권한을 갖는다(문서 문자열 1371~1373행, 그래서 `set_low`의 `SetTokenInformation`이 된다).
- `_Api.restrict_user` 1634~1650행(`CreateRestrictedToken(token, 0, 1, [user SID, 0], 0, NULL, 0, NULL)`), `_token_user` 1619~1632행(`GetTokenInformation` 두 번, `TOKEN_INFO_MAX` 4096 1399행), `set_low` 1708~1720행(`ConvertStringSidToSidW` → `SetTokenInformation` → `LocalFree`), 바인딩 `_set_info` 1580행·`_string_sid` 1574행·`_sid_length`·`_local_free`.
- 시험 계약: `HK3ALauncherTests.test_restrict_user_arguments` 11105~11130행(`object.__new__(gw.LowLauncher._Api)`에 `_ct`·`_wt`·`_sid_and_attributes`·`_token_user`·`_restrict`만 넣고 `restrict_user(11) == 77`, `_token_user` None → None), `test_launcher_source_words` 11186~11200행(`advapi.CreateRestrictedToken`·`advapi.CheckTokenMembership` 각 1번, `self._restrict(token, 0, 1, ct.byref(entry), 0, None, 0, None, ct.byref(new))` 글자 그대로, `entry.Attributes = 0`, 금지 낱말 `DISABLE_MAX_PRIVILEGE`·`LUA_TOKEN`·`WRITE_RESTRICTED`·`SANDBOX_INERT`·`Privilege`·`ImpersonateLoggedOnUser`·`SetThreadToken`·`bInheritHandles=True`, `run` 안 순서), `test_restricted_order_and_facts` 11013행~(`api.names()[:9]`), `FakeLowApi` 7970행~, `advapi.CreateProcessAsUserW` 1번 9072행, `LowLauncher` flags 줄 2개 9086~9090행 근처, `LowLauncher` 소스 금지 낱말 9077~9080행(`AdjustTokenPrivileges`·`LookupPrivilege`·`ShellExecute`·`runas`·`RunAs`·`Popen`·`os.system`·`subprocess.run`·`SeRelabel`·`SeDebug`·`SeTcb`·`SeImpersonate`)과 `Cred`·`KeyringProbe` 금지(`HK2B2BSourceContractTests`), `WinSec`이 이미 `ACL_REVISION`(1136행)·`advapi.InitializeAcl`(1180행)을 가짐, `CreateProcess` 낱말은 `LowLauncher` 안에서만, `Popen(` 수 2 단언(6886·7428·7911·9142·9469·10287행), ASCII·`kiwoom` 금지 2771~2778행.

## 바꿀 파일 (이 4개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py` (아래 '바꿔도 되는 기존 단언'만)
- `manage-us-stock-strategy/tests/test_gemini_hk3a5.py` (새 파일 — 새 시험 전부)
- `docs/claude/gemini-hk3a5-report.md` (새 보고서)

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
3. 문서 문자열: `LowLauncher` 클래스 문서의 gemini-hk3a 단락 끝에 한두 문장(여러 줄로 나눠 99자 이하) — "gemini-hk3a5: the restricted token's default DACL is set to the logon SID and SYSTEM (GENERIC_ALL) right after it is made, so objects the child makes (pipes for its own children) are open to its own token; the owner is unchanged; when this fails nothing is started." 금지 낱말(`Privilege` 등)을 쓰지 않는다.
4. 워커의 다른 곳(점검·운영 길·명령·ps1)은 바꾸지 않는다. `run_r1_trial`·`run_r1_hook`은 아래 5~7번만 바꾼다.

### 측정을 손 입력 없이 (사장 지시 2026-12-08 08:36 KST)

공식 문서 확인(2026-12-08 08:4x KST): `antigravity.google/docs/cli/reference` — "`-p`, `--print`, `--prompt` … Run a single prompt non-interactively in headless mode and print the response", `…/docs/cli/headless` — "Pass a prompt with `-p` … to run once and exit", 인증이 없으면 "exits with an `authentication required` error instead of hanging". 이 저장소의 점검(stream-json 표준입력 꼴, 워커 3737~3742행)에서 SessionStart·PreInvocation 표지는 두 출처 모두 찍혔다(판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 18절) — `-p "hi"` 꼴이 같은 표지를 내는지, 폴더 신뢰·첫 실행 화면에서 멈추는지는 확인 필요이고 `h2_low`가 대조다. 운영 `agy_argv`의 `-p` 없음 단언 4곳(시험 1359·2143·2654·2836행)과 가짜 agy의 `-p` 거절(시험 173~174행)은 불변이다.

5. 새 상수 `R1_PRINT_PROMPT = "hi"`, `R1_PRINT_ARGS = ("-p", R1_PRINT_PROMPT)`, `R1_PRINT_TIMEOUT_SECONDS = 180`(ASCII, 고정 — 작업 글·사용자 글이 아님; `R1TRIAL_TIMEOUT_SECONDS` 60과 시험 11888행 단언 불변). `R1_PRINT_ARGS`를 쓰는 함수는 `r1_hook_round`·`r1_login`뿐(새 단언). 권한 우회 인자(`dangerously…`·`yolo` 꼴)는 어디에도 쓰지 않는다(새 단언).
6. `r1_hook_round`(6700행~): agy 인자를 `list(cfg.launcher) + list(R1_PRINT_ARGS)`로(콘솔 공유 `True`·300초·env·cwd 그대로). 안내 줄을 `gemini-r1-hook AGY round=<name>: no typing needed; agy answers once and exits (about 30 seconds)`로. 그 밖(표지 수 집계·기록·DONE 줄) 불변.
7. `r1_login`(6508행~)의 M9: 1회차 앞에 **print 확인(0회차)** 한 번 — 제한 토큰·콘솔 공유로 `list(cfg.launcher) + list(R1_PRINT_ARGS)`, 시간 `R1_PRINT_TIMEOUT_SECONDS`, 안내 줄 `gemini-r1-trial PRINT round=0: no typing needed; agy answers once and exits`(`CHECK`·`LOGIN` 낱말 없음). 결과는 **항상** m9 맨 앞에 `{"round": 0, "var": None, "login_exit": None, "check_exit": <끝 코드>, "asked_again": None, "changed": <같은 방식의 홈 변화>}`로 남긴다(키 6개 불변). 끝 코드가 0이면 거기서 끝내고(대화형 실행·질문 0번), 아니면 1회차부터 지금 그대로 간다(사장 손 — 그때만). `launch` 호출은 위치 인자로만 쓴다(키워드 `restricted=`·`console=`면 시험 11856행 holders 단언이 깨짐). `r1_login`·`r1_hook_round`의 문서 문자열과 `run_r1_trial`·`run_r1_hook` 문서 문자열의 해당 문장('the user's hand', 'the prompt line')은 새 동작에 맞게 고친다.


## 시험 (가짜만 — 실제 토큰·프로세스·agy 호출 0)

- **둘 곳**: 아래 새 시험은 모두 새 파일 `test_gemini_hk3a5.py`에 쓴다. 기존 시험의 수정은 `test_gemini_worker.py` 안에서 허용 목록만 한다. 기존 시험을 새 파일로 옮기거나 지우지 않는다(파일별 시험 수 감소 = `TEST_DEFS_DECREASED`, `devpipe.py` 716~731행). 새 파일은 `test_gemini_worker.py`처럼 `gemini_worker`를 불러오고, 가짜(`FakeR1Launcher`·`FakeLowApi` 등)가 필요하면 `import test_gemini_worker as base`로 모듈째 불러 `base.FakeR1Launcher`처럼 쓴다 — `from test_gemini_worker import <TestCase 클래스>`는 쓰지 않고, 기존 시험 클래스(`base.HK3ATrialTests` 등 `test_` 메서드가 있는 것)를 상속하지도 않는다(그 시험이 새 파일에서 한 번 더 돈다). 틀이 필요하면 `base.BenchCase`만 상속한다. 새 파일도 ASCII만, `kiwoom`·권한 표지 문자열 없음.

- `_logon_default_dacl`: 가짜 ctypes 바인딩으로(가짜 `_token_info`는 실제 ctypes 구조 — DWORD + SidAndAttributes — 로 만든 버퍼를 채우고, `AddAccessAllowedAce`가 받은 SID 주소가 그 버퍼 안 로그온 SID인지, `_set_info` 넷째 값이 포인터 크기인지, 넘긴 구조체가 ACL 버퍼를 가리키는지 단언) — 호출 차례(`_token_info` 크기 질의·읽기 → `_string_sid("S-1-5-18")` → `InitializeAcl` → `AddAccessAllowedAce` 2번(로그온 SID, SYSTEM 차례, 권한 0x10000000, 개정 2) → `_set_info(token, 6, …)` → `LocalFree`), `GroupCount != 1`·Sid 비어 있음·크기 0·크기 초과·각 단계 실패·예외 → False이고 그 뒤 단계 안 부름, `_string_sid` 성공 뒤 실패에도 `LocalFree` 부름.
- `restrict_user`: `_logon_default_dacl`가 True면 새 핸들, False·예외면 새 핸들을 닫고 None, `_token_user` None이면 `_logon_default_dacl` 안 부름.
- 측정(가짜 실행기): `r1_hook_round`가 `R1_PRINT_ARGS`를 붙여 콘솔 공유로 띄움, 새 안내 줄, `r1_login`이 print 확인 0이면 m9 = 0회차 한 항목·대화형 실행·질문 0번, print 확인이 0이 아니면(1·None) 0회차 항목(그 값 그대로)에 이어 지금 시험의 대화형 순서, 시간 180초, 워커 소스에 `dangerously`·`yolo` 낱말 없음.
- 소스 계약(새 단언): `LowLauncher` 소스(`inspect.getsource(gw.LowLauncher)` 안에서만 센다 — 파일 전체로는 `advapi.InitializeAcl`이 2)에 `advapi.InitializeAcl`·`advapi.AddAccessAllowedAce` 각 1번, `TokenOwner`·`TOKEN_OWNER`·`SetSecurityInfo`·`SetKernelObjectSecurity` 없음, `restrict_user` 안에서 `self._restrict(` 다음에 `self._logon_default_dacl(` 순서, `duplicate_primary` 소스에 `_logon_default_dacl` 없음.
- **바꿔도 되는 기존 단언(이것뿐, 보고 (b)에 '옛 → 새')**: `test_restrict_user_arguments`(11105~11130행)에 `api._logon_default_dacl`(True 가짜)·`api._close`(가짜) 주입만 — 기존 `seen` 인자 단언(`(11, 0, 1, 0x1234, 0, 0, None, 0, None)`)·`_token_user` None 단언·끝의 `len(seen) == 1`(11130행)은 그대로. False·예외 갈래는 새 시험 메서드로 따로 쓴다. · `FakeR1Launcher.word_place`(시험 11441~11449행)와 그 문서 문자열에 한 갈래: 인자 끝이 `-p`,`hi`면 `("login", "print")` — 낱말은 `login` 그대로, 자리만 `print`(시험은 `codes[("login", "print", True)]`로 print 확인 값을 따로 준다; 낱말을 새로 만들지 않는다 — 훅 시험 11962~12194행·trial 11713~11755행이 `login` 낱말에 걸림) · `HK3ATrialTests` 11548~11550·11564~11568·11583~11588·11676~11685·11698~11700행: print 확인(0회차) 1회 몫만큼 실행 수·인덱스·시간(180)·argv 갈래·m9 기대값(0회차 항목이 앞에 붙음)·DONE 줄 끝(`m9=-,0,-` 또는 `m9=-,1,-/…`)을 고치는 것만, 옛 대화형 순서를 보는 시험은 print 확인에 0이 아닌 값을 주어 그대로 본다 · `HK3A2HookTests` 12034~12050행(agy 인자 `list(cfg.launcher)` → 뒤에 `-p`·`hi`, 안내 줄 두 개)과 소스 문자열 12251~12252행(`launch(list(cfg.launcher), restricted, True, …)` → 새 인자 식). 그 밖 0(`test_launcher_source_words`·`test_restricted_order_and_facts`·`FakeLowApi`·`Popen(` 수·flags 줄·금지 낱말·`INTERNAL_NAME_RE`·R1 trial/hook 단언 불변).

## 지켜야 할 것

- 워커 소스(주석 포함)는 ASCII만, `kiwoom` 낱말 없음. `LowLauncher` 클래스 소스에는 주석까지 `Cred`·`KeyringProbe`·`Popen`·`subprocess.run`·`AdjustTokenPrivileges`·`Privilege` 낱말을 쓰지 않는다. `CreateProcess` 낱말은 `LowLauncher` 밖에 쓰지 않는다. 권한 표지 문자열은 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- 시험: 대상 시험은 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3a5.py"`(`tools/dev_pipeline/builder-rules.md` 6행 꼴 글자 그대로). 기존 단언을 고친 `test_gemini_worker.py`는 한 번 약 21분이라 마지막에 한 번만 `-p "test_gemini_worker.py"`로 돌리고, 실패한 때만 고쳐 다시 돌린다. 큰 파일을 돌린 뒤 워커·시험을 또 고쳤으면 두 시험을 다시 돌린다.
- 서식(hk3a3·hk3a4 1회차 Judge FAIL 이유): `FACT_KEYS` 줄(기준 1400행 — 위에 상수를 더하면 번호만 밀림)은 글자 그대로 `    FACT_KEYS = ("has_restrictions", "user_attributes", "user_enabled", "level")`이고 한 글자도 바꾸지 않는다. 새로 쓰거나 고친 줄(문서 문자열 포함)은 120자 이하(파일 폭; 지난번 142자 줄이 FAIL). 무관한 줄의 공백·줄바꿈·따옴표를 바꾸지 않는다. 끝내기 전에 `git diff`를 직접 보고 요구 밖 줄이 없는지 확인한다.
- agy·실제 점검·워커·`--r1-hook`·`--r1-trial`·`--login`·`--setup-low`·`--undo-low` 실행 금지. 실제 `C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다.
- 운영 길(`run_once`·`process_job`·`run_child`·`call()`), `run_probe`·판정·관문, `run_r1_trial`·`run_r1_hook`의 측정 값·기록 키(5~7번 밖), 훅·설정 바이트, 두 보조 바이트, ps1 두 개는 바꾸지 않는다. 소켓·포트·Job Object 없음.
- `gemini-job-rules.md`·설계·검수·사전 등록·켜기 파일·큐는 고치지 않는다.
- 판단이 필요하면 BLOCKED.md.

## 보고 docs/claude/gemini-hk3a5-report.md

- 보고 연결표는 아래 연결표를 이번 결과 행 번호로 맞춰 옮긴다. ②③⑤ 칸에 파일:줄도 끊김도 아닌 말만 쓰지 않는다.
- (a) 바뀐 함수·행, 보통 Low 길·기본 길·`run` 순서 불변 증거, 소유자 불변 증거.
- (b) 시험 요약·'옛 → 새'(허용 목록 안인지).
- (c) 최종 바이트에서 돌린 두 시험(`-p "test_gemini_hk3a5.py"`, `-p "test_gemini_worker.py"`) 각각의 마지막 3줄, `git diff --ignore-cr-at-eol --stat` — 직접 돌린 출력 그대로('예상'·'미실행' 문장 금지). 파일 해시 값은 넣지 않는다.
- (d) 사장 손: 병합 뒤 **보통** PowerShell에 `-R1Trial` 줄, 그다음 `-R1Hook` 줄을 붙여넣고 기다리기만 한다(agy 입력 없음; 멈춘 듯 보여도 아무것도 치지 않는다 — 치면 그 회차 무효). 예외: m9 0회차가 0이 아니면(로그인 필요) `-R1Trial`이 대화형 로그인을 띄운다 — 그때만 브라우저 로그인 뒤 `/quit`·y/n. 토큰 구성이 바뀌었으니 M1 키링·M2 프로필·M3 NPKI는 불변이 기대값이고, 하나라도 달라지면 hk3b로 가지 않고 판독한다.
- (e) 한계: print 모드에서 훅 표지는 `h2_low`(대조)로 확인한다 — `h2_low`가 0이면 이 방식으로는 못 가름 · `h2_restricted_exit`가 0이 아니거나 `-`(300초 초과)이면서 표지 0이면 고침 실패가 아니라 판독 불가 — m9 0회차 값과 agy 기록으로 가른다 · 판정 없는 기록, 원인 판단은 측정값으로 — `h2_restricted`가 Low와 같으면 고침 확인, 여전히 0이면 agy 기록의 같은 줄을 다시 본다 · h1 둘째 값(제한·콘솔 없음)이 0이 되면 0xC0000142도 같은 원인, 그대로 3221225794면 콘솔 쪽 별개 원인이라 콘솔 없는 운영 길(hk3b)에서 훅 자식이 안 뜰 수 있다 · 이 고침은 토큰 기본 DACL을 쓰는 객체에만 닿는다 — agy 아래 프로그램이 이름 있는 pipe를 기본 보안으로 만들면(기본 ACL이 소유자 기준, MS 'CreateNamedPipe') 소유자가 거부 전용이라 안 풀릴 수 있다; 고친 뒤에도 0이고 agy 기록 줄이 달라졌으면 소유자 원인으로 보고 설계 6절로 간다 · 상속 ACL이 있는 파일·폴더는 불변이나, 워커가 띄우는 제한 자식 자신의 프로세스·스레드 객체도 새 DACL을 받는다(MS 'CreateProcessAsUserW' lpProcessAttributes) — 사용자 SID가 거부 전용이면서 로그온 SID를 가진 프로세스(제한 자식끼리, 같은 세션의 다른 앱 샌드박스 프로세스)가 여는 권한이 읽기·실행에서 전체로 넓어진다(procrisk 범위, 기록만); 워커는 만든 핸들로 계속 열고 끈다 · hk3b(운영 전환) 전에는 운영에 닿지 않는다.

## 연결표

새 예약·새 명령 없음. 새 산출 없음(병합 뒤 기존 `-R1Hook`·`-R1Trial` 기록이 다시 생김).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| r1-hook·r1-trial 기록(고친 뒤) | 워커 `run_r1_hook`·`run_r1_trial`(`manage-us-stock-strategy/scripts/gemini_worker.py` `main` 7123행에서 부름), 사장 `-R1Hook`·`-R1Trial`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1:38`·`:64~69`) | 끊김(메울 변경: 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: `docs/claude/gemini-keyring-close-design-2026-12-07.md` 6절 갈림, 안 B면 사장 결정 카드) | hk3b 지시문으로 가거나 안 B 카드 | 끊김(메울 변경: 사장이 '완료'를 친 뒤 판독 절이 없으면 사장실 다음 답 첫 줄에 🟡 · 승인 경로: 같은 판독 절) | **끊김** — 판정 없는 기록이라 사람 판독 단계 |
| 기본 DACL 설정 실패(아무것도 안 띄움) | `LowLauncher._Api.restrict_user`(`manage-us-stock-strategy/scripts/gemini_worker.py:1634`~) → `run`이 None → 측정 값 `-` | 끊김(메울 변경: 사장실이 결과 줄의 `-`를 판독 절에 적음 · 승인 경로: 없음, 읽기만) | 실패면 사장실이 agy 기록·원인 확인 안내 | 끊김(메울 변경: 사장실이 붙여넣은 결과 줄을 판독 절에 적음 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 손 |

## Judge 확인 항목

1. 허용 파일 4개(새 시험은 `test_gemini_hk3a5.py`, `test_gemini_worker.py`는 허용 목록 단언 수정만), 무관한 서식 변경 0(`FACT_KEYS` 줄 불변, 새·고친 줄 120자 이하).
2. 제한 길에만 기본 DACL 설정(로그온 SID·SYSTEM, GENERIC_ALL, ACL 개정 2), 소유자·특권·그룹·제한 SID 불변, 보통 Low 길·기본 길·`run` 순서 불변, 실패면 아무것도 안 띄움, `CreateProcessAsUserW` 바인딩 1곳.
3. SID 문자열·사용자 이름·로그온 SID 값을 기록·출력하지 않음, `FACT_KEYS`·기록 꼴 불변.
4. 바뀌는 곳은 `r1_login`·`r1_hook_round` 본문과 문서 문자열(및 `run_r1_trial`·`run_r1_hook` 문서 문자열의 해당 문장), 새 상수뿐 — `R1TRIAL_KEYS`·`R1HOOK_KEYS`·`r1_done_line`·`r1_hook_done_line` 불변, m9 항목 값 조합만 7번대로, 권한 우회 인자 없음, 운영 길·점검·관문·ps1 불변, 두 보조 바이트·훅 바이트 불변, `Popen(` 수 2.
5. 바꾼 기존 단언이 허용 목록 안, 그 밖 0, skip 0, 새 실패 0.
6. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경 · 승인 경로)'(사람 손 행 포함). 보고 (a)~(e), 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-hk3a5", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 200, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_hk3a5.py", "docs/claude/gemini-hk3a5-report.md"], "target_tests": ["test_gemini_hk3a5.py"], "commit_message": "fix(gemini-hk3a5): rerun of hk3a4 - restricted r1 token default DACL of logon SID and SYSTEM (owner unchanged); r1 hook and r1 trial login check use agy -p"}
```

조언 기록(hk3a3 판): 조언(Fable high) 8건 — 결론 바뀜 0 · 정정 8 · 미반영 0.
조언 기록(hk3a4 더한 5~7번): 조언(Fable high) 8건 — 결론 바뀜 1(M9 print 확인 값을 0회차 항목으로 항상 기록) · 정정 6(가짜 실행기 자리 갈래, 허용 행 넓힘·안내 줄 낱말, 시간 180초, 실행 순서 Trial→Hook·판독 불가 갈래, -p 근거 정정·agy_argv 단언 불변, 불변 문구·위치 인자) · 미반영 1(파일 저장 변수 print 확인: 앞선 기록 20261207-155819.json m9가 1회차·변수 없음·n이라 불필요).
조언 기록(hk3a5 재실행): 내용 불변, 기계적 바꿈(id·파일·대상 시험·서식 경고). 형식 점검 조언(Fable medium) 5건 — 결론 바뀜 0 · 정정 4(FACT_KEYS 행 1400·글자, 줄 폭 99→120, 보고 (c) 두 시험, 상속 금지) · 확인 1(순서 조건 문구).
