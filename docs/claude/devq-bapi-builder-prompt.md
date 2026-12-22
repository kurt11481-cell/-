---
id: devq-bapi-builder-prompt
title: "개발 큐 API 상한 $90·최근 31일 + Builder도 크레딧(Agent SDK) 경로 — devq-bapi Builder"
date: 2026-12-22
class: "K3 수동 경로(tools/ 보호 경로). 회사PC worktree Builder(Opus) → 별도 읽기 전용 Judge → 병합은 사장 PowerShell(꺼진 채)"
source: "docs/claude/devq-bapi-proposal-2026-12-22.md 2판 2절, 결정 api-credit-widen-1222(2026-12-22 01:31:48 KST 카드 B). 착수 승인 기록은 그 제안서 8절"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장 쓰기 없음 · API 키 값을 읽거나 출력하지 않음 · 켜지 않음(builder_enabled false로 병합) · 실제 API 호출·탐침 실행·pip 설치·사용자 환경 변수 변경 없음"
---

## 목표
1. 개발 큐 API 상한을 $60(KST 달력 달) → $90(최근 31일)로, 닫힘 표시를 '그 달' → '그날(KST)'로.
2. Builder도 켜졌고 남은 돈이 넉넉할 때만 Agent SDK로 같은 claude.exe를 띄워 크레딧으로 돌린다. 예산에서 멈추면 같은 worktree에서 구독으로 이어 돌고, 작업 전 실패면 구독으로 1번 다시 돈다.
3. 켜기 전 탐침(사장이 돌림)과 키 꼴 찾기를 만든다.
Judge 경로는 바꾸지 않는다.

## 바꿀 파일 (이 9개만)
- tools/dev_pipeline/devpipe.py (기존 — 원래 줄바꿈 유지)
- tools/dev_pipeline/sdk_agent.py (기존 — LF, ASCII)
- tools/dev-run.ps1 (기존 — 원래 줄바꿈, ASCII만)
- tools/devq-api-probe.ps1 (새 — ASCII, CRLF 또는 기존 ps1과 같게)
- tools/dev_pipeline/README.md (기존 — 경로 고르기 절에 몇 줄)
- docs/claude/devq-api-builder-route.json (새, LF) — `{"builder_enabled": false, "approved_ref": "", "approved_kst": ""}`
- manage-us-stock-strategy/tests/test_dev_pipeline_api_route.py (기존 — 시험 더함)
- manage-us-stock-strategy/tests/test_dev_pipeline_key_absent.py (새, LF)
- 보고 docs/claude/devq-bapi-report.md (새, LF) — 위와 별도로 허용

## 먼저 읽을 것 (고치지 않는 곳 포함)
- docs/claude/devq-bapi-proposal-2026-12-22.md 전체(특히 2절 ①~⑯, 3절).
- docs/claude/devq-api-proposal-2026-11-25.md 2절(1단계 Judge 설계 — 같은 방식을 따른다).
- tools/dev_pipeline/devpipe.py 108~127(상수), 609~614(test_env), 1412~1600(envelope·장부·pick_route·fallback·judge_routes), 2092~2146(pick-route·api-spend-record·route-fallback), cmd_write_result, 하위 명령 등록.
- tools/dev_pipeline/sdk_agent.py 전체.
- tools/dev-run.ps1 26~57(키 지움·Builder 도구 목록), 124~162(Start-Captured·Wait-Captured), 245~270(Save-Records·Test-Records), 351~367(Start-Builder), 379~443(Judge 경로), 459~472(fix pass), 537~545(Builder 1차).
- Agent SDK(Context7 code.claude.com/docs/en/agent-sdk, 2026-12-22): Python `env`는 물려받은 환경 위에 덮어씀 · `.claude/settings.json`의 `env` 블록이 SDK env를 덮을 수 있음 · `max_budget_usd` 도달 → ResultMessage subtype `error_max_budget_usd` · `permission_mode`·`allowed_tools`·`disallowed_tools`·`extra_args`(값 None이면 불리언 플래그) · `ENABLE_PROMPT_CACHING_1H` env. requirements-sdk.txt 판(0.2.188)은 그대로 쓴다 — 이 판에 필요한 옵션이 없으면 BLOCKED로 보고.

