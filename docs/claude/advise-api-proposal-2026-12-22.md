# Fable 조언 API판 + 실행기 간격 2분 — K3 수정안 ② (advise-api, ② 구현)

- 상태: 수정안 2판(Opus 교차 검토·Fable 조언 반영, 8절). **착수 카드는 ①(devq-bapi) 병합 뒤**(CLAUDE.md 140행 동시 1건). 꺼진 채 병합, 켜기는 별도 카드.
- 근거 결정: api-credit-widen-1222(2026-12-22 01:31:48 KST 카드 B, 원문 docs/claude/api-credit-widen-2026-12-22.md 2절 '안 F1'·7절). api-credit-expand-1125(182행 'P1은 실행기 간격 단축과 함께만')의 조건을 이 수정안이 채운다.
- 부딪히는 결정·규칙(active-decisions.md 검색 2026-12-22 02시 KST): api-credit-expand-1125(182행) · token-usage-1118 B(311행, 사장 요청으로 다시 엶) · 지침 3절(회사PC 스레드 쓰기 = docs/claude만 → 요청 자리를 docs/claude 아래로) · 지침 7절 fable-advisor(부르는 때 — 이 수정안은 부르는 때를 늘리지 않음) · 11/24 사장 '급하면 먼저 답, 조언은 뒤에'.
- 읽은 원문(회사PC HEAD 3048497, 2026-12-22 02시 KST): manage-us-stock-strategy/scripts/run_llm_pilots.ps1 전체(91행, 키 넘기기 55~61) · register_llm_pilots_task.ps1 24·83~89행(10분 반복·IgnoreNew·30분 한도) · llm_runner.py 1~120행(JOBS·HEAD 켜기 파일·모르는 이름 거부 113행) · llm_pilot_common.py 18~72·296~356행(키 이름·월 예산·usage.jsonl) · tools/dev_pipeline/authority-paths.txt(llm 실행기는 보호 목록에 없음) · claude-api 스킬 모델표(2026-11-03 캐시: `claude-fable-5-2` $8/$40, 캐시 읽기 $0.20, effort low~max·'high부터', 30일 보관 필수 — ZDR 조직은 400).
- 일 등급 A(새 유료 호출 통로). 권한 표지 4종 줄 변경 없음.

## 0. 결론
1. **스레드가 요청 파일 1개를 두면, 2분마다 깨는 새 Windows 작업이 Agent SDK로 Fable 5.2(읽기 도구만)를 불러 답 파일을 놓는다.** 지금 실행기(10분, 시범 칸)는 그대로 두고 조언만 따로 2분 작업으로 뺀다 — 시범 칸이 길게 돌 때(IgnoreNew) 조언이 밀리지 않게.
2. **범위는 지금 부르는 fable-advisor 호출을 대신하는 것만, 급하지 않은 것만.** 급한 매도·줄이기 후속 답, 안전·권한 검토, 투자 판단 근거, 사전 등록 고정, K3 마무리 조언은 넣지 않는다(지금 방식 그대로).
3. **Fable이 읽는 곳 = 검사를 통과한 `paths` 파일만 담은 복사본.** 저장소 밖 임시 폴더에 요청이 적은 파일(1~20개)만 HEAD본 또는 작업 트리 초안으로 놓고, 파일마다 비밀 꼴·`p3_mark_hit`·`p3_narrow_hit` 검사를 건다. docs/claude 통째(2,121개 중 220개에 보유·평단·체결 같은 말 — 교차 검토 `git grep`)나 코드 폴더 통째는 넣지 않는다(Fable 30일 보관). `.env`·workspace·상태·일지·원장·.git이 아예 없고, 도구가 그 폴더 밖 경로를 읽으려 하면 훅이 거부한다.
4. **돈:** 1건 상한 $4, 조언 최근 31일 **$8로 시작**(정가 1회 $1.30~1.75 — 11/24 실측, 나란히 견줄 첫 5건분). 개발 큐 상한 $90은 건드리지 않는다(1판의 '켜면 70' 연동은 뺌 — 대상 호출 수를 아직 세지 않았고, 칸을 미리 떼면 쓰지 않는 칸에 돈이 묶인다: api-credit-widen 제안서 2절 '켤 때 실측으로 뗀다'). 조언도 개발 큐처럼 최근 31일로 센다. 합: 90 + 8 + 시범 실제 사용(12월 $0.53) ≈ $99. 시범 코드 예산(달력 달)까지 다 더하면 $100을 넘을 수 있으나, 구매 크레딧·자동 충전이 없어 돈은 안 나가고 크레딧이 바닥나면 모든 API 통로가 닫혀 구독으로 돌아간다. 첫 5건 실측 뒤 $8과 개발 큐 상한을 한 번에 다시 정한다.
5. 기다림: 요청 → 깨어남 최대 2분 + 호출 약 3~8분(추정, 하드 타임아웃 15분). 실행기는 만료까지 남은 시간이 15분 + 2분보다 짧으면 시작하지 않는다. 정한 시각(요청에 적음, 기본 30분)까지 `started` 표시가 없으면 스레드가 '취소'를 두고 지금 방식(구독)으로 한 번. `started`가 있으면 취소하지 않고 시작 시각 + 15분까지 기다린다 — 이중 지불 없음.

