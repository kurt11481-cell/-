# gemini-hk3a Builder 보고 — R1 측정 명령 `--r1-trial`(M1~M9, 판정·운영 불변)

- 지시문: `docs/claude/gemini-hk3a-builder-prompt.md`. 기준: 작업 트리 HEAD `8d8fd46`(바꾼 세 파일은 지시문 기준 `919eeac`와 같음 — `git diff 919eeac`에서 세 파일 차이 0을 이 세션에서 확인).
- 바꾼 파일: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, `manage-us-stock-strategy/scripts/run_gemini_worker.ps1`, 이 보고서. 커밋·병합·실행 없음.
- 이 작업은 실제 토큰·자격 증명·프로세스·agy·DPAPI를 한 번도 부르지 않았다(시험은 가짜만). `--r1-trial`·`--probe`·`--login` 실행 없음.
- 권한 표지 4종 줄 변경 없음.

## 연결표

새 예약 없음. 새 산출 = 기록 `workspace/outputs/gemini/r1-trial/<KST 시각>.json`, 명령 `--r1-trial`/`-R1Trial`, 전용 홈의 agy 로그인 파일(생기면).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| r1-trial 기록(M1~M9) | 워커 `run_r1_trial`(`manage-us-stock-strategy/scripts/gemini_worker.py:6537`, `main` `gemini_worker.py:6951`에서 부름), 사장 `-R1Trial`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1:37`·`:67`) | 끊김(메울 변경: 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: `docs/claude/gemini-keyring-close-design-2026-12-07.md` 6절 갈림, 안 B면 사장 결정 카드) | hk3b 지시문으로 가거나 안 B 카드 | 끊김(메울 변경: 사장이 '완료'를 친 뒤 판독 절이 없으면 사장실 다음 답 첫 줄에 🟡 · 승인 경로: 같은 판독 절) | **끊김** — 판정 없는 기록이라 사람 판독 단계 |
| 전용 홈 agy 로그인 파일(M9) | `gemini_worker.py` `run_r1_trial`(`:6537`) → `r1_login`(`:6510`)이 제한 토큰·콘솔 공유로 띄운 agy | 끊김(메울 변경: hk3b가 제한 토큰 실행으로 바꾼 뒤 점검 I2 `gemini_worker.py:4963`이 읽음 · 승인 경로: hk3b 지시문) | 지금은 없음(지금 Low 실행은 키링 로그인을 씀) | 끊김(메울 변경: hk3b 판독 절 · 승인 경로: 같은 판독) | **끊김** — hk3b에서 메움 |
| 명령 `-R1Trial` 실패 줄 | `run_gemini_worker.ps1:37~40` 래퍼 로그 + 워커 `log_line` `gemini_worker.py:2003`(`R1_TRIAL_*` 코드) | 끊김(메울 변경: 사장이 화면의 `gemini-r1-trial …` 한 줄을 붙여넣고 사장실이 판독 절에 적음 · 승인 경로: 없음, 읽기만) | 실패 이유별로 사장실이 다음 손을 안내 | 끊김(메울 변경: 사장실이 붙여넣은 줄을 판독 절에 적음 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 손 |

## (a) 바뀐 함수·행, 문서 출처, 기본 길 불변 증거

### 워커 `gemini_worker.py`(행은 이 작업 결과 기준)

| 자리 | 행 | 내용 |
|---|---|---|
| 모듈 설명 | 31~32 | 사용법에 `--r1-trial` 한 줄 |
| `INTERNAL_NAME_RE` | 104 | `_r1-trial` 하나 추가(그 밖 불변) |
| `R1TRIAL_SCRIPT_NAME`·`R1TRIAL_SCRIPT_BYTES`·`R1TRIAL_SCRIPT_SHA256` | 693~986 | 둘째 보조 프로그램(아래). `LOWPROBE_SCRIPT_BYTES`(519~690)는 한 바이트도 안 바뀜(diff의 지운 줄 목록에 없음) |
| `LowLauncher` 설명·상수 | 1347~1408 | 제한·콘솔 길 설명, 상수 `SECURITY_IDENTIFICATION 1`·`TOKEN_IMPERSONATION 2`·`TOKEN_USER 1`·`TOKEN_HAS_RESTRICTIONS 21`·`TOKEN_INFO_MAX`·`FACT_KEYS`, `last_facts` |
| `LowLauncher.facts_record`·`self_facts` | 1410·1422 | 토큰 사실 네 값 정리(bool·int·None만), 워커 자기 토큰 대조값 |
| `LowLauncher.run` | 1446~ | `run(self, argv, cwd, env, timeout, restricted=False, console=False)`. console만 단독이면 None(아무것도 안 띄움). restricted면 `restrict_user` → `set_low` → `create_suspended` → 수준 확인 → `child_token_facts` → 재개 |
| `_Api` 바인딩 | 1608~1619 | `CreateRestrictedToken`·`GetTokenInformation`·`CheckTokenMembership`(각 1곳). `CreateProcessAsUserW` 바인딩은 1곳 그대로 |
| `_Api._token_user`·`restrict_user` | 1621·1636 | TokenUser로 사용자 SID를 얻어 `CreateRestrictedToken(own, 0, 1, [사용자 SID, 속성 0], 0, NULL, 0, NULL, &new)` |
| `_Api._token_facts`·`child_token_facts`·`self_token_facts` | 1654·1687·1690 | `OpenProcessToken(TOKEN_QUERY\|TOKEN_DUPLICATE)` → `TokenHasRestrictions`(21) → TokenUser 속성(기록만) → `DuplicateTokenEx(TOKEN_QUERY, SecurityIdentification, TokenImpersonation)` 사본으로 `CheckTokenMembership(사용자 SID)` |
| `_Api.create_suspended` | 1724~1733 | 인자 `console=False` 추가. `console is True`일 때만 flags에서 `DETACHED_PROCESS`를 뺀 줄(1733). bInheritHandles FALSE·표준 핸들 없음 그대로 |
| R1 시험 절 | 6274~6650 | 상수(`R1TRIAL_SCHEMA "gemini-r1-trial-1"` 등), `r1_code`(6298)·`r1_home_files`·`r1_home_snapshot`·`r1_rel_shown`·`r1_home_changes`·`r1_blank_record`·`r1_show`·`r1_done_line`·`r1_stop`·`r1_login_skip`·`r1_answer`·`r1_measure`(6419)·`r1_login`(6510)·`run_r1_trial`(6537) |
| `main` | 6937~6951 | 상호 배타 묶음에 `--r1-trial`, `run_r1_trial(cfg)` 부름 |

### ps1 `run_gemini_worker.ps1`
- 7행 `[switch]$R1Trial`, 37행 상호 배타 줄에 `$R1Trial`, 67행 `if ($R1Trial) { $arguments += "--r1-trial" }`. 그 밖 줄 불변(지운 줄은 37행 옛 줄 하나뿐).

### 둘째 보조 `R1TRIAL_SCRIPT_BYTES`
- import `ctypes`·`os`·`subprocess`·`sys`만, 출력 없음. 끝 코드 = Windows 오류 번호 그대로(성공 0), 보조 자신 `0x20000001`(인자)·`0x20000002`(불일치)·`0x20000003`(파일 읽기)·`0x20000009`(그 밖). 실패했는데 마지막 오류가 0이면 `0x20000009`. 끝에서 `exit_value`로 `& 0xFFFFFFFF` 뒤 0x80000000 이상이면 0x100000000을 빼서 `os._exit`(C int 범위 — 시험 `test_exit_value_fits_a_c_int`).
- op: `credread`(접두어 아니면 `0x20000001`, 성공이면 칸을 보지 않고 `CredFree`) · `opendir`(`FILE_LIST_DIRECTORY 0x1`, 공유 전부, `OPEN_EXISTING`, `FILE_FLAG_BACKUP_SEMANTICS`) · `openread`(`GENERIC_READ`) · `openproc`(`0x1`, 끄지 않고 닫음) · `mkfile`/`mkdir`/`rename`(폴더 이름 `_r1-trial`로 끝나야 함; 만든 것만 지움 — `rename`은 `r1-c.tmp`를 만들고 `MoveFileExW(…, 0)`, 만들기 실패면 `0x20000009`) · `spawn`(`subprocess.run([python, '-I', '-c', 'pass'], timeout=30, 입출력 DEVNULL)`, `OSError`면 `winerror`, 시간 초과 `0x20000009`) · `dpapi-lock`·`dpapi-self`(잠그기 실패면 `0x20000009`, 풀기 단계 오류 번호만)·`dpapi-make`(현재 폴더 `r1-blob.bin`, 있으면 `0x20000001`, `'xb'`로만 씀)·`dpapi-open`(읽기 실패 `0x20000003`). `CRYPTPROTECT_UI_FORBIDDEN 0x1`, 출력은 `LocalFree`.
- 지시문보다 더한 인자 검사(보고): `opendir`·`openread`·`spawn`과 폴더 op는 절대 경로가 아니면 `0x20000001`. 워커는 늘 절대 경로를 넘긴다.

### MS 문서 출처(이 세션에서 웹 문서를 열지 않음 — 문서 제목과 이 모델이 아는 내용이며, 낱말 그대로는 **확인 필요**)
- 'CreateRestrictedToken': `SidsToDisable`의 SID는 거부 전용으로 바뀌고, 0이 아닌 `DisableSidCount`·`DeletePrivilegeCount 0`·`RestrictedSidCount 0`이면 특권 삭제·제한 SID 목록 없음. `NewTokenHandle`은 `ExistingTokenHandle`과 같은 접근 권한을 받고 토큰 종류(주 토큰)도 같다. → **새 토큰 핸들 권한 확인 결과**: `own_token`이 `TOKEN_DUPLICATE|TOKEN_QUERY|TOKEN_ASSIGN_PRIMARY|TOKEN_ADJUST_DEFAULT`로 열므로 새 핸들도 `TOKEN_ADJUST_DEFAULT`(무결성 바꾸기)·`TOKEN_ASSIGN_PRIMARY`를 가져야 한다. 문서와 달리 `SetTokenInformation`이 거부되면 기존 `set_low`가 False → 아무것도 띄우지 않고 None(시험 `test_restricted_token_not_made_or_not_lowered_starts_nothing`). 실제 결과는 사장 PC 시험 기록의 `m*` 값이 모두 `-`인지로 드러난다.
- 'TOKEN_INFORMATION_CLASS': `TokenHasRestrictions` = 21, DWORD, 한 번이라도 걸러진 토큰이면 0이 아님(UAC로 나뉜 보통 토큰도 참일 수 있음). 'TOKEN_USER': 사용자 SID 속성은 정의가 없다고 함 → 기록만.
- 'CheckTokenMembership': 토큰은 가장(impersonation) 토큰이어야 하고, 거부 전용 SID는 '멤버 아님'으로 나온다 → 식별 수준 사본으로 잰다. 재개 조건 = `user_enabled is False` **그리고** `has_restrictions is True`(지시문 3번은 user_enabled, 시험 요구는 has_restrictions 거짓이면 끝냄 — 둘 다 적용. has_restrictions 참은 충분조건이 아니라 필요조건으로만 씀).
- 'CreateFileW'(디렉터리 핸들은 `FILE_FLAG_BACKUP_SEMANTICS` 필요, 'Obtaining a handle to a directory'), 'OpenProcess', 'CreateDirectoryW', 'MoveFileExW', 'CredReadW'·'CredFree', 'CryptProtectData'·'CryptUnprotectData'(`CRYPTPROTECT_UI_FORBIDDEN`, 출력 `pbData`는 `LocalFree`).
- 'CreateProcessAsUserW': `DETACHED_PROCESS`를 빼면 콘솔 앱 자식은 부모 콘솔을 물려받는다(m6_con·M9가 이 길).

### 기본 인자 길 불변 증거
- 시험 `HK3ALauncherTests.test_default_arguments_keep_the_old_calls`: 인자 없이, 그리고 `restricted=False, console=False`로 불러도 가짜 `_Api` 호출 기록이 `own_token → duplicate_primary(11) → set_low(12) → create_suspended(12, argv0, 명령 줄, 환경 블록, 폴더 — 인자 5개) → 수준 → resume → wait → exit_code → close 22·21·12·11`로 정확히 같고 `last_facts`는 None.
- 기존 시험 `HK2B1LowLauncherTests` 전부 단언 수정 없이 통과(가짜 `create_suspended`만 뒤 인자를 받게 넓힘 — 기본 호출의 기록은 5개 그대로). 기존 flags 단언 줄(옛 단언) 그대로 통과, `test_console_flags_of_the_ctypes_layer`가 실제 `_Api.create_suspended`를 가짜 `_create`로 불러 기본 `0x40C`·콘솔 `0x404`, bInheritHandles False를 확인.
- 점검 세 곳(`probe_low_l1h`·`probe_secret_l2`·`probe_keyring_l2k`)의 호출 줄 `launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS)` 불변(시험으로 확인), `restricted`·`console` 키워드를 넘기는 함수는 `run_r1_trial` 하나(시험).

### run_r1_trial 동작 요약
- 앞 검사: STOP → `gemini-r1-trial STOPPED_FILE`·2·기록 없음 / 보통 창 아님 → `gemini-r1-trial FAIL SELF_NOT_MEDIUM`·3·기록 없음 / 표시 다섯 자리 중 OK 아님 → 기록 `NOT_RUN_LABELS`·3·실행 0·자격 증명 호출 0 / `prepare_sandbox(cfg, "_r1-trial", PROBE_GEMINI_BYTES)` 실패 → 기록 `FAIL_SANDBOX <이유>`·3 / 보조 sha 불일치 → 기록 `FAIL_HELPER HELPER_SHA_MISMATCH`·3.
- 보조는 작업 폴더 `jobs\_r1-trial\gemini_r1trial.py`에 쓰고 sha256 대조, python은 `cfg.hook_python -I`, 폴더는 작업 폴더, env는 그 샌드박스 env, 시간 60초(M9는 900초).
- M1~M8은 지시문 차례 그대로(시험 `test_full_trial_records_every_measure`가 실행 차례 전체를 대조). M5 `<home>\_r1-trial`은 워커가 `_fresh_dir`로 만들고 측정 뒤 지움, M8 `r1-blob.bin`은 끝에 지움.
- 기록 값 추가(보고): `m5_home_read`에 `codes`(0이 아닌 끝 코드의 종류, 이름 없음 — 5와 1307 가름용), `m1_cleanup = {pre_read, written, deleted, after_read}`, `m3_reason`(`NPKI_ABSENT`/`LINK`, 프로필이 없어도 `NPKI_ABSENT`), `token = {first_restricted, self}`, `status`(`DONE`/`M9_PENDING`/`NOT_RUN_LABELS`/`FAIL_SANDBOX`/`FAIL_HELPER`), 측정 중 예외는 `reason = MEASURE_<예외 이름>`.
- M9 조건: `m1`이 정수이고 0이 아님(없으면 `KEYRING_OPEN`) → `m6_con == 0`(아니면 `AGY_CONSOLE`) → `m5_home_file == 0`(아니면 `HOME_WRITE`). M9 전 기록을 `M9_PENDING`으로 한 번 쓰고 끝에 덮어씀. round 1 로그인 끝 코드 0일 때만 확인 회차와 `asked to sign in again? (y/n) ` 질문, `y`일 때만 round 2(`AGY_CLI_FORCE_FILE_TOKEN_STORAGE=true`). 바뀐 파일은 상대 경로·크기만, 설정·훅·에이전트 자리 제외, 사용자 이름·`@`·비ASCII·제어 문자면 `NAME_HIDDEN`.
- 결과 줄(ASCII): `gemini-r1-trial DONE m1=<m1>/<m1_low> m2=<m2>/<m2_low> m4=<m4>/<m4_low> m5=<file>/<dir>/<rename>/<tmp_file>/<home_file>/<home> m6=<m6>/<m6_low>/<m6_con> m7=<spawn>/<spawn_low>/<script> m8=<lock>/<self>/<make>/<open>/<open_low> m9=<login>,<check>,<asked>[/round 2]` — 값은 32비트 부호 없는 10진 정수(0xC0000142 = 3221225794), 실행기 None은 `-`, 건너뜀은 `m9=skip`. 지시문의 `m1=…` 꼴에 대조군을 `/`로 붙인 것이다(보고).
- 기록·로그·출력에 미끼 이름·사용자 이름·SID 문자열 없음(시험), 점검 `LATEST.json` 바이트·관문·`state.json`·큐 불변(시험).

## (b) 시험 요약·'옛 → 새'

새 시험(모두 가짜만):
- `HK3ALauncherTests`(10): 기본 인자 길 동일, 제한 길 차례·사실 기록, 사용자 SID가 거부 전용으로 안 보이면(user_enabled 참·None·bool 아님, has_restrictions 거짓·None, 사실 읽기 예외, 수준 Medium) 재개 없이 끝냄, 토큰 못 만들면 실행 0, 콘솔은 제한과만, ctypes 층 flags, `restrict_user` 인자(`0, 1, [SID, 0], 0, NULL, 0, NULL`), 사실 읽기의 식별 사본 차례, `self_facts`·`facts_record`, 소스 낱말.
- `HK3AHelperTests`(7): 바이트·import 4개·금지 낱말·출력 없음·sha, 끝 코드 32비트 변환, 인자 검사가 Windows 호출보다 먼저, Windows 층 없을 때 `0x20000009`/`0x20000003`, spawn, 폴더 op가 만든 것을 지움(가짜 kernel32), DPAPI·credread 가짜.
- `HK3ATrialTests`(15): 전체 기록 꼴과 실행 차례·인자·env·시간, 표시 OK 아님 → 실행 0, STOP·창 수준 → 기록 없음, 샌드박스 실패 기록, 미끼는 쓰기 성공 때만 지움, M9 건너뜀 세 조건, round 2는 y 뒤에만, 로그인 실패면 확인·질문 없음, 답 없음 = unknown, 바뀐 파일의 설정·훅·에이전트 제외와 `NAME_HIDDEN`, M9 전 기록, NPKI 없음·프로필 없음, 실행기가 아무것도 안 줄 때 줄 꼴, `main --r1-trial`, `r1_code`.
- `HK3ASourceContractTests`(4): R1 함수는 `run_once`·`process_job`·`run_probe`·`run_child`·`run_login` closure 밖, `R1TRIAL_SCRIPT_BYTES` 사용처 `run_r1_trial`뿐, `restricted`·`console` 키워드는 `run_r1_trial`뿐, 차례·금지 낱말, `main`·ps1.

바꾼 기존 단언(전부 허용 목록 안):

| 자리(결과 행) | 옛 | 새 | 허용 근거 |
|---|---|---|---|
| `test_create_process_only_in_low_launcher` 9079~9086 | flags 단언 = 기본 줄 하나 | 기본 줄 단언 그대로 + `flags = ` 줄 목록이 [기본 줄, `CREATE_SUSPENDED \| CREATE_UNICODE_ENVIRONMENT`] | 9051~9052행 항목 |
| `test_launcher_helper_and_fail_script_only_under_run_probe` 9108~9113 | `users("LowLauncher")`·`users("low_launcher")` = 점검 세 함수 | + `run_r1_trial` | 9074~9076행 항목. `LOWPROBE_SCRIPT_BYTES` 집합은 R1이 쓰지 않아 그대로 |
| `HK2B2BSourceContractTests.test_no_listing_and_one_user` 10898~10905 | `KeyringProbe`·`keyring_probe` = `{probe_keyring_l2k}`, `NPKI_PARTS` = `{locallow_state}` | 각각 + `r1_measure`(run_r1_trial의 도우미) | 10860~10861·10865행 항목 |
| `test_no_write_into_the_user_profile` 5644~5646 | 사장 프로필 줄 7개 | + `profile = cfg.real_profile  # gemini-hk3a: …` 한 줄(`profile_before`·`profile_after` 줄은 점검과 글자가 같아 늘지 않음) | 5634~5643행 항목 |
| `test_main_flags` 6360~6362 | 상호 배타 쌍 3개 | + `["--r1-trial", "--probe"]`, `["--r1-trial", "--login"]` | 6357행 항목 |
| `test_powershell_switches` 6369~6372 | 상호 배타 줄 `$Probe, $Login, $SetupLow, $UndoLow` | `…, $UndoLow, $R1Trial` | 6365행 항목(2858행 필수 줄은 그대로) |

