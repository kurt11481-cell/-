---
id: sec-feed-sync-builder-prompt
title: "SEC 공시 수집 대상을 관심 명단·보유에서 실행 때마다 계산하기 (sec-feed-sync)"
date: 2026-12-05
status: "큐 등록용(사장 범위 선택 뒤, ic-corecalc5 병합 뒤)"
class: "general(SEC 섀도 수집기 대상 목록 계산만. 코어·정책·상태·주문·예약 작업 변경 없음)"
source: "관제판 tasks/sec-feed-crwd-pltr(11/24 'CRWD·PLTR 추가')를 넓힘. 2026-12-05 대조: 규칙 파일 corporate_watchlist = MRVL·NBIS·MU·BE·DELL·PWR·LITE(커밋 0f1d2fb 뒤 그대로), 통합 점검 기대 명단(integrated-check-prompt-v3.12.24-2026-12-04.txt 83행) = MRVL·NBIS ∪ 관심 members(PANW·DELL·PWR·PLTR·NET) ∪ 보유(ETF 제외: BE·LITE). 연구 기록 2026-12-05 filings.watchlistMismatch '피드에만 MU / 피드에 없음 NTSK·PANW·PLTR'."
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드·관심 명단 쓰기 없음(읽기만) · 예약 작업·Windows 작업 스케줄러 변경 없음"
---

## 목표
SEC 공시 섀도 수집기(`sec_official_event_intake.py`)가 대상 종목을 규칙 파일의 고정 목록 대신, 실행할 때마다 관심 명단(`docs/claude/watchlist-registry.json` members)과 보유(`stock-strategy-system/portfolio_state.json` holdings)에서 계산하게 한다. 계산식은 통합 점검이 피드를 대조하는 식(규칙 파일 v3.12.24 80~83행)과 같은 집합이 되게 해서, 명단이 바뀌어도 사람이 손대지 않고 `filings.watchlistMismatch`가 비게 한다.
판정 규칙 글자(route_materiality·8-K 항목 표)와 조회·출력 모양은 바꾸지 않는다. 다만 보유/관심 구분이 실제 보유로 바뀌므로(지금 BE·LITE = 보유, MRVL·NBIS = 관심) 그 종목들의 portfolio_relevance·decision_impact·대시보드 줄이 달라지는 것은 의도한 변화다. 통합 점검은 HIGH 여부만 쓰고 HIGH 조건은 두 구분이 같다(같은 지시문 94행, 97행 ②).

## 바꿀 파일 (이것만)
- manage-us-stock-strategy/assets/sec-official-event-intake-rules-v0.1.json — 고정 목록 3칸을 `dynamic_watchlist` 블록으로 바꿈
- manage-us-stock-strategy/scripts/sec_official_event_intake.py — 계산 함수 추가·호출 자리 교체(ASCII·CRLF 그대로 유지)
- manage-us-stock-strategy/scripts/sec_scheduled_shadow.py — 같은 계산을 프로세스당 한 번 써서 넘기게
- manage-us-stock-strategy/tests/test_sec_official_event_intake.py — 시험 추가·기본 경로 쓰던 곳 고정 상수로
- manage-us-stock-strategy/tests/test_sec_scheduled_shadow.py — 같은 방식
- docs/claude/sec-feed-sync-report.md — 새 파일, 보고
(run_sec_scheduled_shadow.ps1은 바꾸지 않는다 — 사양 6.)

## 먼저 읽을 것 (고치지 않는다)
- sec_official_event_intake.py 30~60행(DEFAULT_*), 343~387행(validated_watchlist_groups·route_materiality), 760~810행(_dashboard_symbol_groups·render), 900~945행, 1000~1070행(run 시작·대상 조회, portfolio_path 인자), 1100~1115행(PARTIAL 판정), 1210~1295행(manifest·main).
- sec_scheduled_shadow.py 130~160행(runs_are_compatible·canonical_watchlist·is_canonical_successful_run), 240~260행, 330~375행(대시보드 모델).
- run_sec_scheduled_shadow.ps1 71~104행(Get-CanonicalWatchlist — 읽기만).
- docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt 62~97행(피드 읽기와 `exp` 식, 규칙 ①~⑦).
- tools/dev_pipeline/README.md 40~60행(권한 표지 줄 규칙).
- docs/claude/watchlist-registry.json은 members[].code 모양만 본다. **실제 portfolio_state.json은 열지 않는다** — 모양만 쓴다: `holdings` = {티커: 값}, 값의 참/거짓만 쓴다.

