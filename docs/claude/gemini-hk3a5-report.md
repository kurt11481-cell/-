# gemini-hk3a5 Builder 보고 — 제한 토큰 기본 DACL(로그온 SID·SYSTEM) + 측정 agy `-p`(손 입력 없음)

- 지시문: `docs/claude/gemini-hk3a5-builder-prompt.md` (gemini-hk3a4 재실행, 내용 동일·새 시험은 작은 새 파일)
- 기준 커밋: `db425a8` (worktree-gemini-hk3a5 머리). 워커·시험·ps1은 `155dcae`와 바이트 같음(`git diff 155dcae HEAD --stat -- <세 파일>` 출력 없음, 직접 확인).
- 바꾼 파일 4개: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`(허용 목록 단언만), `manage-us-stock-strategy/tests/test_gemini_hk3a5.py`(새 파일), 이 보고서.
- 커밋·병합·push·git add 하지 않음. agy·워커·`--r1-hook`·`--r1-trial`·`--login`·`--setup-low`·`--undo-low` 실행 0, 실제 토큰·프로세스 0(시험은 가짜만).
- 권한 표지 4종 줄 변경 없음.

## (a) 바뀐 함수·행 (결과 행 번호)

| 곳 | 행 | 내용 |
|---|---|---|
| `LowLauncher` 클래스 문서 | 1380~1384 | gemini-hk3a 단락 끝에 hk3a5 문장(줄 99자 이하): 제한 토큰 기본 DACL = 로그온 SID·SYSTEM(GENERIC_ALL), 소유자 불변, 실패면 아무것도 안 띄움 |
| `LowLauncher` 상수 | 1404~1408 | `TOKEN_LOGON_SID = 28`, `TOKEN_DEFAULT_DACL = 6`, `ACL_REVISION = 2`, `GENERIC_ALL = 0x10000000`, `SYSTEM_SID = "S-1-5-18"` |
| `FACT_KEYS` | 1409 | **불변**(글자 그대로 `    FACT_KEYS = ("has_restrictions", "user_attributes", "user_enabled", "level")`, 행 번호만 1400→1409) |
| `_Api.__init__` | 1627~1642 | 구조체 `TokenGroupsOne`(DWORD `GroupCount` + `SidAndAttributes * 1`), `DefaultDaclInfo`(`DefaultDacl` void_p — 상수 이름과 겹치지 않음), 바인딩 `advapi.InitializeAcl`(1637)·`advapi.AddAccessAllowedAce`(1640) 각 1번 |
| `_Api.restrict_user` | 1659~1684 | `CreateRestrictedToken` 호출 줄 글자 그대로, 그 뒤 `self._logon_default_dacl(new.value) is True`(예외 → False). 아니면 `self._close(new.value)` 뒤 `None` |
| `_Api._logon_default_dacl` (새) | 1686~1724 | `GetTokenInformation(TokenLogonSid=28)` 크기 질의(`sizeof(TokenGroupsOne) <= size <= TOKEN_INFO_MAX`) → 읽기 → `GroupCount == 1`·`Groups[0].Sid` 비어 있지 않음 → `ConvertStringSidToSidW("S-1-5-18")` → ACL 크기 `(8 + 2*8 + 두 SID 길이 + 3) & ~3` → `InitializeAcl(…, 2)` → `AddAccessAllowedAce(acl, 2, 0x10000000, sid)` 로그온 SID·SYSTEM 차례 → `SetTokenInformation(token, 6, &DefaultDaclInfo{DefaultDacl=acl 주소}, sizeof)` → `finally`에서 `LocalFree`(SYSTEM SID를 받았을 때만). 토큰 정보·ACL 버퍼는 `_set_info` 뒤 `del`까지 살아 있음. 어느 단계든 실패·예외 → False |
| `R1_PRINT_PROMPT`·`R1_PRINT_ARGS`·`R1_PRINT_TIMEOUT_SECONDS` (새) | 6360~6364 | `"hi"`, `("-p", R1_PRINT_PROMPT)`, `180`. `R1TRIAL_TIMEOUT_SECONDS` 60 불변 |
| `r1_login` | 6587~6619 | 문서 문자열 고침. 맨 앞 print 확인(0회차): 안내 줄 `gemini-r1-trial PRINT round=0: no typing needed; agy answers once and exits`, `launch(list(cfg.launcher) + list(R1_PRINT_ARGS), True, True, R1_PRINT_TIMEOUT_SECONDS, dict(env))`(위치 인자만), m9 첫 항목 `{"round": 0, "var": None, "login_exit": None, "check_exit": <값>, "asked_again": None, "changed": <홈 변화>}` 항상 기록, 0이면 끝. 아니면 1회차부터 기존 그대로 |
| `run_r1_trial` 문서 문자열 | 6623~6628 | M9 문장에 'print 확인 먼저, 0이 아닐 때만 대화형' |
| `r1_hook_round` | 6788~6806 | 문서 문자열 고침('the user's hand'·'the prompt line' → no typing·notice line·agy -p), 안내 줄 `gemini-r1-hook AGY round=<name>: no typing needed; agy answers once and exits (about 30 seconds)`, `argv = list(cfg.launcher) + list(R1_PRINT_ARGS)` → `launch(argv, restricted, True, R1HOOK_TIMEOUT_SECONDS, job_dir, env)`. 표지 수 집계·기록·DONE 줄 불변 |
| `run_r1_hook` 문서 문자열 | 6814~6816 | H2 문장에 'agy -p with the one fixed prompt (no typing)' |

불변 증거:
- 보통 Low 길·기본 길: `LowLauncher.run`(1455~)은 한 글자도 안 바뀜(diff에 없음). `duplicate_primary`·`set_low`·`create_suspended`·`child_token_facts`·`own_token` 불변, 이 소스들에 `_logon_default_dacl` 없음(새 시험 `DaclSourceTests.test_launcher_words`). 기존 `test_default_arguments_keep_the_old_calls`·`test_restricted_order_and_facts`(`api.names()[:9]`)·`HK3A2LauncherTests`가 그대로 통과(c).
- 소유자 불변: `LowLauncher` 소스에 `TokenOwner`·`TOKEN_OWNER`·`SetSecurityInfo`·`SetKernelObjectSecurity`·`TokenPrimaryGroup` 없음(새 단언). `SetTokenInformation`은 정보 종류 6(TokenDefaultDacl)과 기존 25(무결성)만.
- 특권·그룹·제한 SID: `CreateRestrictedToken` 인자 줄 글자 그대로(기존 `test_launcher_source_words` + 새 단언), 바인딩 `advapi.CreateRestrictedToken`·`advapi.CheckTokenMembership`·`advapi.CreateProcessAsUserW` 각 1곳 그대로.
- 기록: `facts_record`·`FACT_KEYS`·`R1TRIAL_KEYS`·`R1HOOK_KEYS`·`r1_done_line`·`r1_hook_done_line` 불변. SID 문자열·사용자 이름·로그온 SID 값은 기록·출력하지 않음(`_logon_default_dacl`은 값을 돌려주지 않고 True/False만).
- 운영 길(`run_once`·`process_job`·`run_child`·`call()`)·`run_probe`·판정·관문·`agy_argv`·ps1 두 개·훅·설정·두 보조 바이트: diff 없음. `Popen(` 수 2 불변. 권한 우회 인자(`dangerously…`·`yolo`) 워커 소스에 없음(새 단언).
- 참고(지시문보다 엄격한 한 곳): 크기 하한을 `0 <`가 아니라 `sizeof(TokenGroupsOne) <=`로 했다. 버퍼가 구조체보다 작으면 `Groups[0]`을 버퍼 밖에서 읽게 되므로 막은 것이고, 크기 0은 여전히 False(시험 `test_size_zero_too_small_or_too_large`: 0·4·4097).

## (b) 시험 요약

새 파일 `manage-us-stock-strategy/tests/test_gemini_hk3a5.py` — 19개. `import test_gemini_worker as base`로 모듈째 불러 `base.FakeR1Launcher`·`base.FakeLowApi`·`base.FakeLevel`·`base.BenchCase`만 씀(시험 클래스 상속·import 없음). ASCII만, `kiwoom` 없음.

- `LogonDefaultDaclTests`(7): 가짜 바인딩 — `_token_info`는 실제 ctypes 구조(DWORD + SidAndAttributes)로 버퍼를 채우고 SID 주소를 그 버퍼 안에 둔다. 호출 차례 전체(크기 질의·읽기 → `_string_sid("S-1-5-18")` → `InitializeAcl(size, 2)` → `AddAccessAllowedAce` 2번(개정 2, 0x10000000, 로그온 SID → SYSTEM, 같은 ACL 버퍼) → `_set_info(41, 6, 포인터 크기)` → `LocalFree(SYSTEM)`), 로그온 SID 주소가 토큰 정보 버퍼 안, 넘긴 구조체가 ACL 버퍼 주소를 가리킴, ACL 크기 4바이트 맞춤, 상수 값, `GroupCount` 0·2·Sid 비어 있음, 크기 0·4·4097, 각 단계 실패(읽기·SID 변환·InitializeAcl·Ace 1번째·2번째·SetTokenInformation)와 예외 → False이고 그 뒤 단계 안 부름, SID 변환 성공 뒤 실패·예외에도 `LocalFree`.
- `RestrictUserDaclTests`(4): True면 새 핸들 77·닫지 않음, False·1·None·예외면 77을 닫고 None, `_token_user` None·`_restrict` 실패면 `_logon_default_dacl` 안 부름, 제한 토큰이 안 만들어지면 `run`이 아무것도 안 띄움.
- `DaclSourceTests`(3): `LowLauncher` 소스 안에서만 `advapi.InitializeAcl`·`advapi.AddAccessAllowedAce` 각 1, `self._logon_default_dacl(` 1, 소유자·보안 설정 낱말과 기존 금지 낱말 없음, `restrict_user`에서 `self._restrict(` 다음 `self._logon_default_dacl(`, `duplicate_primary`·`set_low`·`create_suspended`·`own_token`·`run`에 없음, `FACT_KEYS` 줄 글자 그대로; `R1_PRINT_ARGS` 쓰는 함수 = `r1_login`·`r1_hook_round`뿐, `R1_PRINT_TIMEOUT_SECONDS`는 `r1_login`뿐, 두 함수의 `launch` 호출은 키워드 없음; 워커 소스에 `dangerously`·`yolo` 없음.
- `TrialPrintTests`(3): print 확인 0 → m9 = 0회차 한 항목(키 6개), agy 실행 1번(제한·콘솔 공유·180초·`launcher + ["-p","hi"]`·샌드박스 env), 질문 0, `LOGIN`·`CHECK`·`/quit` 없음, DONE 끝 `m9=-,0,-`; print 확인 1·None → 0회차 항목(그 값) 뒤 기존 대화형 순서(PRINT → LOGIN → CHECK, 시간 180·900·900, 대화형 argv는 `list(cfg.launcher)`), 질문 1번, DONE 끝 `m9=-,1,-/0,0,n`·`m9=-,-,-/0,0,n`; M9 건너뛰면 print 확인도 없음.
- `HookPrintTests`(2): 두 회차 agy가 `launcher + ["-p","hi"]`, 콘솔 공유, 300초, Low → 제한 차례, 새 안내 줄 2개, `/quit` 없음; 운영 `agy_argv`에 `-p` 없음.

기존 `test_gemini_worker.py` 단언 '옛 → 새'(모두 지시문 허용 목록 안; 기존 시험 이동·삭제·skip 0):

| 곳 | 옛 | 새 |
|---|---|---|
| `test_restrict_user_arguments` | 가짜 주입 `_ct`·`_wt`·`_sid_and_attributes`·`_token_user`·`_restrict` | + `api._logon_default_dacl = lambda token: True`, `api._close = lambda handle: True` (주입만; `seen` 인자 단언·`_token_user` None·`len(seen) == 1` 그대로) |
| `FakeR1Launcher.word_place`·클래스 문서 | 그 밖 argv는 `("login", "")` | 인자 끝이 `-p`,`hi`면 `("login", "print")` 한 갈래 + 문서 문자열 한 문장 |
| `HK3ATrialTests.test_full_trial_records_every_measure` | 실행 끝 `login` 2번, m9 = 1회차 `(0, 0, "n")`, 시간 login 900, argv `list(cfg.launcher)`, DONE `m9=0,0,n`, 안내 LOGIN·CHECK, 질문 1번 | 실행 끝 `login` 1번(print), m9 = 0회차 `check_exit 0`, 시간 180, `(place, argv) == ("print", launcher + ["-p","hi"])`, DONE `m9=-,0,-`, 안내 PRINT 한 줄(`lines[:-1]`), 질문 0 |
| `HK3ATrialTests.test_round_two_only_after_yes` | m9 = 1·2회차, logins = word login 전부, DONE `m9=0,0,y/0,0,unknown` | print 확인에 1을 줌(`self.low.codes[("login", "print", True)] = 1` 한 줄 추가 — 지시문 '옛 대화형 순서를 보는 시험은 print 확인에 0이 아닌 값을 주어 그대로 본다'), m9 앞에 `(0, None, None, 1, None)`, logins = place가 print 아닌 것(나머지 4개 단언 그대로), DONE `m9=-,1,-/0,0,y/0,0,unknown` |
| `HK3ATrialTests.test_no_check_or_question_after_a_failed_login` | m9 = 1회차 한 항목, login 수 1 | 기존 키 `("login", True, True)`가 print 확인에도 걸려 같은 값 → m9 앞에 0회차 항목(`check_exit` = 그 값), login 수 2. 질문 0·`CHECK` 없음 그대로 |
| `HK3A2HookTests.test_full_run_records_every_measure` | agy argv `list(cfg.launcher)`, 안내 줄 'type hi … /quit' 2개 | argv `list(cfg.launcher) + ["-p", "hi"]`, 안내 줄 'no typing needed; agy answers once and exits (about 30 seconds)' 2개 |
| `HK3A2SourceContractTests.test_hook_order_and_words` | `"launch(list(cfg.launcher), restricted, True, R1HOOK_TIMEOUT_SECONDS, job_dir, env)"` | `"launch(argv, restricted, True, R1HOOK_TIMEOUT_SECONDS, job_dir, env)"`(새 인자 식은 바로 위 `argv = list(cfg.launcher) + list(R1_PRINT_ARGS)`, 새 파일이 그 줄을 단언) |

그 밖 0: `test_launcher_source_words`·`test_restricted_order_and_facts`·`FakeLowApi`·`Popen(` 수·flags 줄·금지 낱말·`INTERNAL_NAME_RE`·R1 trial/hook 기록 키·`R1TRIAL_TIMEOUT_SECONDS` 단언·운영 `agy_argv`의 `-p` 없음 4곳·가짜 agy `-p` 거절 불변. 바꾼 줄마다 `# gemini-hk3a5 … (old: …)` 주석을 달았다.

## (c) 최종 바이트에서 돌린 시험

워커·두 시험 파일을 마지막으로 고친 뒤 두 시험을 돌렸다(그 뒤 이 보고서만 고침).

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3a5.py"` — 마지막 3줄:

```
Ran 19 tests in 0.489s

OK
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"` — 끝 코드 0. unittest 요약 3줄(시험 중 워커가 찍는 표준 출력 `gemini-probe …`·`gemini-login STOPPED_FILE` 줄은 파이프 버퍼 때문에 이 요약 뒤에 나와 생략):

```
Ran 628 tests in 1279.960s

OK
```

`git diff --ignore-cr-at-eol --stat` (새 파일 2개 `manage-us-stock-strategy/tests/test_gemini_hk3a5.py`·이 보고서는 추적 전이라 안 나옴):

```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 124 ++++++++++++++++++---
 .../tests/test_gemini_worker.py                    |  64 ++++++-----
 2 files changed, 145 insertions(+), 43 deletions(-)
```

`git diff --stat`(CR 무시 없음)도 같은 줄 수 — 고친 두 파일의 CRLF 유지. 새·고친 줄은 120자 이하(120자 넘는 줄은 모두 기존 줄), 워커와 새 시험 파일은 ASCII만.

## (d) 사장 손

병합 뒤 **보통**(관리자 아님) PowerShell에서 아래 두 줄을 차례로 붙여넣고 **기다리기만** 한다. agy에 아무것도 치지 않는다(멈춘 듯 보여도 치지 않는다 — 치면 그 회차 무효).

1. `-R1Trial` 줄(`run_gemini_worker.ps1 -R1Trial`) — M1~M8 뒤 M9는 print 확인(0회차)만 돈다.
2. 그다음 `-R1Hook` 줄(`run_gemini_worker.ps1 -R1Hook`) — H2 두 회차(Low → 제한) 모두 agy `-p hi`로 한 번 답하고 끝난다(회차당 약 30초, 최대 300초).

예외(그때만 사장 손): `-R1Trial` 결과 줄 m9 첫 값(0회차)이 0이 아니면(로그인 필요 등) 같은 실행이 이어서 대화형 로그인을 띄운다 — 그때만 브라우저 로그인 뒤 `/quit`, 확인 회차 `/quit`, y/n 답.

토큰 구성이 바뀌었으니 M1 키링·M2 프로필·M3 NPKI는 **불변이 기대값**이다. 하나라도 달라지면 hk3b로 가지 않고 판독한다.

## (e) 한계

- print 모드에서 훅 표지는 `h2_low`(대조)로 확인한다 — `h2_low`가 0이면 이 방식으로는 못 가른다(`-p` 꼴이 같은 표지를 내는지, 폴더 신뢰·첫 실행 화면에서 멈추는지는 확인 필요).
- `h2_restricted_exit`가 0이 아니거나 `-`(300초 초과)이면서 표지 0이면 고침 실패가 아니라 **판독 불가** — m9 0회차 값과 agy 기록으로 가른다.
- 판정 없는 기록이다. 원인 판단은 측정값으로: `h2_restricted`가 Low와 같으면 고침 확인, 여전히 0이면 agy 기록의 같은 줄(`pipe: Access is denied.`)을 다시 본다.
- h1 둘째 값(제한·콘솔 없음)이 0이 되면 0xC0000142도 같은 원인, 그대로 3221225794면 콘솔 쪽 별개 원인이라 콘솔 없는 운영 길(hk3b)에서 훅 자식이 안 뜰 수 있다.
- 이 고침은 토큰 기본 DACL을 쓰는 객체에만 닿는다. agy 아래 프로그램이 이름 있는 pipe를 기본 보안으로 만들면(기본 ACL이 소유자 기준, MS 'CreateNamedPipe') 소유자가 거부 전용 사용자 SID라 안 풀릴 수 있다. 고친 뒤에도 0이고 agy 기록 줄이 달라졌으면 소유자 원인으로 보고 설계(`docs/claude/gemini-keyring-close-design-2026-12-07.md`) 6절로 간다.
- 상속 ACL이 있는 파일·폴더는 불변이나, 워커가 띄우는 제한 자식 자신의 프로세스·스레드 객체도 새 DACL을 받는다(MS 'CreateProcessAsUserW' lpProcessAttributes). 사용자 SID가 거부 전용이면서 로그온 SID를 가진 프로세스(제한 자식끼리, 같은 세션의 다른 앱 샌드박스 프로세스)가 여는 권한이 읽기·실행에서 전체로 넓어진다(procrisk 범위, 기록만). 워커는 만든 핸들로 계속 열고 끈다.
- 기본 DACL 설정이 실패하면 제한 회차는 아무것도 띄우지 않고 그 측정 값이 `-`가 된다(원인 단계는 기록하지 않음 — `FACT_KEYS`·기록 꼴을 늘리지 않는 요구).
- hk3b(운영 전환) 전에는 운영에 닿지 않는다(`run_r1_trial`·`run_r1_hook`은 `main`에서만 부름, 운영·점검 길 closure에 없음 — 기존 `HK3ASourceContractTests`·`HK3A2SourceContractTests`).

## 연결표

새 예약·새 명령 없음. 새 산출 없음(병합 뒤 기존 `-R1Hook`·`-R1Trial` 기록이 다시 생김).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| r1-hook·r1-trial 기록(고친 뒤) | 워커 `run_r1_hook`·`run_r1_trial`(`manage-us-stock-strategy/scripts/gemini_worker.py:7237`·`:7239`, `main` 7213행에서 부름), 사장 `-R1Hook`·`-R1Trial`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1:38`·`:68~69`) | 끊김(메울 변경: 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: `docs/claude/gemini-keyring-close-design-2026-12-07.md` 6절(92행) 갈림, 안 B면 사장 결정 카드) | hk3b 지시문으로 가거나 안 B 카드 | 끊김(메울 변경: 사장이 '완료'를 친 뒤 판독 절이 없으면 사장실 다음 답 첫 줄에 🟡 · 승인 경로: 같은 판독 절) | **끊김** — 판정 없는 기록이라 사람 판독 단계 |
| 기본 DACL 설정 실패(아무것도 안 띄움) | `LowLauncher._Api.restrict_user`(`manage-us-stock-strategy/scripts/gemini_worker.py:1659`~, 실패 갈래 `:1677~1683`) → `run`이 None(`:1476~1480`) → 측정 값 `-` | 끊김(메울 변경: 사장실이 결과 줄의 `-`를 판독 절에 적음 · 승인 경로: 없음, 읽기만) | 실패면 사장실이 agy 기록·원인 확인 안내 | 끊김(메울 변경: 사장실이 붙여넣은 결과 줄을 판독 절에 적음 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 손 |
