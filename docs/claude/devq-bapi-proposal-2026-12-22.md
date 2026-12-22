# 개발 큐 API 상한 올림 + Builder도 크레딧으로 — K3 수정안 ① (devq-bapi, ② 구현)

- 상태: 수정안 2판(Opus 교차 검토·Fable 조언 반영, 9절). 사장 착수 카드(당일 1회) 전. tools/ 변경이라 K3 수동 경로(worktree Builder → 별도 읽기 전용 Judge → 사장 PowerShell 병합). **꺼진 채 병합**하고 켜기는 탐침 통과 뒤 별도 카드.
- 근거 결정: api-credit-widen-1222(2026-12-22 01:31:48 KST 카드 B 'Fable 조언 API판도 함께', 원문 docs/claude/api-credit-widen-2026-12-22.md 2·7절). 이 문서는 K3 두 건 중 ①(S0·B1). ②(F1·실행기 간격)는 advise-api-proposal-2026-12-22.md — ① 병합 뒤 따로 카드(CLAUDE.md 140행 '권한·한도 변경 동시 1건').
- 부딪히는 결정(active-decisions.md 검색 2026-12-22 02시 KST): **devq-api-on-1125**(184행 '하지 않음: Builder API 전환' — 284행 api-credit-widen-1222로 엶) · **devq-api-1125**(183행, Judge 경로 — 그대로 둠) · CLAUDE.md 85~100행 Authority/limit change(카드 기록 4가지·당일 1회) · 152~155행 Manual route · 140행 동시 1건 상한(아래 6절).
- 읽은 원문(회사PC HEAD 3048497, 2026-12-22 01:5x KST): tools/dev_pipeline/devpipe.py 108~127(상수)·609~614(test_env)·1423~1535(장부·pick_route)·1555~1577(fallback_decision)·2092~2146(하위 명령) · tools/dev_pipeline/sdk_agent.py 전체(237행) · tools/dev-run.ps1 26~57(키 지움·Builder 도구)·124~137(Start-Captured)·351~367(Start-Builder)·379~443(Judge 경로)·459~472(fix pass)·537~541(Builder 1차) · .claude/settings.json 최상위 키(effortLevel·permissions·hooks·worktree, env 없음) · workspace/outputs/dev-runs/_api-spend.jsonl 끝 5줄 · Agent SDK 문서(Context7 code.claude.com/docs/en/agent-sdk, 2026-12-22: Python `env`는 물려받은 환경 위에 덮어씀·설정 파일 env 블록이 덮을 수 있음·`max_budget_usd` 도달 = `error_max_budget_usd`·`ENABLE_PROMPT_CACHING_1H`) · claude-api 스킬 모델표(2026-11-03 캐시).
- 일 등급 A(보호 경로·비용 통로). 권한 표지 4종 줄 변경 없음 · 주문·키움·정책·상태 무관.