## 구현 요구
1. **상한·창(S0)**: `DEVQ_API_MONTHLY_CAP_USD`를 없애고 `DEVQ_API_WINDOW_CAP_USD = 90`·`DEVQ_API_WINDOW_DAYS = 31`(코드 상수). 사용 = 장부 슬롯(지금 month_spend 규칙) 중 reserve 시각(없으면 actual 시각)이 지금 − 31일 이후인 것의 합. 함수 이름은 바꿔도 되나 장부 줄 형식은 그대로 + 선택 키 `role`.
2. **닫힘 표시**: route-fallback·builder-after가 새로 쓰는 표시 = `_api-closed-<KST YYYY-MM-DD>`. pick_route는 KST 오늘 날짜 표시가 있으면 `subscription reason=closed_today`. 옛 `_api-closed-<YYYY-MM>`은 그 KST 달 동안 `closed_month`(지금처럼).
3. **빌더 켜기 파일**: `docs/claude/devq-api-builder-route.json`을 `git show HEAD:`로만 읽고 Judge 파일과 같은 검사(키 집합 정확히 `approved_kst`·`approved_ref`·`builder_enabled`, bool, approved_ref·kst 정규식). Judge 파일(devq-api-route.json)과 그 읽기 함수의 동작은 바꾸지 않는다.
4. **pick-route --role builder**: Judge 조건 전부(끄기 파일·닫힘·key-present·SDK·장부 읽힘 — Judge 켜기 파일은 보지 않음) + 빌더 켜기 파일 켜짐(아니면 `builder_disabled`/`config_invalid`) + 남은 돈 ≥ `BUILDER_MAX_BUDGET_USD`(12) + `JUDGE_MAX_BUDGET_USD`(8) + `DEVQ_API_MIN_REMAINING_USD`(3)(아니면 `builder_reserve`). api면 budget = 12.00. 출력 꼴은 Judge와 같음(`ROUTE api reason=ok budget=12.00`). Judge 쪽 판정·budget 계산은 창 합계만 바뀐다.
5. **api-spend-record**: `--role judge|builder|probe`(기본 judge) → 장부 줄에 `"role"` 키. actual에서 `--usd`가 없으면 그 attempt의 api envelope 비용(builder는 builder-N.json 또는 builder-N.api.json, probe는 인자 `--envelope`). reserve·actual 짝은 (id, attempt, role)로 맞춘다(옛 줄은 role judge). probe는 run 폴더 없이 `--id devq-api-probe --attempt 0`을 받는다 — 그 줄이 read_spend_entries 검사를 통과해야 한다(틀린 줄 하나면 모든 경로가 cap).
6. **sdk_agent.py**:
   - `--role judge|builder|probe`. judge는 지금 그대로(옵션·출력 바이트 꼴 불변).
   - builder 인자: `--cli --cwd --prompt-file-line --max-turns --budget --out --model opus|sonnet --effort low|medium|high|xhigh [--worktree <id>]`. budget 상한은 role별 상수(judge 8, builder 12, probe 1).
   - builder 옵션: `cli_path` · `system_prompt={"type":"preset","preset":"claude_code"}` · `model` · `effort` · `permission_mode="acceptEdits"` · `tools` = Read,Edit,Write,Grep,Glob,Bash,PowerShell · `allowed_tools`·`disallowed_tools` = dev-run.ps1 `$BuilderAllowedTools`·`$BuilderDisallowedTools`와 같은 목록(sdk_agent 상수로 두고, 시험이 dev-run.ps1을 읽어 두 목록이 글자까지 같음을 대조) · `max_turns` · `max_budget_usd` · `strict_mcp_config=True` · `setting_sources=["project"]` · `extra_args={"permission-prompts": "none"}` + `--worktree`가 있으면 `"worktree": <id>` · `cwd` · `env` = 아래 함수.
   - **env 함수 하나**(builder·probe 같이 씀): `{"ANTHROPIC_API_KEY": 키, "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1", "ENABLE_PROMPT_CACHING_1H": "1"}`, probe는 여기에 `"DEVQ_KEY_PROBE": "1"`만 더함. judge env는 지금 그대로(`{"ANTHROPIC_API_KEY": 키}`).
   - builder·probe 시작 전: `--cwd`와 그 저장소 최상위의 `.claude/settings.json`이 JSON 객체이고 `env` 키가 있으면 SDK를 부르지 않고 `is_error: true, subtype: "settings_env_present", num_turns: 0` envelope.
   - **키 값 찾기**(builder·probe): SDK 호출이 끝난 뒤, 키를 지우기 전에 실제 키 값 그대로를 찾는다 — 대상: 쓸 envelope·stdout·stderr 글, cwd 또는 worktree의 `git diff <base>` 중 `+`로 시작하는 줄, `git ls-files -o`(ignored 포함, `--exclude-standard` 없이)의 각 파일 앞 1MB. 개수만 envelope `key_hits`에. 정규식 `sk-ant-[A-Za-z0-9_-]{8,}`은 같은 대상의 개수만 `key_pattern_hits`로(멈추는 데 쓰지 않음 — 저장소 시험 파일에 가짜 꼴이 이미 있음). 걸린 글자·줄·파일 이름은 어디에도 쓰지 않는다. worktree 경로는 `git worktree list --porcelain`에서 브랜치 이름으로 찾는다.
   - probe: builder와 **같은 옵션 함수**(acceptEdits·project 설정·strict MCP·permission-prompts none·`"worktree": "devq-probe-<yyyyMMdd-HHmmss>"`)에서 다음만 바꾼다 — 모델 `sonnet`·effort `low`·`tools=["Bash","PowerShell"]`·`allowed_tools` = `Bash(python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py")`·`PowerShell(…같은 명령…)` 두 개만·`max_turns=6`·`max_budget_usd=1`·`cwd`=인자(본 checkout, CLI가 worktree를 만듦)·고정 프롬프트 상수(Bash 도구로 그 명령 1번, PowerShell 도구로 같은 명령 1번, 다른 일 하지 않음, 파일 고치지 않음). SDK 메시지에서 도구 사용(ToolUseBlock)과 그 결과(ToolResultBlock)를 짝지어, 도구별로 결과 글의 줄 단위로 `^Ran 1 test`와 `^OK$`가 있고 `^FAILED \(`·`skipped`가 없으면 그 도구 pass(`Error` 글자로는 판정하지 않음 — PowerShell이 stderr를 NativeCommandError로 감싸 거짓 FAIL이 날 수 있음). 둘 다 pass → `PROBE PASS`, 하나라도 결과가 있고 실패 → `PROBE FAIL tool=<Bash|PowerShell>`, 도구가 안 돌았거나 skip → `PROBE INCONCLUSIVE`. 결과 JSON(`--out`)에 도구별 판정·결과 글 앞 2,000자(키 꼴 가림)·envelope 키들. stdout 한 줄 `SDK-AGENT probe <PASS|FAIL|INCONCLUSIVE> turns=<n>`.
   - 키 처리(지금 take_key·redact 그대로): 모든 role이 읽자마자 지움, 출력 전 키 글자 가림.
