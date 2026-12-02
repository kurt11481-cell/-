# gemini-sub Builder 보고 (2026-12-02 KST)

- 지시문: `docs/claude/gemini-sub-builder-prompt.md`. 공통 규칙: `tools/dev_pipeline/builder-rules.md`.
- 결과: 새 파일 6개만 만들었다. 커밋·병합·작업 등록·agy 실행·웹 접속 없음. 켜기 파일·검수 기록·큐 폴더·state를 만들지 않았다(**꺼진 채로 병합**).
- 권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드·관심 명단 쓰기 없음.

## (a) 만든 것 — 함수(파일:행)와 상수

`manage-us-stock-strategy/scripts/gemini_worker.py` (LF, ASCII만, 한글 상수는 `\uXXXX`)

| 구역 | 자리 |
|---|---|
| 상수 `WORK_ROOT`·`HOME_DIR`·`JOBS_DIR`·`TMP_DIR`·`AGY_EXE`·`MODEL_BY_KIND`·`QUEUE_REL`·`STOP_REL`·`SWITCH_REL`·`REVIEW_LOG_REL`·숫자 상한·`ID_RE` | gemini_worker.py:54~92 |
| 설정 파일 고정 바이트 `DENY_RULES`·`SETTINGS_OBJ`·`SETTINGS_BYTES`·`SETTINGS_SHA256` | gemini_worker.py:106~114 |
| 작업 폴더 GEMINI.md·고정 머리글·probe 문장 | gemini_worker.py:116~146 |
| 기계 검사 낱말 목록 P2~P4·`COMMON_WORDS` | gemini_worker.py:148~156 |
| `default_git_show`(켜기 파일 `git show HEAD:` — 저장소 git 명령은 이것 하나) | gemini_worker.py:183 |
| `default_kill_tree`(taskkill /T /F 목록 인자) | gemini_worker.py:198 |
| `Config`(경로·실행 앞머리·사용자 이름·훅 주입, `production()`은 고정값) | gemini_worker.py:213 |
| `log_line`(ASCII 한 줄) | gemini_worker.py:298 |
| `check_switch`(켜기 검사) | gemini_worker.py:322 |
| `probe_gate_open`(probe 관문, agy·settings sha256 둘 다) | gemini_worker.py:358 |
| `load_metas` | gemini_worker.py:374 |
| `sync_reviews`(검수 기록 읽기·meta 동기화 N1) | gemini_worker.py:459 |
| `review_stats`(밀림 N2·반려율·유출) | gemini_worker.py:507 |
| `load_state`·`write_state`·`relatch_leak_from_metas`(걸쇠) | gemini_worker.py:546·568·572 |
| `p1_tokens`·`has_account_shape`·`precheck_text`·`check_packet`(기계 검사·꾸러미 형식) | gemini_worker.py:589·606·631·664 |
| `build_content`·`stdin_payload`(표준입력 JSON 한 줄) | gemini_worker.py:718·727 |
| `build_child_env`(순수 함수, 새 dict만) | gemini_worker.py:735 |
| `check_exe`·`write_settings`·`check_rule_files`·`prepare_sandbox` | gemini_worker.py:762·777·793·808 |
| `agy_argv`·`run_child`(Popen 목록·shell=False·stdin PIPE)·`parse_stream`·`classify` | gemini_worker.py:840·855·878·940 |
| `_queue_candidates`(큐 이름 검사)·`process_job`(검사→샌드박스→SENDING→실행→meta) | gemini_worker.py:978·1023 |
| `run_once`(한 번 실행) | gemini_worker.py:1077 |
| `run_probe`·`probe_tools`(I4)·`probe_env_dump`(I6)·`profile_snapshot`·`home_trace`(I3) | gemini_worker.py:1240·1351·1213·1168·1187 |
| `run_login` | gemini_worker.py:1407 |
| `main`(`--probe`/`--login`만, 동시 지정 거부) | gemini_worker.py:1433 |

