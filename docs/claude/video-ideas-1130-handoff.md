# 영상 아이디어 도입 검토 — 투자_V2 인계 (video-ideas-1130)

- 작성: 2026-11-30 KST, 대화형 Claude Code 세션(Opus 5.5)
- 상태: **사장 결정 2026-11-30 15:19 KST — 1단계(등록부 문서)만 진행, 7절.** (옛 표기: 제안 — 사장 결정 대기.) 정책·상태·예약 작업·코드는 바꾸지 않았다. 이 세션이 새로 쓴 파일은 인계 문서 2개뿐이다(이 문서와 환경영향평가 쪽 문서), 그리고 커밋 목록 `docs/claude/_pending/video-ideas-1130.txt`.
- 받는 곳: 설계·제안 세션(사장실 회사PC 스레드 또는 Cowork). 사장이 이 경로를 직접 넘겨 검토를 맡긴다.
- 권한 변화: 없음. 주문·수량·정책·상태 파일 권한은 그대로이고, 아래 안은 모두 표시·문서만 다룬다.
- 기본 처리(사전 등록): 사장 답이 없으면 **NO_CHANGE**(지금 구조 유지, 알림만).
- 다른 프로젝트 인계: 환경영향평가 쪽은 `E:\사업\##금동한\환경영향평가\00_시스템\claude\영상아이디어_검토_2026-11-30.md`(결론: 도입 없음).

## 1. 출처

- 영상: 알린 ALINN 「이래서 다들 클로드 클로드 하는구나.. 새롭게 추가된 클로드 신기능 7가지 활용법」, 9:55, https://youtu.be/4UHg1RTHshU
- 근거로 본 것: 자동 자막(영어 번역본)과 화면 100장(watch 스킬 local 엔진). 시각은 자막 기준이다.
- 영상이 소개한 7가지: ① 화이트보드(0:40~) ② Claude Sheets(1:20~, 셀 20만 개 제한, 베타) ③ Claude Data(2:30~, 옛 이름 Dashboard. 대시보드·Scrollyteller·Visual Shorts·Visual Analysis, Team·Enterprise는 실시간 공유와 Verified Queries 추가) ④ 인터랙티브 커넥터(4:50~, Notion·Canva·Figma·Slack) ⑤ 커스텀 테마(5:35~, 영상도 "업무·생산성과 무관"이라고 함) ⑥ Claude Meetings(7:00~, Team·Enterprise 베타, Google Meet만) ⑦ /advisor(8:00~).

## 2. 추천 — 안 A: 지표 정의 등록부 (Verified Queries를 저장소 안에서 흉내 내기)

### 2-1. 왜
- 영상 4:20~4:50: 부서마다 매출 계산이 다를 때 정의 하나를 정해 두면 Claude가 대시보드를 만들 때 항상 그 정의를 쓴다. Verified Queries는 Team·Enterprise 전용이다(4:00).
- 투자_V2에도 같은 문제가 실제로 있다.
  - **같은 날, 같은 총자산인데 "HWM 대비"가 두 값으로 나온다.** 2026-10-30 총자산은 코어(`workspace/outputs/auto-core/2026-10-31/decision.json` account.total)와 S7(`…/s7/2026-10-30/portfolio-exposure-review.20261030T224510191727Z.json` equity.closing_equity_usd) 모두 $21,243.86이다. S7 기준 HWM $31,711.76(10/06) 대비로는 **−33.01%**이고(`l3-review-2026-10-31.md:12`), V6 기준 HWM $28,473.94 대비로는 **−25.39%**다(이 세션이 다시 계산). 규칙 파일 122행은 이미 두 HWM을 나란히 적는다("S7 HWM <값>(참고)" 한 줄). 그러나 주간 보고처럼 그 줄을 옮겨 적는 곳에서는 "HWM 대비 −x%"가 어느 기준인지 글자만으로는 알 수 없다(`ceo-weekly-report.md:132`).
  - V6 HWM 값 하나가 세 곳에 따로 적혀 있다: `auto_core_rules.py:47`, `stock-strategy-system/alert_policy.json:813`(hwm_initial_usd), 통합점검 규칙 파일 `integrated-check-prompt-v3.12.21-2026-11-24.txt:122`.
  - R5 정의가 통합점검 규칙 파일과 코어에서 달랐다. 손으로 맞춘 가정 사본(D 등급)에서는 설명 안 된 차이(B7)가 6건에서 1건으로 줄었다. 실제 효과는 교체 뒤에 확인한다(`r5-align-report.md:18`).

