# gemini-hk3c3 Builder 보고 — 앱 켜짐 때 작업 안 함(F1) · L2P 자격 증명 폴더 4곳(F2) · 관문 세 칸(F3)

- 지시문: `docs/claude/gemini-hk3c3-builder-prompt.md` · 규칙: `tools/dev_pipeline/builder-rules.md`
- 바꾼 파일 5개(허용 목록 그대로): `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_hk3b2.py`, `manage-us-stock-strategy/tests/test_gemini_hk3c.py`(새), `docs/claude/gemini-hk3c3-report.md`(새).
- 실행하지 않은 것: agy·실제 점검·워커·`--login`·r1 측정·`--setup-low`/`--undo-low`, 실제 프로세스 목록, 키움 조회. 커밋·스테이징 없음.
- 아래 행 번호는 이번 작업 트리 기준.

## (a) 바뀐 함수·행 (`gemini_worker.py`)

| 항목 | 행 | 내용 |
|---|---|---|
| 상수 | 292~296 `CRED_PLACES`, 298~300 `APP_PROCESS_NAMES`·`TH32CS_SNAPPROCESS`·`PROCESS_QUERY_LIMITED_INFORMATION` | 자격 증명 폴더 4곳(`open_cred_roaming`·`open_protect`·`open_cred_local`·`open_locker`), 앱 이름 두 개(소문자) |
| `Config.__init__` | 2318~2322 | 키워드 끝에 `app_check=None`(2307행 자리를 두 줄로 나눔, 2305행 글자 그대로) · `self.app_check` |
| `worker_sha256` | 2441 | 이 워커 파일(`os.path.abspath(__file__)`)의 `sha256_file` |
| `app_running` | 2500~2536 (+ 도움 함수 `_process_entry_type` 2448, `_app_prototypes` 2457, `_close_quietly` 2473, `_process_image` 2480) | kernel32 `CreateToolhelp32Snapshot(0x2, 0)` → `Process32FirstW`/`Process32NextW`로 실행 파일 이름만 훑음. 이름이 목록에 있으면 `OpenProcess(0x1000, False, pid)` + `QueryFullProcessImageNameW`로 경로를 받아 `is_under(경로, work_root)`면 건너뜀. 열기·경로 실패·빈 경로 = True. 스냅샷 실패·`WinDLL` 없음·예외 = None. 모든 핸들 닫음. 하위 프로세스·끄기·메모리 읽기 없음 |
| `check_app` | 2539~2545 | `cfg.app_check()` 또는 `app_running(cfg.work_root)`, 예외 = None |
| `probe_gate_open` | 2587~2641, 새 조건 2630~2640 | ① 지금 워커 sha None이거나 기록과 다름 = 닫힘 ② `parse_kst(probe_kst)`~`cfg.clock()`이 0 이상 `SWITCH_MAX_DAYS`(15)일 이하가 아니면 닫힘(파싱 실패·없음 포함) ③ 비밀 목록 파일 sha가 None이거나 기록과 다르면 닫힘. 관문 소스에 `profile_dirs`·`L2P`·`NPKI` 낱말 없음. `PROBE_SCHEMA` = `gemini-probe-14` 그대로 |
| `process_job` 끝 확인 | 4899~4905, 사본 갈래 4944~4945 | `classify`(4895~4896) 바로 다음 `app_end = check_app(cfg)`; SUCCESS이고 `app_end is not False`면 `APP_RUNNING_END`(result.md 안 씀). `meta["status"]` 쓰기 뒤 `meta["app_running_end"] = app_end`. 사본 갈래 `HOOK_STOP`·`LOW_STOP` 다음에 `APP_RUNNING_END` → `copy_ok None, copy_reason "APP_RUNNING"`. 걸쇠·`LATCH_STATUSES`·`meta_latch_reason` 불변 |
| `run_once` 3b | 4978~4983 | 3번 관문(4975~4977) 바로 다음, 4번 메타 읽기 앞. `running is not False`면 `APP_RUNNING` 로그(모름이면 detail `unknown`) 후 `return 0`. 큐·메타·걸쇠·상태 파일 손대지 않음 |
| 점검 기록 두 키·`app_seen` | `probe_self_not_medium` 5422~5424(셋 다 None), `run_probe` 5443(`app_seen = check_app(cfg)` 1번, STOP·SELF_NOT_MEDIUM 확인 뒤) · 5745~5747 | 두 기록 키 집합 같음. `app_seen`은 기록 전용(항목·verdict·관문이 읽지 않음) |
| `judge_profile_l2p` | 6601~6622 | 세 번째 인자 `cred_present=()`. `NPKI_OPEN` 다음 `CRED_OPEN`(words), 판정 대상에 `cred_present` 더함 → 5 아니면 `HELPER_UNKNOWN`. 두 인자 호출은 그대로 |
| `probe_profile_l2p` | 6625~6684 | NPKI_LINK 다음 자리(6648~6652)에서 4곳 경로를 기존 `profile` 변수로 만들고, 링크면 `CRED_LINK`(`{}`, 보조 0회), 폴더인 것만 `cred_present`. 6657~6658 `profile_dirs.update` 자리에만 4키 None. 6671 `plan.extend`로 `open_npki` 다음 차례에 폴더 있는 곳만 보조 `opendir`(restricted). `real_profile` 새 줄 0, `launcher.run(` 1번, 6684 판정에 `cred_present` 넘김 |

