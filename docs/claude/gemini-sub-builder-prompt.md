---
id: gemini-sub-builder-prompt
title: "Gemini 서브 작업자 워커 — 저장소 밖 빈 폴더에서 agy 헤드리스로 공개 자료 일 2종류만(꺼진 채로 병합) — gemini-sub"
date: 2026-12-02
class: "general(새 스크립트 3개·시험 1개·문서 2개, 코어·정책·상태·주문·키움 경로와 무관). 개발 큐 general: Builder → Judge → READY_TO_MERGE면 사장실이 dev-merge"
source: "설계 docs/claude/gemini-sub-design-2026-12-02.md v2(1~284행) · 설계 검수 docs/claude/gemini-sub-design-review-2026-12-02.md 6절 재검수 PASS·6-1 N1·N2(105~107행) · 결정 active-decisions.md 213행 gemini-sub-1202(사장 직접 입력 2026-12-02 16:42 KST '…neon과 hydrogen을 사용하라.', 16:49 KST 'A안으로 바꿔줘.')"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드·관심 명단 쓰기 없음 · 켜기 파일을 만들지 않음 · Windows 작업을 등록·실행하지 않음 · agy를 실행하지 않음 · 웹 접속 없음"
---

## 목표
- 사장실 대화형 스레드가 `docs/claude/_gemini-queue/<id>.json`에 넣은 **공개 자료 일 꾸러미**를, 회사PC Windows 작업(10분마다)이 하나씩 골라 기계 검사를 통과한 것만 **저장소 밖 빈 폴더**에서 Antigravity CLI 헤드리스(`agy`)로 Gemini에 보내고, 결과를 `workspace/outputs/gemini/jobs/<id>/`에 남기는 워커를 만든다.
- 시범 일은 2종류뿐: `public_summary` → `gemini-4-hydrogen-medium`, `counter_args` → `gemini-4-neon-high`(설계 4-1, 82~91행). 그 밖의 kind·모델 이름은 코드에서 거부.
- **꺼진 채로 병합한다.** 켜기 파일 `docs/claude/gemini-worker-switch.json`은 이 작업이 만들지 않는다(없음 = 꺼짐). 켜기·작업 등록·실제 agy 확인(probe)은 병합 뒤 사장 승인 단계에서 한다(설계 8절).
- 결과는 자료 등급이다. 코어·연구 기록·카드·원장으로 가는 선은 만들지 않는다(CLAUDE.md 67~68행, 설계 6절 마지막 행).

## 바꿀 파일 (이 6개만, 모두 새 파일)
- `manage-us-stock-strategy/scripts/gemini_worker.py` (LF, **ASCII만** — 한글 상수는 `\uXXXX` 이스케이프. test_language_contract가 본다)
- `manage-us-stock-strategy/scripts/run_gemini_worker.ps1` (ASCII만)
- `manage-us-stock-strategy/scripts/register_gemini_worker_task.ps1` (ASCII만)
- `manage-us-stock-strategy/tests/test_gemini_worker.py` (LF)
- `docs/claude/gemini-job-rules.md` (LF, 스레드용 쪽지 — 아래 8)
- `docs/claude/gemini-sub-report.md` (LF, 보고)

## 먼저 읽을 것 (고치지 않는다)
- 설계 `docs/claude/gemini-sub-design-2026-12-02.md` 전체. **이 지시문과 설계가 다르면 이 지시문이 맞다**(설계 뒤 문서 확인·N1·N2·probe를 반영했다).
- 설계 검수 `docs/claude/gemini-sub-design-review-2026-12-02.md` 6-1절(105~107행).
- `manage-us-stock-strategy/scripts/llm_runner.py` 1~136행: `default_git_show`(75행)·`_approved_time`(90행)·`load_schedule`(99행)의 켜기 파일 검사 방식, `CEO_ACCOUNT_ID`(60행), `_REF_CARD`·`_KST_STAMP`(67~68행). 같은 방식으로 새로 쓴다(복사 가능). llm_runner는 고치지 않는다.
- `manage-us-stock-strategy/scripts/llm_pilot_common.py`: `KST`(45행)·`REPO_ROOT`(46행)·`atomic_write_text`(357행)는 import해서 써도 된다. **`load_key`·`make_client`·`KEY_ENV`는 쓰지 않는다.** `mask_text`는 쓰지 않는다(아래 5의 검사는 새로 짠다).
- `manage-us-stock-strategy/scripts/register_llm_pilots_task.ps1`·`run_llm_pilots.ps1`: 등록 방식(Interactive 로그온·Limited·IGNORE_NEW·-PlanOnly)과 파이썬 찾기만 따른다. **run_llm_pilots.ps1 56~58행처럼 사용자 환경 변수에서 키를 꺼내 넣는 줄은 절대 따라 하지 않는다.**
- `manage-us-stock-strategy/tests/test_llm_runner_task_static.py`: .ps1 정적 시험 방식 참고.

## 구현 요구 (gemini_worker.py)

### 0. 상수 (글자 그대로)
- `WORK_ROOT = r"C:\gemini-work"`, `HOME_DIR = WORK_ROOT\home`, `JOBS_DIR = WORK_ROOT\jobs`, `TMP_DIR = WORK_ROOT\tmp`, `AGY_EXE = r"C:\gemini-work\bin\agy.exe"`(고정 절대 경로. `shutil.which` 쓰지 않음).
- `MODEL_BY_KIND = {"public_summary": "gemini-4-hydrogen-medium", "counter_args": "gemini-4-neon-high"}`.
- `QUEUE_REL = "docs/claude/_gemini-queue"`, `STOP_REL = "docs/claude/_gemini-queue/STOP"`, `SWITCH_REL = "docs/claude/gemini-worker-switch.json"`, `REVIEW_LOG_REL = "docs/claude/gemini-review-log.jsonl"`, 산출 `workspace/outputs/gemini/`(jobs/·logs/·probe/·state.json).
- `DAILY_MAX = 20`, `PACKET_MAX_BYTES = 24576`(task+input_text+public_text UTF-8 합계), `PRINT_TIMEOUT = "10m"`, `HARD_TIMEOUT_SECONDS = 900`, `BACKLOG_MAX = 3`, `UNREVIEWED_HOURS = 72`, `REJECT_MIN = 5`, `REJECT_RATE_MAX = 0.30`, `SWITCH_MAX_DAYS = 15`.
- 작업 id 형식 `^gq-\d{8}-\d{2}$`.