### 2-2. 무엇을 (1단계: 문서 1개만)
- `docs/claude/`에 지표 정의 등록부 문서 1개(이름 예: `metric-definitions.md`)를 만든다. 문서 전용이라 Judge가 필요 없고 `_pending`으로 자동 커밋된다(CLAUDE.md Change classes·Doc-only commits). 사장 손도 들지 않는다.
- **두 번째 원본을 만들지 않는다.** 값은 적지 않고 원본 위치만 가리킨다. `auto_core_rules.py`의 CONSTANTS 표는 이미 값과 출처를 짝으로 적는다. V6·R5는 47~52행이고, 예를 들면 `"V6_HWM_USD": (…, "rule file 3) V6 HWM")`이다. 등록부는 지표마다 상수 이름, 계산 함수 이름, 규칙 파일 절을 적는다. 줄 번호는 바뀌므로 이름으로 가리킨다.
- 1차로 담을 지표(이번에 원문으로 확인한 위치):

| 지표 | 코드 원본(이름) | 규칙 원본 | 비고 |
|---|---|---|---|
| V6 계좌 선(HWM·1차선·접근·최대선) | `auto_core_rules.py` `V6_*` 상수, `v6_account` | 통합점검 규칙 파일 V6 줄(v3.12.21 122행), `alert_policy.json` hwm_initial_usd | V6 HWM은 고정값 |
| S7 HWM·낙폭 선 | `portfolio_exposure.py` review_lines.hwm_usd(869행 근처), `auto_core_tickets.py`가 받아 옮김(208행) | S7 규칙 | V6와 다른 HWM(이동). `auto_core_decide.py` `s7_hwm_usd`는 값을 옮겨 적는 줄 |
| R5 검토 | S7 peak review가 `REVIEW_OPEN`인지(`r5_state`) | 규칙 파일 2-3)(3) | **`R5_REVIEW_FRACTION`(0.70)은 검토 정의가 아니다.** 이 값은 `auto_core_compare.py:118`의 거리 계산에만 쓰인다. 0.70을 검토 정의로 적으면 r5-align이 없앤 불일치가 되살아난다 |
| R5 근접 | `R5_NEAR_FRACTION`, `r5_state` | 규칙 파일 2-3)(3) | |
| 총자산(V6·N용) | `auto_core_tickets.py` `rule_file_nominal`(현금 = `equity_cash`) | 규칙 파일 1)·2-3)(1) | |
| 총자산(S7용) | `portfolio_exposure.py` `closing_equity` | S7 규칙 | 2026-10-30 하루 표본에서는 V6·N용과 같은 값($21,243.86). 계산 경로가 둘이라는 것만 적는다 |
| 매수 현금 | `auto_core_decide.py` order_available_cash(582행 근처), 원천 fc_ord_alowa(`kiwoom_broker_shadow.py`) | CLAUDE.md Hard safety(현금 = 주문가능금액) | |
| 총자산용 현금 | `auto_core_decide.py` `equity_cash` | t2-equity-cash(2026-10-13) | 검사에 실패하면 세 현금 값 중 가장 작은 값(MIN_FALLBACK). 매수 현금과 다를 수 있다 |
| 카드 신선도 | 확인 필요 | `pick-6c-h1-result-2026-11-19.md` "카드 낡음 정의(운영용)" | 계산 위치 확인 필요 |

- **카드 본문에는 정의 ID를 넣지 않는다.** 카드 절 글자가 바뀌면 해시가 달라져 `CARD_SECTION_CHANGED`로 그 종목의 주문표 자격이 없어진다(`auto_core_inputs.py:174-179`). 카드 근거 등록부 `card-evidence-registry.json`도 권한 경로다(`tools/dev_pipeline/authority-paths.txt:64`). 카드 신선도 정의는 지표 등록부에만 적는다.