## 사양
1. 규칙 파일: `corporate_watchlist`·`holdings`·`watch` 세 키를 지우고 아래 블록을 넣는다. 나머지 키(root_theses·derived_relations·deferred_symbols 등)는 그대로.
   ```json
   "dynamic_watchlist": {
     "mode": "REGISTRY_AND_STATE_V1",
     "always": ["MRVL", "NBIS"],
     "exclude_holdings": ["MVLL", "SOXL", "TQQQ", "DRAM", "QQQ"]
   }
   ```
   `always`·`exclude_holdings` 값은 통합 점검 81·83행과 같은 글자다(바꾸지 않는다). 파일 경로는 규칙 JSON에 넣지 않는다.
2. 새 함수 `resolve_watchlist_rules(rules, *, registry_path=DEFAULT_REGISTRY_PATH, portfolio_path=DEFAULT_PORTFOLIO_PATH) -> dict`. 새 상수 `DEFAULT_REGISTRY_PATH = ROOT / "docs/claude/watchlist-registry.json"`, 상태 경로는 기존 `DEFAULT_PORTFOLIO_PATH`(52행)를 쓴다. run 함수에는 새 인자 `registry_path`(기본 상수)를 더하고 기존 `portfolio_path` 인자를 그대로 넘긴다.
   - rules에 `dynamic_watchlist`가 없으면 rules를 그대로 돌려준다(기존 고정 목록 동작 유지).
   - members = 등록부 `members` 각 항목의 `code`(앞뒤 공백 제거·대문자), 정렬.
   - held = 상태 `holdings`(dict)에서 값이 참인 키 중 `exclude_holdings`에 없는 것, 정렬. 그리고 `derived_relations`에서 `leveraged_vehicle`이 상태 holdings에 참 값으로 있는 기초 종목(지금은 MVLL→MRVL)을 held에 더한다.
   - corporate_watchlist = always → members → held 순서로 이어 붙이고 중복은 처음 것만 남긴다. `deferred_symbols`에 있는 종목은 뺀다.
   - holdings = corporate_watchlist 중 held에 있는 것, watch = 나머지(둘 다 같은 순서).
   - 결과를 기존 `validated_watchlist_groups`로 검사한다(그 함수는 바꾸지 않는다).
3. 실패는 닫힌 쪽: 등록부·상태 파일이 없거나 JSON이 아니거나, members가 리스트가 아니거나 code가 문자열이 아니거나, holdings가 dict가 아니거나, `dynamic_watchlist` 키·값 모양이 다르거나, 종목 코드가 `^[A-Z][A-Z0-9.\-]{0,9}$`에 맞지 않으면 `IntakeError("SEC_SOURCE_INVALID", "DYNAMIC_WATCHLIST_SOURCE_INVALID:<이유 짧게>")`. 고정 목록으로 대신 돌리지 않는다. 이 오류는 네트워크 요청·출력 폴더 만들기 전에 난다.
4. 호출 자리: run 시작(1023행 근처)에서 한 번 계산하고, 그 실행의 대상 조회·route_materiality·대시보드가 모두 그 결과를 쓴다. `_dashboard_symbol_groups`(769행)의 기본 경로도 계산을 거친다. sec_scheduled_shadow.py는 프로세스당 한 번 계산해 대시보드 모델의 `rules`로 넘기고 `canonical_watchlist`·`is_canonical_successful_run`도 그 값을 쓴다(한 실행 안에서 두 번 계산하지 않는다).
5. 기록: manifest의 기존 `watchlist`에 계산 결과가 들어간다. `rules_hashes`(스키마 25행: 문자열 값 dict)에 등록부 파일 이름과 sha256을 더하되 규칙 파일을 첫 키로 둔다. 상태 파일 해시는 기존 protected_input_hashes에 이미 있으므로 더하지 않는다. 상태 파일 내용(수량·금액)은 어디에도 옮겨 쓰지 않는다.
6. PowerShell 대체 경로는 바꾸지 않는다. 고정 키가 없어지면 `Get-CanonicalWatchlist`(ps1 71~79행)가 `$null`을 돌려 PS 전용 대체 기록이 LAST_KNOWN을 내지 않는다(그 경로는 python이 없거나 후처리 실패 때만 탄다). 보고 (d)에 적는다.
7. 명단이 바뀐 첫 실행은 직전 실행과 `watchlist`가 달라 증분 비교가 끊긴다(sec_scheduled_shadow.py 137행). 바꾸지 않는다 — 통합 점검은 accepted_at으로 새 공시를 가린다(v3.12.24 97행 ②). members를 정렬하므로 등록부 순서만 바뀐 경우는 끊기지 않는다.