바꾸지 않은 것: `FIXED_ENV`, `agy_argv`, `run_child`·`run_agy_restricted`·`run_piped`·`run_login`, `LowLauncher`(`FACT_KEYS` 줄 포함), `LOWPROBE_SCRIPT_BYTES`, r1 측정, 훅·설정 바이트, `PROBE_ITEM_KEYS`, 걸쇠 규칙, ps1 두 개, 스위치·켜기 파일. 권한 표지 문자열 없음, 워커 ASCII·`kiwoom` 낱말 없음(기존 시험이 봄), 새·고친 줄 120자 이하.

## (b) 시험

새 파일 `manage-us-stock-strategy/tests/test_gemini_hk3c.py` (37개, `base.Bench`·`base.BenchCase`·`base.FakeLow`만 씀, 실제 프로세스 목록·토큰·사장 프로필 0):

- `AppRunningTests`: 가짜 kernel(`FakeProcKernel`, 허용 함수 6개 밖은 실패)로 이름 없음 → False · `Antigravity.exe` 대소문자 섞음 → True · `language_server.exe`가 `work_root` 아래 → False · 앞글자만 같은 옆 폴더 → True · 열기 실패·경로 실패·빈 경로 → True · 스냅샷 실패(무효 핸들·0·None·예외) → None · 첫 항목 예외·빈 목록 → None(스냅샷 닫힘) · `WinDLL` 없음·예외 → None · 매번 연 핸들 = 닫은 핸들 · 소스에 끄기·하위 프로세스 낱말 없음.
- `RunOnceAppTests`: 앱 True·None이면 `APP_RUNNING`(None은 `unknown`) 로그만, agy 0회, 메타·상태 파일 없음, 큐 그대로, 다음 실행 False면 보냄 · 관문 닫힘이면 앱 확인 전에 `PROBE_REQUIRED`(앱 확인 0회, 소스 차례) · 끝 확인 True·None + SUCCESS → `APP_RUNNING_END`, `result.md` 없음, 사본 폴더 빈 채, `app_running_end` 기록, 걸쇠 없음, `review_stats` 0, 같은 id 다시 안 보냄 · 끝 확인 True인데 `TOOL_RAN`이면 그 상태·`STOP_TOOL_RAN` 걸쇠 그대로 · 둘 다 False면 SUCCESS · `process_job` 소스 차례.
- `L2PCredTests`: 폴더 없음 → 차례 그대로·4키 None·PASS · 폴더 있음(NPKI 포함) → 7번 차례·모두 restricted·PASS · 일부만 있음 · 코드 0 → `CRED_OPEN`, 3·9·None → `HELPER_UNKNOWN` · 없는 자리 코드 0은 판정 안 함 · 4곳 각각 링크 → `CRED_LINK`·`{}`·보조 0회 · 기록에 경로 글자 없음·프로필 아래 불변 · `judge_profile_l2p` 두 인자 호출·차례 · 소스 낱말.
- `GateFieldTests`·`FullProbeFieldTests`: 세 칸 맞음 = 열림 · 워커 sha 다름·없음·지금 None(기록 None 포함) = 닫힘 · `probe_kst` 16일·15일+1초 전·1분 뒤·없음·형식 틀림 = 닫힘, 15일 정각·3일·지금 = 열림 · 목록 sha 다름·None·줄 수 같고 바이트 다름 = 닫힘 · `app_seen` 값은 관문 불변 · Bench 전체 점검 뒤 세 칸 기록·`app_seen` False(앱 확인 1번)·관문 열림 · 앱 True·None이어도 점검 PASS·관문 열림 · SELF_NOT_MEDIUM 기록 세 키 None·앱 확인 0회.

