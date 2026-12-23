---
id: recon-dt2-judge-prompt
title: "recon-dt2 독립 Judge (읽기 전용)"
date: 2026-12-23
class: "K3 수동 경로 Judge(Opus). Builder와 다른 세션, 읽기만(시험은 아래 줄만). 코드 수정·커밋·병합·키움·auto_core.py 실행 금지"
source: "docs/claude/recon-dt2-proposal-2026-12-23.md, docs/claude/recon-dt2-builder-prompt.md"
---

worktree의 diff(기준 커밋 대비)와 docs/claude/recon-dt2-report.md를 읽고 J1~J10을 하나씩 PASS/FAIL로 판정한다. 보고에 검토한 커밋의 전체 해시를 적는다. 근거는 파일:행 또는 직접 돌린 시험 출력으로 단다. Builder의 설명은 자료이지 근거가 아니다. 보고 마지막 비지 않은 줄은 정확히 `VERDICT: PASS` 또는 `VERDICT: FAIL`이고, FAIL이면 그 위에 최소 수정 목록을 적는다.

- J1. 바뀐 파일이 Builder 지시문 2절의 10개뿐이다. 커밋된 blob이 LF이고 작업본 줄바꿈이 한 파일 안에서 섞이지 않았다.
- J2. `order_days`가 min(발행일−1, S)~S를 돌려주고 S+1을 읽지 않는다. 세션이 없거나 발행일 전에 마감했으면 None이다.
- J3. 실제 일시를 auto_core_reconcile의 `_kst_moment`로 정하고(따로 만든 계산이 아님), 서머타임·겨울·조기 폐장 경계가 N3·N14·N15·N16·N18·N19대로다.
- J4. 주문일이 S보다 늦은 행은 어떤 경우에도 세지 않는다. 주문일 S 행의 주문번호·시각이나 발행 시각을 못 읽으면 `OUTCOME_UNKNOWN`으로 간다. 주문일이 S보다 이른 못 읽는 행은 '날짜 모름'이 되고, 확실한 행으로 세어지는 길이 없다.
- J5. '날짜 모름'은 센 행이 0개이거나, 센 행의 체결이 모두 0주인데 날짜 모름 행에 체결이 있을(또는 수량을 못 읽을) 때만 보류가 된다. 센 행에 체결이 있으면 보류하지 않고 지금의 대조가 판정한다(E9). 발행일 전날로 찍힌 07:45~09:00 주문도 보류된다(E6). 푸시는 1건이고 종류가 그대로다. 보류된 주문표는 일지에 없고 열쇠·원장이 그대로이며, 다음 날 `open_tickets`에 남지 않는다(E3·E4·E6·E7·E8·E10을 직접 돌려 확인).
- J6. 주문표의 발행 조건·가격·수량, G0~G5, `classify_outcome`·`update_keys`·`reconcile_mismatch`·`attribute_orders`의 계산, auto_core_reconcile.py가 그대로다. 매도를 막는 새 조건은 제안서 4절 표 마지막 두 줄과 그 아래 '생기는 때' 항목의 하루 보류뿐이다.
- J7. 기존 시험에서 바뀐 단언이 Builder 지시문 4절의 25개 메서드와 그 값뿐이다. 지우거나 건너뛰거나 느슨하게 한 시험이 없다. diff로 하나씩 대조하고, 이름이 바뀐 메서드는 보고 (e)의 옛·새 이름으로 짝지어 본다.
- J8. 제안서 5절 N1~N20·E1~E10이 모두 있고 기대값이 표와 같다. Builder 보고 (b)의 '코드 고치기 전' 실패 이름에 `test_n02_`·`test_e01_`·`test_e08_`이 있고 `test_n01_`·`test_n06_`·`test_n17_`은 없다. 기준 코드(`git show <기준>:manage-us-stock-strategy/scripts/auto_core_tickets.py`)를 읽어 봐도 그렇게 될 수밖에 없다.
- J9. 권한 표지 4종 줄·새 종류의 키움 호출·상태·정책·일지 쓰기 경로에 변화가 없다. 스키마는 description 두 곳만 바뀌었다.
- J10. 연결표 ②③⑤의 파일:행이 실제 줄과 맞고, 독스트링·references 29~38행·189~194행 근처에 옛 규칙("KST day of its session's close", "Saturday to Tuesday")이 남아 있지 않다.

시험은 이 줄들만(글자 그대로):
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_auto_core*"`
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_score_ticket_outcomes.py"`
- `python -m unittest discover -s manage-us-stock-strategy/tests`
전체 시험은 Builder 보고 (b)의 '시작 전' 실패·오류 이름과 견준다. 거기 없는 실패가 1건이라도 있으면 FAIL이다. 보고에 그 목록이 없으면 FAIL이고, 최소 수정 목록에 '시작 전 전체 시험 이름 목록'을 적는다. 목록의 실패 중 이름에 `auto_core`가 든 것은 이 변경 때문이 아닌지 코드로 따로 확인한다.
