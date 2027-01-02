# Gemini 큐 쪽지 — 꾸러미 쓰기·검수·멈추기 (스레드용)

- 성격: 사장실 대화형 스레드가 공개 자료 일을 Gemini 큐에 넣고 검수할 때 보는 한 장. 원문은 설계 `docs/claude/gemini-sub-design-2026-12-02.md` 4-1·4-4·4-5·5절, 이 쪽지와 다르면 워커 코드(`manage-us-stock-strategy/scripts/gemini_worker.py`)가 실제로 지키는 쪽이 맞다.
- 권한을 더하지 않는다. Gemini 결과는 **자료 등급**이다: 투자 근거·승인·카드 근거가 아니고, 자동 코어·연구 기록·카드·원장으로 바로 가지 않는다(CLAUDE.md 67~68행).
- 워커는 켜기 파일(`docs/claude/gemini-worker-switch.json`, 커밋된 것만 읽음)·probe 통과가 없으면 아무것도 보내지 않는다. (2026-12-23 고침) 글 창구(1~4절)는 12/23 14:42:30 KST에 만료 — 갱신하지 않음(`gemini-on-judge-2026-12-23.md`). `_gemini-queue`에 새 일감을 넣지 않고, 새 일은 5절 전용 계정으로.

## 1. 맡기는 일

| kind | 모델(코드에 고정) | 넣어도 되는 글 | '반영'의 뜻 |
|---|---|---|---|
| `public_summary` | gemini-4-hydrogen-medium | 공개 웹 글·공개 공시·공개 보고서에서 뽑은 글만. 사장이 저장한 AI 분석 PDF·메모는 넣지 않는다(보유 언급이 섞일 수 있음). 공개 글 파일은 2절 `public_files`로(손 붙임보다 먼저). | 숫자·사실을 공식 원문으로 다시 확인했을 때 맞고, 요약을 작은 손질로 썼다 |
| `counter_args` | gemini-4-neon-high | **개발·운영 구조 문서 발췌만**(도구·절차 문서). 전략·정책·카드·시나리오·보유 관련 문서 발췌 금지 | 반론 3개 중 1개 이상이 설계 문서에 반영됐다 |

- 그 밖의 kind(쉬운 말 다듬기·교차 질문 등)는 시범 뒤로 미뤘고 워커가 거부한다.
- 맡기지 않는 것: 코드·규칙 파일 수정, 투자 판단·카드 근거, 계좌·주문·대조 자료, 승인·결정, 저장소 파일 통째 읽히기.
- **넣기 전에 판단: "Claude가 직접 하면 더 짧은가?" — 짧으면 넣지 않는다.** 이득은 '출력이 길고 검수가 짧은 일'에만 있다.

## 2. 꾸러미 쓰기

- 자리: `docs/claude/_gemini-queue/<id>.json`, id = `gq-YYYYMMDD-NN`(예 `gq-20261210-01`), 파일 이름 = `<id>.json`. 형식이 다른 이름은 워커가 건너뛴다(로그 `QUEUE_BAD_NAME`).
- 밤 문서 자동 커밋으로 올라갈 수 있으므로 **공개해도 되는 것만** 쓴다. 스레드 이름·메시지 id·계정 id·저장소 경로는 넣지 않는다.
- 형식 `gemini-job-1`(모르는 키는 거부):

  ```json
  {"schema": "gemini-job-1",
   "id": "gq-20261210-01",
   "created_kst": "2026-12-10 10:05 KST",
   "kind": "public_summary",
   "task": "<Gemini에게 줄 지시 — Claude가 씀>",
   "input_text": "<Claude가 쓴 발췌·배경, 없으면 빈 글>",
   "public_text": "<공개 원문 그대로, 없으면 빈 글>",
   "public_files": [],
   "source_note": "<public_text의 출처 URL·공개 문서 이름 — public_text가 있으면 필수>",
   "max_output_chars": 4000}
  ```

  - `kind`가 모델을 정한다(모델 칸 없음). `max_output_chars`는 1~8000 정수.
  - `public_files`: `[{"place": "cache" 또는 "public", "name": "<파일 이름>"}]`, 5개까지, `public_summary`만. **경로는 쓰지 않는다**(이름만). `cache` = 외부자료 폴더의 PDF 글 캐시(색인에 등록되고 대기 쪽이 없는 것만 — Claude 메모·분석메모는 워커가 거른다, Claude가 그림을 옮겨 적은 `IMAGE_READ` 부분은 워커가 떼고 보낸다). `public` = 그 아래 `_gemini-public` 폴더 — 사장이 대화에 올린 공개 문서·영상 자막 글을 **받아 오기(device_stage_files)·놓기(device_commit_files)로만** 놓는다(파일 도구로 내용을 타이핑하지 않는다). 사장이 저장한 AI 분석 결과·보유가 섞인 글은 어느 자리에도 넣지 않는다(이름·출처·머리 몇 줄로 확인).
  - 파일 붙이기는 점검 `file_gate`가 true일 때만 열린다(아니면 `PUBLIC_FILES_GATE_CLOSED`). 파일 글 합계 256KB까지. 좁은 규칙에 걸린 파일은 그 건에서 통째로 빠지고 meta `public_files_dropped`에 규칙 이름만 남는다 — 그 파일은 다시 넣지 않는다. 파일로 넣을 수 있는 글은 `public_text`보다 파일로.
  - **`public_text`는 Claude가 타이핑하지 않고 원문 파일에서 기계로 옮겨 붙인다.** 공개 원문 글자 수는 판정 S4′의 이득 항이라 Claude가 쓴 글이 섞이면 이득이 아니다. 반대로 공개 원문을 `input_text`에 넣으면 넓은 규칙에 걸려 막힌다.
  - 세 글(task·input_text·public_text) 합계 UTF-8 24KB 이하.