기존 단언·고정값 '옛 → 새' (모두 지시문 허용 목록 안):

| 파일:행(지금) | 옛 | 새 |
|---|---|---|
| `test_gemini_worker.py:808~810` `OPENDIR_DEFAULT` | 3키 | 4키 더함(각 5) |
| `test_gemini_worker.py:834~836` `FakeLow.word` | NPKI 아니면 `open_profile` | `CRED_PLACES` 부분으로 끝나면 그 낱말 |
| `test_gemini_worker.py:1049~1050` Bench `gw.Config(` | `app_check` 없음 | `app_check=lambda: False` |
| `test_gemini_worker.py:1105~1112` `probe_pass` 관문 고정 기록 | 세 칸 없음 | `worker_sha256`·`secret_list_sha256`(Bench 목록 파일)·`probe_kst`(`kst_stamp(self.now)`) |
| `test_gemini_worker.py:1424~1432` 관문 고정 기록 | 세 칸 없음 | 같은 세 칸(그 bench 값) |
| `test_gemini_worker.py:1562` `gw.Config(` | `app_check` 없음 | `app_check=lambda: False` |
| `test_gemini_worker.py:9504` `gw.Config(` | `app_check` 없음 | `app_check=cfg.app_check` |
| `test_gemini_worker.py:10072~10073` | 목록 2줄로 다시 씀 | Bench 처음 4줄(1002행 글자 그대로)로 되돌림, 다음 단언 불변 |
| `test_gemini_hk3b2.py:213~215·231~233·377~379·412~414` | `profile_dirs` 3키 | 4키 None 더함(줄 나눔) |
| `test_gemini_hk3b2.py:352~353` `sorted(record)` | 3키 | 7키 |

그 밖 기존 단언 변경 0, skip 0. 277·284·295·316행 `{}` 단언 그대로 통과. 6868행(두 기록 키 집합 비교)은 고치지 않고 그대로 통과(두 기록에 같은 세 키를 넣었으므로).

## (c) 최종 바이트에서 돌린 명령 출력

고침 1차(fix-1: 워커 6637행 독스트링 'three codes' → 'seven codes', 길이·행 수 그대로) 뒤 최종 바이트에서 다시 돌린 출력 그대로(마지막 3줄; 마지막 줄 뒤 빈 줄은 생략).

1. `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3c.py"`

```
Ran 37 tests in 20.975s

OK
```

2. `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3*.py"`

```
Ran 123 tests in 44.876s

OK
```

3. `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"` (시험 요약은 stderr라서 stdout 점검 출력과 섞임 — 요약 줄만 옮김)

```
Ran 631 tests in 812.523s

OK
```

`git diff --ignore-cr-at-eol --stat` (6637행이 기존 줄 고침이 되어 +1·-1):

```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 183 ++++++++++++++++++++-
 .../tests/test_gemini_hk3b2.py                     |  19 ++-
 .../tests/test_gemini_worker.py                    |  28 +++-
 3 files changed, 211 insertions(+), 19 deletions(-)
```

새 파일 2개(`manage-us-stock-strategy/tests/test_gemini_hk3c.py`, `docs/claude/gemini-hk3c3-report.md`)는 추적 전이라 stat에 나오지 않는다. `git diff --stat`(줄끝 포함)도 같은 수 — 줄끝 일괄 변경 없음. 덧붙여 돌린 것: `test_language_contract.py`(2개 OK, 워커 ASCII 시험), `test_v2_5_beginner_renderer.py`(43개 OK), `validate_schema_contracts.py`(PASS).

## (d) 사장 손

병합 뒤 보통 PowerShell(관리자 아님)에서 `-Probe` 1번(Antigravity 앱은 켜 둬도 됨). 기대: 전체 PASS, `profile_dirs`의 새 4키(`open_cred_roaming`·`open_protect`·`open_cred_local`·`open_locker`)는 각각 5 또는 None(폴더 없음), 기록에 `worker_sha256`·`secret_list_sha256`, 앱을 켠 채 돌렸으면 `app_seen` true(false면 이름 두 개가 틀린 것 — 켜기 전에 고침). 작업은 여전히 스위치 파일이 없어 돌지 않는다.

## (e) 한계

