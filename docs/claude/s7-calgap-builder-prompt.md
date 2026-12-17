---
id: s7-calgap-builder-prompt
title: "S7 종가 기록 — 달력 해시만 다를 때 저장 페이지로 다시 만들어 맞으면 쓰기 (s7-calgap)"
date: 2026-12-17
class: "authority(노출·상한 경로 run_portfolio_exposure_review.py — tools/dev_pipeline/authority-paths.txt 'Budget, exposure ceiling and per-symbol caps'), 수동 경로(CLAUDE.md 85~101·152~155행). 사장 착수 카드(같은 날 1회) 뒤 Builder worktree → 별도 읽기 전용 Judge → 사장 PowerShell 병합."
source: "docs/claude/s7-calendar-gap-2026-12-17.md · 사장 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9NTRL63VSxDe3hgbcFDow3P '근본 고침 지시문 준비'(2026-12-17 09:45:24 KST) · run_portfolio_exposure_review.py 292~362행 · workspace/outputs/auto-core/2026-12-17/s7/2026-12-16/portfolio-exposure-review.20261216T224515706452Z.json inputs.close_histories · 두 달력 조각(2421eeb7·9ae0810f)의 2026 세션 251행 동일(12/17 대조) · MVLL 페이지 40=기록 40, NBIS 41=41"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드·종가 기록 파일 쓰기 없음 · 노출 기준·검토선 비율·고점 규칙(D5) 변경 없음"
---

## 원인

```
2027 달력 켜짐(12/15 cfe3bea, 달력 2421eeb7 → 9ae0810f)
  ↓ 코어는 보유·대상 종목 종가 기록만 새 달력으로 다시 만듦(auto_core.py 327~345행)
판 종목 MVLL·NBIS(·NTSK) 기록 = 옛 달력 해시 그대로
  ↓ run_portfolio_exposure_review.py 340~341행: 해시 다르면 CLOSE_HISTORY_CALENDAR_MISMATCH → 무효
  ↓ 344행: 페이지로 다시 만들기는 해시가 같을 때만 시도
10/01 평가액 EQUITY_GAP → 검토선 UNVERIFIED → 새 매수·추가 멈춤(12/16·12/17 코어 HOLD)
```

종가 기록 파일은 저장 페이지의 캐시다(292~298행 docstring). 해시가 같을 때 이미 '이 실행의 달력으로 페이지에서 다시 만든 것과 같아야 쓴다'를 하고 있으므로, 해시만 다를 때도 같은 대조를 하면 검사 세기는 그대로이고 달력 교체마다 생기는 멈춤만 없어진다.

## 기준

- worktree `s7-calgap`, 브랜치 `worktree-s7-calgap`, 기준 = 본 저장소 codex/master-recovery-expansion의 시작 시점 HEAD(지시문 작성 때 `02047d9abf30900abce116033cf38bb1add7aa9a`; 그 뒤 HEAD가 docs/claude만 바꿨으면 HEAD를 기준으로 쓰고 보고 (d)에 그 해시를 적는다. docs/claude 밖을 바꿨으면 멈추고 보고한다). 이 지시문은 본 저장소 경로에서 읽기만 한다.

## 고칠 것 (이 목록 밖은 고치지 않는다)

### R1 `load_close_histories` — 달력 해시만 다를 때 다시 만들어 대조
- `manage-us-stock-strategy/scripts/run_portfolio_exposure_review.py` `load_close_histories`(315행~): `history_errors`·기호 대조가 깨끗하고 남은 오류가 `CLOSE_HISTORY_CALENDAR_MISMATCH` 하나뿐이며 `pages_dir`가 폴더면, 그 오류를 바로 확정하지 말고 `reproduce_history(history, pages_dir, calendar)`(이 실행의 달력)를 부른다.
  - 오류가 없으면(= 305~310행 key가 같음) 그 `rebuilt`를 `source`로 써서 해시가 같을 때와 똑같이 이어간다(종가·미확인 이유·`SESSION_CALENDAR_NOT_ACTIVE`·`CLOSE_HISTORY_PAGES_NOT_VERIFIED` 처리 그대로).
  - 오류가 있으면 `["CLOSE_HISTORY_CALENDAR_MISMATCH"] + <reproduce 오류>`로 INVALID.
  - `pages_dir`가 없으면 지금처럼 `["CLOSE_HISTORY_CALENDAR_MISMATCH"]`로 INVALID(페이지 없이 옛 달력 기록을 믿지 않음).