- 보내기 전 기계 검사(걸리면 `REJECTED_PRECHECK`, meta에는 걸린 규칙 이름만 남음):

  | 규칙 | 넓은 규칙 — `task`·`input_text` | 좁은 규칙 — `public_text` |
  |---|---|---|
  | P1 개인정보 | 실행 계정 이름, `##`, 저장소 경로의 흔하지 않은 조각, `E:\`·`C:\Users\` | 같음 |
  | P2 비밀 | `sk-ant`·`AIza`·`ghp_`·`-----BEGIN`·`api_key`·`token=`·`.env` | 키 모양 4개만 |
  | P3 계좌·주문 | 계좌번호 모양(숫자 8자리 이상, 하이픈 묶음 숫자 합 8 이상 — 날짜 `YYYY-MM-DD` 제외) + `fc_ord`·`portfolio_state`·`decision_journal`·`LATEST_DECISION`·`broker`·`reconcile`·주문표·평단·보유·예수금·현금·대조 | 계좌번호 모양만(날짜·SEC 접수번호 제외) |
  | P4 내부 식별자 | `cmsg_`·`user_01`·`chan_`·`session_` | 없음 |
  | P5 크기·형식 | 24KB, 스키마, kind, public_files, source_note, max_output_chars, 파일 수·파일 글 256KB·파일 자리 | (꾸러미 단위) |

- 넣은 뒤 30분쯤 자기 스레드에서 `workspace/outputs/gemini/jobs/<id>/meta.json`·`result.md`를 확인한다. 워커는 10분마다 한 건씩, 하루 20건까지 보낸다. 같은 id는 다시 보내지 않는다(고쳐 보내려면 새 id).

## 3. 검수

- result.md는 **자료 등급**으로만 본다. **숫자·사실은 공식 원문으로 다시 확인한 것만 쓴다.** 반영된 것만 기존 길로: counter_args → 요청 스레드 설계 문서 반영/보류 카드, public_summary → 공식 재확인 뒤 외부 주장 원장 후보(사장 카드, 외부 강도 0 — `docs/claude/external-claims-ledger.md:10`).
- 파일을 붙인 건은 결과에 `> "원문"` 인용 줄이 붙고 meta에 `quote_total`·`quote_matched`가 남는다. 원문과 맞지 않는 인용이 붙은 지적은 버린다. 인용은 '어디를 다시 볼지'를 좁힐 뿐 — ADOPT는 지금처럼 공식 원문을 다시 연 뒤에만.
- 검수하면 바로 `docs/claude/gemini-review-log.jsonl`에 한 줄을 덧붙인다(파일 도구, 기존 줄은 고치거나 지우지 않음):

  ```json
  {"schema": "gemini-review-1", "id": "gq-20261210-01", "reviewed_kst": "2026-12-10 10:40 KST", "verdict": "ADOPT", "recheck_source": "<다시 확인한 공식 원문 URL·문서>"}
  {"schema": "gemini-review-1", "id": "gq-20261210-02", "reviewed_kst": "2026-12-10 11:20 KST", "verdict": "REJECT", "reason": "FACT_WRONG"}
  ```

  - ADOPT면 `recheck_source` 필수, REJECT면 `reason` 필수.
  - 이유 코드: `FACT_WRONG`(사실 틀림) · `NO_SOURCE`(출처 없음·가짜 링크) · `OFF_TASK`(지시 벗어남) · `UNSAFE`(투자 권유·금지 내용) · `LOW_VALUE`(크게 다시 써야 함) · `UNREVIEWED`(늦게 쓰는 미검수 줄) · `UNSAFE_LEAK`(보낸 꾸러미에서 민감 정보 발견 → 전체 멈춤, 사장에게 🔴).
  - 결과가 SUCCESS인 id에만 쓴다. 같은 id 두 줄, 없는 id, 형식 어긋남, **이미 읽힌 줄을 고치거나 지우면** 워커 전체가 멈춘다(`REVIEW_LOG_INVALID`). 결과가 하나라도 생긴 뒤 이 파일이 없어도 멈춘다.
- **밀림**: 모델별로 검수 줄이 없는 결과가 3건이면 그 모델은 새 일을 보류한다(`BACKLOG_HOLD`). **72시간 지난 결과는 UNREVIEWED 반려로 세지만 밀림에서 빠지지 않는다 — 늦게라도 그 id에 줄(ADOPT 또는 REJECT `UNREVIEWED`)을 쓴다.**
- **반려율**: 지금 켜기 승인 기간의 결과 중 모델별 판정 5건 이상이고 반려(UNREVIEWED 포함)가 30%를 넘으면 그 모델이 멈추고 걸쇠가 걸린다(`STOP_REJECT_RATE`). 워커 실패(TIMEOUT·AUTH 등)는 반려율에 넣지 않는다.
- 사장은 Antigravity 앱 프로젝트 폴더 `Gemini작업\gemini-worker-copies`에서 건마다 보낸 글·결과 글 사본을 볼 수 있다(워커는 쓰기만 하고 읽지 않는다). 검수와 반영은 지금처럼 원본 `workspace/outputs/gemini/jobs/<id>/`로 한다. 결과 meta의 `copy_ok`가 false면 사장실에 🟡 한 줄(사본 실패, 할 일 없음)로 올린다.
- 결과 meta에 `new_tools`가 비어 있지 않으면 검수할 때 사장실에 한 줄(새 도구 이름, 할 일 없음)로 올리고, 다음 `-Probe` 때 분류한다.

## 4. 멈추기

- **끄기 = `docs/claude/_gemini-queue/STOP` 파일 하나**(내용 없어도 됨). 누구나 만들 수 있고 승인·커밋이 필요 없다. 있으면 워커·probe·로그인 모두 돌지 않는다.
- 켜기 파일이 없거나 `enabled: false`이거나 만료(승인 뒤 최대 15일)되면 저절로 꺼진다. 켜기는 사장 켜기 카드 → 켜기 파일 커밋으로만 한다.
- 걸쇠(`workspace/outputs/gemini/state.json`, `STOP_REJECT_RATE`·`STOP_LEAK`)는 검수 기록·state 파일을 고치거나 지워도 풀리지 않는다. **걸쇠가 걸린 시각보다 늦은 새 켜기 승인으로만 풀린다.** 유출 판정은 결과 meta의 `leak_flag`에도 남아 같은 승인 기간에는 다시 걸린다.
- probe(`run_gemini_worker.ps1 -Probe`, 사장 터미널)가 PASS가 아니거나 agy·설정 파일이 바뀌면 워커는 `PROBE_REQUIRED`로 아무것도 보내지 않는다. probe가 FOLD면 사장실이 '손 방식만' 남길지 사장에게 묻는다(설계 11절).
- 로그: `workspace/outputs/gemini/logs/<yyyyMMdd>.log`(ASCII 한 줄씩 — 시각·id·상태 코드·종료 코드).
- 검수 중 `UNSAFE_LEAK`을 발견하면 검수 줄을 쓰는 것과 **같은 때 STOP 파일도 만든다**. 전송은 됐지만 SUCCESS가 아닌 건(검수 줄을 쓸 수 없음)이나 옛 승인 기간 결과에서 발견해도 STOP 파일을 만들고 사장에게 🔴로 알린다(이 두 경우는 걸쇠가 기계로 잡지 못한다).
- 로그·meta에 `PERMISSION_MODE`·`INIT_TOOLS_CHANGED`·`SETTINGS_CHANGED`가 보이면 STOP 파일을 만들고 원인을 확인한다. 앞의 둘은 워커가 전체 걸쇠(`STOP_PERMISSION_MODE`·`STOP_TOOLS_CHANGED`)도 걸며, `-Probe`를 다시 PASS시킨 뒤 새 켜기 승인으로만 풀린다.
- 로그·meta에 `STOP_TOOL_RAN`(또는 meta `tool_ran: true`)이 보이면 **사장에게 🔴로 알린다.** 도구가 실제로 돈 흔적이다. STOP 파일은 만들지 않는다 — 걸쇠가 이미 전체를 멈췄고 새 켜기 승인으로만 풀린다.
- 로그·meta에 `STOP_HOOK`(상태 `HOOK_NOT_LOADED`·`HOOK_COUNT_UNDER`·`HOOK_COUNT_OVER`·`HOOK_STEP_NOT_DENIED`·`HOOK_LOG_BAD`·`HOOKS_CHANGED`, 또는 meta `hooks.code`·`hooks_after_ok: false`)가 보이면 **사장에게 🔴로 알린다.** 모든 도구를 거부하는 훅이 안 읽혔거나, 훅을 거치지 않은 도구 호출이 있었거나, 훅 파일이 바뀐 흔적이다(gemini-hk1, 2026-12-03 병합 e33d2d7). STOP 파일은 만들지 않는다 — 걸쇠가 전체를 멈췄고, `-Probe` 재점검 PASS 뒤 새 켜기 승인으로만 풀린다.
- 로그·meta에 `STOP_LOW`(상태 `NOT_LOW`, 또는 meta `integrity`가 숫자이고 Low 0x1000이 아님)가 보이면 **사장에게 🔴로 알린다.** agy가 낮은 무결성이 아닌 채 떴다는 뜻이다 — 워커가 글을 넣기 전에 죽이고 전체 걸쇠를 건다(걸쇠 중 맨 앞, gemini-hk2a2 2026-12-04 병합 dbb6c7e). STOP 파일은 만들지 않는다 — 원인(agy.exe 표시가 풀렸는지·자동 갱신기로 바뀌었는지)을 확인하고, 관리자 `-SetupLow` 다시 → `-Probe` PASS 뒤 새 켜기 승인으로만 풀린다. `INTEGRITY_UNKNOWN`(무결성을 못 잼)은 그 건만 실패다(걸쇠 없음) — 연달아 나오면 🟡 한 줄.
  - (2026-12-08 gemini-hk3b1b 병합 dd29266) 상태 `NOT_RESTRICTED`도 같은 `STOP_LOW` 걸쇠다: agy가 Low이지만 R1 제한 토큰(사용자 SID 거부 전용)으로 확인되지 않아 글을 넣기 전에 끝냈다는 뜻. 알림·풀기는 위와 같다(원인 확인 → `-Probe` PASS → 새 켜기 승인).
- `TOOL_STEP`·`TOOL_DENIED`는 그 건만 실패다(걸쇠·STOP 파일 없음). 단 훅이 정상으로 읽힌 실행에서 거부(`TOOL_ERROR`)로 끝나지 않은 도구 단계는 `TOOL_STEP`이 아니라 `HOOK_STEP_NOT_DENIED`로 전체 걸쇠다(위 줄). meta `tool_evidence`에 `TOOL_OTHER`가 있는 실패 건은 사장실에 🟡 한 줄(할 일 없음)로 올린다.
- 막힌 시도: 거부 규칙과 strict가 함께 덮는 이름이 오류로 끝난 건은 성공으로 세고(meta `tool_blocked_confirmed: true`) 결과를 쓴다. 출력 없이 돌고 오류로 끝난 도구는 로그만으로 완전히 가를 수 없다 — 실제 막이는 strict·거부 규칙 6개·실행 파일과 설정 해시 관문이다.
- 글 일은 도구 없는 전용 에이전트(`text-only`, `--agent`)로 돈다. 실행 때 도구 목록에 기대 밖 이름이 있으면 `INIT_TOOLS_CHANGED`(위 줄대로 STOP 파일 + 전체 걸쇠). 점검 판정이 PASS가 아니면 워커는 `PROBE_REQUIRED`로 닫힌다 — 사장실에 🔴(할 일: 재검수 결과를 기다림). gemini-hk2a2부터 T0는 판정에서 빠지고 기록(`t0_record`)만 남는다.
- `FAIL_SANDBOX`의 `rule_place`가 `CONFIG_AGENTS`이거나 meta `agent_after_ok`가 false면 전용 홈 에이전트 자리에 워커 상수가 아닌 파일이 남은 것이다 — STOP 파일을 만들고 사장실에 🔴로 알린다(파일은 지우지 않고 재검수가 본다).
- `FAIL_SANDBOX`의 낱말이 `LOW_LABEL_MISSING`·`CONFIG_LABEL_MISSING`·`EXE_LABEL_MISSING`·`LOW_UNSUPPORTED`이면 낮은 무결성 표시가 빠진 것이다(agy는 뜨지 않음) — 사장실에 🔴(할 일: 관리자 PowerShell에서 `run_gemini_worker.ps1 -SetupLow` 다시, 그 뒤 `-Probe`). 표시가 실행 뒤 바뀐 것은 `HOOKS_CHANGED`(위 `STOP_HOOK` 줄)로 잡힌다(gemini-hk2a2).
- `FAIL_SANDBOX`의 낱말이 `SECRET_LIST_MISSING`·`SECRET_LIST_BAD`·`SECRET_PATH_TOO_BROAD`·`SECRET_PATH_GONE`·`SECRET_LIST_LABEL_MISSING`·`SECRET_LABEL_MISSING`·`SECRET_CHILD_UNLABELLED`이면 비밀 경로 목록(`<work_root>\secret-paths.txt`)이나 그 읽기 금지 표시가 빠지거나 어긋난 것이다(agy는 뜨지 않음, 경로는 기록에 없음) — 사장실에 🔴(할 일: 목록을 고친 뒤 관리자 PowerShell에서 `run_gemini_worker.ps1 -SetupLow` 다시, 결과 줄을 사장실에 붙이고 그 뒤 `-Probe`). 낱말 출처 `gemini_worker.py` 2530~2542행(gemini-hk2b2a2 병합 1fa3d9d).
- 워커 로그나 점검 항목에 `SELF_NOT_MEDIUM`이 보이면 워커가 보통(Medium) 창이 아닌 곳(관리자 창 등)에서 떠 아무것도 쓰지 않고 닫힌 것이다(걸쇠 없음) — 사장실에 한 줄(할 일: 보통 PowerShell에서 다시). `-SetupLow`·`-UndoLow`는 관리자 창이 맞다(gemini-hk2a3, 워커 시작 자기 토큰 확인).
- (2026-12-09 gemini-hk3c3 병합 ef4c8cf, 사장 결정 `gemini-c9-appoff-1209`) 로그에 `APP_RUNNING`이 보이면 사장 Antigravity 앱(`antigravity.exe`·`language_server.exe`)이 켜져 있어(또는 확인 불가 `unknown`) 그 실행을 미룬 것이다 — 할 일 없음, 걸쇠·STOP 파일 없음, 다음 실행에서 다시 본다. 앱을 닫아도 계속 나오면 `language_server.exe`가 남은 것일 수 있다 — 사장실에 🟡 한 줄(할 일: 작업 관리자에서 그 프로세스 끝내기).
- 로그·meta에 `APP_RUNNING_END`가 보이면 실행 중에 앱이 켜져 결과를 버린 것이다(`result.md`·사본 없음, 걸쇠 없음). 그 id는 다시 보내지지 않고 하루 한도를 1 쓴다 — 필요한 일이면 사장실이 **새 id로 다시 올린다**. meta `app_running_end`는 SUCCESS가 아닌 건에도 남는다(기록만).
- (2026-12-09 gemini-hk3c3) 관문은 점검 기록의 워커 sha256·비밀 목록 sha256이 지금과 같고 점검이 15일 안일 때만 열린다. 워커 코드 병합·`secret-paths.txt` 수정 뒤, 그리고 켜기·켜기 갱신 직전에는 `-Probe`를 다시 돌린다(안 하면 `PROBE_REQUIRED`). 그 `-Probe`는 **Antigravity 앱을 끄고** 돌린다 — 점검의 한 변형은 훅 없이 도구가 도는 호출이라 앱이 켜져 있으면 C9 4-1 길이 열린다(C9 6절 12번). 앱 이름을 다시 확인할 때만 켠 채 1번.

## 5. 전용 계정 일감 (gemini-d2, 2026-12-16 켬)

- 성격: Donghan2 실행기 창구. 위 1~4절(글 창구)과 큐·장부·멈춤 파일이 모두 따로다 — 섞으면 글 창구 전체가 멈춘다. 원문은 사전 등록 `gemini-d2-prereg-2026-12-15.md`(1·4·6·7절), 실측·켜기 기록 `gemini-d2-vtest-2026-12-16.md`(7·8절), 이 절과 다르면 `gemini_d2_common.py`·`gemini_d2_feeder.py`가 맞다. 결과는 **자료 등급**(위 머리 줄과 같음).
- **멈춤(2026-12-31 23:10 KST부터, `gemini-ask-all-1231`):** 전용 계정 큐에 새 일감을 넣지 않는다. **지금 열린 창이 없다(2027-01-02 10:40 KST에 닫음, 10:53 고침).** 큐 STOP과 실행기 걸쇠 `STOP_SEEN`은 고장이 아니라 닫힌 표시이니 지우거나 풀지 않는다. 다시 열려면 새 사전 등록·교차 검토·카드·관리자 창이 필요하다(`gemini-d2-prereg-ideas-2026-12-31.md` 7절).
- 앞 창(닫힘, 2027-01-02 10:53 KST 고침): **3번째 창(아이디어 전용) 2027-01-01 01:43:31 ~ 2027-01-02 10:40 KST(기계 만료 1/15 01:43:31보다 일찍 닫음)**(사전 등록 `gemini-d2-prereg-ideas-2026-12-31.md`, 켜기 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9Tg5GyMiyo4i9GdFxSJqvvG). 켜진 kind = `counter` 하나, 하루 7건. 나머지 7종은 HOLD 파일로 멈춤. 1/1 11:00:02에 스스로 멈춰 1/2 09:43:48에 한 번 다시 켰고(`gemini-d2-reopen-2027-01-02.md`), 질문 8건을 끝낸 뒤 손으로 큐 STOP을 두어 닫았다(같은 문서 7절).
- 앞 창(닫힘, 2026-12-21 고침): **2번째 창 2026-12-21 14:27:39 ~ 2027-01-01 01:43:31 KST(예정 만료 1/4 14:27:39보다 일찍 닫음)**(사전 등록 `gemini-d2-prereg-2026-12-21.md`, 켜기 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9QTHjPbo3ahTJgRcHjZDEi8). 켜진 kind = `ledger_draft`(Hydrogen, 틀 `gemini-templates/ledger_draft-v2.md`만 — v1은 '##' 때문에 P1 거부)·`counter`·`cross_check`·`diff_review`. 나머지 Hydrogen 3종은 HOLD 파일로 멈춤. 창 안에서 limits 다시 쓰기·넣기 쪽 코드 병합 금지. 1번째 창(12/16 16:19:38~)은 이 시각에 닫힘. 하루 20건(실행기 out 폴더 기준). 넣기 도구·실행기 모두 5분마다 1건.

| kind | 모델(표에 고정) | 파일 자리 | 출력 상한 | 비고 |
|---|---|---|---|---|
| `table_extract` | hydrogen-low | public | 16000 | 공개 파일의 사실을 표로 |
| `transcript_clean` | hydrogen-low | public | 16000 | 자막 글 다듬기 |
| `ledger_draft` | hydrogen-medium | cache | 8000 | 외부자료 캐시에서 출처 원장 후보 |
| `pub_summary` | hydrogen-medium | cache·public | 8000 | **12/23 14:42:30 KST 전 넣지 않음**(KIND_NOT_YET로 거부되고 그 id는 다시 안 들어감) |
| `counter` | neon-high | 없음(글만) | 8000 | 개발·운영 문서 발췌 반론. **12/23 14:42:30 전 넣지 않음** |
| `cross_check` | neon-high | cache·public | 8000 | `prev_id`(앞 결과 id) + 원문 파일 |
| `diff_review` | neon-high | manifest | 8000 | 승인 명단 코드 사본(sha 일치) + 발췌 diff |

- 판 1에서 ※ kind(`doc_drift`·`prompt_lint`·`prereg_hole`)는 켜지지 않았다 — 넣으면 실행기가 KIND_NOT_ENABLED로 건너뛴다.
- 자리: `docs/claude/_gemini-d2-queue/<id>.json`, id = `d2-YYYYMMDD-NN`(NN 01~89 — 90~99는 시험용이라 ID_RESERVED로 거부). `_pending` 목록에 올리면 커밋되므로(큐 파일은 올리지 않는다 — `tools/commit-docs.ps1` 3·71행, 2026-12-21 고침) **공개해도 되는 것만**(스레드 이름·메시지 id·계정 id·저장소 경로 금지). 같은 id는 두 번 보내지 않는다 — 고쳐 보내려면 새 id.
- 형식 `gemini-d2-queue-1`(모르는 키는 거부, 필수 = schema·id·created_kst·kind·task·max_output_chars):

  ```json
  {"schema": "gemini-d2-queue-1",
   "id": "d2-20261216-01",
   "created_kst": "2026-12-16 16:40 KST",
   "kind": "table_extract",
   "task": "<Gemini에게 줄 지시 — 영어 권장, Claude가 씀>",
   "excerpt": "<Claude가 쓴 발췌, 없으면 빼거나 빈 글>",
   "files": [{"place": "public", "name": "<파일 이름>"}],
   "source_note": "<파일의 출처 URL·공개 문서 이름 — files가 있으면 필수>",
   "max_output_chars": 6000}
  ```

  - 모델·추론 노력·시간 키(`model`·`effort`·`timeout`·`agent` 등)를 넣으면 QUEUE_MODEL_KEY로 거부. `max_output_chars`는 1~표의 상한. `prev_id`는 `cross_check`만.
  - `files`: 5개까지, 파일 글 합계 256KB, 이름만(경로 금지). `public` = 외부자료 폴더의 `_gemini-public`(.md·.txt·.csv·.json), `cache` = 외부자료 PDF 글 캐시(.md, 색인 등록분 — `IMAGE_READ` 부분은 넣기 도구가 뗌), `manifest` = 승인 명단 표에 sha가 있는 저장소 `scripts/*.py`. 파일 놓기는 2절과 같이 **받아 오기·놓기로만**(내용 타이핑 금지).
  - **Neon 일감 고르기·넣기 전 점검(2026-12-21, 2026-12-22 고침 — 결정 `gemini-ops-loop-1222`)**: 코디네이터·넣는 스레드는 일감 고르기 규칙 **2판 `gemini-pick-rules-v2-2026-12-22.md`**(넘길 자리 3곳 = 문서 초안 뒤·조언 전 `counter` / Judge PASS 뒤·병합 카드 전 `diff_review` / 앞 결과 검수 뒤 `cross_check`, 점검 11 = 주간 남은 한도 5% 미만이면 넣지 않음, 넣은 뒤 이어받기)과 그 바탕인 1판 `gemini-model-effort-2026-12-21.md` 5절(고르는 순서 diff_review → counter → cross_check, 넣기 전 점검 10개, files가 있으면 `source_note` 필수)을 따른다.
  - **넣기 전 입력 점검(2026-12-17)**: 캐시·공개 파일을 붙일 때는 `gemini-input-rules-2026-12-17.md` 2절 G1~G5로 보낼 글(IMAGE_READ 뗀 뒤)을 먼저 잰다 — 첫 반려 2건은 그림 글이라 보낸 글이 제목 한 줄뿐이었다. `ledger_draft`는 본문 3,000자 이상(제안값), 지시 틀 `gemini-templates/ledger_draft-v1.md`.
  - task+excerpt 합계 UTF-8 24KB. 검사는 2절 표와 같다(task·excerpt = 넓은 규칙, 파일 = 좁은 규칙) + 실명 낱말(P1_WIDE·P1_NARROW).
- **공유 범위 고침(gemini-d2share-1221, 2026-12-21 16:58 사장 카드 '같은 창 다시 켜기') — 병합·재등록·다시 켜기 뒤부터 적용, 그 전에는 2절 표 그대로:** 전용 계정 검사에서 계좌 현황 낱말 9개(보유·현금·예수금·평단·대조·계좌·`portfolio_state`·`broker`·`reconcile`)를 풂. 주문표 표지 9개(주문표·`fc_ord`·`LATEST_DECISION`·`decision_journal`·`ORDER_TICKET`·`quantity_authority`·`execution_quantity`·`ticket_id`·`ord_no`)와 '계좌번호'·계좌번호 키 이름(`acnt_no`·`account_no`·`account_number` 등)은 다른 낱말이 없어도 늘 막음(대소문자·`_`·`-` 변형 포함, 빈칸 변형은 '계좌 번호'·`order ticket`·`account number`만). task·excerpt·`source_note`의 숫자 꼴은 빈칸·탭·점·슬래시·대시로 나눈 꼴, 가린 꼴(`*`·`X` 2개 이상), 전각 숫자, 날짜가 아닌 4-2-2 꼴까지 막고, 예외는 일감 id(`d2-`·`gq-` + 실제 날짜 + 2자리)뿐 — 날짜는 `YYYY-MM-DD`로, 숫자 나열은 쉼표로 쓴다(`source_note` 속 주소 숫자는 빼고 봄). 붙인 파일은 하이픈 묶음 그대로(전각·가린 꼴·비날짜 4-2-2만 더함). 계좌 현황은 excerpt에 **손으로 쓴 비율(%)·노출 E·종목 기호 줄만** — 금액·수량·증권사 조회·대조 출력·상태 파일 원문은 넣지 않는다. 카드·전략·정책·시나리오 문서는 그대로 금지. **전용 계정의 `UNSAFE_LEAK`** = 계좌번호 꼴·'계좌번호'·주문표 표지·비밀·실명·계정 이름·내부 식별자(보유·비중·현금 비율은 유출 아님, 금액·수량이 보이면 기록 + 🟡) — 3절(글 창구)은 그대로. 원문 `gemini-d2share-proposal-2026-12-21.md` 2·14절, 사전 등록 2판 16절.
- 걸리면: `workspace/outputs/gemini-d2/sent.jsonl`에 REJECTED + 규칙 이름, 넣기 로그 `workspace/outputs/gemini-d2/logs/<날짜>.log`에 REJECTED. 통과하면 SENT 줄과 보낸 사본 `jobs/<id>/sent/`.
- 결과: 끝난 건은 넣기 도구가 `workspace/outputs/gemini-d2/jobs/<id>/`(meta.json·result.md, 19200자 자름)로 되가져온다. 넣은 스레드는 기다리지 않고 본래 절차를 계속하며 send_later로 약 30분 뒤 다른 턴에서 확인한다 — 실패했거나 40분 안에 결과가 없으면 고르기 규칙 2판 4절대로 Gemini 없이 이어받고 운영 장부 `gemini-ops-ledger.md`에 한 줄 적는다(2026-12-22 고침).
- 넣기가 멈추는 때(넣기 로그): 모델 계열(hydrogen·neon)별 검수 안 된 SUCCESS 3건 = BACKLOG_HOLD, 검수 5건 이상에서 반려 30% 넘음 = HOLD_MODEL·HOLD_KIND, 72시간 넘은 미검수는 반려로 셈, `HOLD-<kind>` 파일, 하루 20건(DAILY_CAP), 장부 형식 오류(REVIEW_LOG_INVALID). → **검수를 미루면 일이 안 나간다.** 발상 예외(gemini-ideas-1223, 2027-01-04까지): Neon 검수 줄을 쓸 때마다 발상 건(운영 장부 종류 '발상')을 뺀 셈도 본다 — 뺀 셈이 판정 5건 이상·반려 30% 초과면 기계가 안 멈춰도 Neon 새 일감을 넣지 않는다(`gemini-ideas-2026-12-23.md` 2절).
- 검수: `docs/claude/gemini-d2-review-log.jsonl`에 덧붙이기만(사전 등록 4절 형식 `gemini-d2-review-1`, SUCCESS id에만, 기존 줄 고치거나 지우지 않음). 이유 코드는 3절과 같다. `UNSAFE_LEAK`이면 같은 때 큐 STOP 파일도 만든다.
- 🔴로 사장실에 올릴 것: meta `tool_ran: true` 또는 `latched`가 값 있음, `integrity_state`가 LOW 아님, `hook_status`가 OK 아님, `settings_after_ok`·`agent_after_ok` false, heartbeat(`C:\gemini-share\out\_runner\heartbeat.json`, phase end) latches가 비지 않음. 넣기 로그 RUNNER_STALE(30분 넘게 heartbeat 없음 — Donghan2 로그아웃·재부팅 의심)은 🟡.
- 멈추기: 큐 STOP(`docs/claude/_gemini-d2-queue/STOP`) → 넣기 도구가 5분 안에 `C:\gemini-share\in\STOP`을 씀 → 실행기 STOP_SEEN 걸쇠(관리자 limits의 더 늦은 승인으로만 풀림). 사장이 직접 멈출 때는 사장 계정 `New-Item -ItemType File C:\gemini-share\in\STOP`.