- 앱 확인은 실행 시작(3b)·끝(보낸 뒤) 두 번뿐 — 실행 중에 켜면 끝에서 결과를 버린다.
- 이름 두 개(`antigravity.exe`·`language_server.exe`)만 본다 — 앱이 다른 이름으로 바뀌면 못 잡는다(판이 바뀌면 다시 본다).
- 점검 `-Probe`는 앱 켠 채 돈다(결정 범위 밖, `app_seen`은 기록만).
- 인증서·보안 프로그램 포트는 남는다.
- 자격 증명 폴더 열기 5는 그 안 파일 거부를 직접 잰 것이 아니다(폴더 ACL 상속 추론).
- 관문 점검 나이 15일 = 스위치 최대 기간과 같다 — 점검 뒤 15일째에 스위치 만료보다 먼저 `PROBE_REQUIRED`로 멈출 수 있다(켜기·갱신 직전에 `-Probe`).
- 끝 확인으로 버린 작업은 다시 보내지 않고 하루 한도를 1 쓴다(사장실이 새 id로 다시 올림).
- 앱을 꺼도 `language_server.exe`가 남으면 계속 `APP_RUNNING`(사장 손으로 끝내야 함).
- SUCCESS 아닌 상태에서 끝에 앱이 켜져 있으면 메타 칸(`app_running_end`)에만 남는다.
- `Process32NextW`가 목록 끝이 아닌 다른 오류로 멈춰도 False(없음)로 끝난다 — 마지막 오류 번호는 보지 않는다(지시문 범위: 스냅샷 실패·예외만 None).

## 연결표

새 예약·새 명령 없음. 새 로그 낱말 `APP_RUNNING`·`APP_RUNNING_END`, 새 메타 칸 `app_running_end`, 새 점검 기록 칸 `worker_sha256`·`secret_list_sha256`·`app_seen`(기록 전용), L2P 기록 4키.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 앱 확인 `check_app` | `run_once` 3b(`manage-us-stock-strategy/scripts/gemini_worker.py:4980`), `process_job` 끝 확인(`:4899`) | `run_once`(`gemini_worker.py:4959`)·`process_job`(`:4830`) 안 새 갈래(`:4981`·`:4900`) | 켜짐·모름 = 그 실행 안 함, 끝에서 켜짐 = 결과 버림 | 끊김(메울 변경: 병합 뒤 `docs/claude/gemini-job-rules.md`에 `APP_RUNNING`·`APP_RUNNING_END` 뜻 한 줄, 사장실이 워커 로그 `workspace/outputs/gemini/logs/<날짜>.log`를 판독 · 승인 경로: `docs/claude/_pending` 문서 커밋) | **끊김**(문서 한 줄) |
| L2P 4키(`profile_dirs`) | `probe_profile_l2p`(`gemini_worker.py:6625`), 사장 `-Probe`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1`) | `judge_profile_l2p`(`gemini_worker.py:6601`) → `verdict`(`:5696`) → `probe_gate_open`(`:2587`) | FOLD면 관문 닫힘 | 끊김(메울 변경: 사장이 `-Probe` 결과를 붙이면 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 판독 |
| 끝 확인으로 버린 작업(`APP_RUNNING_END`) | `process_job`(`gemini_worker.py:4830`) 메타 | 큐 제외 `gemini_worker.py:4739~4740`, 하루 한도 `:5033~5034` | 다시 안 보냄, 한도 1 씀 | 끊김(메울 변경: 병합 뒤 `docs/claude/gemini-job-rules.md`에 '새 id로 다시 올림' 한 줄 · 승인 경로: `docs/claude/_pending` 문서 커밋) | **끊김**(문서 한 줄) |
| 점검 기록 `app_seen` | `run_probe` 기록(`gemini_worker.py:5705~5748`, 값 `:5443`) | 끊김(읽는 코드 없음 - 기록 전용; 메울 변경: 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 없음, 읽기만) | 없음 — 사장실이 켜기 카드 전 판독 | 끊김(메울 변경: 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 판독 |
| 관문 세 칸 | `run_probe` 기록(`gemini_worker.py:5705~5748`) | `probe_gate_open`(`gemini_worker.py:2630~2640`) | 워커 바뀜·15일 넘음·목록 바뀜 = `PROBE_REQUIRED` | 워커 로그 `PROBE_REQUIRED` 줄(`gemini_worker.py:4976`) → 끊김(메울 변경: 사장실 판독 · 승인 경로: 없음) | 연결(로그) / 판독 끊김 |