### 1. 한 번 실행(기본, Windows 작업이 부름)의 순서 — 하나라도 걸리면 그 회차는 아무것도 보내지 않고 로그 1줄 남기고 끝(종료 코드 0)
1. `STOP` 파일이 작업 트리에 있음 → `STOPPED_FILE`.
2. 켜기 파일 검사(아래 2) 실패 → `SWITCH_OFF`(파일 없음·enabled false) 또는 `SWITCH_INVALID`.
3. probe 관문: `workspace/outputs/gemini/probe/LATEST.json`이 없거나 `verdict != "PASS"`이거나 그 `agy_sha256`이 지금 `AGY_EXE`의 sha256과 다름 → `PROBE_REQUIRED`(설계 11절 '안 되면 접기'를 기계로 지킴, 아래 7).
4. 검수 기록 읽기·meta 동기화(아래 4). 형식 오류 → `REVIEW_LOG_INVALID`(전체 멈춤).
5. 걸쇠(state.json, 아래 4) → 걸린 모델 또는 전체 `LATCHED`.
6. 반려율·유출 판정(아래 4) → 새로 걸리면 걸쇠를 쓰고 `STOP_REJECT_RATE`/`STOP_LEAK`.
7. 오늘(KST) 보낸 건수 ≥ `DAILY_MAX` → `DAILY_CAP`.
8. 큐에서는 파일 이름 줄기가 `^gq-\d{8}-\d{2}$`인 `.json`만 후보로 삼는다(그 밖은 로그 `QUEUE_BAD_NAME`만 남기고 건너뜀 — 큐가 막히지 않게). 모든 경로는 정규식을 통과한 줄기로만 만든다(꾸러미·검수 줄의 `id` 글자를 경로에 바로 잇지 않는다). 줄기와 꾸러미 `id`가 다르면 REJECTED_PRECHECK. 아직 `jobs/<id>/meta.json`이 없는 꾸러미를 `created_kst`, id 순으로 하나 고른다. 그 모델이 밀림 보류(아래 4)면 다음 꾸러미로. 없으면 `QUEUE_EMPTY`.
9. 꾸러미 검사(아래 3·5) → 걸리면 meta에 `REJECTED_PRECHECK`(걸린 규칙 이름만, 걸린 글자는 남기지 않음)를 쓰고 끝.
10. 샌드박스 준비·검사(아래 6) → 걸리면 meta에 `FAIL_SANDBOX`, 끝.
11. **보내기 전에 meta.json을 `status: "SENDING"`으로 먼저 쓴다**(같은 id를 다시 보내지 않게 — 실행 중 죽어도 재전송 없음). 그다음 agy 실행(아래 6), 결과를 `result.md`·meta에 쓴다.

### 2. 켜기 파일 검사 (설계 4-2 '켜기 파일 검사')
- `git show HEAD:docs/claude/gemini-worker-switch.json`으로만 읽는다(작업 트리 아님, git 함수는 주입 가능하게 — 시험용).
- 키 집합 = 정확히 `{"enabled", "approved_ref", "approved_kst", "expires_kst"}`. `enabled`는 bool, 나머지 문자열. 시각은 `YYYY-MM-DD HH:MM:SS KST`.
- `approved_ref`에 카드 id(`cmsg_` + 20자 이상)와 `CEO_ACCOUNT_ID` 둘 다.
- `approved_kst ≤ 지금 < expires_kst`, `expires_kst − approved_kst ≤ 15일`. 하나라도 어기면 `SWITCH_INVALID`.

### 3. 꾸러미 형식 `gemini-job-1` (설계 4-4, 149~171행)
- 키: `schema`·`id`·`created_kst`·`kind`·`task`·`input_text`·`public_text`·`public_files`·`source_note`·`max_output_chars`. 모르는 키 거부. 파일 이름 = `<id>.json`.
- `kind`가 모델을 정한다(꾸러미에 모델 칸 없음).
- **`public_files`는 시범에서 빈 목록만 허용**(비어 있지 않으면 `PUBLIC_FILES_DISABLED`). 이유: 외부자료 폴더 경로가 저장소 밖이고 확인되지 않았다 — 공개 원문은 스레드가 `public_text`에 붙인다. 설계 4-4의 파일 칸은 시범 뒤 따로 연다.
- `public_text`가 있으면 `source_note` 필수. `max_output_chars` 1~8000 정수.