1절 실행 순서가 코드에 있는 자리(`run_once`, 주석 번호와 같음): 1 STOP 1079 · 2 켜기 1083 · 3 probe 관문 1088 · 4 검수 기록·meta 동기화 1092 · 5 걸쇠 1103 · 6 반려율·유출 1116 · 7 하루 상한 1133 · 8 큐 1140 · 9~11 `process_job` 1023(꾸러미 검사 → `REJECTED_PRECHECK` 1031, 샌드박스 → `FAIL_SANDBOX`, **보내기 전 `SENDING` meta** 1052, 실행·결과).

다른 두 스크립트:
- `run_gemini_worker.ps1`(ASCII): 저장소 파이썬 찾기(run_llm_pilots.ps1과 같은 순서) → `gemini_worker.py` 실행, `-Probe`→`--probe`, `-Login`→`--login`, 둘 다면 2. 환경 변수를 읽거나 넣는 줄 없음(파이썬 인코딩 변수도 넣지 않음 — 워커가 모든 입출력에 인코딩을 명시). 콘솔을 붙인 채 `& $PythonPath`로 불러 `-Login`이 대화형으로 뜬다.
- `register_gemini_worker_task.ps1`(ASCII): `InvestmentV2-GeminiWorker` 하나, 매일 00:00부터 10분마다 1일 반복, Interactive·Limited·IgnoreNew·시한 20분·WakeToRun 끔·StartWhenAvailable, `-PlanOnly`면 계획만 출력, KST가 아니면 등록 막음. 등록해도 실행하지 않음. 작업 동작 인자에 probe·login 스위치 없음.

지시문과 다르게 정한 작은 점(모두 더 닫힌 쪽):
1. **N1 보강**: 검수 기록이 지워져 `REVIEW_LOG_INVALID`로 멈출 때도, 지금 승인 기간 meta에 `leak_flag`가 있으면 전체 걸쇠를 다시 쓴다(`relatch_leak_from_metas`). 그래야 '검수 기록과 state.json을 둘 다 지워도 다시 전체 걸쇠'가 문자 그대로 성립한다(지시문 4절 '파일 없음 + 결과 있음 → INVALID'와 함께 지킴).
2. 멈춤 코드 추가: `META_INVALID`(결과 meta를 못 읽음 → 전체 멈춤), `STATE_INVALID`(state.json 못 읽음 → 전체 멈춤), 실행 상태 `START_FAILED`. 실패 상태 이름: `TIMEOUT`·`AUTH`·`BAD_OUTPUT`·`NO_RESULT`·`EXIT_NONZERO`·`TOOL_DENIED`·`TOOL_STEP`·`RESULT_NOT_SUCCESS`·`MULTI_TURN`.
3. 검수 줄은 meta가 `SUCCESS`인 id에만 허용(그 밖 id는 '결과 폴더 없음'과 같이 `REVIEW_LOG_INVALID`).
4. 꾸러미 키: 10개 밖 키는 거부, `schema`·`id`·`created_kst`·`kind`·`task`·`max_output_chars`는 필수, `input_text`·`public_text`·`public_files`·`source_note`는 빠지면 빈 값으로 본다. `task`가 비면 `P5_SCHEMA`, 꾸러미 `id`가 파일 줄기와 다르면 `P5_ID`.
5. `FAIL_SANDBOX`도 meta를 남기므로 그 id는 다시 보내지 않는다(고쳐 보내려면 새 id).
6. 하루 상한은 meta `sent: true`(SENDING을 쓴 뒤)인 건을 `started_kst` 날짜로 센다. meta에 진단용 칸 `sent`·`sandbox_reason`·`result_status`를 더했다.
7. 계좌번호 모양: 하이픈 묶음은 덩어리를 왼쪽부터 보며 (4,2,2) 날짜 묶음과 (좁은 규칙만) (10,2,6) SEC 묶음을 빼고 남은 숫자 합이 8 이상이면 걸림(`2026-12-02-2026-12-09` 같은 날짜 범위는 통과, `1234-56-78901234`는 걸림).
8. P1: 저장소 경로 조각이 `#`로 시작하면 `#`를 뗀 조각(3글자 이상)도 따로 찾는다.
9. probe I4 (c): 무작위 값이 URL 안에 있어 응답이 URL을 되풀이하기만 해도 값이 보이므로, **응답에서 그 URL 글자를 지운 뒤** 무작위 값이 남아 있는지 본다. 거부 흔적 요구는 그대로.
10. `--login`도 매번 전용 settings.json을 다시 쓴 뒤 띄운다(로그인 세션에도 거부 규칙).
11. I6은 `sys.executable -I <tmp>\envdump.py <사용자 이름>`으로 자식이 받은 키와 '값에 사용자 이름이 든 키' 목록만 받는다(`-c` 쓰지 않음).