## 1. 흐름
```
스레드: fable-advisor를 부를 때 중 급하지 않은 것
   ↓  파일 도구로 docs/claude/_advise-inbox/<id>.json 1개 (질문·읽을 파일 목록·만료 시각)
새 Windows 작업 InvestmentV2-LLMAdvise (2분마다, IgnoreNew, 20분 한도)
   ↓  검사 → 잘라낸 복사본 → Agent SDK · claude-fable-5-2 · effort high · Read·Grep·Glob만 · 1건 $4
   ↓  workspace/outputs/llm/advise/<id>/result.md + envelope.json + usage.jsonl 1줄
스레드: 답 읽기 → 반영("Fable 조언(API)") / 만료·started 없음이면 <id>.cancel 두고 구독판 한 번
```

## 2. 수정안 (수동 경로 Builder가 만들 것)
허용 파일: 새 `manage-us-stock-strategy/scripts/llm_advise.py` · 새 `manage-us-stock-strategy/scripts/run_llm_advise.ps1` · `manage-us-stock-strategy/scripts/register_llm_pilots_task.ps1`(작업 1개 추가) · `manage-us-stock-strategy/scripts/llm_pilot_common.py`(Fable 가격 줄만) · 새 `docs/claude/llm-advise-route.json` · `tools/dev_pipeline/authority-paths.txt`(새 파일 등록) · `.gitignore`(`docs/claude/_advise-inbox/` 한 줄 — 지금 156·159·163행에 _pending·_dev-queue·_gemini-d2-queue만 있음) · 새 시험 `manage-us-stock-strategy/tests/test_llm_advise.py` · 보고 새 `docs/claude/advise-api-report.md`.

