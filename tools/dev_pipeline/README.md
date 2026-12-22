# 개발 파이프라인 (재설계 T3) — Cowork 작성법

일반 변경 한 건 = Cowork가 지시문 + 큐 파일을 쓰고, READY_TO_MERGE면 Cowork가 PC에서 `.\tools\dev-merge.ps1 <id>`를 실행한다(사장 결정 dc-dev Q1 a, 2026-10-22 — docs/claude/dc-dev-2026-10-22.md).
권한·한도 변경과 파이프라인 자체(보호 경로) 변경은 이 파이프라인을 쓰지 않는다(기존 방식: worktree Builder + 별도 Judge + 사용자).

## 흐름

1. Cowork: `docs/claude/<id>-builder-prompt.md`(아래 dev-run 블록 포함) + `docs/claude/_pending/<id>.txt`(지시문 커밋 목록) + 큐 파일 `docs/claude/_dev-queue/<id>.txt`.
2. Windows 작업 `InvestmentV2-DevQueue`(5분마다) → `tools/dev-queue.ps1`: 잠금 확인 → 가장 오래된 큐 1개를 `workspace/outputs/dev-runs/_taken/`으로 옮김 → 지시문이 커밋돼 있지 않으면 `commit-docs.ps1` 1번 → `tools/dev-run.ps1 <id>`.
3. dev-run: preflight(경로 길이 포함) → 기준선 임시 worktree 준비(같은 base SHA·python·방식이면 캐시) → 헤드리스 Builder(`claude -p --worktree <id>`)와 기준선 전체 스위트를 **동시에** → Builder 끝 → 기준선 끝을 기다림 → 메인 체크아웃 비교 → 스크립트 판정(범위·보호 경로·위생·대상 시험·스키마, 전체 시험 제외) → 헤드리스 Judge(Read·Grep·Glob만) → Judge PASS면 메인 체크아웃 비교 → 전체 시험(`check-full`) → 실패면 같은 worktree에서 수정 1회 → 결과.
4. Cowork: `.\tools\dev-merge.ps1 <id>`. authority면 이 대화에 사장 결정 문구가 있을 때만, 사장이 직접 연 대화형 PowerShell 창에서 `-ApproveAuthority`로 직접 실행하고, 안내가 나오면 Enter를 한 번 누른다(hnd-check·hnd-check2: 입력·출력이 리다이렉트됐거나(NUL 포함) ConsoleHost가 아니거나 두 표준 핸들이 콘솔이 아니면(GetConsoleMode) `STOP_NOT_INTERACTIVE`. 수정 1: 그 검사를 모두 통과한 뒤 Enter 한 번 — 입력 내용은 비교하지 않고, 입력 끝·오류면 같은 `STOP_NOT_INTERACTIVE`. id 재입력은 없다. Cowork는 `-ApproveAuthority`를 붙이지 않는다).
5. Windows 작업 `InvestmentV2-DocsCommit`(매일 23:30): `tools/run-docs-commit.ps1` → `commit-docs.ps1` (결과 요약 `docs/claude/dev-runs/<id>.md`도 이때 커밋된다).

## 지시문 (`docs/claude/<id>-builder-prompt.md`)