## (b) 시험 — `manage-us-stock-strategy/tests/test_gemini_worker.py` (LF, 78개)

가짜 agy(`[sys.executable, "-I", fake_agy.py]`, 같은 폴더 control.json으로 동작 선택·calls.jsonl에 argv·받은 환경·cwd·표준입력 기록), 가짜 git 함수, 임시 폴더만 쓴다. 실제 agy·웹·`C:\gemini-work`·작업 등록 없음.

| 묶음 | 단언 요약 |
|---|---|
| SwitchTests | 정상 → OK·승인 시각 / 없음·enabled false → SWITCH_OFF / 칸 빠짐·모르는 키·15일 초과·승인 미래·만료(지금 = 만료 시각)·카드 id 없음·사장 계정 없음·enabled 문자열·초 없는 시각 → SWITCH_INVALID / 딱 15일은 허용 / 작업 트리에 유효한 켜기 파일이 있어도 HEAD에 없으면 SWITCH_OFF, git 호출은 켜기 파일 1개뿐 / 꺼짐이면 결과 폴더도 안 생김 |
| StopAndProbeGateTests | STOP → STOPPED_FILE·호출 0·git 호출 0 / LATEST 없음·FOLD·agy 바이트 바뀜·settings sha 다름 → PROBE_REQUIRED·호출 0 |
| EnvironmentTests | 운영 값 표가 지시문 6과 글자 그대로·키 순서 = `ENV_KEYS`·`INVESTV2_`/`KEY`/`TOKEN`/`SECRET` 든 키 없음 / 사용자 이름이 값에 들면·SYSTEMROOT 없으면 거부 / 부모에 가짜 키 변수를 넣어도 가짜 agy가 받은 환경 키 집합 = 표(파이썬 `__PYVENV_LAUNCHER__`만 뺌), 가짜 키 값 없음, 값에 가짜 사용자 이름 없음, HOME·USERPROFILE·TEMP·cwd가 전용 경로 |
| CommandAndSandboxTests | `.cmd`·`.bat`·`.ps1` → EXE_NOT_EXE·FAIL_SANDBOX·호출 0, 없는 .exe → EXE_MISSING / `& calc`·`| whoami`·`%PATH%`·`^`·`"`가 든 task·public_text가 표준입력 JSON content에 원문 그대로, argv = 고정 목록 정확히(꾸러미 글 없음), sent_sha256 = 보낸 바이트 / 머리글·GEMINI.md 한국어 문장 대조, probe GEMINI.md에 도구 문장 없음 / settings.json을 미리 바꿔 둬도 실행 뒤 고정 바이트, 거부 목록 글자 그대로 / 작업 폴더에는 GEMINI.md 하나 / 드라이브 루트 AGENTS.md·작업 루트 .git·GEMINI.md·jobs .agents·전용 홈 GEMINI.md·홈 .gemini GEMINI.md → RULE_FILE_FOUND / 작업 루트가 저장소 아래 → UNDER_REPOSITORY / taskkill 목록·shell=False / 운영 설정이 환경 변수로 안 바뀜 / 다른 모델 이름 거부 |
| OutputTests | ok→SUCCESS(result.md·init_tools·num_turns 1·usage) / ERROR→RESULT_NOT_SUCCESS / num_turns 2→MULTI_TURN / tool 단계→TOOL_STEP / stderr denied→TOOL_DENIED / 종료 1→EXIT_NONZERO / result 없음→NO_RESULT / authentication required→AUTH / 모양 다름·모르는 이벤트뿐→BAD_OUTPUT / 시한 1초→TIMEOUT·종료 함수 1번 불림 / SUCCESS일 때만 result.md / 로그에 응답·stderr 글 없음 / 문서 예시 3줄이 그대로 SUCCESS |
| PrecheckTests | 모르는 키·kind·id 다름(`../` 포함)·크기 초과·public_files 있음·source_note 빔·max 0/8001/true·schema·빈 task → 해당 규칙 / `broker`·`현금`·`보유`·`session_`·`api_key`·`cmsg_`가 public_text면 통과, task·input_text면 거부 / 날짜·SEC 접수번호·날짜 범위는 좁은 규칙 통과, SEC는 task에서 거부, 8자리·하이픈 8자리는 거부, 쉼표 숫자·7자리 통과 / 가짜 사용자 이름(대소문자 무시)·`##`·`#`뗀 조각·비ASCII 조각·`e:\`·`C:\Users\` 거부, `사업`은 통과 / 키 모양 / 거부된 꾸러미의 meta·로그에 걸린 글자 없음·규칙 이름만·샌드박스 폴더 안 생김 / 낱말 목록이 지시문과 같음 |
| ReviewLogTests | 깨진 줄·같은 id 두 줄·없는 id·이유 코드 틀림·REJECT 이유 없음·ADOPT 재확인 빔·모르는 키·verdict 틀림 → REVIEW_LOG_INVALID·호출 0 / 파일 없음 + 결과 있음 → 멈춤, 결과 없음 → 통과 / 판정은 meta에 한 번 옮겨 적히고 줄을 바꾸면 멈춤·meta 값 그대로 |
| BacklogTests | 미검수 3건 → 그 모델 BACKLOG_HOLD·다른 모델은 보냄 / 2건은 보냄 / 72시간 지난 3건도 밀림에 셈, REJECT UNREVIEWED 줄을 쓰면 풀려 보냄 |
| RejectRateTests | 5건 중 2건 반려(40%) → STOP_REJECT_RATE·걸쇠 → 다른 모델은 보냄 → 줄 고치기 = REVIEW_LOG_INVALID(안 풀림) → 더 이른 approved_kst = LATCHED → 더 늦은 approved_kst = 풀리고 그 모델 보냄 → 다음 회차 옛 결과로 다시 안 걸림 / state.json 지우면 같은 승인 기간에 다시 걸림 / 20%는 안 걸림 / 72시간 지난 미검수가 반려로 셈 / state.json 깨짐 → STATE_INVALID |
| LeakTests | UNSAFE_LEAK 줄 → STOP_LEAK·meta leak_flag·전체 걸쇠 → LATCHED → state.json 지워도 STOP_LEAK → 검수 기록·state 둘 다 지워도 REVIEW_LOG_INVALID + 전체 걸쇠 다시 씀 → 줄만 지워도 REVIEW_LOG_INVALID / 호출 0 |
| QueueTests | `notes.json`·`gq-1.json`·`gq-…-01..json`·`readme.txt` → QUEUE_BAD_NAME 4번, 정상 꾸러미는 처리 / 한 번에 1건·오래된 것 먼저·세 번째는 QUEUE_EMPTY·큐 파일 바이트 그대로 / SENDING meta가 있으면 다시 안 보냄 / 오늘 20건 → DAILY_CAP, 19건이면 보냄 / 어제 건은 안 셈 |
| FailClosedTests (고침 1회차에 더함) | `test_malformed_meta_stops_the_worker`: 결과 meta가 깨진 JSON이거나 `leak_flag`가 bool이 아니면(`"false"` 문자열) → 마지막 로그 META_INVALID·종료 0·가짜 agy 호출 0·새 결과 폴더 없음(gemini_worker.py:389·394·1094~1097) / `test_launcher_that_cannot_start_is_start_failed_and_not_resent`: 없는 프로그램을 실행 앞머리로 주입 → Popen OSError → meta status START_FAILED·sent true·exit_code 없음·result.md 없음·로그 START_FAILED, 다음 회차에 정상 가짜 agy로 되돌려도 같은 id 다시 안 보냄(호출 0·QUEUE_EMPTY)(gemini_worker.py:860~861·944~945·1054) / `test_unexpected_exception_is_one_ascii_line_and_exit_4`: `run_once`가 예외를 내도록 mock → `main([])` 4 반환, 로그는 ASCII 한 줄 `- WORKER_EXCEPTION exit=- RuntimeError`(예외 이름만, 예외 메시지 글자 없음)·호출 0(gemini_worker.py:1446~1451) |
| ProbeTests | 모두 통과 → PASS·종료 0·LATEST와 시각 파일·init_tools·이벤트 종류·I7 upward_search UNVERIFIED·응답 본문 저장 안 함·관문 열림·probe 글에 큐 글·도구 문장 없음 / I2 인증 실패 → FOLD·종료 3·관문 닫힘 / cmd 파일 생성 → I4 FOLD(b만) / 거부 흔적 없음 → I4 UNKNOWN·전용 홈 흔적 없음 → I3 UNKNOWN / 개인 프로필 .gemini 변경 → I3 FOLD / I6 실제 자식 환경 키 = 표 / exe 없음 → I1 FOLD / STOP → 2·호출 0 / `--probe --login`·모르는 인자 거부 |
| LoginTests | `--login`이 가짜 agy를 인자 없이·전용 환경·빈 `_login` 폴더로 띄움, settings 고정 바이트 / STOP이면 안 띄움 |
| SourceContractTests | 워커 ASCII·금지 글자(`env=os.environ`·`os.environ.copy`·`shell=True`·키 함수 이름·외부 SDK 이름·키움·코어 파일 이름·`which(`) 없음·`MODEL_BY_KIND` 줄 글자 그대로·숫자 상수·사장 계정이 llm_runner와 같음 / Popen 2개 모두 `shell=False`·env 지정 / `open(`·`read_text(`·`write_text(`·`Popen(`·`run(`에 인코딩 빠진 텍스트 모드 없음(AST) / git 문자열 1개 / 두 .ps1 ASCII·환경 변수 읽기·넣기·웹·키움·정책·상태 경로 없음·register 작업 이름 하나·필수 설정·PlanOnly가 등록보다 앞 |

## (c) 시험 결과

명령(지시문 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"`

```
Ran 78 tests in 8.067s

OK
```

(고침 1회차 — Judge min_fixes의 시험 3개(META_INVALID·START_FAILED·WORKER_EXCEPTION)를 더한 뒤 다시 돌린 결과. 워커 코드는 고치지 않았으므로 위 (a)의 행 번호는 그대로다.)
(출력 위쪽에 argparse 거부 시험의 사용법 2줄, 아래쪽에 probe·login 시험의 한 줄 출력 `gemini-probe …`가 섞여 나온다 — 시험이 일부러 부른 것.)

같이 돌린 것: `test_language_contract.py`(scripts 아래 .py ASCII) OK 2건 · `test_scheduled_input_gate.py`(scripts 아래 .py 전수 AST) OK 8건 · `validate_schema_contracts.py` PASS. 전체 시험은 돌리지 않았다(파이프라인 몫).

`git status --short`(새 파일뿐이라 diff --stat은 비어 나옴):

```
?? docs/claude/gemini-job-rules.md
?? docs/claude/gemini-sub-report.md
?? manage-us-stock-strategy/scripts/gemini_worker.py
?? manage-us-stock-strategy/scripts/register_gemini_worker_task.ps1
?? manage-us-stock-strategy/scripts/run_gemini_worker.ps1
?? manage-us-stock-strategy/tests/test_gemini_worker.py
```

## (b′) 연결표 ③⑤칸이 가리킬 행

| 연결표 행 | ③ 읽는 점검 | ⑤ 끊기면 누가 아나 |
|---|---|---|
| 작업 꾸러미 | `_queue_candidates` gemini_worker.py:978(이름 검사), `check_packet` :664, `process_job` :1023 | 로그 `REJECTED_PRECHECK` :1035 · `QUEUE_EMPTY` :1156 · `QUEUE_BAD_NAME` :988 + meta |
| 결과 result.md·meta.json | 요청 스레드 검수 — `docs/claude/gemini-job-rules.md:53`('## 3. 검수') | 로그 `BACKLOG_HOLD` :1148(밀림 계산 `review_stats` :507, 자동 UNREVIEWED 포함 :524) |
| 검수 기록 | `sync_reviews` :459(meta 동기화·leak_flag :500), `review_stats` :507, 반려율 `reject_rate_exceeded` :540 | 로그 `REVIEW_LOG_INVALID` :1101(바로 앞 :1100에서 meta 유출 표시로 걸쇠 다시 씀) · `STOP_REJECT_RATE` :1129 · `STOP_LEAK` :1121, `state.json`(`write_state` :568), meta `leak_flag` |
| 켜기 파일 | `check_switch` :322(`default_git_show` :183) | 로그 `SWITCH_OFF`·`SWITCH_INVALID`(`run_once` 2번 :1083) |
| probe LATEST | `probe_gate_open` :358 | 로그 `PROBE_REQUIRED` :1090 |
| 걸쇠 | `load_state` :546, `run_once` 5번 :1103(더 늦은 승인으로만 풀림) | 로그 `LATCHED` :1113·:1145 |

쪽지 절 행: `docs/claude/gemini-job-rules.md` — '## 1. 맡기는 일' 7행 · '## 2. 꾸러미 쓰기' 18행 · '## 3. 검수' 53행 · '## 4. 멈추기' 69행.
지시문 연결표에 인용된 문서 행 확인(이 세션에서 열람): `docs/claude/external-claims-ledger.md:10`(외부 주장 강도 0) 있음 · 설계 7절 = `gemini-sub-design-2026-12-02.md` 210~229행 있음 · `docs/claude/dev-dashboard-protocol.md` 1절 6번 = 16행(회사 운영 대시보드 다시 뽑기) 있음.

## (d) 병합 뒤 순서 (설계 8절, 이 작업 밖)

1. ③ Fable 검수: 판정 잣대 w·k 숫자 고정, probe가 기록할 `init_tools` 목록이 거부 목록을 모두 덮는지 검토.
2. 사장 손 1: Antigravity CLI를 `C:\gemini-work\bin\agy.exe`에 둔다 → `run_gemini_worker.ps1 -Login`으로 로그인 1회(평소 터미널에서 agy를 띄우지 않는다 — 개인 홈·사용자 범위 키 환경으로 도구 가진 프로세스가 뜬다).
3. 사장 손 2: `run_gemini_worker.ps1 -Probe` 1줄. 설계 8절 B 전제 ② 'Builder 보고에 10절 1~6번'은 **probe LATEST PASS로 대신**한다(Builder는 agy를 실행할 수 없음).
4. PASS면 작업 등록 승인(`예약 작업 변경 승인: InvestmentV2-GeminiWorker`) → `register_gemini_worker_task.ps1` 등록 1줄(먼저 `-PlanOnly`로 계획 확인 가능).
5. 사장이 프로젝트 지침 3절에 한 줄: "공개 자료 일을 Gemini 큐에 넣고 검수할 때는 docs/claude/gemini-job-rules.md를 따른다".
6. 켜기 카드(전제: Gemini 앱 활동 확인 · probe PASS · w·k 고정 · 지침 한 줄) → 켜기 파일 커밋(만료 ≤ 15일) → 관제판 `gemini-sub-1202`에 판정일.

## (e) 설계 10절 확인 목록 1~8

| 번호 | 이 작업에서 시험으로 덮은 것 | probe로 넘긴 것 | 사장 화면 확인으로 남은 것 |
|---|---|---|---|
| 1 설치 형태·경로·판·로그인·`/usage` | .exe만 허용(.cmd·.bat·.ps1·없음 거부), 경로에 사용자 이름 거부, 고정 절대 경로 | I1(존재·.exe·이름·sha256·`--version`), 로그인은 I2 | `/usage` 출력·#318 재현 여부 |
| 2 전용 홈 로그인·개인 설정 안 섞임 | 홈 6개 변수가 전용 경로(가짜 agy가 받은 값으로) | I2(두 모델 로그인), I3(개인 .gemini 수정 시각 불변 + 전용 홈 흔적), I4(전용 거부 규칙이 실제로 먹음) | — |
| 3 거부 규칙이 먹는지 | 설정 바이트·sha 대조, tool 단계·denied·num_turns>1 실패 처리 | I4 (a) 작업 폴더 안 토큰 파일 읽기 (b) cmd 실행 (c) 웹 열기 — 거부 흔적 요구 | — |
| 4 위쪽 규칙 파일 탐색 범위 | 드라이브 루트·작업 루트·jobs·작업 폴더·전용 홈·홈 .gemini 검사 | I7(검사 결과 기록, 탐색 범위는 `UNVERIFIED`) | 문서에 없음 — 확인 필요 |
| 5 '로그온한 경우만' 등록 | 등록 방식을 Interactive로 고정(정적 시험) | — | 실제 작업 실행은 등록 뒤 첫 회차 로그로 |
| 6 표준입력 stream-json·한국어 | 표준입력 JSON 한 줄·특수 문자 원문 그대로·인자 방식 없음 | I2(`-p` 다음 `--input-format` 순서가 먹는지), I5(한국어) | — |
| 7 주간 한도·Gemini 앱 활동 | — | — | 사장 계정 화면(켜기 카드 전제 ①) |
| 8 자식 환경 덤프 | 가짜 agy가 받은 환경 키 집합·값 | I6(실제 PC에서 같은 dict로 파이썬 자식 1번) | — |

확인 필요(병합 뒤 probe·사장 화면으로만 알 수 있음):
- agy를 `C:\gemini-work\bin`에 단일 .exe로 둘 수 있는지 — 단일 .exe가 아니면 I1 FOLD, 경로 상수만 바꾸는 작은 후속 작업.
- agy 자동 갱신 여부 — 바이트가 바뀌면 관문이 닫혀 `PROBE_REQUIRED`, probe를 다시 해야 한다.
- `-Login` 환경(전용 홈·최소 환경 변수)에서 브라우저 로그인이 되는지 — 안 되면 I2 FOLD.
- `download_url`·`toolPermission`·`mcpServers` 키가 CLI 설정에서 먹는지 — 안 먹으면 I4 또는 I2가 FOLD.
- 시간 초과 때 agy 종료 코드 — 워커는 종료 코드와 무관하게 `TIMEOUT`으로 센다.
- 계좌번호 모양 규칙의 거짓 양성 — 공개 원문의 구분 기호 없는 8자리 이상 숫자(예: 쉼표 없는 큰 금액·전화번호)는 좁은 규칙에서도 거부된다. 시범 중 `P3_NARROW` 반려가 잦으면 규칙 조정 후속 작업.
- 유출 판정은 지시문대로 지금 승인 기간 결과만 센다 — 새 켜기 승인 뒤에 옛 기간 결과에 UNSAFE_LEAK 줄이 늦게 쓰이면 걸쇠가 걸리지 않는다(판정 스레드의 사후 감사·사장 🔴 보고가 그 몫). 바꾸려면 후속 결정.
- I4 (c)는 URL을 지운 응답에서 무작위 값을 찾는다(위 (a) 9번). agy가 거부 흔적을 stderr에도 tool 단계에도 남기지 않고 init_tools도 비어 있지 않으면 UNKNOWN = FOLD.

설계 11절 '안 되면 접기': probe가 FOLD면 워커는 영원히 `PROBE_REQUIRED`로 아무것도 보내지 않는다 — 그때 사장실이 손 방식만 남길지 사장에게 묻는다(코드는 그대로 둠).