### 2-3. 2단계 (정의 ID를 숫자가 나오는 자리에 붙이기)
- 낙폭 숫자의 원천은 둘이다. 통합점검 규칙 파일의 V6 줄(v3.12.21 122행)과 코어의 S7 산출이다.
  - 주간 보고의 "HWM 대비" 줄은 통합점검 결정 요청을 옮겨 적은 것이다(`ceo-weekly-report.md:124·132`).
  - 미국주식 현황판 마감 정리 지시문(`scheduled-prompts/us-stock-board-close.txt`)에는 HWM·V6·R5·낙폭이 나오지 않는다(grep 0건). 그래서 2단계 대상이 아니다.
- 따라서 2단계는 **통합점검 규칙 파일을 다음에 교체할 때** V6 줄에 정의 ID를 넣는 것이다.
  - 승인 종류는 예약 작업 변경 승인 1건이다(`approval-venue-table-2026-10-25.md` 7행). 규칙 파일 새 판을 만들고 로더의 경로·해시를 바꾸는 방식이며, v3.12.10~21 교체가 이 선례다(`scheduled-prompts/README.md:12`).
  - V6 줄의 숫자와 판정 문구는 그대로 두고 ID 표시만 넣는다. 그렇게 하는 한 권한·한도 변경이 아니다. 출력 글자는 바뀌므로 요청 전에 옛 판과 새 판의 비교(H1)를 붙인다.
  - 규칙 파일은 권한 경로가 아니다. K3로 간 선례는 승인 상품 목록을 건드린 v3.12.19뿐이다.
- 주간 팀장회의 지시문은 현행이 v1.6.1이고 대기 중인 교체가 없다(`scheduled-prompts/README.md:15`). 주간 보고에 정의 ID를 표시하려면 다음 교체 제안에 넣는다. 이것은 별도 승인 1건이다.
- **우선순위:** 올리지 않는다. 두 총자산은 하루 표본에서 같은 값이었고, HWM 두 값은 규칙 파일이 이미 나란히 적는다. 그래서 두 지시문 각각의 다음 교체 때 묶어 넣는다.

### 2-4. 연결표 (analysis-linkage-map 1절 8항)

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| `docs/claude/metric-definitions.md`(1단계) | 끊김 — 대화형 세션이 1회 작성. 정의가 바뀔 때 갱신하게 하는 행이 없다(세션 기억 의존). 메울 변경: 등록부의 이름이 코드에 실제로 있는지 대조하는 단위 시험 1개(일반 변경, 개발 큐). 시험은 새 파일 1개(예: `manage-us-stock-strategy/tests/test_metric_definitions.py`)로 두고 코드를 읽기만 한다. `test_auto_core*`·`test_portfolio_exposure*` 같은 권한 경로 무늬(`authority-paths.txt:25·51`)와 겹치거나 기존 `test_auto_core_rules.py`에 덧붙이면 권한 변경으로 올라간다 | 끊김 — 등록부를 읽는 점검이 없다. 메울 변경: 통합점검 규칙 파일 V6 줄 다음 교체(예약 작업 변경 승인 1건, 2-3) | 주간 보고 결정 요청 줄(알림)과 통합점검 V6 줄에 정의 ID 표시. 기존 경로이고 표시만 한다 | **부분 메움** — ②의 단위 시험은 등록부 이름이 코드에서 사라지는 변경이 개발 큐로 들어올 때만 새 실패로 잡는다(`tools/dev_pipeline/devpipe.py:682`). 문서 전용 커밋이나 수동 경로로 깨진 경우는 다음 실행의 기준선 실패로 빠져 경고만 남는다(`devpipe.py:93`, 1~9건 증가는 경고). 값·뜻이 바뀐 경우는 못 잡는다. R5_REVIEW_FRACTION처럼 이름은 그대로인데 뜻이 다른 경우가 그 예다 | **끊김(메울 변경: ② 단위 시험 = 일반 변경 / ③ 통합점검 규칙 파일 교체 = 예약 작업 변경 승인 1건 / 주간 보고 줄 표시는 주간 팀장회의 지시문 교체 승인 1건이 따로. ⑤의 뜻 변화는 이 변경들로도 남는 끊김)** |