① **요청 파일** `docs/claude/_advise-inbox/<id>.json`(스레드가 파일 도구로 씀, 커밋하지 않음 — _pending에 올리지 않음). 모르는 키는 거부. 키: `schema`="advise-req-1" · `id`(`^adv-\d{8}-\d{2}$`, KST 날짜) · `created_kst` · `expires_kst`(created 뒤 20~60분, 기본 30분) · `question`(UTF-8 8KB 이하) · `paths`(1~20개, 저장소 상대 경로, 각 512KB 이하·합 2MB 이하) · `thread`(cmsg_…, 기록용). 모델·노력·예산 키를 넣으면 거부(코드 상수만).
② **검사(fail closed, 걸리면 `REJECTED <규칙>`만 쓰고 부르지 않음)**: 경로가 허용 접두어 안(`docs/claude/`·`manage-us-stock-strategy/{scripts,references,schemas,tests}/`·`tools/`)이고 `..`·절대 경로·링크·`_advise-inbox`·`_pending`·`_dev-queue`·`_gemini-d2-queue`·`dev-runs`가 아님 · 파일 이름 `.env*`·`*secret*`·`*token*`·`*credential*` 아님 · 내용에 비밀 꼴(`sk-ant-`·`api_key\s*[:=]`·`Bearer `·`-----BEGIN`)·계좌번호 꼴·주문표 표지가 없음(**`gemini_d2_common.py`의 `p3_mark_hit`(675행, 주문표·계좌번호 표지)·`p3_narrow_hit`(694행, 붙인 파일용 숫자 꼴)를 import해 재사용**, 새로 쓰지 않음 — REUSE; 그 파일은 보호 경로라 고치지 않고 읽기만) · question에도 같은 검사. 정상 문서가 숫자 꼴로 자주 걸리면(첫 2주 거절 중 오탐 2건 이상) 5절 '바뀔 조건'으로 다시 본다.
③ **잘라낸 복사본**: 저장소 **밖** 임시 폴더(`tempfile.mkdtemp`, 사용자 TEMP 아래)에 `paths` 파일만 같은 상대 경로로 놓는다 — 작업 트리본이 HEAD와 다르면 작업 트리본, 같으면 `git show HEAD:<경로>`. 넣는 모든 파일이 ②를 통과해야 하고 하나라도 걸리면 그 요청 전체를 REJECTED. 링크·심볼릭 링크는 거부. git 폴더가 아니므로 claude_code 프리셋이 저장소 git 상태·커밋 메시지를 넣지 않는다. 끝나면(성공·실패·타임아웃 모두) 임시 폴더를 지운다(결과·envelope만 남김).
④ **호출**: claude_agent_sdk `query` · `model="claude-fable-5-2"` · `effort="high"` · `tools=["Read","Grep","Glob"]` · `disallowed_tools=["mcp__*"]` · `setting_sources=[]` · `strict_mcp_config=True` · `extra_args={"permission-prompts":"none"}` · `permission_mode="default"`(명시) · `hooks`: PreToolUse `HookMatcher(matcher="Read|Grep|Glob")` 콜백이 `file_path`·`path`·`pattern`의 실제 경로(realpath)가 tree 안이 아니면 `permissionDecision: "deny"`, 콜백 오류도 deny(`on_failure="block"`이 고정 판 0.2.188에 있으면 그것, 없으면 콜백 안에서 예외를 잡아 deny — 판 확인 필요) · `max_turns=40` · `max_budget_usd`=min(4, 최근 31일 남은 조언 예산) · `cwd` = tree · `system_prompt` = preset claude_code + 덧붙임(코드 상수, fable-advisor 스킬의 조언 틀: "결론 바뀜/정정/미반영으로 나눠 근거 파일:행과 함께, 1,500단어 이하") · env = `{"ANTHROPIC_API_KEY": 키, "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1"}`. 키는 `INVESTV2_ANTHROPIC_API_KEY`(시범과 같은 키·같은 Console workspace 한도 — 새 사용자 변수 없음). 읽자마자 프로세스 환경에서 지움(sdk_agent.take_key와 같은 규칙).
   - SDK·CLI 위치: run_llm_advise.ps1이 devpipe와 같은 방식으로 claude.exe와 python을 찾는다(없으면 `NO_CLI`/`NO_SDK`로 끝, 요청은 남김 → 스레드가 만료 뒤 구독판).
⑤ **시작 표시와 예약 줄(SDK를 부르기 전)**: `started/<id>`(시작 KST 시각)와 usage.jsonl 예약 줄(pilot "advise", kind "reserve", cost = 그 건의 max_budget)을 먼저 쓴다. `started`가 있는 id는 다시 부르지 않는다(작업 20분 한도로 강제 종료·claude.exe만 남음·크래시 때도 같은 id를 2분마다 다시 부르지 않고, 쓴 돈도 예약 줄로 잡힌다). python 쪽 하드 타임아웃 15분(작업 한도 20분보다 짧게) — 넘으면 claude.exe 프로세스 트리를 죽이고 `error timeout`. 끝나면 예약 줄 짝으로 실제 비용 줄(kind "actual")을 쓴다. 예산 합은 짝마다 actual 있으면 actual, 없으면 reserve.
⑤-2 **결과**: `workspace/outputs/llm/advise/<id>/result.md`(ResultMessage.result, 키 꼴 가림), `envelope.json`(subtype·is_error·num_turns·total_cost_usd·duration_ms·api_error_status·kst_end·읽힌 파일 목록), `usage.jsonl` 1줄(pilot "advise", model "claude-fable-5-2", cost_usd_est = SDK total_cost_usd). 처리 표시 `done/<id>`(같은 id 다시 안 함).
⑥ **건너뛰기**: `<id>.cancel`이 있음 · expires 지남 · 만료까지 남은 시간 < 17분 · `done/<id>` 또는 `started/<id>` 있음 · 켜기 파일 꺼짐(HEAD) · 끄기 파일 `workspace/outputs/llm/advise/_off` · 최근 31일 조언 예산 남은 돈 < $2(예산 $1짜리 호출이 답 없이 멈추고 구독판이 또 도는 것을 막음) · 그날(KST) 조언 닫힘 표시 `workspace/outputs/llm/advise/_closed-<YYYY-MM-DD>` 있음 · 1시간 안 처리 4건 넘음(폭주 막기). 건너뛴 이유는 로그 한 줄.
⑦ **켜기 파일** `docs/claude/llm-advise-route.json` = `{"advise_enabled": false, "approved_ref": "", "approved_kst": ""}`(devq-api-route.json과 같은 꼴·검사, HEAD본만).
⑧ **Windows 작업**: register_llm_pilots_task.ps1에 `InvestmentV2-LLMAdvise`(2분 반복·IgnoreNew·20분 한도·같은 사용자·숨김 창 — 기존 작업과 같은 설정 방식) 추가. 기존 `InvestmentV2-LLMPilots`(10분)는 바꾸지 않는다. 등록은 병합 뒤 사장 PowerShell 1줄(관리자 아님, 기존과 같음).
⑨ **예산 줄**: 조언 예산 상수 `ADVISE_WINDOW_BUDGET_USD = 8`·`ADVISE_WINDOW_DAYS = 31`은 **보호 파일 llm_advise.py 안에** 둔다(llm_pilot_common.py는 authority-paths에 없어 일반 개발 큐 작업이 K3 없이 올릴 수 있음 — 교차 검토). llm_pilot_common에는 `PRICES`에 `claude-fable-5-2: (8.00, 40.00)`·캐시 읽기 배수(0.20/8 = 0.025)만 더한다. 다른 시범 값은 그대로.
⑩ **거절 닫힘·빈 inbox**: 인증·잔액·한도 거절(401·403·429, 400+credit·limit)이면 그날 조언 닫힘 표시를 쓴다(개발 큐와 같은 규칙, 표시는 따로). run_llm_advise.ps1은 inbox에 `.json`이 없으면 python을 띄우지 않고 로그도 쓰지 않는다(하루 720번 깸). devpipe.py는 고치지 않는다.
⑪ **authority-paths.txt**: `llm_advise.py`·`run_llm_advise.ps1`·`test_llm_advise.py`·`register_llm_pilots_task.ps1`·`llm_pilot_common.py`·`docs/claude/llm-advise-route.json`을 '유료 API 통로' 묶음으로 등록 — 뒤에 개발 큐 일반 작업이 이 통로를 넓히면 사장 승인 없이 병합되지 않게.