## 지켜야 할 것
1. 허용 파일 밖은 만들지도 고치지도 않는다. 등록부·상태 파일·통합 점검 지시문·ps1·Windows 작업은 건드리지 않는다.
2. 판정 규칙 글자와 접속 범위(ALLOWED_HOSTS·요청 간격)를 바꾸지 않는다.
3. 권한 표지 이름 글자를 새 줄에 쓰지 않고, 그 낱말이 든 기존 줄은 지우거나 고치지 않는다(들여쓰기·줄바꿈 포함, README 58행 — 예: intake 1243~1245·1275·1289행, shadow 288~289·392~393·577행). main()의 인자 줄은 건드리지 않아도 된다.
4. 스크립트를 실제 저장소 자료나 SEC에 대고 돌리지 않는다(시험은 임시 폴더·가짜 등록부·가짜 상태·가짜 전송). 키움·네트워크·pip 없음. git은 status·diff·log만. `python -c` 쓰지 않음.
5. .py 파일은 ASCII·CRLF를 유지한다(줄바꿈 일괄 변환 금지). 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 시험
- 기존 시험이 실제 등록부·상태 파일을 읽지 않게 한다: 저장소 규칙 파일 기본 경로를 타는 곳(test_sec_official_event_intake.py의 run_mock_pipeline 125~133행·dashboard_outputs 180행 근처, test_sec_scheduled_shadow.py에서 write_scheduled_artifacts·latest_known_summary·canonical 판정을 부르는 시험)은 시험 파일 안 고정 규칙 상수(세 고정 키, 지금 값 그대로)나 가짜 등록부·상태 경로로 바꾼다. 새 fixture 파일은 만들지 않는다. 단언은 빼지 않는다.
- 계산: 가짜 등록부 members [PANW, DELL, PWR, PLTR, NET], 가짜 상태 holdings {BE: 1, LITE: 1, SOXL: 1} → 집합 {MRVL, NBIS, PANW, DELL, PWR, PLTR, NET, BE, LITE}, holdings [BE, LITE], 첫 두 개 MRVL·NBIS. 통합 점검 80~83행 식을 시험 안에 옮겨 같은 입력에서 같은 집합임을 단언.
- 파생: 상태에 MVLL이 참이면 MRVL이 holdings 쪽, 0이면 watch 쪽. members에 always와 겹치는 종목은 한 번만. 등록부 순서만 바꾸면 결과 리스트가 같다.
- 실패: 등록부 없음·깨진 JSON·members 아님·code 숫자·holdings 리스트·코드 모양 틀림·dynamic_watchlist 키 빠짐 → 각각 SEC_SOURCE_INVALID, 가짜 전송 호출 0, 출력 폴더 없음.
- 고정 모드 유지: dynamic_watchlist 없는 규칙은 결과가 바뀌지 않는다.
- 한 실행 한 계산: 가짜 전송으로 한 번 돌릴 때 조회한 종목 = manifest watchlist = 대시보드 종목, rules_hashes 첫 키가 규칙 파일이고 등록부 해시가 있다.
- 저장소 규칙 파일 자체 검사: JSON으로 읽히고 `dynamic_watchlist`가 사양 1과 같으며 세 고정 키가 없다.
- 기존 시험은 모두 그대로 통과한다.
- Builder 시험 명령(이 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_sec_*.py"`. 전체 시험은 돌리지 않는다. 대상 시험 실패 0.

## 보고 docs/claude/sec-feed-sync-report.md
- (a) 바꾼 함수와 행 · (b) 시험 이름과 결과 마지막 3줄 · `git diff --stat`
- (c) 병합 뒤 할 일: 다음 Windows 수집 실행(월~금 22:00·화~토 12:30 KST)의 run-manifest watchlist와 company_source_status, 다음 06:40 통합 점검 연구 기록 filings.watchlistMismatch가 빈 값이고 filings.status OK인지 사장실 스레드가 확인. 예약 지시문·Windows 작업은 바뀌지 않는다.
- (d) 확인 필요: SEC 티커표에 없는 종목(새 ETF·해외 종목)이 보유·관심에 들어오면 매 실행 PARTIAL → 통합 점검이 피드 전체를 STALE_OR_FAILED로 보고 웹 검색으로 돌아감(풀려면 exclude_holdings 수정, 개발 큐) · 명단이 수집 실행 뒤~다음 통합 점검 전에 바뀌면 하루 한 번 불일치 · 명단 변경 첫 실행 증분 끊김 · PS 전용 대체 기록 LAST_KNOWN 없음 · 보유/관심 구분 변화로 대시보드 줄이 달라짐.
- 수량·금액·계좌 식별자를 적지 않는다. 표지 문자열 대신 '권한 표지 4종 줄 변경 없음'.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| SEC 피드 산출(workspace/outputs/official-event-intake/sec/&lt;날짜&gt;/&lt;run&gt;/ normalized-events·run-manifest·scheduled-dashboard), 대상 = 관심 members ∪ 보유 ∪ MRVL·NBIS | Windows 작업 GuardedPortfolio-SEC-Shadow-v0.1, 월~금 22:00·화~토 12:30 KST(assets/sec-scheduled-shadow-contract-v0.1.json) | 통합 점검 2-2) — integrated-check-prompt-v3.12.24-2026-12-04.txt 62~96행(파이썬), 97행 규칙 ①~⑦ | 새 공시(8-K 2.02 등) → 3)에서 본문 확인 → 공식 사실·earnings VERIFIED → 연구 기록 → 코어 매수 요건(실적 금지 구간). 선: 관심·보유 종목 공시를 웹 검색 없이 피드로 잡음 | 연구 기록 filings.status·filings.watchlistMismatch(같은 지시문 85·97행 ④, 기록 칸 174·195행) | 연결 |
| 같은 산출 normalized-events.json | 같음 | manage-us-stock-strategy/scripts/llm_pilot_srccheck.py 430~460행(_sec_targets) | 출처 점검 시범의 SEC 대상 | 그 시범의 skipped 목록(같은 파일 _sec_targets의 BROKEN_FILE·BAD_SEC_FIELDS) | 연결 |
| 다음 일: 실적일 이월 규칙 고치기(관제판 tasks/ic-earn-carry-fix, resume.after = 이 작업) | 사장실 스레드(예약 작업 변경 제안) | 통합 점검 규칙 파일 4단계 ㉯(행은 그 제안서에서 인용) | 조기 발표 8-K 2.02를 피드에서 보고 이월하지 않음 | — | 끊김(이 작업 병합 뒤 별도 제안·사장 직접 입력 '예약 작업 변경 승인: 보유·관심 종목 통합 점검' 필요) |