1단계만 하면 사람과 세션이 참고하는 데 그친다. ②의 단위 시험이 들어가면 이름이 없어지는 것만 알아챌 수 있다. ③이 들어가면 낙폭 숫자에 정의가 붙는다.

### 2-5. 바뀔 조건
- 총자산(V6·N용과 S7용)과 현금(매수 현금과 총자산용 현금)은 각각 두 곳에서 계산된다(2-2). 그러나 2026-10-30 하루 표본에서 두 총자산은 같은 값이었다. **다른 날 두 총자산이 다르게 나오거나, 매수 현금과 총자산용 현금이 달라지는 날(MIN_FALLBACK)이 기록되면** 2단계 우선순위를 올린다.
- 사장이 Team·Enterprise 요금제로 옮기면 영상의 Verified Queries를 직접 쓰는 안을 다시 본다. 다만 이 기능은 Claude Data로 만든 대시보드에서 쓰는 것이고, 관제판을 Dashboard 유형으로 다시 만드는 일은 닫혀 있다(4절). 그래서 그때도 결론이 바뀔 가능성은 낮다.
- 통합점검 규칙 파일 122행이나 `scheduled-prompts/README.md:15`가 바뀌면 2-3을 다시 본다.

## 3. 선택 — 안 B: 데스크톱 앱 입력창 위 상태 줄

- 영상 6:40은 테마로 문맥 사용량을 화면에 보여 주는 예다. 이 안은 그 방식을 응용한 것으로, 영상에 직접 나온 안이 아니다.
- 할 일: Claude 데스크톱 앱 입력창 위에 auto-core의 오늘 상태 한 줄(예: 수집 ✓ · 대사 HOLD · 티켓 2)을 띄운다. 표시만 하고, 도구 호출도 지시문 훅도 쓰지 않는다.
- 위치: mod는 저장소 밖 개인 PC 설정에 저장된다는 것이 1차 조언(plugin-authoring 스킬 안내)이다. 그렇다면 `.claude/**` 보호 경로의 수동 경로 대상이 아니다. 이 세션에서 직접 확인하지는 않았다(확인 필요).
- 가치가 낮은 이유: 코어 결과는 이미 화~토 08:50 자동 코어 알림으로 온다(`ceo-room-merge-2026-10-22.md:30`).
- 확인 필요: mod가 headless Builder·Judge 세션에도 실리는지. 실린다면 Judge 환경이 달라지므로 만들지 않는다.
- GitHub ZIP 테마를 받아 설치하는 방식(영상 6:30)은 쓰지 않는다. 출처를 확인할 수 없는 파일을 내려받아 실행하게 되기 때문이다.

## 4. 제외한 것

| 영상 기능 | 이 프로젝트 적용안 | 제외 이유(원문) |
|---|---|---|
| Claude Data 대시보드 | 개발 관제판·미국주식 현황판을 Data 유형으로 이전 | 관제판: 닫힌 결정. board-merge '하지 않음' "관제판을 Dashboard 유형으로 다시 만들기"(`active-decisions.md:29`, 원문 `ceo-room-merge-2026-10-22.md:65`), 닫힌 질문은 다시 제안하지 않음(`analysis-linkage-map-2026-10-05.md:35`). 현황판: 닫힌 결정은 없지만, 이미 예약 작업이 자료를 갱신하고 디자인 규칙이 있다(`artifact-design-rules-2026-10-14.md:16`). 옮겨서 얻는 것이 없다 |
| Scrollyteller | 주간 팀장회의 보고를 스크롤 발표형으로 | dash-1025 B가 주간 팀장회의의 대시보드 쓰기 단계를 v1.4.1에서 뺐다(`active-decisions.md:28`). 그와 반대 방향 |
| Visual Shorts·Visual Analysis·실시간 공유 | — | 붙일 곳 없음(실시간 공유는 Team·Enterprise 전용) |
| Sheets | — | 투자_V2의 표 자료는 JSON·스크립트가 원본이다. 붙일 곳 없음 |
| 화이트보드 | — | eli-draw·diagram-design-eli 스킬과 겹침 |
| 인터랙티브 커넥터 | — | 지원 앱(Notion·Canva·Figma·Slack)을 이 프로젝트가 쓰지 않음 |
| Meetings | — | Team·Enterprise 베타, Google Meet만 |
| /advisor | — | 프로젝트 스레드에서 막혀 있어 fable-advisor 스킬로 이미 대신 쓰는 중(fable-advisor SKILL.md 첫 절). 영상의 "Pro도 추가 요금 없이"(8:20)는 외부 주장이다. Fable 사용분이 한도로 잡히는지 크레딧으로 청구되는지는 스킬에도 확인 필요로 열려 있다 → 다음 `/usage` 때 한 줄 확인 |