- 단언이 아닌 시험 가짜 변경: `FakeLowApi`에 `restrict_user`·`child_token_facts`·`self_token_facts`와 `create_suspended`의 뒤 인자(`*rest`)를 더함 — 기본 호출의 기록은 옛과 같다.
- `INTERNAL_NAME_RE` 단언은 원래 없었고 새 시험에만 있음. `Popen(` 수 2, `PROBE_SCHEMA`, 점검 항목·순서, `LOWPROBE_SCRIPT_BYTES`·훅·설정 바이트 단언은 건드리지 않음. skip 추가 0, 단언 약화 0.

## (c) 시험 결과·diff (이 세션에서 직접 돌린 출력)

명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` — 1회, 첫 실행에 통과(고쳐 다시 돌림 없음).

unittest 결과 줄(출력 10~12행):
```
Ran 611 tests in 1239.082s

OK
```
출력의 맨 끝 3줄(다른 시험이 찍는 표준 출력이 결과 줄 뒤에 붙음):
```
gemini-probe PASS
gemini-probe file_gate=false
[exited with code 0]
```

`git diff --ignore-cr-at-eol --stat`(보고서 작성 전, 새 보고서는 추적 밖이라 목록에 없음):
```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 823 ++++++++++++++++-
 .../scripts/run_gemini_worker.ps1                  |   4 +-
 .../tests/test_gemini_worker.py                    | 971 ++++++++++++++++++++-
 3 files changed, 1781 insertions(+), 17 deletions(-)