## 0. 결론
1. **S0: 월 상한 $60 → $90, 세는 법을 '최근 31일'로.** 지금은 KST 달력 달로 센다(devpipe.py 1492~1507·1525). 크레딧은 결제 주기(지난 만료 12/02·12/29 — 주기 시작일은 확인 필요)라, 상한이 차는 바쁜 달에는 월말·월초 두 몫이 한 주기에 겹쳐 크레딧이 바닥나고, 그러면 `_api-closed-<달>`이 **그 달 전체**를 구독으로 닫는다(2131~2143행). 최근 31일 합으로 세면 어느 주기(28~31일)든 $90을 넘지 않는다. 닫힘 표시도 '그 달'에서 '그날(KST)'로 줄여, 다음 날 다시 한 번 시도한다(거절된 시작은 돈이 안 들고 몇 초 뒤 구독으로 넘어감). 주기가 바뀌면 다음 날 저절로 다시 열린다.
2. **B1: Builder도 크레딧이 넉넉할 때만 Agent SDK로.** 조건 = 켜기 파일(새 `docs/claude/devq-api-builder-route.json`, HEAD본) + 남은 돈 ≥ Builder 1회 $12 + 같은 run의 Judge $8 + 바닥 $3 = **$23**. 아니면 지금 `claude -p`(구독) 그대로.
3. **예산에서 멈춘 Builder는 같은 worktree에서 구독으로 이어 돈다**(지금은 이 상태가 없어 반쪽 작업이 check로 넘어감 — dev-run.ps1 540~541행, devpipe.py 1565행). 작업 전 실패(턴 ≤ 1이고 worktree 변경 없음)는 Judge와 같이 구독으로 1번 다시. 일하던 중 크레딧·한도 거절도 같은 worktree에서 구독으로 이어 돈다.
4. **키 새는 길 막기 4겹 + 켜기 전 탐침 1건.** ① dev-run·test_env는 이미 키 이름 셋을 지움 ② Builder CLI env에 `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` ③ 탐침: Builder와 같은 옵션으로 Bash·PowerShell 도구가 각각 돌린 unittest 자식에 키 이름 셋이 없음을 도구 결과로 확인 ④ API Builder가 끝날 때마다, 키를 쥔 sdk_agent가 **실제 키 값 그대로**를 산출물·worktree diff의 `+`줄·추적 안 된 파일(git-ignored 포함)에서 찾고, 있으면 그 run을 멈추고 API 전체를 끔(사장이 전용 키 폐기). `sk-ant-` 꼴 정규식은 개수 기록만 — 저장소에 가짜 키 꼴이 이미 있어(test_gemini_worker.py 4곳·test_dev_pipeline_api_route.py 1곳, HEAD 3048497 `git grep`) 멈추는 데 쓰면 오탐으로 Judge API까지 꺼진다. 한계: 훅 자식(문서상 '대부분' scrub)과 같은 Windows 계정에서 다른 프로세스 환경·사용자 변수를 의도적으로 읽는 길은 탐침으로도 확인 못 함 — 방어선은 전용 키·Console workspace 월 한도·자동 충전 꺼짐.
5. 기다림: Judge와 같은 claude.exe를 SDK가 띄우므로 늘지 않음(추정). 예산 멈춤 뒤 이어 돌기만큼은 늘 수 있음 — 첫 5회 실측.