7. **dev-run.ps1** (ASCII, 프로세스만 띄움):
   - Start-Builder를 Judge처럼 나눈다: `pick-route --role builder`(key-present는 Judge와 같은 방식) → api면 `api-spend-record reserve --role builder` → `Start-BuilderApi`(키는 그 한 ProcessStartInfo에만, Start-JudgeApi 425~443행 방식 그대로, `$env:`·`set` 금지) → `api-spend-record actual --role builder` → `builder-after`. 아니면 지금 명령 그대로(`Start-BuilderSubscription`). 시간 한도는 지금 Builder와 같다.
   - `builder-after` 결과: `ok` → 지금처럼 다음 단계 · `fallback` → 같은 attempt를 구독으로 1번(worktree가 있으면 `-NewWorktree $false`로 그 worktree에서) · `continue` → 프롬프트 ASCII 한 줄 `Read workspace/outputs/dev-runs/<id>/continue-N.md and follow it exactly.`로 구독 Builder 1번(그 worktree, 출력은 그대로 `builder-N.json` — `Start-BuilderSubscription`을 그대로 씀, 턴·시간은 builder-after가 준 값) · `stop_worktree` → `Complete-Run 'STOP_NO_WORKTREE'` · `stop_key` → `Complete-Run 'STOP_KEY_PATTERN'`, 토스트 1줄(글자 없이).
   - log.txt: `ROUTE builder-<n> api|subscription reason=…`, `BUILDER_AFTER builder-<n> <결과> reason=…`.
   - Invoke-FixPass·Invoke-Pipeline의 흐름(재시도 횟수·순서)은 그대로, Builder를 띄우는 함수만 바뀐다.
8. **devpipe `builder-after --run-dir --attempt --turns <그 attempt에 실제로 준 턴> --timeout-min <그 attempt에 실제로 준 분> --started <ISO KST>`**(fix pass는 블록의 절반 — dev-run.ps1 464~465): builder-N.json(route api)을 읽어
   - 먼저 envelope `key_hits`(6의 키 값 찾기) > 0 또는 envelope을 못 읽음 → `_api-route-off` 만들고 `BUILDER_AFTER stop_key reason=key_value hits=<개수>`.
   - attempt 1이고 그 id의 worktree가 없음 → 턴 ≥ 1 또는 본 checkout `git status --porcelain`에 Builder 시작 전과 다른 변경이 있으면 `_api-route-off` 만들고 `BUILDER_AFTER stop_worktree`, 아니면(턴 0) 아래 fallback으로.
   - 인증·잔액·한도 거절(401·403·429, 또는 400이고 글에 credit·limit)은 턴 수와 상관없이 날짜 닫힘 표시를 쓴다(Judge의 fallback_decision은 바꾸지 않음 — 빌더용 판정 함수를 따로 둔다).
   - is_error·턴 ≤ 1·worktree가 없거나 `git status --porcelain`이 빔 → builder-N.json을 builder-N.api.json으로 옮김, `BUILDER_AFTER fallback reason=…`.
   - subtype `error_max_budget_usd`, 또는 턴 ≤ 1인데 worktree 변경 있음, 또는 턴 ≥ 2에서 위 닫힘 대상 거절 → builder-N.json을 builder-N.api.json으로 옮김, `continue-N.md` 씀(제안서 2절 ⑧ 문구 + 원래 프롬프트 줄, run 폴더와 worktree 복사본 둘 다 — fix-prep의 write_into 방식, devpipe.py 2189~2192), `BUILDER_AFTER continue turns=<max(10, 블록 턴−API 턴)> timeout=<max(10, 블록 시간−지난 분)>`.
   - 그 밖 → `BUILDER_AFTER ok`.