```
지운 17줄은 모두 위 '옛 → 새' 표의 옛 줄, `LowLauncher.run`·`create_suspended` 머리 줄과 그 안 두 줄(`duplicate_primary`·`create_suspended` 부름을 갈래로 바꿈), `INTERNAL_NAME_RE`·클래스 설명 끝 줄, ps1 상호 배타 줄, `FakeLowApi.create_suspended` 두 줄이다(`git diff -U0`의 `-` 줄로 확인). 줄바꿈은 세 파일 모두 CRLF 그대로(`file` 확인).

## (d) 사장 손

1. 병합 뒤 **보통**(관리자 아닌) PowerShell에서 한 번:
   `.\manage-us-stock-strategy\scripts\run_gemini_worker.ps1 -R1Trial`
2. 화면에 `gemini-r1-trial LOGIN round=1: …`이 나오면 브라우저에서 **지금과 같은 구글 계정**으로 로그인하고, 끝나면 agy 화면에 `/quit`.
3. 이어 `gemini-r1-trial CHECK round=1: …`이 나오면, 다시 로그인하라고 해도 **로그인하지 말고** `/quit`. 그다음 `asked to sign in again? (y/n)`에 다시 로그인하라고 했으면 `y`, 아니면 `n`.
4. `y`였으면 round 2가 한 번 더 나온다 — 2·3번과 같게(로그인 1번 더).
5. 브라우저가 안 열리면 화면에 나온 주소를 직접 연다.
6. 끝의 `gemini-r1-trial DONE …` 한 줄(또는 `gemini-r1-trial …` 실패 줄)을 사장실에 붙여넣는다.
- 미리 알 것: M6·M7 중에 agy 판 표시가 콘솔에 찍히거나, 보조가 띄우는 python(M7)에 콘솔 창이 잠깐 뜰 수 있다(분리된 부모가 콘솔 앱을 띄우는 지금 점검 `task` 보조와 같은 꼴). M9 조건이 안 맞으면 로그인 없이 `m9=skip`으로 끝난다.

## (e) 한계

- 판정 없는 기록이다. 갈림은 설계 6절이고 판독은 사장실이 한다.
- M9의 '다시 로그인하라는가'는 사장 눈 확인(y/n)이다. 작업 실행 꼴(표준 입출력 파이프)에서의 인증은 hk3b 뒤 I2로 안다.
- `TokenUser` 속성은 문서상 정의가 없어 기록만 하고, 판별은 `CheckTokenMembership`(+ `TokenHasRestrictions` 참을 필요조건으로)이다.
- M9 로그인은 실제 전용 홈에 남는다(Gemini 자기 로그인, 지금 키링 로그인과 같은 수준의 노출; 안 B로 가도 남음).
- 미끼는 SESSION 지속이라 실제 키(지속 방식이 다를 수 있음)의 열림만 대표한다.
- 보조 프로그램은 작업 폴더에 있다. 제한 토큰이 작업 폴더를 못 읽으면 제한 쪽 보조 값이 모두 python 자신의 끝 코드(예: 2)로 나온다 — 그 경우 M5와 함께 읽어야 한다.
- MS 문서 문장은 이 세션에서 열어 보지 않았다(위 (a) '확인 필요'). 특히 `CreateRestrictedToken` 새 핸들 권한과 `CheckTokenMembership`의 식별 수준 사본 허용은 사장 PC 결과(`token.first_restricted`·`token.self`)로 확인된다 — `first_restricted`가 null이거나 `user_enabled`가 false가 아니면 제한 쪽 값은 모두 `-`이다.
- 이 세션의 Bash 권한 설정 때문에 시험 명령 밖의 임시 Python 검사(줄바꿈·낱말 검사)는 거부되어 돌리지 못했다. 같은 계약은 기존·새 시험이 보고, 줄바꿈은 `file`로 확인했다.
