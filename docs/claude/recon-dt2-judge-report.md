---
id: recon-dt2-judge-report
title: "recon-dt2 독립 Judge 보고"
date: 2026-12-23
class: "K3 수동 경로 Judge(읽기 전용, 회사PC 별도 세션). 답 원문을 그대로 옮김"
source: "docs/claude/recon-dt2-judge-prompt.md, 브랜치 worktree-recon-dt2 ee1f1b9(기준 fc86468)"
---

# recon-dt2 독립 Judge 보고 (읽기 전용)

🟢 통과. J1~J10이 모두 PASS이고, 제가 직접 돌린 시험 3개에서 새 실패는 0건입니다.
① 사장 할 일: 병합할지 결정(사장실이 새 카드로 여쭙니다. 2027-01-03까지 병합되지 않으면 수정안 8절대로 멈춤)
② 주의: 이번 '착수' 승인에 병합은 들어 있지 않습니다. 병합은 화~토 06:10~08:45 KST를 피하고, 그날 decision.json이 써진 것을 본 뒤에 합니다.
③ 바뀐 것: 없음(검사만 함)
④ 다음: 이 글을 docs/claude/recon-dt2-judge-report.md로 옮기고 병합 카드를 올림

## 검토 대상
- 검토 커밋: ee1f1b9507befa76a9e4f3a11a304c2cb3fec804 (브랜치 worktree-recon-dt2, 커밋 1개)
- 기준 커밋: fc864681988f97302ecd67a008b778b6f502846e (검토 커밋의 부모이고, 지금도 작업 브랜치의 끝)
- 검사 장소: 이 세션은 자기 worktree 없이 본 저장소 폴더에서 열렸습니다. 그래서 체크아웃은 바꾸지 않고 Builder worktree에서 읽기와 시험만 했습니다. 시험 뒤에도 그 worktree의 HEAD는 검토 커밋이고 바뀐 파일은 없습니다.

아래에서 tickets = scripts/auto_core_tickets.py, decide = scripts/auto_core_decide.py, orddt = tests/test_auto_core_tickets_orddt.py (모두 manage-us-stock-strategy 아래)입니다.

## J1~J10
| 항목 | 판정 | 근거 |
|---|---|---|
| J1 파일·줄바꿈 | PASS | 바뀐 파일은 지시문 2절의 10개뿐(수정 8, 새 파일 2). 바이트로 세어 보니 커밋된 10개는 모두 CR 0개(LF), 작업본은 모든 줄이 CRLF라 섞인 파일이 없음 |
| J2 읽는 날 | PASS | tickets 530~537. 세션이 달력에 없으면 None, 마감의 한국 날짜가 발행일보다 이르면 None, 그 밖은 min(발행일−1, S)~S. S+1은 목록에 없음 |
| J3 실제 일시 | PASS | tickets 27에서 대조 코드의 `_kst_moment`·`ET`·`US_DAY_CLOSE`를 가져와 620~622에서 부름. 경계값은 대조 코드의 체결 시각 계산과 같음. N3·N14·N15·N16·N18·N19(orddt 94·148·154·161·177·183) 통과 |
| J4 늦은 행·못 읽는 행 | PASS | S보다 늦은 행은 주문번호·시각을 보기 전에 건너뜀(594~596). S 행의 번호·충돌·시각과 발행 시각을 못 읽으면 note가 서고(605~618) decide 274~278에서 `OUTCOME_UNKNOWN`. S보다 이른 못 읽는 행은 '날짜 모름'(599~604). 세는 곳은 624~626 한 곳이고 `day == S`가 조건 |
| J5 보류 조건 | PASS | tickets 629~630이 두 조건 그대로. 보류는 기존 불일치 길을 탐(decide 283~289): 일지 제외(portfolio_review_journal.py 646), 열쇠·원장 그대로(decide 731~736), 푸시 1건·종류 그대로(711~719). E3·E4·E6·E7·E8·E9·E10은 직접 돌린 시험에서 통과 |
| J6 바꾸지 않은 것 | PASS (아래 '남는 위험' 1·2 참고) | 함수별 구조 비교: 계산이 바뀐 함수는 `order_days`·`ticket_rows`·`read_outcomes`·`_run`뿐. `_run`은 푸시 글과 주석만 바뀜. `session_close`·`classify_outcome`은 설명 글만. `update_keys`·`reconcile_mismatch`·`attribute_orders`·관문·가격·수량 함수는 그대로. auto_core_reconcile.py는 diff에 없음 |
| J7 기존 시험 | PASS | 바뀐 메서드는 7+8+1+9 = 25개로 지시문 4절과 같고, 새 값도 하나씩 대조해 같음. 이름이 바뀐 8개는 보고 (e)와 짝이 맞음. 네 파일의 메서드 수는 앞뒤가 같고 건너뛰기 표시는 0개. 메서드 밖은 설명 글만 바뀜 |
| J8 새 시험 | PASS | N1~N20·E1~E10이 모두 있고 기대값이 표와 같음. '고치기 전' 실패 목록에 n02·e01·e08이 있고 n01·n06·n17은 없음. 기준 코드는 발행일 행을 07:45와만 견주므로 N2·E1은 떨어지고 N1·N6·N17은 남음. E8은 기준 코드에 보류 길이 없고, 같은 틀의 기존 시험(test_auto_core_decide.py 404행~)이 주문표를 내므로 실패가 맞음. subTest까지 세어 본 실패 수 38개도 보고와 같음 |
| J9 권한·호출·쓰기 | PASS | 바뀐 줄에 권한 표지 4종 없음. 읽는 연산은 기존 2종 그대로이고, 상태·정책·일지 쓰기 경로에 변화 없음. 스키마는 옛·새 JSON을 비교해 `attributed_orders`·`f6_ran`의 description 2곳만 다름 |
| J10 연결표·옛 문구 | PASS | 보고 (d)의 행 번호를 실제 줄과 대조해 맞음(예약 등록 27행, 일지 644~653, 채점 366~371, 알림 14·23행과 read.py 30행, 결과 모음 24행). 줄이 나뉜 경우까지 찾아도 옛 규칙 문구는 두 코드 파일·references·스키마에 없음 |