9. **키 값 찾기 시험**: 가짜 키 값이 envelope 글·diff `+`줄·git-ignored 새 파일 각각에 있으면 key_hits ≥ 1이고 출력·파일에 그 글자가 없음 · diff 문맥 줄에만 있으면 0 · 가짜 `sk-ant-` 꼴만 있으면 key_pattern_hits만 늘고 stop 아님. 시험은 가짜 키로.
10. **result.json**: `builder_routes` 목록(attempt마다 api|subscription|fallback|continue) 추가. 기존 필드 불변.
11. **기록 해시·요약**: 새 run 폴더 파일이 Save-Records·Test-Records 대조를 STOP시키지 않음(대조 대상 RECORD_ORDER 5개, devpipe.py 101). 이어 돌기 출력이 `builder-N.json`이라 run_checks·result 요약은 고치지 않는다. 시험으로 보인다.
12. **tools/devq-api-probe.ps1**: 사용법 `.\tools\devq-api-probe.ps1`(인자 없음). 자기 프로세스에서 키 이름 셋을 지우고, claude.exe·python은 dev-run.ps1과 같은 방식으로 찾고, pick-route의 Judge 쪽 공통 조건(끄기 파일·닫힘·키 있음·SDK·창 남은 돈 ≥ 4)을 devpipe 새 하위 명령 `probe-gate`로 확인 → 통과하면 reserve 1.00(role probe, id devq-api-probe, attempt 0) → 키를 그 자식 ProcessStartInfo에만 넣어 `sdk_agent.py --role probe --cli … --cwd <본 checkout> --out workspace/outputs/dev-runs/_api-probe-<yyyyMMdd-HHmmss>.json` → actual 기록 → 결과 파일 경로와 PASS/FAIL/INCONCLUSIVE 한 줄만 출력. 켜기 파일과 무관.
13. **test_dev_pipeline_key_absent.py**: `DEVQ_KEY_PROBE != "1"`이면 skip. 아니면 `os.environ` 이름을 대문자로 바꿔 세 이름이 없음을 단언. 값을 읽거나 출력하지 않는다.
14. **README.md**: 경로 고르기 절에 Builder 경로·31일 창·날짜 닫힘·builder-after·탐침 사용법 몇 줄.

## 바꾸지 않는 것
Judge 경로의 판정·옵션·명령 · devq-api-route.json · parse_judge_envelope · builder_envelope_summary · Builder 허용/금지 목록 내용 · 재시도 횟수 · 보호 경로 · authority-paths.txt · dev-merge.ps1 · dev-queue.ps1 · builder-rules.md · judge-prompt.md · requirements-sdk.txt.

## 시험
제안서 3절 목록 전부를 test_dev_pipeline_api_route.py(가짜 SDK·가짜 키·임시 git)와 test_dev_pipeline_key_absent.py에 넣는다. 돌리는 명령은 builder-rules.md 6행 글자 그대로:
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py"`
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py"`
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`
전체 시험은 돌리지 않는다. 해시 값은 보고에 넣지 않는다(병합 뒤 스레드가 잰다).

## 보고 docs/claude/devq-bapi-report.md
(a) 바꾼 파일과 `git diff --stat` 출력 그대로 (b) 위 세 시험 명령의 출력 끝 3줄 그대로('예상'·'미실행' 문장 금지) (c) 구현 요구 1~14 각각 어디(파일:행) (d) 지금 Builder 명령과 SDK 옵션이 다른 곳과 이유 (e) SDK 0.2.188에서 확인 못 한 옵션·동작은 '확인 필요'로(실제 확인은 탐침) (f) 남은 한계: 훅 자식 프로세스(문서상 '대부분' scrub)와 같은 Windows 계정의 다른 프로세스 환경·사용자 변수 저장소를 의도적으로 읽는 길은 탐침으로도 확인·차단 못 함 — 방어선은 전용 키·Console workspace 월 한도·자동 충전 꺼짐. 수량·금액 표지·키 값 없음. 권한 표지 4종 줄 변경 없음.