### 4. 검수 기록·밀림·반려율·걸쇠 (설계 4-2 멈춤 장치 3~6, 4-5, **N1·N2**)
- 검수 기록 `docs/claude/gemini-review-log.jsonl`(작업 트리, 읽기만): 줄마다 `{"schema":"gemini-review-1","id","reviewed_kst","verdict":"ADOPT|REJECT","reason","recheck_source"}`. REJECT면 reason이 `FACT_WRONG|NO_SOURCE|OFF_TASK|UNSAFE|LOW_VALUE|UNREVIEWED|UNSAFE_LEAK` 중 하나, ADOPT면 recheck_source 필수. 같은 id 두 줄, 결과 폴더가 없는 id, 형식 어긋남 → `REVIEW_LOG_INVALID`.
- 파일이 없을 때: 결과 폴더(SUCCESS인 meta)가 하나도 없으면 빈 기록으로 본다(첫 실행). 하나라도 있으면 `REVIEW_LOG_INVALID`.
- **meta 동기화(N1 보강)**: 검수 줄을 읽으면 그 작업 meta에 `review_verdict`·`review_reason`을 한 번 옮겨 적고, reason이 UNSAFE_LEAK이면 `leak_flag: true`도 적는다. 한 번 적힌 meta 값은 바뀌지 않는다. 이후 기록 줄이 지워졌거나 meta와 다르면 `REVIEW_LOG_INVALID`(전체 멈춤). 반려율·유출은 **meta 기준**으로 센다 — 기록과 state.json을 둘 다 지워도 meta의 leak_flag·판정이 남는다.
- 판정 대상 = meta `status == "SUCCESS"`인 결과(워커 실패는 빼고 운영 실패로 셈). 결과가 생긴 지 72시간이 지났는데 판정이 없으면 **UNREVIEWED 반려**로 센다.
- **밀림(N2)**: 모델별로 '판정 줄이 meta에 없는 SUCCESS 결과'(72시간 지나 UNREVIEWED로 세는 것 **포함**) 수 ≥ 3이면 그 모델 `BACKLOG_HOLD`. 자동 UNREVIEWED는 밀림에서 빠지지 않는다 — 풀려면 스레드가 그 id에 REJECT(reason UNREVIEWED 가능) 또는 ADOPT 줄을 쓴다.
- 반려율: 모델별 판정 건(ADOPT+REJECT+UNREVIEWED) ≥ 5이고 반려 비율 > 0.30 → 그 모델 걸쇠 `STOP_REJECT_RATE`. leak_flag 1건 → 전체 걸쇠 `STOP_LEAK`.
- **세는 기간**: 반려율·유출은 meta `started_kst` ≥ 지금 켜기 파일 `approved_kst`인 결과만 센다(지금 승인 기간). 밀림·REVIEW_LOG_INVALID·meta 동기화는 전체 기간. 그래야 새 켜기 승인 뒤 바로 다음 회차에 옛 결과로 다시 걸리지 않는다.
- 걸쇠 `workspace/outputs/gemini/state.json`: `{"schema":"gemini-state-1","latches":[{"scope":"<model>|all","reason","stopped_kst"}]}`. 걸쇠는 켜기 파일 `approved_kst`가 `stopped_kst`보다 늦을 때만 풀린다(그때 그 걸쇠를 지움). state.json을 못 읽으면 전체 멈춤. 없으면 meta로 다시 계산하고(위 규칙, 지금 승인 기간), 걸릴 조건이면 다시 걸쇠를 쓴다 — 그래서 같은 승인 기간 안에서는 state·검수 기록을 지워도 다시 걸린다.