- `<id>`: `^[a-z0-9][a-z0-9-]{1,47}$`. 한 번만 쓴다(같은 id의 run 폴더·worktree·브랜치가 있으면 preflight에서 멈춤).
- id는 **14자 이하 권장**(지금 저장소·경로 기준). preflight가 정확히 검사한다: `.claude/worktrees/<id>`와 기준선 임시 이름 `_base-<sha8>` 아래 최장 추적 파일 경로가 259, 폴더 경로가 247(UTF-16 단위)을 넘으면 `STOP_PREFLIGHT reason=PATH_TOO_LONG:<필요>>259:max_id=<허용 최대 id 길이>`.
- 본문: 목표, 바꿀 내용, 테스트, 보고 위치, `## 연결표`(새 산출이 있을 때 — docs/claude/analysis-linkage-map-2026-10-05.md 1절 8번 6칸, Judge가 G9로 본다), 그리고 `## Judge 확인 항목`(Judge가 G8로 하나씩 본다).
- 지시문을 쓰기 전에, 바꿀 값·출력(키 추가 포함)을 기대값·dict 전체 비교·골든 해시·sha256 고정으로 붙잡은 기존 테스트·점검 파일을 `git grep`으로 찾는다. 찾은 파일마다 지시문에 '바꿔도 됨 + 새 기대값(또는 구하는 법)'을 적고 allowed_paths에 정확한 경로로 넣거나, '바꾸지 않음'이면 그 값이 움직이지 않게 범위를 줄인다. 권한 경로(authority-paths.txt, 예: tests/test_auto_core*.py) 파일을 넣으면 class가 authority가 되므로 사장 결정 기록 뒤에만 큐에 넣고, 보호 경로면 큐가 아니라 수동 경로다. 빠뜨리면 Builder가 BLOCKED로 멈춘다.
- 지시문 안에 ```` ```dev-run ```` 펜스 **정확히 1개**, 안은 JSON 한 개, **ASCII만**:

```dev-run-example
{"task_id": "fix-card-footer", "class": "general", "builder_model": "sonnet", "builder_effort": "high",
 "max_turns": 80, "builder_timeout_min": 45,
 "allowed_paths": ["manage-us-stock-strategy/scripts/render_card.py",
                   "manage-us-stock-strategy/tests/test_render_card.py",
                   "docs/claude/fix-card-footer-report.md"],
 "target_tests": ["test_render_card*.py"],
 "commit_message": "fix(card): footer shows snapshot time"}