## 직접 돌린 시험
| 명령 | 결과 | 실패 |
|---|---|---|
| `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_auto_core*"` | 720개, 116.053초, 실패 1·건너뜀 1 | 아래 1번 |
| `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_score_ticket_outcomes.py"` | 14개, 0.083초, OK | 없음 |
| `python -m unittest discover -s manage-us-stock-strategy/tests` | 5443개, 1590.639초, 실패 5·건너뜀 4, 오류 0 | 아래 1~5번 |

전체 시험의 실패 이름 5개는 Builder 보고 (b)의 '시작 전' 목록 5개와 정확히 같습니다(더해진 것 0, 빠진 것 0).
1. test_auto_core_decide.RegistryTests.test_real_registry_is_schema_valid_and_every_hash_matches (SOXL)
2. test_dev_pipeline_api_route.BuilderPickRouteTests.test_repository_builder_switch_is_off
3. test_dev_pipeline_api_route.PickRouteTests.test_repository_switch_is_off
4. test_llm_pilot_pdfcmp.PdfcmpTests.test_script_source_contract
5. test_test_only_scheduler_control_plane.TestOnlySchedulerControlPlaneTests.test_os_diagnostic_d_uses_harmless_launcher

이름에 auto_core가 든 1번은 이 변경 때문이 아닙니다. 카드 등록부의 SOXL 줄이기 목표 칸에 값이 있는데 시험(1369행)은 빈 값을 기대해서 실패합니다. 등록부와 이 시험은 diff에 없습니다.

## 확인 못 한 것
- 00:00~05:00 KST에 넣은 주문과 예약 주문이 실제로 어느 주문일로 조회되는지(키움 조회 금지). 새벽 주문이 한국 날짜로 찍힌 실제 행이 나오면 이 변경은 틀린 것입니다.
- 실제 코어 실행. 모두 가짜 읽기로 돌린 시험입니다.
- 기준 코드의 '시작 전' 결과는 다시 돌리지 않았습니다(허용된 명령 3개만 돌림). 그 목록은 Builder 보고의 것입니다.
- 제 확인용 검색 명령 1개가 주문 문구 차단 훅에 막혀 그 검색은 뺐습니다. 새 키움 호출이 없다는 판정은 전체 diff를 읽은 것과 다른 검색으로 했습니다.

## 병합 뒤 남는 위험 (FAIL 아님)
1. **며칠 이어질 수 있는 멈춤 1가지.** 토요일·휴일 앞 주문표에서 세션 날짜 행의 주문 시각을 못 읽으면, 전에는 그대로 셌지만 이제는 `OUTCOME_UNKNOWN`이 되어 풀릴 때까지 매도까지 멈춥니다. J6의 '하루 보류뿐'이라는 글자와는 어긋나지만, J4와 지시문 3절 2번이 시킨 동작입니다. 평일 주문표에서는 전에도 그랬습니다. 수정안에는 못 읽는 주문 시각이 실제로 나온 기록이 없습니다.
2. 세션보다 이른 날짜의 행에서 주문번호가 서로 충돌해도 하루 보류됩니다. 지시문 3절 2번에는 있으나 수정안 4절 '생기는 때' 목록에는 적혀 있지 않습니다.
3. 같은 날 한 주문표는 날짜 모름, 다른 주문표는 진짜 수량 불일치이면 푸시 글에는 날짜 이야기만 나옵니다. 결정 파일의 이유 목록에는 둘 다 남습니다.
4. 보류된 주문표의 결과는 일지에 영구히 빈칸이고, 다음 날 같은 판단의 주문표가 다시 나올 수 있습니다(수정안 7절에 적힌 한계). 보류 푸시를 받으면 키움에서 그 종목 주문을 먼저 확인해야 합니다.
5. 사소함: test_auto_core_tickets.py 281행의 도우미 주석에 'last order day'라는 옛 표현이 남아 있습니다. 동작과 무관합니다.

## 최소 수정 목록
없음

검토 완결: 원문 확인 10/10(J1~J10, 바뀐 파일 10개 전부 읽음) · 내장 재검토 0회(이 세션이 독립 Judge) · 미해결 2(새벽 주문·예약 주문의 실제 주문일) · 자료 시점 2026-12-23 07:22 KST · 바뀔 조건: 새벽 주문이 한국 날짜로 조회된 실제 행이 나오거나, 병합 전에 작업 브랜치의 같은 파일이 바뀌면 다시 검사

VERDICT: PASS