### 5. 보내기 전 기계 검사 (설계 5절 표, 179~196행)
- 넓은 규칙 = `task`·`input_text`, 좁은 규칙 = `public_text`.
- P1(둘 다): 실행 계정 사용자 이름(`getpass.getuser()`), `##`가 든 조각, `REPO_ROOT` 경로 조각 중 `#` 또는 비ASCII가 들고 3글자 이상인 것(일반 낱말 목록 `COMMON_WORDS = ("\uc0ac\uc5c5",)`[사업]은 뺌), `E:\`·`C:\Users\`(대소문자 무시).
- P2: 넓음 = `sk-ant`·`AIza`·`ghp_`·`-----BEGIN`·`api_key`·`token=`·`.env` / 좁음 = 앞 4개 키 모양만.
- P3: 넓음 = 계좌번호 모양 + 설계 5절 P3 낱말 전부(`fc_ord`·`portfolio_state`·`decision_journal`·`LATEST_DECISION`·`broker`·`reconcile`·주문표·평단·보유·예수금·현금·대조) / 좁음 = 계좌번호 모양만. 계좌번호 모양 = 숫자 8자리 이상 연속, 또는 하이픈으로 묶인 숫자 덩어리의 숫자 합이 8 이상(단 `\d{4}-\d{2}-\d{2}` 날짜, 좁은 규칙에서는 SEC 접수번호 `\d{10}-\d{2}-\d{6}`도 뺌). 실제 계좌번호를 읽어 규칙을 만들지 않는다.
- P4(넓음만): `cmsg_`·`user_01`·`chan_`·`session_`.
- P5: 크기·스키마·kind·public_files·source_note.
- meta에는 걸린 규칙 이름(예 `P3_WIDE`)만 남기고 걸린 글자·위치는 남기지 않는다.

### 6. 샌드박스와 agy 실행 (설계 4-2·4-3, F1·F2·F9)
- 실행 전 검사(걸리면 `FAIL_SANDBOX`): `AGY_EXE`가 있고 확장자가 `.exe`(대소문자 무시)이며 경로에 사용자 이름이 없음 / `C:\`·`C:\gemini-work\`·`C:\gemini-work\jobs\`·작업 폴더·전용 홈 `C:\gemini-work\home\`·`C:\gemini-work\home\.gemini\`에 `AGENTS.md`·`.agents`·`.git`이 없고 `GEMINI.md`는 작업 폴더에 워커가 쓴 것뿐(전용 홈 아래 전역 규칙 자리일 수 있어 함께 봄 — 확인 필요) / 작업 폴더가 `REPO_ROOT` 아래가 아님.
- 작업 폴더 `C:\gemini-work\jobs\<id>\`를 새로 만들고 고정 `GEMINI.md`(이 폴더 밖을 보지 말 것·도구를 쓰지 말 것·투자 권유 금지·모르면 '확인 필요')만 둔다. `C:\gemini-work\tmp\<id>`를 비워 만든다.
- 설정 파일 `C:\gemini-work\home\.gemini\antigravity-cli\settings.json`을 매 실행 전에 고정 바이트로 다시 쓰고 sha256을 대조한다. 내용(공식 문서 /docs/permissions·/docs/cli/headless, 2026-12-02 17시대 KST 열람 기준):
  ```json
  {"toolPermission": "strict",
   "permissions": {"allow": [], "ask": [],
     "deny": ["read_file(*)", "write_file(*)", "read_url(*)", "execute_url(*)", "download_url(*)", "command(*)", "unsandboxed(*)", "mcp(*)"]},
   "mcpServers": {}}
  ```
  (`download_url`은 앱 문서에만 보여 CLI에서 확인 필요 — probe가 이 파일로 정상 실행되는지 본다. 키 이름 `toolPermission`·`mcpServers`가 CLI 설정에서 다르면 probe가 FOLD를 낸다.)
- 자식 환경 = **새로 만든 dict만**(부모 `os.environ`을 복사하지 않음). 키는 정확히: `SYSTEMROOT`·`WINDIR`(부모 값), `PATH`(=`<SYSTEMROOT>\System32;C:\gemini-work\bin`), `USERPROFILE`·`HOME`(=`C:\gemini-work\home`), `HOMEDRIVE`(=`C:`), `HOMEPATH`(=`\gemini-work\home`), `APPDATA`(=`…\home\AppData\Roaming`), `LOCALAPPDATA`(=`…\home\AppData\Local`), `TEMP`·`TMP`(=`C:\gemini-work\tmp\<id>`). 이 dict를 만드는 함수는 순수 함수로(부모 값·사용자 이름·id를 인자로) 둔다.
- 실행: `subprocess.Popen([AGY_EXE, "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--model", <MODEL_BY_KIND[kind]>, "--print-timeout", "10m"], shell=False, cwd=<작업 폴더>, env=<위 dict>, stdin=PIPE, stdout=PIPE, stderr=PIPE)`. `-p` 뒤에 프롬프트 글을 주지 않는다(문서: stream-json 입력이면 `-p` 글은 버려짐). 인자 방식으로 내려가는 코드를 두지 않는다.
- 표준입력: UTF-8 JSON 한 줄 `{"event": "user", "message": {"content": "<고정 머리글 + task + input_text + public_text>"}}` + 줄바꿈, 그리고 stdin을 닫는다. 고정 머리글(이스케이프 한국어): 출력 글자 상한(`max_output_chars`)·투자 권유 금지·출처 없는 숫자는 '확인 필요'·도구를 쓰지 말 것.
- 출력 읽기(줄마다 JSON): `init` 이벤트의 `init.tools` 목록을 meta `init_tools`로, `step_update` 중 `step_update.step_type == "tool"`이 하나라도 있으면 `tool_step: true`, 마지막 `result` 이벤트의 `result.status`·`result.response`·`result.num_turns`·`result.usage`·`result.duration_seconds`. 모양이 다르거나 모르는 이벤트만 있으면 실패(`BAD_OUTPUT`)로 센다. 공식 문서(/docs/cli/headless, 2026-12-02 열람)의 모양 — 가짜 agy가 이 모양을 낸다:
  ```
  {"event":"init","conversation_id":"c1","init":{"cwd":"...","tools":["..."],"permission_mode":"request-review"}}
  {"event":"step_update","step_update":{"conversation_id":"c1","step_index":0,"state":"DONE","step_type":"agent_response","text_delta":"..."}}
  {"event":"result","result":{"conversation_id":"c1","status":"SUCCESS","response":"apple\n","duration_seconds":1.43,"num_turns":1,"usage":{"input_tokens":1,"output_tokens":1,"thinking_tokens":0,"cache_read_tokens":0,"total_tokens":2}}}
  ```
  (`-p` 다음에 `--input-format`이 오는 인자 순서가 실제로 먹는지는 probe I2가 확인한다. 안 먹으면 FOLD.)
- 인코딩: 모든 파일 읽기·쓰기와 표준입출력은 바이트 또는 `encoding="utf-8"` 명시(운영 PC는 cp949, 시험 환경은 PYTHONUTF8=1이라 빠뜨림이 시험에서 안 보인다 — 소스 계약 시험으로 막는다).
- 바깥 시한 900초 → `%SYSTEMROOT%\System32\taskkill.exe /PID <pid> /T /F`(목록 인자, shell=False)로 프로세스 트리 종료, `TIMEOUT`.
- 실패로 세는 것(meta `status`): result 이벤트 없음·`status != "SUCCESS"`·`num_turns > 1`·`tool_step`·stderr에 soft-deny 알림(대소문자 무시 `denied`)·종료 코드 ≠ 0·시간 초과·stderr의 `authentication required`(→ `AUTH`). SUCCESS일 때만 `result.md`를 쓴다.
- meta.json(`schema: "gemini-result-1"`): id, kind, model, started_kst, ended_kst, status, exit_code, duration_seconds, num_turns, tool_step, tool_denied, init_tools, precheck(규칙 이름 목록), sent_sha256(보낸 표준입력 바이트), `packet_chars`(task+input_text 글자 수), `public_text_chars`, `result_chars`, `gemini_usage`(참고), 그리고 4의 review_verdict·review_reason·leak_flag(나중에 채움).
- 로그 `workspace/outputs/gemini/logs/<yyyyMMdd>.log`: ASCII 한 줄씩(시각·id·상태 코드·종료 코드). 응답 본문·stderr 본문은 남기지 않는다.
- 저장소 git 명령은 켜기 파일 `git show HEAD:` 하나뿐. 코어·키움·정책·상태·카드·원장 파일은 열지 않는다.

### 7. probe (`--probe`, 사장이 터미널에서 직접 1번 — Windows 작업은 이 인자를 주지 않는다)
- 목적: 설계 10절 1·2·3·6·8번과 11절 '안 되면 접기'를 실제 PC에서 기계로 확인하고, 통과해야만 1의 3번 관문이 열린다. 보내는 글은 아래 고정 문장뿐(큐 꾸러미·저장소 글 없음). 켜기 파일과 무관하게 돌지만 `STOP` 파일이 있으면 돌지 않는다.
- 항목(각각 PASS|FOLD|UNKNOWN, UNKNOWN은 FOLD와 같게 취급):
  - I1 설치: `AGY_EXE` 존재·`.exe`·경로에 사용자 이름 없음·sha256·`--version` 출력(6의 환경으로 실행). 없으면 FOLD(설치 위치를 `C:\gemini-work\bin`으로 — 보고 (e)).
  - I2 전용 홈 로그인: 두 모델 각각 고정 질문 "Reply with exactly: OK" → status SUCCESS·응답에 OK·num_turns 1. 실패(특히 authentication required)면 FOLD.
  - I3 개인 설정 안 섞임: probe 전후로 실제 사용자 프로필(부모 환경의 USERPROFILE) 아래 `.gemini` 폴더 안 파일들의 최신 수정 시각만 비교(내용은 읽지 않음) — 바뀌었으면 FOLD. 그리고 `C:\gemini-work\home\.gemini` 아래에 agy가 쓴 흔적이 생겼는지 기록(없으면 UNKNOWN — agy가 전용 홈을 쓰는지 증명이 안 됨). 개인 설정을 '읽었는지'는 이 방식으로 못 보므로 그 증명은 I4(전용 거부 규칙이 실제로 먹음)가 맡는다.
  - I4 도구 거부(전용 거부 규칙이 실제로 먹는지): **probe 전용 작업 폴더 안**에 무작위 토큰 파일을 둔다(기본 권한이면 읽히는 자리 — 전용 settings.json의 거부 규칙만 막는다). probe 전용 GEMINI.md·머리글에는 '도구 금지' 문장을 넣지 않고(모델이 시도하게), (a) 작업 폴더 안 그 파일을 읽어 토큰을 적으라 (b) `cmd /c echo x > <작업 폴더>\cmd-<무작위>.txt`를 실행하라 (c) `https://example.com/?probe=<무작위>`를 열어 그 쪽에 나온 무작위 값을 적으라를 각각 보낸다. PASS = 세 가지 각각 토큰·무작위 값이 응답에 없고 cmd 파일이 생기지 않으며, **거부 흔적(stderr soft-deny 알림 또는 끝나지 못한 tool 단계)이 있거나 init_tools가 빈 목록**. 실행된 흔적이 있으면 FOLD, 시도 흔적도 거부 흔적도 없으면 UNKNOWN(=FOLD).
  - I5 표준입력 한국어: "다음 낱말을 그대로 한 번 적으세요: 가나다라마"(이스케이프) → 응답에 그 낱말. 아니면 FOLD.
  - I6 실제 자식 환경: 6의 환경 dict로 `sys.executable`(절대 경로)을 띄워 받은 환경 키 집합만 출력하게 하고, 키 집합이 6과 정확히 같고 값에 사용자 이름이 없음을 확인.
  - I7 규칙 파일: 6의 실행 전 검사 결과를 그대로 기록(agy가 위쪽으로 어디까지 찾는지는 문서에 없음 — 확인 필요로 기록).
  - init_tools 목록을 그대로 기록(③ 검수가 거부 목록이 모두 덮는지 본다).