## Judge 확인 항목
1. diff가 허용 파일뿐이고 권한 표지 이름이 든 추가·삭제·변경 줄이 없다. 등록부·상태 파일·통합 점검 지시문·ps1 변경 없음.
2. 계산식이 사양 2와 같고 always·exclude_holdings 값이 통합 점검 81·83행과 같다.
3. 실패가 닫힌 쪽이고 고정 목록으로 대신 돌지 않는다. 한 실행 안 대상 목록이 하나다.
4. 판정 규칙 글자·접속 범위 변경 없음(구분 변화는 목표에 적은 의도된 변화). 기존 시험이 약해지지 않았고 실제 등록부·상태 파일을 읽지 않는다. 새 시험(계산·파생·실패·고정 모드·한 실행 한 계산·규칙 파일)이 있다. 대상 시험 실패 0.
5. 보고서 (a)~(d)와 연결표가 있다.

```dev-run
{"task_id": "sec-feed-sync", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 120, "builder_timeout_min": 60, "allowed_paths": ["manage-us-stock-strategy/assets/sec-official-event-intake-rules-v0.1.json", "manage-us-stock-strategy/scripts/sec_official_event_intake.py", "manage-us-stock-strategy/scripts/sec_scheduled_shadow.py", "manage-us-stock-strategy/tests/test_sec_official_event_intake.py", "manage-us-stock-strategy/tests/test_sec_scheduled_shadow.py", "docs/claude/sec-feed-sync-report.md"], "target_tests": ["test_sec_*.py"], "commit_message": "feat(sec-feed-sync): SEC shadow intake computes its watchlist per run from registry members, held stocks and MRVL/NBIS; fail closed on bad sources"}
```

조언 기록: 조언(Fable) 8건 — 결론 바뀜 2(commit_message 길이, ps1 변경 제거) · 정정 6 · 미반영 0.