## 1. 숫자 (회사PC 원문)
| 항목 | 값 | 근거 |
|---|---|---|
| 12월 Builder | 64회, 정가 환산 $294.76, 중앙값 $3.70, 최대 $52.26, $12 넘은 것 3회 | api-credit-widen-2026-12-22.md 1절(dev-runs/*/builder-*.json) |
| 12월 Judge(API) | 25회 $31.19(12/7~12/14) | _api-spend.jsonl actual 합 |
| 12월 1~14일 Judge 전부 | 56회 $96.20 | 같은 문서 0절 4 |
| 지금 상수 | 상한 60 · 바닥 3 · Judge 1회 8 | devpipe.py 120~122 |
- $90에서 Builder 몫: Judge가 바쁜 달 월 $50~60을 먼저 쓰면 Builder는 월 $30~40(약 8~10회)만 크레딧으로 돈다. B1이 더하는 몫: 한가한 달(Judge 11월 $52.84 기준) 약 $0~37을 Builder가 크레딧으로 더 쓴다. 바쁜 달은 크레딧 총량이 같고 Builder가 먼저 당겨 쓸 뿐이다(Judge가 그만큼 구독으로). 이번 달 남은 약 $67은 이 건으로 못 건진다(_dev-queue 비어 있음, 장부 마지막 줄 12/14). 주간 한도의 몇 %인지는 확인 필요.

## 2. 수정안 (수동 경로 Builder가 만들 것)
허용 파일: `tools/dev_pipeline/devpipe.py` · `tools/dev_pipeline/sdk_agent.py` · `tools/dev-run.ps1` · 새 `tools/devq-api-probe.ps1` · `tools/dev_pipeline/README.md` · 새 `docs/claude/devq-api-builder-route.json` · 시험 `manage-us-stock-strategy/tests/test_dev_pipeline_api_route.py`(기존, 늘림) · 새 `manage-us-stock-strategy/tests/test_dev_pipeline_key_absent.py` · 보고 새 `docs/claude/devq-bapi-report.md`.

### S0 상한·세는 법
- ① `DEVQ_API_MONTHLY_CAP_USD = 60` → 이름을 `DEVQ_API_WINDOW_CAP_USD = 90`으로, 창 `DEVQ_API_WINDOW_DAYS = 31`(코드 상수, docs 파일로 못 올림). 사용 = 장부에서 reserve 시각이 지금부터 31일 안인 슬롯 합(슬롯 규칙은 지금 month_spend 그대로: actual 있으면 actual, 없으면 reserve).
- ② 닫힘 표시: 새로 쓰는 것은 `_api-closed-<KST YYYY-MM-DD>`(거절 난 날). pick_route는 오늘(KST) 날짜 표시가 있으면 `closed_today`. 옛 `_api-closed-<YYYY-MM>`은 그 달 동안 지금처럼 존중(이미 만든 표시를 무시하지 않음).
- ③ 크레딧이 남았는지 Console 값과 맞추는 장치는 만들지 않는다(키·Console을 읽지 않음). 장부와 실제가 어긋나면 크레딧 바닥 → API 거절 → 닫힘 → 구독(돈 안 나감)으로 끝난다.

### B1 Builder 경로
- ④ **켜기 파일** `docs/claude/devq-api-builder-route.json` = `{"builder_enabled": false, "approved_ref": "", "approved_kst": ""}`(Judge 파일과 같은 꼴·같은 검사, HEAD본만). Judge 파일(devq-api-route.json)은 건드리지 않는다 — 키 집합을 바꾸면 지금 켜져 있는 Judge가 config_invalid로 꺼진다(devpipe.py 1449행 키 집합 비교).
- ⑤ **pick-route --role builder**(지금 1512~1513행 'builder_stage1'을 바꿈): Judge 조건 전부(끄기 파일·닫힘·key-present·SDK·장부 읽힘) + 빌더 켜기 파일 켜짐 + 남은 돈 ≥ `BUILDER_MAX_BUDGET_USD`(12) + `JUDGE_MAX_BUDGET_USD`(8) + `DEVQ_API_MIN_REMAINING_USD`(3). budget = 12(고정). 새 reason: `builder_disabled`·`builder_reserve`(남은 돈 < 23). attempt 1(첫 Builder)과 attempt 2(fix pass) 모두 같은 규칙.
- ⑥ **sdk_agent.py `--role builder`**: 지금 Start-Builder 명령(dev-run.ps1 356~362행)과 같은 값 — `model`·`effort` = 블록 값(인자로 받음, opus|sonnet · low~xhigh만) · `permission_mode="acceptEdits"` · `extra_args={"permission-prompts": "none"}`(첫 Builder는 `"worktree": <id>` 추가) · `tools` = Read,Edit,Write,Grep,Glob,Bash,PowerShell · `allowed_tools`·`disallowed_tools` = dev-run.ps1 44~57행 목록과 **글자까지 같게**(두 곳이 어긋나지 않게 시험으로 대조) · `max_turns` · `strict_mcp_config=True` · `setting_sources=["project"]` · `system_prompt` preset claude_code · `cwd` = 첫 Builder는 본 checkout, fix pass·이어 돌기는 worktree · `max_budget_usd` = 12 이하. env = `{"ANTHROPIC_API_KEY": 키, "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1", "ENABLE_PROMPT_CACHING_1H": "1"}` — 1시간 캐시는 시험 실행으로 5분 넘게 쉬는 턴이 있어 켠다(차이 크기는 첫 5회 실측, 5절). 이 env를 만드는 함수 하나를 builder·probe 역할이 같이 쓴다.
  - `.claude/settings.json`에 `env` 블록이 생기면 SDK 값을 덮을 수 있다(SDK 문서). sdk_agent는 시작 때 worktree/본 checkout의 `.claude/settings.json`에 `env` 키가 있으면 SDK를 부르지 않고 `settings_env_present` 오류 envelope(턴 0 → 구독으로 넘어감).
  - 결과 envelope: `builder-N.json`에 `claude -p --output-format json`과 같은 키 + `route:"api"`·`api_error_status`·`kst_end`(Judge와 같은 함수). `builder_envelope_summary`(1412행)는 고치지 않는다.
- ⑦ **dev-run.ps1 Start-Builder**: Judge처럼 `pick-route --role builder` → api면 reserve 기록 → `Start-BuilderApi`(키는 그 한 ProcessStartInfo에만, 1회 쓰고 지움 — Start-JudgeApi 425~443행과 같은 방식) → actual 기록 → 아래 ⑧ 판정. 그 밖은 지금 명령 그대로(`Start-BuilderSubscription`으로 이름만 나눔). 시간 초과는 지금처럼 TIMEOUT.
- ⑧ **Builder 넘기기·이어 돌기**(devpipe 새 하위 명령 `builder-after --run-dir --attempt` → 한 줄 `BUILDER_AFTER ok|fallback|continue|stop_key reason=…`):
  - 닫힘 먼저: 인증·잔액·한도 거절(상태 401·403·429, 또는 400이고 글에 credit·limit)은 **턴 수와 상관없이** 날짜 닫힘 표시(②)를 쓴다(지금 fallback_decision은 턴 ≥ 2면 close=False — devpipe.py 1570행).
  - `fallback`: is_error이고 턴 ≤ 1이고 **worktree가 없거나 `git status --porcelain`이 비어 있음**(작업 전 실패) → api envelope을 `builder-N.api.json`으로 보관, 같은 attempt를 구독으로 1번. worktree가 이미 있으면(첫 Builder에서 CLI가 만들었으면) `--worktree` 없이 그 worktree에서. 턴 ≤ 1이어도 worktree에 변경이 있으면 `continue`로.
  - `continue`: subtype `error_max_budget_usd`, 또는 턴 ≥ 2에서 위 닫힘 대상 거절 → api envelope 보관, `continue-N.md`(지시: "앞 실행이 비용 상한에서 멈췄다. 같은 worktree에서 builder-rules와 작업 지시문을 다시 읽고, git status·git diff로 한 일을 확인한 뒤 남은 일만 끝내라. 처음부터 다시 하지 마라.")를 쓰고 구독 Builder를 그 worktree에서 1번 — 턴 = max(10, 블록 턴 − API가 쓴 턴), 시간 = max(10분, 블록 시간 − 지난 시간). 이어 돌기는 attempt를 늘리지 않는다(재시도 횟수 불변). 출력은 그대로 `builder-N.json`(API 것은 이미 `builder-N.api.json`으로 옮김)이라 `Start-BuilderSubscription`과 run_checks·result 요약(devpipe.py 1948·2322)을 고치지 않는다. `continue-N.md`는 fix-prep처럼 worktree 복사본에도 쓰고(devpipe.py 2189~2192 방식), 프롬프트는 ASCII 한 줄 `Read workspace/outputs/dev-runs/<id>/continue-N.md and follow it exactly.`
  - 첫 Builder가 API로 돈 뒤 그 id의 worktree가 없고(턴 ≥ 1 또는 본 checkout에 새 변경) → `stop_worktree`: `STOP_NO_WORKTREE`로 run 종료 + `_api-route-off`(SDK `extra_args`의 worktree 플래그가 무시돼 acceptEdits Builder가 본 checkout을 고쳤을 수 있음). 턴 0 오류이고 본 checkout 변경 없음이면 fallback(구독이 worktree를 만듦).
  - `stop_key`: ⑨의 `key_hits` > 0 → `STOP_KEY_PATTERN`으로 run 종료, `_api-route-off`를 만들어 Judge·Builder API 모두 끔, 토스트. 걸린 글자는 어디에도 쓰지 않는다(파일 이름·행 수만).
  - 그 밖(`ok`, 턴 ≥ 2 실패, error_max_turns): 지금처럼 check로.
- ⑨ **키 값 찾기**: sdk_agent(builder·probe)가 SDK 호출이 끝난 뒤, 키를 지우기 전에 **실제 키 값 그대로**를 찾는다. 대상 = 자기가 쓸 envelope·stdout·stderr 글, worktree(또는 cwd)의 `git diff <base>` 중 `+`로 시작하는 줄, `git ls-files -o`(ignored 포함, `--exclude-standard` 없이) 파일 내용(각 앞 1MB). 개수만 envelope `key_hits`에 쓴다(걸린 글자·줄·파일 이름은 쓰지 않음). 정규식 `sk-ant-[A-Za-z0-9_-]{8,}`은 같은 대상의 개수만 `key_pattern_hits`로 기록하고 멈추는 데 쓰지 않는다. builder-after는 `key_hits` > 0이면 stop_key, envelope을 못 읽으면 stop_key(fail closed).
- ⑩ **장부 role**: `api-spend-record`에 `--role judge|builder|probe`(기본 judge) — 장부 줄에 `"role"` 키 추가(옛 줄은 role 없음 = judge로 읽음). reserve·actual 짝은 **(id, attempt, role)**로 맞춘다(지금은 (id, attempt) — devpipe.py 1491~1501). 탐침은 run 폴더가 없으므로 `--id devq-api-probe --attempt 0`을 인자로 받고, 그 줄이 read_spend_entries 검사를 통과함을 시험으로 보인다(형식이 틀린 줄 하나면 모든 경로가 cap으로 막힘). 합계는 role 구분 없이(공용 상한).
- ⑪ **result.json**: `builder_routes`(attempt마다 api|subscription|fallback|continue)를 judge_routes처럼 더한다. 기존 필드는 바꾸지 않는다.
- ⑫ **기록 해시**: 새 run 폴더 파일(builder-N.api.json·continue-N.md)이 Save-Records·Test-Records 대조를 깨지 않게(대조 대상은 RECORD_ORDER 5개뿐 — devpipe.py 101).

### 탐침(켜기 전 1건, 사장 PowerShell 1줄)
- ⑬ 새 `tools/devq-api-probe.ps1`(ASCII): 사용자 범위 `INVESTV2_DEVQ_API_KEY`를 그 자식 ProcessStartInfo에만 넣어 `sdk_agent.py --role probe`를 1번 띄우고 결과 파일 경로 한 줄만 출력. **켜기 파일과 무관하게 돌지만** 장부에 reserve/actual(role probe)을 남기고 상한·끄기 파일·닫힘을 지킨다.
- ⑭ `--role probe`: Builder와 **같은 옵션 함수와 env 함수**(⑥) — `permission_mode="acceptEdits"`·`setting_sources=["project"]`(같은 훅이 걸림)·`strict_mcp_config`·`extra_args`에 `"worktree": "devq-probe-<yyyyMMdd-HHmmss>"`(실제 Builder처럼 SDK 경로로 worktree 안에서 돎 — 이 플래그가 SDK에서 먹는지도 함께 확인, 남은 worktree 지우기는 사장 몫) — 다른 점만: `model="sonnet"`·`effort="low"`·`tools=["Bash","PowerShell"]`·`allowed_tools` = 아래 두 명령만 · `max_turns=6`·`max_budget_usd=1` · `cwd` = 본 checkout · 고정 프롬프트(코드 상수): Bash 도구로 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py"`, 이어 PowerShell 도구로 같은 명령, 그 밖은 하지 않음. env에 `DEVQ_KEY_PROBE=1`을 더한다. 시험 파일은 자기 작업 폴더가 `.claude/worktrees/` 아래임도 단언한다(아니면 FAIL — worktree 플래그가 안 먹음).
- ⑮ `test_dev_pipeline_key_absent.py`: `DEVQ_KEY_PROBE`가 "1"일 때만 돌고(아니면 skip — 사장 PC의 대화형 세션은 사용자 변수 `INVESTV2_ANTHROPIC_API_KEY`를 물려받으므로), 키 이름 셋(`INVESTV2_DEVQ_API_KEY`·`INVESTV2_ANTHROPIC_API_KEY`·`ANTHROPIC_API_KEY`, 대소문자 무시)이 `os.environ`에 **없음**을 단언. 값은 읽지 않는다.
- ⑯ 판정(모델 글이 아니라 SDK 메시지의 도구 결과로): Bash·PowerShell 도구 결과 둘 다 `Ran 1 test`와 `OK`가 있고 `skipped`·`FAILED`가 없으면 `PROBE PASS`. 하나라도 FAIL이면 `PROBE FAIL tool=<…>`, 도구가 안 돌았거나 skip이면 `PROBE INCONCLUSIVE`. 결과 `workspace/outputs/dev-runs/_api-probe-<KST 시각>.json`(도구별 판정·턴·비용, 도구 결과 원문은 키 꼴을 가린 뒤 앞 2,000자).
- PowerShell 쪽만 FAIL이면: 켜기 카드 대신 'API Builder 도구에서 PowerShell 빼기' 고침(별도 K3)을 올린다. Bash도 FAIL이면 B1을 접는다(제안서 5절 '바뀔 조건').

### 바꾸지 않는 것
- Judge 경로·Judge 상수·devq-api-route.json·parse_judge_envelope·builder_envelope_summary·Builder 허용/금지 목록 내용·재시도 횟수·보호 경로 목록·authority-paths.txt·dev-merge.ps1·dev-queue.ps1·builder-rules.md·judge-prompt.md.

## 3. 시험 (가짜 SDK·가짜 키·임시 git 저장소)
- 31일 창: 32일 전 reserve 제외·30일 전 포함, reserve만/actual 있음 합산, 옛 줄(role 없음).
- 닫힘: 오늘 날짜 표시 → closed_today, 어제 표시 → 열림, 옛 달 표시는 그 달만.
- worktree: 첫 Builder API 뒤 worktree 없음·턴 ≥ 1 → stop_worktree, 턴 0·본 checkout 변경 없음 → fallback.
- builder pick-route 표: 빌더 꺼짐(Judge 켜짐) / 작업 트리만 켜짐 / 남은 돈 22.99 → builder_reserve / 23 → api budget 12 / 끄기 파일·닫힘·키 없음·SDK 없음·장부 못 읽음.
- builder-after: 턴 0 오류·worktree 깨끗 → fallback(+401이면 닫힘), 턴 1 오류·worktree 변경 있음 → continue, error_max_budget_usd → continue(턴·시간 계산), 턴 5에서 429·400 credit → 날짜 닫힘 + continue, 턴 5 그 밖 오류 → ok, 정상 → ok, key_hits > 0 → stop_key, envelope 못 읽음 → stop_key.
- 키 값 찾기(sdk_agent): 가짜 키 값이 envelope 글·diff `+`줄·git-ignored 새 파일 각각에 있으면 key_hits ≥ 1이고 출력·파일에 그 글자가 없음, diff 문맥 줄(` `로 시작)에만 있으면 0, 저장소의 가짜 `sk-ant-` 꼴은 key_pattern_hits만 늘고 stop이 아님.
- 장부 짝: 같은 (id, attempt)에 judge·builder 줄이 있어도 따로 짝지어짐, 탐침 줄(id devq-api-probe, attempt 0)이 읽힘.
- 이어 돌기: builder-N.api.json으로 옮긴 뒤 구독 출력이 builder-N.json이고 run_checks·result 요약이 그것을 읽음, continue-N.md가 worktree 복사본에도 있음.
- sdk_agent builder: 허용/금지 목록이 dev-run.ps1 상수와 같음(파일을 읽어 대조), env에 SCRUB·1H 캐시·키만 더해짐, 키 이름 셋이 sdk_agent 프로세스 환경에서 지워짐, settings env 있으면 오류 envelope, 키 값이 envelope·stdout에 없음.
- probe 판정: 두 도구 OK → PASS, PowerShell 결과에 FAILED → FAIL tool=PowerShell, skip → INCONCLUSIVE.
- key_absent 시험: DEVQ_KEY_PROBE 없음 → skip, 있고 이름 없음 → 통과, 있고 이름 있음(가짜 값) → 실패.
- 기존 test_dev_pipeline_api_route.py·test_dev_pipeline.py 그대로 통과.

## 4. 켜기까지 (이 카드에 들지 않음)
1. 병합(꺼진 채) → 사장 PowerShell 1줄 `.\tools\devq-api-probe.ps1` → `PROBE PASS` 확인(이 프로젝트가 결과 파일을 읽음, 키 값은 안 봄).
2. 켜기 카드 전제(사장이 Console에서 다시 확인): dev 키 workspace 월 한도 ≤ $90 · 구매 크레딧·자동 충전 없음 · 최근 31일 장부 합.
3. 켜기 카드: devq-api-builder-route.json `builder_enabled: true` + approved_ref·approved_kst를 _pending으로 커밋. 효력은 HEAD에 들어간 뒤.
4. 첫 5회: log.txt `ROUTE builder-N`·`BUILDER_AFTER`, builder-N.json `total_cost_usd`·`duration_ms`, 장부 role builder를 구독 정가 환산(같은 크기 작업)과 견줌.

## 5. 바뀔 조건
- 탐침 Bash FAIL → B1 접음(S0만 남김). PowerShell만 FAIL → PowerShell 빼는 고침 뒤 다시 탐침.
- 첫 5회 1회 값이 같은 크기 구독 정가 환산보다 1.5배 넘게 비싸면(캐시) 1시간 캐시·1회 상한·고르는 규칙을 다시 본다.
- 이어 돌기가 반쪽 작업을 망가뜨린 run이 1건이라도 나오면 Builder API를 끄고(끄기 파일) 원인 수정.
- Anthropic이 Claude Code를 크레딧 대상에 넣으면 이 경로 대신 설정만 바꾸는 안으로.

## 6. 연결표 (지침 8절)
| 칸 | 내용 | 상태 |
|---|---|---|
| 자료 | 개발 큐 _queue · _api-spend.jsonl · 두 켜기 파일(HEAD) · 끄기·닫힘 표시 | 연결(Judge) / 끊김 — 빌더 켜기 파일은 이 병합으로 생김 |
| 읽는 점검 | devpipe pick-route --role builder · builder-after · 키 꼴 찾기 | 끊김 — 이 수동 경로 Builder |
| 바뀌는 행동 | dev-run.ps1 Start-Builder가 api/구독, 예산 멈춤 이어 돌기 | 끊김 — 병합 + 탐침 + 켜기 카드 |
| 끊김 알림 | log ROUTE·BUILDER_AFTER, result.json builder_routes, STOP_KEY_PATTERN 토스트 → 사장실이 첫 5회 읽음. 매일 자동으로 읽는 곳 없음 — 메울 변경: 결과 모음에 'API 크레딧 최근 31일 $X/$90' 한 줄(지침 4절 예약 변경 절차, 이 작업 밖) | 끊김(알림) |
| 승인 경로 | 코드 = 오늘 착수 카드 → 이 스레드가 Builder·별도 Judge 시작 → 사장 PowerShell 병합 · 켜기 = 탐침 PASS 뒤 별도 카드 | — |

## 7. 동시 1건 상한 (CLAUDE.md 140행)
- 지금 열린 권한·한도 변경: gemini-d2share는 병합 끝(worktree-gemini-d2share2가 HEAD 조상, 2026-12-22 확인). **gemini-d2he 1단계**는 브랜치 998384e만 있고 병합은 2027-01-04 14:27 뒤(active-decisions 265행). 글자대로면 '진행 중'이라 이 K3는 1/4 뒤로 밀린다. 파일은 겹치지 않는다(d2he = gemini_d2_common.py·test_gemini_d2.py·보고서, 이 건 = tools/dev_pipeline·dev-run.ps1). d2he 1단계 Judge가 끝났는지는 확인 필요(docs/claude에 d2he Judge 보고서 없음, 2026-12-22 02시). 이 상한을 겹쳐 다룬 선례는 active-decisions에 없다.
- 카드 선택지(사장이 고름 — 사장의 최신 승인은 CLAUDE.md보다 앞선다, 지침 2절):
  - **A 오늘 착수(권장)**: ① 전체. 문구에 'd2he는 병합 대기로 동결, 이번 한 번만 동시 1건 예외. ①이 1/4 14:27까지 병합 안 되면 멈추고 d2he 먼저. ② 착수는 d2he 병합 뒤'를 넣는다.
  - **B S0만 오늘**: devpipe.py 상수·창·닫힘과 시험만. B1(Builder API)은 d2he 병합 뒤 다시 카드.
  - **C 1/4 d2he 병합 뒤 전부**: 예외 없음. 약 2주 늦어진다.
  - 권장 이유: 두 건이 파일을 나누고 d2he는 병합만 남아 서로 덮을 일이 없으며, 지금 B1이 없으면 Builder 64회분이 계속 구독에서 나간다.

## 9. 검토 기록
- [등급 A] 교차 검토(Opus · 기본 노력, 안전) 12건 — 결론 바뀜 2(키 찾기를 정규식 → 실제 키 값으로: 저장소 가짜 꼴 5곳 `git grep` 확인 · 탐침을 Builder와 같은 옵션으로) · 정정 10(일하던 중 한도 거절 닫힘·이어 돌기, fallback은 worktree 깨끗할 때만, 장부 짝 role, 탐침 id, 켜기 전 Console 한도 확인, 훅·같은 계정 한계 명시, 요약 호출부 등) · 미반영 0. 원문 확인: devpipe.py 1556~1577(fallback_decision 턴 > 1이면 close False)·2189~2192(fix-prep write_into)·dev-run.ps1 464~465(fix pass 절반). 검토자가 `.claude/settings.json`을 `python3 -c`로 한 번 읽음(읽기만, 셸 읽기 규칙 어김 — 기록). (작업자 Opus, 약 19만 토큰, 6.1분)
- [등급 A] 조언(Fable · high) 8건 중 이 문서 몫 5건 — 결론 바뀜 1(카드 선택지: 동시 1건 예외를 문구에 적은 A 권장, B S0만, C 1/4 뒤) · 정정 4(닫힘 3일 → 그날만, 이어 돌기 출력을 builder-N.json으로 둬 기존 함수 그대로·continue-N.md를 worktree에도, worktree 플래그 무시 시 STOP, 탐침 판정 줄 단위·`Error` 뺌, builder-after 턴·시간은 그 attempt 실제 값) · 미반영 0. 'devq-order-1208'은 active-decisions에 없는 기억 메모 이름이라 인용을 CLAUDE.md 140행으로 고침. (작업자 Fable, 약 22만 토큰, 10.6분)

## 8. 사장 결정
- 착수 카드: cmsg_0137MRzn9nuDvvQmVxm6WeX97GnR4KXJqcCAykFrrXHW3k · 수정안 id devq-bapi(이 문서 2판) · 고른 항목 A '오늘 착수(동시 1건 예외)' · 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH · 2026-12-22 02:05:44 KST(사장이 직접 누름). 질문 '개발 큐 API 상한·Builder 크레딧 고침(①)을 오늘 착수할까요?'
- 범위(카드 문구 그대로): ① 전체를 오늘 Builder·Judge로 시작. d2he는 병합 대기로 묶고, 1/4 14:27까지 ① 병합 못 하면 멈추고 d2he 먼저. CLAUDE.md 140행 '권한·한도 변경 동시 1건'에 대한 이번 한 번만의 예외. ② advise-api 착수는 d2he 병합 뒤 별도 카드.
- 이 카드가 하지 않는 것: 병합(사장 PowerShell 1줄, Judge PASS 뒤), 탐침 실행, 켜기(builder_enabled true), ② 착수.
- 실행: 이 스레드가 같은 날 Builder(RC, 기준 HEAD 3048497, 브랜치 worktree-devq-bapi)·별도 읽기 전용 Judge(RC)를 띄운다. 지시문 sha256 — devq-bapi-builder-prompt.md 017b9e1cad2552c1cb5e8d81db0396a1a6f467753ef7300c67c6bf36c1c9e41e · devq-bapi-judge-prompt.md 3670657992290eebe811e9313929e1c2d768556457c4884ab5d19dd250e553c6.
- (2026-12-22 09:25 KST 덧붙임) 병합: 사장이 PowerShell로 직접 실행(09:20 KST 이 스레드에 결과 붙임, "MERGED branch=776b241a main=9b99fed / DEVQ_BAPI_DONE"). 병합 커밋 9b99fed(09:17:43 KST, 부모 3048497·776b241). 파일 9개 blob이 Judge가 본 776b241과 같음, 작업 폴더 차이는 줄끝(CRLF)뿐. docs/claude/devq-api-builder-route.json builder_enabled=false. 남은 것: 탐침(사장 PowerShell 1줄) → PASS면 켜기 카드. 켜기 전 볼 것: API Builder가 시간 초과로 끊기면 키 값 검사가 돌지 않음(Judge 보고서 참고 항목).