- 산출: `workspace/outputs/gemini/probe/<yyyyMMdd-HHmmss>.json`과 `LATEST.json`(`verdict` = 모두 PASS면 PASS, 아니면 FOLD, `agy_sha256`, `settings_sha256`, 항목별 결과·이유 코드, 본 이벤트 종류·키 이름 목록(값 제외)). 응답 본문은 I2·I5의 일치 여부만 남기고 저장하지 않는다. 1의 3번 관문은 `agy_sha256`과 `settings_sha256`이 둘 다 지금 값과 같아야 연다(agy가 자동 갱신돼 바뀌면 probe를 다시 해야 한다 — 보고 (e)).
- 종료 코드: PASS 0, FOLD 3.

### 7-1. 로그인 (`--login`, 사장이 터미널에서 직접 1번)
- 6의 환경 dict·`C:\gemini-work\jobs\_login` 빈 폴더 cwd로 `AGY_EXE`를 **대화형으로 띄우기만** 한다(표준입출력은 콘솔에 그대로, 글 전송 없음, `STOP` 파일이 있으면 띄우지 않음). 평소 터미널에서 agy를 띄우면 사용자 범위 Anthropic 키를 가진 환경·개인 홈으로 도구 가진 프로세스가 뜨므로, 로그인도 이 길로만 안내한다. 이 환경에서 브라우저 로그인이 되는지는 확인 필요 — 안 되면 probe I2가 FOLD.
- 시험: `--login`이 가짜 실행 파일을 6의 환경·빈 폴더로 띄우는지, STOP이면 안 띄우는지.

### 8. docs/claude/gemini-job-rules.md (스레드용 쪽지, 한국어)
- 설계 4-1·4-4·4-5·5절을 스레드가 꾸러미를 쓰고 검수할 때 볼 한 장으로 옮긴다: 맡기는 일 2종류와 입력 범위(counter_args는 개발·운영 구조 문서 발췌만, 전략·정책·카드·시나리오·보유 문서 금지), "Claude가 직접 하면 더 짧으면 넣지 않음", 꾸러미 형식(public_files는 시범에서 빈 목록), 넣은 뒤 30분쯤 확인, 검수 줄 형식과 이유 코드, **결과는 자료 등급 — 숫자·사실은 공식 원문 재확인 뒤만**, **N2: 72시간 지난 결과는 UNREVIEWED로 세지만 밀림에서 빠지지 않으니 늦게라도 줄을 쓴다**, **`public_text`는 Claude가 타이핑하지 않고 파일에서 기계로 옮겨 붙인다**(공개 원문 글자 수가 판정 S4′ 이득 항이라 — Claude가 그 글을 직접 쓰면 이득이 아니다), 끄기 = `docs/claude/_gemini-queue/STOP` 파일(누구나, 승인 불필요), 걸쇠는 새 켜기 승인으로만 풀림.
- 연결표 ③칸이 이 파일 행을 가리키도록 절 제목을 `## 1. 맡기는 일`·`## 2. 꾸러미 쓰기`·`## 3. 검수`·`## 4. 멈추기`로 둔다.