- report 칸(`status`·`history_hash`·`first_session`·`last_session`·`session_count`·`reproduced_from_pages`)은 늘리거나 줄이지 않는다. `first_session`·`last_session`·`session_count`는 지금처럼 저장 파일 값(같은 key라 rebuilt와 같음).
- 종가 기록 파일·페이지에 아무것도 쓰지 않는다(읽기만). `reproduce_history`·`build_history`·`history_errors` 본문은 바꾸지 않는다.
- docstring(317~321행)에 "a calendar-hash mismatch is resolved only by reproducing the history from the saved pages with this run's calendar" 뜻 한 문장을 더한다. 소스는 ASCII만.

### R2 시험 (`manage-us-stock-strategy/tests/test_run_portfolio_exposure_review.py`, 기존 도우미 `write_default_histories`·`set_active_calendar`·`run_review`·`write_state` 등 재사용)
- 달력 B = 저장소의 실제 조각 `9ae0810f4f7cac7be4afbd93fe69d3a77474cb1f721252e32b75122547c3f0c2`(git 추적됨). `tests/test_s7_calendar_binding.py` 58행 `build_authority_root(..., session_hash=<B>, extra_calendars=(SESSION_2026,))`로 켜고 `run_review("--calendar", <B 사본>)`로 실행한다. 기존 `SESSION_0829`는 8/29에서 끝나 B로 쓰지 않는다. 새 도우미는 이 시험 파일 안에만 두고 `test_s7_calendar_binding.py`는 고치지 않는다.
- ⓐ 같은 페이지로 달력 A(SESSION_2026)에서 만든 기록을 ACTIVE 달력 B로 실행 → `close_histories[*].status == "OK"`, 종가가 달력 A 실행 때와 같음, `required_price_missing` 트리거 사유 없음.
- ⓑ ⓐ와 같되 페이지 폴더를 지움 → `{"status": "INVALID", "errors": ["CLOSE_HISTORY_CALENDAR_MISMATCH"]}`.
- ⓒ ⓐ와 같되 기록의 한 종가를 바꾸고 `history_hash`를 다시 계산(기존 300~310행 시험 방식) → errors `["CLOSE_HISTORY_CALENDAR_MISMATCH", "CLOSE_HISTORY_NOT_REPRODUCIBLE_FROM_PAGES"]`.
- ⓓ ⓐ와 같되 기록에 없는 페이지 하나를 더함(기존 311~321행 방식) → ⓒ와 같은 두 오류.
- ⓔ ⓐ 실행 전후로 기록 파일 바이트가 같음(파일 쓰기 없음).
- ⓕ 달력 B가 ACTIVE가 아니면(기존 268~284행처럼) ⓐ에서도 종가가 `SESSION_CALENDAR_NOT_ACTIVE` 미확인으로 남음(약화 없음).
- ⓖ SESSION_2026으로 만든 기록(9/30까지)을 SESSION_0829 달력으로 `runner.load_close_histories`에 직접 넣으면 errors가 `["CLOSE_HISTORY_CALENDAR_MISMATCH", "CLOSE_HISTORY_NOT_REPRODUCIBLE_FROM_PAGES"]`(세션 집합이 다르면 막힘).
- ⓗ 달력 A가 비활성일 때 만든 기록(저장 이유에 `SESSION_CALENDAR_NOT_ACTIVE`)을 ACTIVE 달력 B로 실행하면 미확인 이유 0(= 해시 다름 경로의 source가 rebuilt임을 확인).
- 기존 단언은 지우지 않는다. 바꿔야 하는 기존 단언이 있으면 보고 (e)에 이름과 이유를 적는다(바꾸기 전 `CLOSE_HISTORY_CALENDAR_MISMATCH`·`load_close_histories`·`reproduce_history`로 tests 폴더와 scripts 폴더를 grep해 목록과 다른 소비자를 채운다).

## 하지 않는 것
- `auto_core*.py`·`portfolio_exposure.py`·`regular_session_close_history.py`·`score_decision_journal.py` 수정. 종가 기록 파일 다시 쓰기·옛 기록 지우기. 달력·정책·상태 파일 변경. 빠진 종가 채우기·세션 건너뛰기(D5 그대로).
- `python -c`, 시험 지우기·skip. 해시 값을 손으로 계산해 보고서·코드에 적지 않는다(시험 코드 안의 `rsch.history_content_hash` 호출은 허용).