## 5. 받는 세션이 할 것

1. 2-2 표의 "확인 필요"(카드 신선도 계산 위치)를 원문에서 찾는다.
2. 등록부가 값을 복사하지 않고 위치만 가리키는지(두 번째 원본 금지) 확인한다. R5 검토 정의에 0.70을 쓰지 않는다.
3. 효과가 크지 않다는 점(2-1: HWM 두 값은 규칙 파일이 이미 나란히 적음, 2-4: ⑤ 부분 메움)을 놓고, 1단계가 비용만큼 가치가 있는지 판단한다.
4. 사장에게 1단계(등록부 문서)와 ② 단위 시험(일반 변경)을 함께 진행할지 묻는다. 기본값은 NO_CHANGE다.
5. 3절 안 B를 진행한다면 headless 세션에 mod가 실리는지부터 확인한다.

## 6. 검토 기록

- 1차 초안(대화 답) → Fable 조언 1회(effort high): 8건 — 결론 바뀜 5 · 정정 3 · 미반영 0. 결론이 바뀐 것: 2·3·5번 제외, 1번 축소(문서 1개)·카드 제외, 4번 등급·순위. (작업자 172,870 토큰, 약 4분 30초)
- 인계본 1판 → Fable 조언 1회(effort high): 8건 — 결론 바뀜 2 · 정정 6 · 미반영 0. 결론이 바뀐 것: 2단계 대상(현황판 지시문 → 통합점검 규칙 파일 V6 줄), 2-5 조건 충족으로 2단계 우선순위 올림. 정정: R5 검토 정의, S7 HWM 원본, 같은 날 비교, 연결표 ②④, 주간 팀장회의 현행 판, 인용·표기. (작업자 214,053 토큰, 약 6분)
- 이 세션이 원문으로 확인한 것: `active-decisions.md:24-32`, `auto_core_inputs.py:168-181`, `authority-paths.txt:64`, `analysis-linkage-map-2026-10-05.md:28-35`, `r5-align-report.md:18`, `auto_core_rules.py:44-55·723-729`, `auto_core_tickets.py:161-166·208`, `portfolio_exposure.py:415·869`, `auto_core_decide.py:144-153·582·1134`, `auto_core_compare.py:118`, `alert_policy.json:813`, `integrated-check-prompt-v3.12.21-2026-11-24.txt:122`, `scheduled-prompts/README.md:15·19`, `us-stock-board-close.txt`(낙폭 단어 0건), `ceo-room-merge-2026-10-22.md:30·63-66`, `l3-review-2026-10-31.md:12`, S7 2026-10-30 산출 JSON(review_lines·equity), `ceo-weekly-report.md:132`, eia-pdf-intake SKILL.md:44. 퍼센트 두 개는 다시 계산했다.
- 인계본 2판(2절 바뀐 곳만) → Fable 조언 1회(effort high): 5건 — 결론 바뀜 2 · 정정 3 · 미반영 0. 결론이 바뀐 것: 2단계 우선순위 올림 철회(두 총자산 하루 표본 같은 값, HWM 두 값은 규칙 파일이 이미 나란히 적음), ⑤를 '부분 메움'으로. 정정: 규칙 파일 교체 승인 종류 확정(예약 작업 변경), 시험 파일 이름 조건, ⑥ 승인 건수. (작업자 156,148 토큰, 약 4분)
- 3회째에서도 결론이 바뀌었다. CLAUDE.md 검토 안정성 규칙에 따라 추가 회차는 돌리지 않는다. 남은 것은 미해결로 두고, 기본 처리(NO_CHANGE)에 따라 알림만 한다.
- 3회째에 이 세션이 추가로 원문 확인한 것: `decision.json`(2026-10-31) account.total·s7_hwm_usd, 규칙 파일 122행 "S7 HWM <값>(참고)" 문장, `devpipe.py:93·680-684`, `scheduled-prompts/README.md:12`, `authority-paths.txt:25·51`.
- 확인하지 않은 것: plugin-authoring의 mod 저장 위치, `ceo-weekly-report.md:124`·`ceo-weekly-meeting.txt:27`(조언의 인용), `tools/dev_pipeline/README.md:79` 문구.