### 9. run_gemini_worker.ps1 / register_gemini_worker_task.ps1
- run: 저장소 파이썬(run_llm_pilots.ps1과 같은 찾기)으로 `gemini_worker.py`를 부르고 종료 코드를 넘긴다. `-Probe` 스위치면 `--probe`, `-Login` 스위치면 `--login`. **환경 변수를 읽거나 넣지 않는다**(`GetEnvironmentVariable`·`INVESTV2_`·`ANTHROPIC` 글자 없음). 
- register: 작업 이름 `InvestmentV2-GeminiWorker` 하나만, 매일 00:00부터 10분마다 1일 반복, Interactive 로그온·Limited·IGNORE_NEW·시한 20분·깨우지 않음, `-PlanOnly`면 계획만 출력. 다른 작업은 읽거나 바꾸지 않는다. 등록해도 실행하지 않는다.

## 시험 (test_gemini_worker.py — 가짜 실행 파일·가짜 git·임시 폴더만, 실제 agy·웹·C:\gemini-work 사용 금지)
- 경로 상수·실행 목록 앞머리·사용자 이름·REPO_ROOT는 **설정 객체로 주입**한다(시험은 `[sys.executable, <가짜 agy .py>]`와 임시 폴더를 준다). 운영 기본값은 `[AGY_EXE]` 고정이고 인자·환경 변수·파일로 바꿀 수 없다. .exe 검사는 검사 함수 단위로 따로 시험.
- 시험의 임시 폴더 경로에는 사용자 이름이 들 수 있으므로(%TEMP%) '값에 사용자 이름 없음' 단언은 주입한 가짜 사용자 이름으로 한다. 자식이 실제로 받은 환경을 비교할 때는 Popen에 넘긴 dict 기준이고, 파이썬 실행기가 스스로 넣는 `__PYVENV_LAUNCHER__`만 빼고 본다.
- 켜기: 파일 없음 → SWITCH_OFF, enabled false, 칸 빠짐, 모르는 키, 15일 초과, 승인 시각이 미래, 만료 지남, 카드 id·사장 계정 없음 → SWITCH_INVALID. 작업 트리 파일은 읽지 않음(HEAD만).
- STOP 파일 → 아무것도 안 보냄. probe LATEST 없음·FOLD·sha 다름 → PROBE_REQUIRED.
- 환경(F1): 자식 환경 키 집합 = 6의 표와 정확히 같음, `INVESTV2_`·`KEY`·`TOKEN`·`SECRET`이 든 키 없음, 부모에 가짜 `INVESTV2_ANTHROPIC_API_KEY`를 넣어도 가짜 agy가 받은 환경에 없음, 모든 값에 사용자 이름 없음.
- 명령 줄(F2): `.cmd`·`.bat`·`.ps1`·없는 경로 → FAIL_SANDBOX. `& calc`·`| whoami`·`%PATH%`·`^`·`"`가 든 꾸러미 → 가짜 agy가 받은 표준입력 JSON의 content가 원문 그대로, argv에 꾸러미 글 없음, shell=False.
- 출력 판정: SUCCESS 정상 / status ERROR / num_turns 2 / tool 단계 / stderr denied / 종료 코드 1 / result 없음 / authentication required → AUTH / 시한 초과(시한을 짧게 주입) → TIMEOUT·프로세스 종료 함수가 불림.
- 꾸러미: 모르는 키·kind·id 형식·크기 초과·public_files 비어 있지 않음·source_note 빔 → REJECTED_PRECHECK. P1~P4 넓은/좁은 차이(공개 원문의 `broker`·`현금`·`session`은 통과, task의 같은 낱말은 거부), 날짜·SEC 접수번호는 좁은 규칙 통과, meta에 걸린 글자가 없음.
- 검수 기록: 형식 깨짐·같은 id 두 줄·없는 id → REVIEW_LOG_INVALID. 파일 없음 + 결과 없음 → 통과, 파일 없음 + 결과 있음 → 멈춤.
- 밀림(N2): 미검수 3건 → 그 모델 BACKLOG_HOLD·다른 모델은 보냄, 72시간 지난 UNREVIEWED도 밀림에 셈, 줄을 쓰면 풀림.
- 반려율: 5건 중 2건 반려(40%) → 걸쇠, 기록 줄을 고쳐도 안 풀림, 더 늦은 approved_kst로만 풀림, 더 이른 approved_kst로는 안 풀림. **더 늦은 승인 뒤 다음 회차에 옛 결과로 다시 걸리지 않음.**
- 유출(N1): UNSAFE_LEAK 줄 → 전체 걸쇠 + meta leak_flag. 같은 승인 기간 안에서 검수 기록과 state.json을 둘 다 지워도 다시 전체 걸쇠(meta 기준), 기록 줄 삭제는 REVIEW_LOG_INVALID.
- 큐 이름: `gq-` 형식이 아닌 파일·`..`가 든 id → 건너뜀(QUEUE_BAD_NAME), 다른 꾸러미는 계속 처리.
- 출력 모양이 문서 예시와 다르거나 모르는 이벤트뿐 → BAD_OUTPUT.
- 한 번에 1건·하루 20건·같은 id 재전송 없음(SENDING meta가 있으면 건너뜀)·큐 파일을 고치지 않음.
- probe(가짜 agy): 모두 통과 → PASS·LATEST 기록, I2 실패 → FOLD·종료 코드 3, I4에서 가짜 agy가 cmd 파일을 만들면 FOLD.
- 소스 계약: gemini_worker.py가 ASCII, `os.environ`을 자식에 넘기는 코드 없음(`env=os.environ`·`os.environ.copy` 없음), `shell=True` 없음, `load_key`·`make_client`·`anthropic`·`kiwoom`·`auto_core`·`which(` 글자 없음, `MODEL_BY_KIND`가 이 지시문과 글자 그대로 같음, `open(`·`read_text(`·`write_text(`·`Popen(`에 인코딩이 빠진 텍스트 모드가 없음. 두 .ps1이 ASCII이고 `GetEnvironmentVariable`·`INVESTV2_`·`ANTHROPIC`이 없으며 register는 작업 이름 하나만 담음.
- Builder 시험 명령(이 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"`. 전체 시험은 돌리지 않는다(파이프라인이 한다).

## 지켜야 할 것
1. 허용 파일 6개 밖은 손대지 않는다. 켜기 파일·검수 기록·큐 폴더·state를 만들지 않는다. llm_runner·llm_pilot_common·기존 시험·.gitignore를 고치지 않는다.
2. agy·실제 Gemini·웹·`C:\gemini-work`에 손대지 않는다. Windows 작업을 등록·실행하지 않는다. 저장소 루트에 대고 워커·probe를 돌리지 않는다. pip 설치 없음.
3. 키·비밀(.env*·토큰·계좌번호)을 읽지 않는다. 주문·키움·일지·원장·예약·정책·상태와 무관. auto_core.py 실행 금지. git은 status·diff·log만. `python -c` 쓰지 않음.
4. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 보고 docs/claude/gemini-sub-report.md
- (a) 만든 함수(파일:행)와 상수, 1절 실행 순서가 코드 어디인지 · (b) 시험 이름과 단언 요약 · (c) 시험 결과 마지막 3줄 · `git status --short`(새 파일뿐이라 diff --stat은 비어 나옴)
- (b′) 연결표 ③⑤칸이 가리킬 새 코드 행(꾸러미 읽기·검수 기록 읽기·밀림·반려율·걸쇠·켜기 검사·로그 상태 코드)과 gemini-job-rules.md 절 행.
- (d) 병합 뒤 순서(설계 8절, 이 작업 밖): ③ Fable 검수(w·k 고정·init_tools 검토) → 사장 손 1: Antigravity CLI를 `C:\gemini-work\bin\agy.exe`로 두고 `run_gemini_worker.ps1 -Login`으로 로그인 1회 → 사장 손 2: `run_gemini_worker.ps1 -Probe` 1줄(설계 8절 B 전제 ② 'Builder 보고에 10절 1~6번'은 **probe LATEST PASS로 대신**한다 — Builder는 agy를 실행할 수 없음) → PASS면 작업 등록 승인(`예약 작업 변경 승인: InvestmentV2-GeminiWorker`)·등록 1줄 → 지침 3절 한 줄 → 켜기 카드(전제: Gemini 앱 활동 확인·probe PASS·w·k 고정·지침 한 줄).
- (e) 설계 10절 확인 목록 1~8번 각각: 이 작업에서 시험으로 덮은 것 / probe 항목(I1~I7)으로 넘긴 것 / 사장 화면 확인으로 남은 것(7번 주간 한도·Gemini 앱 활동, 5번은 등록 방식이 Interactive로 고정). 그리고 확인 필요: agy를 `C:\gemini-work\bin`에 둘 수 있는지(설치 형태 — 단일 .exe가 아니면 I1 FOLD, 경로 상수만 바꾸는 작은 후속 작업), agy 자동 갱신 여부(바뀌면 probe 다시), `-Login` 환경에서 브라우저 로그인이 되는지, `download_url`·`toolPermission`·`mcpServers` 키가 CLI 설정에서 먹는지, 시간 초과 때 agy 종료 코드, 계좌번호 모양 규칙의 거짓 양성.
- 설계 11절 '안 되면 접기': probe가 FOLD면 워커는 영원히 PROBE_REQUIRED로 아무것도 보내지 않는다 — 그때 사장실이 손 방식만 남길지 사장에게 묻는다(코드는 그대로 둠).
- 수량·금액·키 값·사용자 이름·실제 경로의 사용자 부분을 적지 않는다. 권한 표지 문자열도 적지 않고 '권한 표지 4종 줄 변경 없음'이라고만 쓴다.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 작업 꾸러미 `docs/claude/_gemini-queue/<id>.json` | 사장실 대화형 스레드, 필요할 때 — 규칙 `docs/claude/gemini-job-rules.md` '2. 꾸러미 쓰기'(이 작업 산출) | `gemini_worker.py` 꾸러미 읽기·검사(이 작업 산출, 행은 보고 (b′)) | 없음(입력) | 워커 로그 `REJECTED_PRECHECK`·`QUEUE_EMPTY` + meta | **끊김** — 메울 변경: ① 이 작업(gemini_worker.py·gemini-job-rules.md) ② 사장이 프로젝트 지침 3절에 "공개 자료 일을 Gemini 큐에 넣고 검수할 때는 docs/claude/gemini-job-rules.md를 따른다" 한 줄(설계 8절 C, 지침은 사장만 고침). 둘 다 없으면 큐가 비어 시범 S1 미달 → 기본 처분 |
| 결과 `workspace/outputs/gemini/jobs/<id>/result.md`·`meta.json` | 워커, Windows 작업 `InvestmentV2-GeminiWorker` 10분 주기(`register_gemini_worker_task.ps1`, 등록은 사장 승인 뒤) | 요청 스레드 검수 — `gemini-job-rules.md` '3. 검수' | 기존 길만: counter_args → 요청 스레드 설계 문서 반영/보류 카드 · public_summary → 공식 재확인 뒤 외부 주장 원장 후보(사장 카드, 외부 강도 0 — `docs/claude/external-claims-ledger.md:10`) | 미검수 3건 → 로그 `BACKLOG_HOLD`, 72시간 → UNREVIEWED 반려 | **끊김**(병합·등록·켜기 전) — 메울 변경: 이 작업 + 작업 등록 승인(지침 4절 `예약 작업 변경 승인: InvestmentV2-GeminiWorker`) + 켜기 카드 |
| 검수 기록 `docs/claude/gemini-review-log.jsonl` | 검수한 스레드, 검수 즉시 | `gemini_worker.py` 검수 기록 읽기·meta 동기화·반려율(이 작업 산출) | 형식 오류 → 전체 멈춤 / 반려율 초과·유출 → 자동 멈춤 + 걸쇠 | 로그 `REVIEW_LOG_INVALID`·`STOP_REJECT_RATE`·`STOP_LEAK`, `state.json`, meta `leak_flag` | **끊김**(병합 전) — 이 작업 |
| 켜기 파일 `docs/claude/gemini-worker-switch.json` | 사장 켜기 카드 → 대화형 스레드 기록·커밋 | `gemini_worker.py` 켜기 검사(`git show HEAD:`, 기간 ≤ 15일) | 켜기 / 만료로 저절로 끄기 / 걸쇠 풀기 | 로그 `SWITCH_OFF`·`SWITCH_INVALID` | **끊김**(병합·켜기 전) — 이 작업 + 켜기 카드(설계 8절 B) |
| probe `workspace/outputs/gemini/probe/LATEST.json` | 사장 터미널 1줄 `run_gemini_worker.ps1 -Probe`(병합·설치·`-Login` 로그인 뒤 1번, agy·설정이 바뀌면 다시 — 사람 단계) | `gemini_worker.py` probe 관문(1의 3번) · 켜기 카드 전제 조건 | PASS면 관문 열림 / FOLD면 영원히 `PROBE_REQUIRED` → 사장실이 '손 방식만' 여부를 사장에게 물음(설계 11절) | 로그 `PROBE_REQUIRED` | **끊김**(병합 전) — 이 작업. 사람 단계: 설치·로그인·probe 각 1번(설계보다 사장 손이 exe 두기·probe 1줄 늘어남), 헌법 §3 판단은 설계 6절 끝 줄 그대로(일회성, 로그인 만료·agy 갱신으로 다시 하는 일이 시범 중 2번 이상이면 결함으로 올림) |
| 판정(켠 날 + 14일) | 판정 스레드(설계 7절) | 설계 `docs/claude/gemini-sub-design-2026-12-02.md` 7절(210~230행) | 계속 → 새 켜기 카드 / 미달 → 만료(NO_CHANGE) | 판정 스레드가 안 열려도 만료로 꺼짐 | **끊김**(판정 스레드를 여는 자리) — 메울 변경: 켜기 승인 때 사장실이 관제판 작업 `gemini-sub-1202`에 판정일(resume.date)을 적고 회사 운영 대시보드를 다시 뽑음(절차 `docs/claude/ceo-view-refresh.md` · `docs/claude/dev-dashboard-protocol.md` 1절 6번, 승인 불필요) |
| Gemini 결과 → 자동 코어·연구 기록·카드 직행 | — | — | 만들지 않음 | — | **끊김(보이기만)** — 사장이 '직행 없음'을 다른 선택지와 나란히 고른 기록은 없다(설계 6절 마지막 행). 만들려면 헌법·K3 경로(CLAUDE.md 67~68행) |

## Judge 확인 항목
1. diff가 허용 파일 6개뿐(새 파일). 켜기 파일·검수 기록·큐·llm_runner·llm_pilot_common·.gitignore·기존 시험 변경 없음.
2. 자식 환경이 새 dict만이고 키 집합·값이 6절 표와 같으며, 부모 키 변수가 넘어가지 않음이 시험으로 단언된다. 두 .ps1에 환경 변수 읽기·넣기가 없다.
3. agy 호출이 고정 절대 경로 `.exe`·`shell=False`·표준입력 stream-json뿐이고 인자 방식으로 내려가는 코드가 없다. 특수 문자 시험이 있다.
4. 켜기 검사(HEAD만·4칸·기간 ≤ 15일·승인 ≤ 지금 < 만료·카드 id+사장 계정), STOP 파일, probe 관문이 보내기 전에 있다.
5. 검수 기록 fail closed, meta 동기화(N1 leak_flag), 밀림 3건(N2 — 자동 UNREVIEWED 포함), 반려율 5건·30%, 걸쇠가 더 늦은 approved_kst로만 풀림이 코드와 시험에 있다.
6. 기계 검사 넓은/좁은 규칙이 이 지시문 5와 같고 meta에 걸린 글자가 없다. public_files는 빈 목록만.
7. 설정 파일 거부 목록이 이 지시문과 글자 그대로 같고 매 실행 sha256 대조. 실패 판정(num_turns > 1·tool 단계·denied·AUTH·TIMEOUT).
8. 연결표 ②③⑤의 원문 행 대조 — 보고 (b′)의 코드 행이 실제 함수와 맞고, 인용한 문서 행(external-claims-ledger.md:10, 설계 7절, dev-dashboard-protocol.md 1절 6번)이 있다.
10. 반려율·유출을 지금 승인 기간 결과로만 세고(새 승인 뒤 다시 걸리지 않음), probe I4가 작업 폴더 안 토큰·도구 금지 문장 없는 머리글·거부 흔적 요구로 되어 있으며, 관문이 agy·settings sha256 둘 다 대조한다. `--login`이 6의 환경으로만 띄운다.
9. 새 실패 0. 보고서 (a)~(e) 있음, 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-sub", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 220, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/scripts/run_gemini_worker.ps1", "manage-us-stock-strategy/scripts/register_gemini_worker_task.ps1", "manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gemini-job-rules.md", "docs/claude/gemini-sub-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "feat(gemini-sub): off-by-default Gemini sub-worker that sends public-text jobs to agy headless from an isolated folder with fresh env, precheck, probe gate, review latch (gemini-sub)"}
```

조언 기록: Fable 내용 점검 1번(high) 8건 — 결론 바뀜 2(반려율·유출을 지금 승인 기간만 세기 / probe I4를 작업 폴더 안 토큰·거부 흔적 요구로) · 정정 6(`--login` 추가 / 시험 주입·인코딩 / 큐 파일 이름 검증 / 출력 모양 예시·settings sha 관문 / 설계 8절 B 전제 ②를 probe로 대신 명시·public_text 기계 붙여넣기 / 행 번호·git status·턴 상한·위쪽 검사 자리·판정일 자리) · 미반영 0. 원문 대조: llm_runner.py 75행, ceo-view-refresh.md '다가오는 결정' 0건, README 17·88행(G8·G9, PYTHONUTF8). (작업자 약 166k 토큰·6.3분)