### 바꾸지 않는 것
- 기존 시범 4개·llm_runner.py·llm-pilots-schedule.json·InvestmentV2-LLMPilots 일정 · 개발 큐 Judge/Builder 경로(①)·devpipe.py(상한 연동 없음) · fable-advisor 스킬 파일(아래 3절, 켜기 뒤 따로) · 지침 7절.

## 3. 켜기까지와 쓰는 법 (이 카드에 들지 않음)
1. 병합(꺼진 채) → 사장 PowerShell 1줄로 작업 등록 → 켜기 카드(llm-advise-route.json 커밋). 켜기 카드 전제: 구매 크레딧·자동 충전 없음(Console) · 2분 작업이 숨김 창으로 깜빡이지 않음(확인 필요 — Windows 작업 검은 창 메모).
2. fable-advisor 스킬 '부르는 법'에 한 줄: "급하지 않고 2절 범위 안이면 API판 요청을 먼저 두고, 만료(기본 30분)까지 started가 없으면 지금 방식(started가 있으면 시작 + 15분까지 기다림)". 스킬은 사장 계정 것이라 propose_skills 카드로 저장(사장이 누름). 지침 7절에도 한 줄 — 지침 개정은 코디네이터 몫.
3. 첫 2주 5건은 구독판과 나란히 돌려 '결론 바뀜' 수를 견준다(api-credit-widen 제안서 2절). 나란히 도는 5건은 구독도 쓰므로 그 2주는 덜어내는 효과가 작다.