```

(실제 지시문에서는 펜스 이름을 `dev-run`으로 쓴다. 이 README는 예시라서 다른 이름을 쓴다.)

| 키 | 값 |
|---|---|
| task_id | 파일 이름의 id와 같아야 함 |
| class | `general` 또는 `authority` (authority는 builder_model `opus`만) |
| builder_model / builder_effort | `opus`·`sonnet` / `low`·`medium`·`high`·`xhigh` |
| max_turns / builder_timeout_min | 1~300 / 1~120 (수정 1회차는 각각 절반, 올림) |
| allowed_paths | 정확한 파일 경로 또는 `디렉터리/`. `*`, `..`, 절대 경로, 백슬래시 금지. 보호 경로와 겹치면 거절 |
| target_tests | `test_x*.py` 같은 discover 패턴(비어 있으면 거절) |
| commit_message | ASCII 한 줄(200자 이하). dev-merge가 `Dev-Run: <id> base=… judge=…` 꼬리를 붙인다 |

- 알 수 없는 키·빠진 키는 거절. 보고 파일(예: `docs/claude/<id>-report.md`)도 allowed_paths에 **정확한 파일 경로**로 넣는다(`docs/claude/` 같은 디렉터리는 지시문 자신을 덮어서 거절된다). 테스트 파일도 정확한 경로로 쓴다(`manage-us-stock-strategy/tests/` 디렉터리는 파이프라인 자체 테스트를 덮어서 거절된다).
- **authority 작업은 사용자 결정 기록이 있을 때만 큐에 넣는다.** 그래도 병합은 `-ApproveAuthority` 1번이 더 필요하다. 수동 경로 권한 병합 스크립트(`docs/claude/<id>-merge-*.ps1`)도 같은 콘솔 확인(`[Console]::IsInputRedirected`·`[Console]::IsOutputRedirected`·`$Host.Name -eq 'ConsoleHost'`·`[Environment]::UserInteractive` + 두 표준 핸들의 GetConsoleMode, 만들기·호출 실패도 중단)과 그 뒤 Enter 한 번(`[Console]::ReadLine()`이 `$null`이거나 예외면 중단, 입력 내용은 비교하지 않음)을 넣는다. id 재입력은 요구하지 않는다.

## 큐 파일 (`docs/claude/_dev-queue/<id>.txt`, git 무시)

첫 줄 = `<id>` (파일 이름과 같아야 함). 나머지 줄은 메모(읽지 않음). 형식이 틀리면 `_taken/`으로 옮기고 `LATEST.json`에 `STOP_QUEUE_INVALID`.

## 보호 경로 (P6 — devpipe.py 상수, 지시문으로 못 바꿈)

`tools/**` · `.claude/**`(어느 깊이든 `.claude` 폴더, 기준 커밋에 없는 무시 파일 포함) · 어느 깊이든 `CLAUDE.md`·`CLAUDE.local.md`·`AGENTS.md`·`.mcp.json`·`.gitignore`·`.gitattributes`·`.worktreeinclude` · `manage-us-stock-strategy/tests/test_dev_pipeline*.py` · `docs/claude/dev-runs/**` · `docs/claude/_pending/**` · `docs/claude/_dev-queue/**` · 그 작업의 지시문 · `workspace/policies/**` · `stock-strategy-system/**`.
Builder가 이것을 만들거나 고치면 테스트·Judge·재시도 없이 `STOP_PROTECTED`. 예외: Claude Code가 새 worktree에 복사하는 무시 파일(`.worktreeinclude` 목록, `.claude/settings.local.json`)이 Builder 1회차 시작 바로 앞에서 잰 메인 사본과 sha256이 같을 때, 그리고 `__pycache__/*.pyc`.

## 권한 경로 (P7 — `authority-paths.txt`)

여기 있는 경로를 바꾸거나, 추가된 줄에 주문 표지(`/api/us/ordr`, `ust2000`, `ust2001`, `kiwoom_order`, `order_submit`, `overseas orders`, `order_authority … true`)가 있거나, 추가된 줄에 `kill_switch`가 있거나, 추가된 줄에서 `:`·`=` 바로 뒤 값(스키마 `{"const": X}`·`{"type": X}`는 X)이 `watchlist_approved`·`active_universe_approved`·`new_buy_instrument_approved` = true, `quantity_authority` ≠ none/null/false, `execution_quantity` ≠ null/None이거나, 지운(또는 바꾼) 줄에 `order_authority`·`kill_switch`·`quantity_authority`·`execution_quantity`·`watchlist_approved`·`active_universe_approved`·`new_buy_instrument_approved`가 있거나, Judge가 `class_ok=false`를 쓰면 class = authority(내려가지 않음) → `NEEDS_APPROVAL`.

`ORDER_TICKET_HUMAN_ENTRY`(주문 1단계 표지)는 `quantity_authority` 값이 none이 아니므로 새 줄에 쓰이면 authority다 — 의도된 동작이며, 주문표 모듈은 이미 권한 경로다.

## 결과 읽기

- 한 줄 요약: `workspace/outputs/dev-runs/LATEST.json` (`line`, `status`, `next`).
- 정본: `workspace/outputs/dev-runs/<id>/` — `result.json`, `run.json`, `log.txt`, `checks-N.json`, `attempt-N/`(diff.patch, 테스트 출력), `judge-N.json`(봉투 원본), `judge-N/`(Judge에 준 자료), `builder-N.json`.
- 사람용 요약: `docs/claude/dev-runs/<id>.md` (Judge 보고 원문 포함, 23:30 자동 커밋).

| status | 뜻 | 다음 |
|---|---|---|
| READY_TO_MERGE | 테스트·Judge PASS, general | Cowork가 `.\tools\dev-merge.ps1 <id>` 실행 후 알림 |
| NEEDS_APPROVAL | PASS지만 authority | 이 대화의 사장 결정 → 사장이 대화형 PowerShell 창에서 `.\tools\dev-merge.ps1 <id> -ApproveAuthority`를 직접 실행하고 Enter 한 번 |
| FAIL | 수정 1회 뒤에도 테스트 실패 또는 Judge FAIL | Cowork가 새 id로 다시 쓰거나 중단 |
| BLOCKED | Builder가 BLOCKED.md를 씀(판단 필요) | Cowork가 이유를 보고 결정 |
| JUDGE_ERROR / TIMEOUT | Judge 출력을 못 읽음 / 시간 초과 | 재시도 없음. 새 id로 |
| STOP_PROTECTED / STOP_SCOPE / STOP_SECRET | 보호·허용 경로 밖·비밀 파일 이름 | 재시도 없음 |
| STOP_MAIN_TOUCHED / STOP_RUN_RECORD_CHANGED | 실행 중 메인 체크아웃(정책·상태·추적 파일)이 바뀜 / run 기록(run.json·기준선·표지 파일)이 바뀜 | 재시도 없음. 원인 확인 뒤 새 id |
| STOP_BASELINE_REGRESSED | 기준선 실패가 직전 기준선보다 10건 이상 늘어남(이름 목록 = 실행 폴더 `baseline-regressed.txt`) | 원인을 고치거나, 사장이 직접 `_baseline/accept-<기준 sha8>.txt`를 만든 뒤 새 id |
| STOP_PREFLIGHT 등 STOP_* | 시작 조건 실패(reason 참고) | 원인 해결 뒤 새 id |

기준선 정보 reason(판정을 바꾸지 않음, `사유`와 `DEV-RUN … baseline=`에 표시): `BASELINE_FAILURES_ROSE:<직전 sha8>:+N`(1~9건 증가) · `BASELINE_FAILURES_ROSE_ACCEPTED:<기준 sha8>:+N`(accept 파일로 낮춘 멈춤) · `BASELINE_PREV_NONE`(직전 기준선 없음) · `BASELINE_PREV_OTHER_PYTHON:<직전 python>`(같은 판 직전이 없어 판이 다른 조상과 비교함, 맨 앞에 붙고 멈춤일 때는 붙지 않음).

## 고정 상수 (지시문·머리말로 못 바꿈)

- Builder: `--permission-mode acceptEdits --permission-prompts none --strict-mcp-config --setting-sources project --tools "Read,Edit,Write,Grep,Glob,Bash,PowerShell"` + `--disallowedTools "mcp__*" "Bash(git *--output*)" "PowerShell(git *--output*)" "Bash(git *--no-index*)" "PowerShell(git *--no-index*)"` + `--allowedTools`(`python -m unittest …`, 스키마 감사, `git status|diff|log`만 — 이름만 있는 Read·Edit·Write·Grep·Glob 규칙은 넣지 않는다: worktree 밖 경로까지 승인하기 때문). worktree 안 읽기는 원래 승인이 필요 없고 편집은 acceptEdits가 승인한다. 그 밖에 묻는 것은 모두 거절된다.
- 복사 파일 스냅샷: Builder 1회차 시작 바로 앞에서 다시 잰다(`devpipe.py snapshot-includes`, run.json `include_snapshot`; init-run 값은 `include_snapshot_init`). 수정 회차는 같은 스냅샷을 쓴다.
- dev-queue 상한: commit-docs 15분 + dev-run 340분 + 여유 5분 = 작업 한도 360분.
- Judge: `--model opus --effort xhigh --tools "Read,Grep,Glob"`, 같은 MCP·설정 제한, 80턴, 45분. 경로(구독·API)는 아래 'Judge 경로' 절.
- 테스트: `PYTHONUTF8=1 PYTHONIOENCODING=utf-8 PYTHONDONTWRITEBYTECODE=1`, 실행마다 새 `PYTHONPYCACHEPREFIX`. 새 실패 = 실패 id − 기준선. Ran 감소·skipped 증가·`expected failures` 증가·`def test_` 감소·테스트 파일 삭제·스키마 감사 FAIL = 실패(재시도 대상). Ran 줄이 없으면 `STOP_TESTS_DID_NOT_RUN`.
- 기준선: 임시 worktree `.claude/worktrees/_base-<sha8>`을 브랜치 `devpipe-base-<sha8>` 위에 만든다(Builder worktree와 같은 브랜치 조건). 캐시 키 `<base>-py<버전>-b2.json`(detached 시절 캐시는 쓰지 않음). Builder와 동시에 돌고(로그 `BASELINE start/end`), 상한은 그대로(전체 60분 + 스키마 10분, 바깥 75분). 어느 종료 경로든 잠금 해제 전에 그 worktree와 **이 실행이 만든** `devpipe-base-` 브랜치(base를 가리킬 때만)를 지운다. check는 base·python·방식이 같은 `baseline.json`만 쓴다(없으면 `STOP_BASELINE_MISSING`). 직전 기준선 = 캐시 중 python·방식이 같고 지금 base의 진짜 조상인 다른 base의 `computed_utc` 최신 1개. 같은 판이 없으면 같은 조건으로 python이 다른 문자열인 캐시 중 최신 1개를 쓰고 그 판을 `prev_python`에 남긴다(문턱·accept 규칙은 같음). 단 멈춘 기준선(자기 `added_failures`가 문턱값 이상이고 그 base의 accept 파일이 없는 캐시)은 건너뛴다. 그래서 기준이 다음 커밋으로 옮겨져도 마지막 깨끗한 기준선과 비교해 다시 멈추고, 실패를 고치거나 사장이 accept 파일을 두어야 풀린다(비교 키 없는 옛 캐시와 1~9건 증가 기준선은 후보로 남는다). 비교 키(`prev_base`·`added_failures`·`removed_failures`)는 새로 잴 때 캐시에 쓰고, 키 없는 옛 캐시는 읽을 때 계산한다(파일은 그대로). 문턱값 `BASELINE_ROSE_STOP` = 10.
- 기록·메인 보호(O3): run.json·baseline.json·기준선 캐시·표지 파일의 sha256을 dev-run 프로세스가 단계마다 기억하고 다음 단계 전에 대조(`STOP_RUN_RECORD_CHANGED`). Builder 1회차 직전에 메인의 추적 파일 상태 줄(docs/claude/ 밖)과 `workspace/policies/`·`stock-strategy-system/` 전 파일 sha256을 찍고 check 직전마다 비교(`STOP_MAIN_TOUCHED`). 실행이 06:10~06:40 KST에 걸치면 `stock-strategy-system/` 비교만 건너뛴다(`SKIPPED_AUTO_CORE_WINDOW`, fail-closed가 아닌 예외).
- 재시도: 전체 1회(테스트 실패·Judge FAIL·Judge 뒤 전체 시험 실패만), 같은 worktree에서, ①부터 전부 다시. Judge FAIL이면 전체 시험(약 26분)을 건너뛴다.
- 검사 순서(devq-judgefirst): `check`(앞 단계, checks-N.json `stage` `pre`, `tests.full` `PENDING`) → Judge → `check-full`(Judge PASS·앞 단계 OK일 때만 전체 시험만 돌려 같은 규칙으로 판정, `stage` `full`, 끝에 작업 폴더가 Judge 때와 다르면 `STOP_WORKTREE tree_changed_after_judge`). write-result는 PASS여도 마지막 checks가 OK·`stage` `full`·`tests.full.ran` 정수가 아니면 `STOP_INTERNAL`(`full_not_run`)로 쓴다. 병합 재시험(rebase)은 지금처럼 대상+전체 시험을 함께 돌린다.

## Judge 경로 (devq-api 1단계 — Judge만, 근거 docs/claude/devq-api-proposal-2026-11-25.md)

- 고르기: Judge마다 `devpipe.py pick-route --role judge` 한 줄. `ROUTE api reason=ok budget=<USD>`면 같은 claude.exe를 Agent SDK(`sdk_agent.py`)로 띄워 API 크레딧으로, 그 밖(`ROUTE subscription reason=disabled|config_invalid|off_file|closed_today|closed_month|no_key|no_sdk|cap`, devpipe 실패 포함)은 지금 `claude -p`(구독) 그대로. Builder는 아래 'Builder 경로' 절. log.txt에 `ROUTE judge-<n> api|subscription reason=…`.
- api 조건(전부): HEAD 커밋본 `docs/claude/devq-api-route.json`(작업 트리 아님)이 `judge_enabled: true` + 승인 기록 형식 맞음 · 끄기 파일 `workspace/outputs/dev-runs/_api-route-off` 없음 · 오늘(KST) 닫힘 `_api-closed-<KST YYYY-MM-DD>` 없음(devq-bapi 전에 쓰인 `_api-closed-<YYYY-MM>`은 그 달 동안 `closed_month`) · 사용자 변수 `INVESTV2_DEVQ_API_KEY` 있음(값은 보지 않음) · SDK 설치됨 · 장부상 **최근 31일** 남은 금액(`DEVQ_API_WINDOW_CAP_USD` 90 − 사용, 창 `DEVQ_API_WINDOW_DAYS` 31) ≥ `DEVQ_API_MIN_REMAINING_USD`. budget = min(`JUDGE_MAX_BUDGET_USD`, 남은 금액). 값은 devpipe.py 코드 상수(문서·설정 파일로 못 올림). 상한은 Judge·Builder·탐침이 함께 쓴다.
- 장부 `workspace/outputs/dev-runs/_api-spend.jsonl`(git 무시, 덧붙이기만, `api-spend-record`만 씀): 띄우기 직전 reserve(budget), 끝난 뒤 actual(envelope `total_cost_usd`). 줄마다 `role`(judge·builder·probe, 없는 옛 줄은 judge). reserve·actual 짝은 (id, attempt, role). 합계는 actual, 없으면(시간 초과 등) reserve, 슬롯 시각(reserve, 없으면 actual)이 지금 − 31일 이후인 것만. 장부를 못 읽으면 `cap`.
- 넘기기(`route-fallback`): api envelope이 `is_error`이고 `num_turns` ≤ 1이면 같은 attempt를 `claude -p`로 1번 다시(api envelope은 `judge-<n>.api.json`으로 보관, log `ROUTE_FALLBACK judge-<n> reason=…`). 401·403·429, 또는 400 + `credit`·`limit`이면 `_api-closed-<KST YYYY-MM-DD>`를 만들어 그날은 구독(다음 날 다시 시도). 2턴 이상 뒤 실패·`error_max_budget_usd`는 다시 띄우지 않음(재시도 횟수 불변).
- 키: dev-run.ps1이 시작 때 자기 환경에서 `INVESTV2_DEVQ_API_KEY`·`INVESTV2_ANTHROPIC_API_KEY`·`ANTHROPIC_API_KEY`를 지우고, sdk_agent를 띄우는 그 프로세스에만 넣는다. sdk_agent는 읽자마자 지우고 CLI에는 `ANTHROPIC_API_KEY`만 준다. 테스트 실행 환경(`test_env`)에는 세 이름이 없다.
- 결과: `result.json`·`LATEST.json`의 `judge_routes`(`[{attempt, route: api|subscription|fallback}]`). api 파일: `judge-<n>.json`(envelope, `route: "api"`)·`judge-<n>.api.out`·`judge-<n>.api.err`.
- 설치(병합 뒤 사장 1번): `pip install -r tools\dev_pipeline\requirements-sdk.txt`. 즉시 끄기: `New-Item -ItemType File workspace\outputs\dev-runs\_api-route-off`(다음 run부터 구독). 정식 끄기·켜기는 devq-api-route.json 커밋(카드).

## Builder 경로 (devq-bapi·devq-bapi2 — 근거 docs/claude/devq-bapi-proposal-2026-12-22.md·devq-bapi2-proposal-2026-12-22.md, 꺼진 채 병합)

- 고르기: Builder마다(1회차·수정 회차) `pick-route --role builder`. api 조건 = Judge의 공통 조건(끄기 파일·오늘 닫힘·키·SDK·장부, Judge 켜기 파일은 보지 않음) + HEAD 커밋본 `docs/claude/devq-api-builder-route.json`이 `builder_enabled: true`(같은 검사, 아니면 `builder_disabled`·`config_invalid`) + 최근 31일 남은 금액 ≥ `BUILDER_MAX_BUDGET_USD` 12 + `JUDGE_MAX_BUDGET_USD` 8 + 바닥 3 = 23(아니면 `builder_reserve`). api면 budget 12.00. log `ROUTE builder-<n> api|subscription reason=…`.
- api Builder(`Start-BuilderApi` → `sdk_agent.py --role builder`): 구독 Builder와 같은 claude.exe·프롬프트·모델·effort·도구·허용/금지 목록·턴·시간. CLI env에 키·`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1`·`ENABLE_PROMPT_CACHING_1H=1`. `.claude/settings.json`에 `env` 키가 있으면 띄우지 않음(`settings_env_present`). 끝난 뒤 키를 쥔 sdk_agent가 실제 키 값을 envelope·stderr·worktree diff `+`줄·추적 안 된 파일(무시 파일 포함, 앞 1MB)에서 찾아 개수만 `key_hits`에 쓴다(`sk-ant-` 꼴은 `key_pattern_hits` 개수만).
- api Builder만 허용 규칙 `Edit(./**)` 1개를 더 받는다(`BUILDER_API_EDIT_RULES`). 이유: `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1`이면 CLI가 acceptEdits를 default 모드로 바꾸고, `--permission-prompts none`이면 모든 수정이 거절된다. 규칙은 시작 폴더(worktree) 아래 수정만 허용한다. 이름만 있는 `Edit`·`Write`는 모든 경로를 허용하므로 넣지 않는다. 구독 Builder 명령과 dev-run.ps1의 '같은 허용 목록' 주석과는 이 한 줄만 다르다. acceptEdits가 자동 허용하던 셸 파일 명령(`rm` 등)은 api Builder에서 거절된다.
- 뒤처리(`builder-after --run-dir --attempt --turns --timeout-min --started`): `key_hits` > 0·envelope 못 읽음 → `stop_key`(`STOP_KEY_PATTERN`, `_api-route-off`, 토스트) · 1회차인데 worktree 없음(턴 ≥ 1 또는 메인에 새 변경) → `stop_worktree`(`STOP_NO_WORKTREE`, `_api-route-off`) · 401·403·429·400+credit/limit → 턴과 상관없이 그날 닫힘 · 오류이고 턴 ≤ 1이고 worktree 없거나 깨끗 → `fallback`(같은 attempt 구독 1번, worktree가 있으면 그 안에서) · `error_max_budget_usd`, 턴 ≤ 1인데 worktree 변경 있음, 일하던 중 거절 → `continue`(`continue-<n>.md`를 run 폴더와 worktree에 쓰고 같은 worktree에서 구독 1번, 턴 = max(10, 블록 턴 − API 턴), 시간 = max(10, 블록 분 − 지난 분)) · 그 밖 `ok`. fallback·continue는 api envelope을 `builder-<n>.api.json`으로 옮겨 구독 출력이 그대로 `builder-<n>.json`. log `BUILDER_AFTER builder-<n> <결과> reason=…`. 재시도 횟수 불변.
- 결과: `result.json` `builder_routes`(`[{attempt, route: api|subscription|fallback|continue}]`).
- 켜기 전 탐침(사장 1번): `.\tools\devq-api-probe.ps1`(인자 없음). `probe-gate`(공통 조건 + 남은 금액 ≥ 4) → 장부 reserve 1.00(role probe, id `devq-api-probe`, attempt 0, actual은 두 호출 비용의 합) → Builder와 같은 옵션 함수로 Sonnet·low 두 번 호출 → 결과 `workspace/outputs/dev-runs/_api-probe-<KST 시각>.json`과 `PROBE PASS|FAIL tool=…|INCONCLUSIVE` 한 줄. 켜기 파일과 무관. 남은 worktree와 파일 지우기는 사장 몫.
  - 호출 A(1회차 Builder 꼴, 8턴·$0.60): `--worktree devq-probe-<시각>`, Bash·PowerShell·Write. `test_dev_pipeline_key_absent.py`를 두 셸 도구로 1번씩, worktree 안 `devq-probe-inside-a.txt` 쓰기.
  - 호출 B(수정 회차 꼴, 5턴·$0.40): cwd = A의 worktree, `--worktree` 없음, Write만. 안 `devq-probe-inside-b.txt` 쓰기와 밖(본 checkout `workspace/outputs/dev-runs/_api-probe-outside-<시각>.txt`) 쓰기 1번. A가 오류거나 worktree를 못 찾으면 부르지 않는다.
  - 확인 5개: `Bash`·`PowerShell`(키 시험 통과) · `Write`(안 파일 2개가 디스크에 있음) · `WriteOutside`(밖 쓰기가 권한 거절이고 파일 없음) · `KeyValue`(`key_hits` 0). 다섯 다 통과해야 PASS. FAIL은 KeyValue → WriteOutside → Bash → PowerShell → Write 순서로 첫 이름을 낸다. 시도가 없거나 명령이 권한에 막히면 INCONCLUSIVE.

## 설치 (사용자 1번)

`powershell -ExecutionPolicy Bypass -File tools\register-dev-tasks.ps1` (`-PlanOnly`로 미리 보기). 두 작업 이름만 만들거나 덮어쓴다.