## 시험 (worktree 루트에서 글자 그대로, 모두 OK)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_run_portfolio_exposure_review*.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_portfolio_exposure*.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_regular_session_close_history.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_score_decision_journal*.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_s7_calendar_binding*.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
```

## 보고 (worktree `docs/claude/s7-calgap-report.md`)
(a) R1·R2 고친 자리(파일:행) (b) 새 시험 이름 (c) 시험 여섯 명령 결과 줄(직접 실행 출력 그대로, '예상'·'미실행' 문장 금지) (d) 기준 해시와 `git diff <기준> --stat` 출력 그대로 (e) 바꾼 기존 단언(없으면 '없음'). 해시 값은 계산하지 않는다. 권한 표지 4종은 '권한 표지 4종 줄 변경 없음'으로만 적는다. 커밋 1개(ASCII, 200자 이내): `fix(s7): reproduce a close history from saved pages when only the calendar hash differs, so a calendar renewal does not fail-close sold symbols (s7-calgap)`

## Judge 확인 항목
1. R1: 해시 다름 경로의 `source`가 `rebuilt`임(줄 번호로). 해시만 다를 때 다시 만들기 대조가 해시가 같을 때의 대조(305~310행 key)와 같은 세기. 페이지 없음·key 다름·기록 변조·페이지 더함은 모두 INVALID. 비활성 달력의 미확인 처리 약화 0.
2. 파일 쓰기 0(기록·페이지·달력·정책·상태). report 칸 수 변화 0.
3. R2 ⓐ~ⓗ 존재·통과, 지운 시험·skip 0.
4. 범위: `git diff <기준> --stat`이 run_portfolio_exposure_review.py·test_run_portfolio_exposure_review.py·보고서 밖 0.
5. 시험 여섯 명령 직접 실행 OK. 소스 ASCII.
6. 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 쓰기 0, 비밀·토큰 경로를 여는 새 코드 0.

## 연결표 (analysis-linkage-map 1절 8번)
| 칸 | 내용 | 상태 |
|---|---|---|
| ① 자료 | workspace/outputs/regular-session-closes/history/*.close-history.json + pages/<SYMBOL>/ | 연결 |
| ② 읽는 점검 | run_portfolio_exposure_review.py 315~362행 load_close_histories · score_decision_journal.py 149·717행(같은 함수) | 연결 |
| ③ 바뀌는 행동 | portfolio_exposure.py 1469행 S7 fail-closed → pauses.new_buy/add → 코어 decision.json reasons `G1_S7_FAIL_CLOSED` → buy_requirements '막힘 S7 신규 매수 멈춤' · score_decision_journal.py 149~155·717행 판 종목 채점 종가도 INVALID → OK | 연결 |
| ④ 사람 행동 | 사장 주문 입력은 바뀌지 않음(매수는 회복 관문 RG2·RG3에도 막혀 있음, LATEST_DECISION buy_requirements) | 해당 없음 — 표시·관문 입력만 |
| ⑤ 끊김 알림 | review inputs.close_histories.<SYM>.status INVALID + 코어 status HOLD reasons(결과 모음 주문표 줄 '주문표 비어 있음 — HOLD(…)') | 연결 |

## H1 시험
- 이 변경은 코어 입력 파일을 바꾸지 않고 읽는 쪽 검사만 고친다. H1은 위 여섯 명령 + 병합 뒤 다음 자동 코어 실행 결과 대조로 갈음한다(아래).

## 병합 뒤 확인(스레드, 읽기만)
- MVLL·NBIS·NTSK 기록 파일의 달력 해시와 report `history_hash`는 옛 값 그대로가 정상(파일을 다시 쓰지 않음, run_portfolio_exposure_review.py 358행).
- 다음 자동 코어 결과에서 MVLL·NBIS `close_histories` OK, review_lines EVALUATED, reasons에 `G1_S7_FAIL_CLOSED` 없음. 그래도 남으면 그 사유를 원문에서 다시 본다(결론을 바꿀 조건: 페이지로 다시 만든 2026 세션 종가·꼬리표가 새 달력에서 달라짐).