## 4. 시험 (test_llm_advise.py, 가짜 SDK·가짜 키·임시 git 저장소)
- 요청 검사 표: 모르는 키·모델 키·id 꼴·만료 범위·경로 밖·`..`·링크·`.env`·크기 초과·비밀 꼴·계좌번호 꼴·주문표 표지(재사용 함수가 불림) → REJECTED, 정상 → 통과.
- 건너뛰기 표: cancel·만료·남은 시간 < 17분·done·started·꺼짐·끄기 파일·31일 예산 < 1·1시간 4건.
- 복사본: tree가 저장소 밖이고 `paths` 파일만 있음(docs/claude 다른 파일·.git·workspace·.env 없음), 작업 트리 초안이 들어감, `paths` 중 하나가 p3·비밀 꼴에 걸리면 요청 전체 REJECTED, 링크 거부, 끝나면(타임아웃 포함) tree 지워짐.
- 경로 훅: tree 밖 절대 경로·`..`·링크로 나가는 Read·Grep·Glob이 deny, 콜백 예외도 deny, tree 안은 통과.
- 시작 표시: SDK 부르기 전에 started·reserve 줄이 있음, 가짜 SDK가 멈추면 15분(시험에선 짧게) 뒤 프로세스가 죽고 다음 실행이 같은 id를 다시 부르지 않음, reserve만 있는 짝도 예산 합에 들어감.
- SDK 옵션 값(모델·노력·도구·setting_sources 빈 목록·permission_mode default·훅·cwd=tree·budget), env에 키·SCRUB만, 키 값이 result·envelope·로그·stdout에 없음.
- 거절 닫힘: 가짜 envelope 429·400 credit → 그날 표시, 다음 실행 건너뜀, 다음 날 열림 · 빈 inbox면 ps1이 python을 안 띄움(정적 시험).
- 예산 창: 32일 전 advise 줄 제외·30일 전 포함(달이 바뀌어도 이어 셈).
- 등록 스크립트 정적 시험: 새 작업 2분·IgnoreNew·20분, 기존 작업 값 그대로.

## 5. 바뀔 조건
- 1건이 $4를 자주(5건 중 2건 이상) 넘거나 구독판보다 결론을 놓치거나(나란히 5건 중 2건 이상) 기다림이 일을 막으면 상한·범위를 다시 본다.
- 조직이 ZDR이라 400이면 끔(Fable 5.2는 30일 보관 필수 — 첫 호출로 확인).
- 첫 5건 실측 뒤 조언 몫($8)과 개발 큐 상한($90)을 한 번에 다시 정한다(쓰는 때가 많으면 개발 큐에서 떼고, 적으면 그대로).

## 6. 연결표 (지침 8절)
| 칸 | 내용 | 상태 |
|---|---|---|
| 자료 | docs/claude/_advise-inbox/<id>.json | 끊김 — 이 병합으로 생김 |
| 읽는 점검 | InvestmentV2-LLMAdvise → llm_advise.py 검사·건너뛰기 | 끊김 — 병합 + 작업 등록 + 켜기 카드 |
| 바뀌는 행동 | fable-advisor 스킬 '급하지 않으면 API판 먼저' | 끊김 — 켜기 뒤 스킬 저장 카드 + 지침 7절 개정 |
| 끊김 알림 | 만료·REJECTED·예산 바닥 → 스레드가 구독판으로 넘어가며 "Fable 조언(구독, API판 <이유>)" 한 줄 · 월 사용은 usage.jsonl → 결과 모음 크레딧 줄(①과 같은 예약 변경 안건) | 끊김(알림) |
| 승인 경로 | 코드 = ① 병합 뒤 당일 착수 카드 → Builder·별도 Judge → 사장 PowerShell 병합 · 켜기·작업 등록·스킬 = 각각 카드 | — |

## 7. 사장 결정
(카드 뒤 기록)

## 8. 검토 기록
- [등급 A] 교차 검토(Opus, 안전) 이 문서 몫 5건 — 결론 바뀜 2(복사본이 docs/claude 통째 → 검사 통과한 `paths`만, 저장소 밖 임시 폴더 · 시작 표시·예약 줄을 부르기 전에, 하드 타임아웃 15분) · 정정 3(취소 경쟁: 남은 시간 < 17분이면 시작 안 함·started 있으면 스레드가 기다림, tree 밖 읽기를 PreToolUse 훅으로 거부, 예산 상수를 보호 파일로·llm_pilot_common.py도 보호 묶음) · 미반영 0. 원문 확인: llm_pilot_common.py 331·350(`ts[:7]` 달력 달), authority-paths.txt에 llm 항목 0줄. (작업자 Opus, 약 19만 토큰, 6.1분)
- [등급 A] 조언(Fable · high) 이 문서 몫 4건 — 결론 바뀜 2(개발 큐 70 연동 뺌·조언 31일 $8로 시작·남은 돈 < $2면 건너뜀 · 복사본 범위 — 교차 검토와 같은 결론, 더 좁은 쪽 채택) · 정정 2(거절 그날 닫힘 표시, `.gitignore`에 `_advise-inbox`·빈 inbox면 python 안 띄움) · 미반영 1(자체 한도 12분 대신 15분 + 시작 문턱 17분 유지 — 작업 한도 20분 안에서 Fable 긴 턴 여유, 같은 효과). 원문 확인: .gitignore 156·159·163행. (작업자 Fable, 약 22만 토큰, 10.6분)