검토 완결: 원문 확인 27/31 · 내장 재검토 3회(반영 21건) · 미해결 3(카드 신선도 계산 위치, mod 저장 위치, 1단계 가치 판단) · 자료 시점 2026-11-30 KST 작업 트리 · 바뀔 조건 2-5

## 7. 사장 결정과 처리 (2026-11-30, 받는 세션 = 사장실 회사PC 스레드 '영상 아이디어 인계 문서 적용하기')
- 결정: 15:19:12 KST 사장 결정 카드 '등록부 문서만 지금 만들기'(카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9FVgtxv8qp5JWoCyxpzjzHC, 누른 계정 = 사장). 고르지 않은 것: 문서 + 자동 시험 개발 큐 · 지금 안 함.
- 처리: `docs/claude/metric-definitions.md` 작성(값 없음, 이름만). active-decisions.md C절에 video-ideas-1130 행 추가.
- 5절 1번(카드 신선도 계산 위치): 코드가 아니라 통합점검 규칙 파일 안 계산 블록이다 — `scheduled-prompts/pending-swing-1124/integrated-check-prompt-v3.12.21-2026-11-24.txt:334`("카드 낡음 계산(v3.12.18, 6-C …)")~400행, 태그 `CARD_STALE*`는 395~397행. 등록부 MD-CARD-STALE 줄에 반영.
- 5절 2번: `auto_core_rules.py:51` `R5_REVIEW_FRACTION`의 유일한 사용처가 `auto_core_compare.py:118`(거리 계산)임을 grep으로 다시 확인. 등록부는 0.70을 검토 정의로 적지 않음.
- 미룬 것: ② 이름 대조 단위 시험(일반 변경) — 사장 15:18 KST 질문 "자동시험도 나중에 개발큐에 넣는것이 좋을까?"에 '나중'으로 답함. 재개 조건 = 진행 중 개발 2개 이하. ③ 통합점검 규칙 파일 V6 줄 ID 표시 — 다음 규칙 파일 교체 때 예약 작업 변경 승인 1건. 안 B(상태 줄)는 진행하지 않음.

## 8. 이름 대조 시험 착수 (2026-12-22, 사장실 회사PC 스레드 '승인된 개발 일 앞당겨 API 크레딧 쓰기')
- 결정: 2026-12-22 19:19:06 KST 사장 결정 카드 '지금 만들기'(카드 cmsg_0137MRzn9nuDvvQmVxm6WeX96d4THHwXbftfDM1uAUBypL, 누른 계정 = 사장). 카드 범위: 지시문을 써서 개발 큐에 1건 올림, 새 시험 파일 1개, 병합은 결과를 보고 진행. 이 결정은 병합 승인이 아니다.
- 7절 '미룬 것 ②'의 재개 조건(진행 중 개발 2개 이하)은 같은 날 관제판에서 확인(진행 중 1건).
- 지시문: `docs/claude/metric-test-builder-prompt.md`(작업 id `metric-test`). 시험이 읽을 수 있게 등록부 코드 칸 4곳(MD-R5-REVIEW·MD-R5-NEAR·MD-EQ-V6·MD-CASH-BUY)에 파일 이름과 백틱을 채웠다. 뜻은 바꾸지 않았다.
- 7절 '미룬 것 ③'(통합점검 규칙 V6 줄 ID)은 그대로 미룸.
