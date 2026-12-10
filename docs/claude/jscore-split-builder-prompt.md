# jscore-split — 결정 일지 채점기를 3개 모듈로 나누기 (옮기기만, 동작 변경 없음)

부딪히는 결정: 없음(active-decisions.md 'journal_score'·'score_learning' 검색 0건, 2026-12-10 KST). 근거: 사장 지침 struct-1210(12/10 17:24 KST), 사장 카드 '고칠 때 떼기 + 시범 1건'·'3개로 나누기'(12/10). 설계: docs/claude/jscore-split-design-2026-12-10.md. 적용 교훈: docs/claude/ops-fixes.md D04·D05·D06.

## 목표 (한 줄)
manage-us-stock-strategy/scripts/score_decision_journal.py의 공통 계산 도구와 학습 채점 덩어리를 같은 폴더의 새 모듈 2개로 **옮기기만** 한다. 동작·출력·보고 바이트는 그대로, 기존 `import score_decision_journal as scorer`와 `scorer.<이름>` 접근도 그대로.

## 확인된 사실 (2026-12-10, HEAD 89f0487)
- 대상 파일 2,151줄. 학습 덩어리 = 865행 구분 주석(`# ----` 줄)부터 render_learning 끝(2047행 `return lines`)까지, 최상위 정의 97개(c3bd452). 그 뒤 _learning_block(2050행)·_no_inputs(2074행)·main(2080행).
- 학습 덩어리가 쓰는 본체 이름 14개: COUNTERFACTUAL_GRADE, COUNTERFACTUAL_LABEL, DAY_FOLDER, DECISION_FILE, MIN_SCORED_FOR_CONCLUSION, REPORT_FILE, REPO_ROOT, _completed_sessions, _decimal, _moment, _not_scorable, _score_horizon, _split_suspect, _text. (check_output_root는 본체의 write_report·_learning_block·main만 쓴다(774·788·2058·2107행) → 본체에 남긴다.) 그 밖에 학습 덩어리는 portfolio_review_journal의 JOURNAL_ORDER_TICKET, corporate_actions의 STATUS_INVALID·STATUS_OK·adjust_closes·applicable_actions, 표준 라이브러리를 쓴다. 이들이 다시 쓰는 것: SKILL_ROOT, PROTECTED_OUTPUT_PARENTS, BENCHMARK_SYMBOL, PRICE_SOURCE, PLACES, portfolio_exposure의 SPLIT_GUARD_LOW·SPLIT_GUARD_HIGH.
- 본체 main이 학습 쪽에서 쓰는 이름: DEFAULT_EPOCHS_PATH, DEFAULT_MUSEUM_PATH, _learning_block, _no_inputs, learning_symbols, load_decision_days, render_learning.
- 시험이 본체 모듈 속성을 바꿔치기한다: test_score_learning.py 233~236행(score_learning·load_decision_days·find_previous_learning·load_learning_document — '기본 실행은 학습 코드에 닿지 않음' 안전 시험), 961·983행(score_learning), 1033행(_day_units). 그 밖에 load_inputs(test_decision_journal_cards.py 643행, test_score_ticket_outcomes.py 266·449행, test_score_learning.py 194행).
- 소스 글자 안전 시험: test_decision_journal_cards.py 697~711행(본체가 portfolio_review_journal에서 가져오는 이름이 정확히 6개, 쓰기 속성 0, `write_json(` 1회), 778행·test_event_calendar.py 330행·test_score_learning.py 1050행(본체 ASCII). scripts 전체 ASCII: test_v2_5_beginner_renderer.py 51~53행.
- auto_core_decide.py 1287~1289행이 `import score_decision_journal` 뒤 main(["--journal", ...])을 부른다(권한 경로 파일 — 바꾸지 않는다).

## 바꿀 내용
1. 새 파일 manage-us-stock-strategy/scripts/journal_score_common.py: 위 14개 중 함수 7개(_decimal, _text, _moment, _split_suspect, _not_scorable, _score_horizon, _completed_sessions)와 이들·학습 덩어리가 쓰는 상수(SKILL_ROOT, REPO_ROOT, PROTECTED_OUTPUT_PARENTS, REPORT_FILE, BENCHMARK_SYMBOL, MIN_SCORED_FOR_CONCLUSION, PRICE_SOURCE, PLACES, DECISION_FILE, DAY_FOLDER, COUNTERFACTUAL_GRADE, COUNTERFACTUAL_LABEL)를 글자 그대로 옮긴다. SKILL_ROOT·REPO_ROOT 계산식은 같은 폴더라 값이 같다. 모듈 맨 위에 한 줄 docstring(역할)만 더한다.
2. 새 파일 manage-us-stock-strategy/scripts/journal_score_learning.py: 865행 구분 주석부터 render_learning 끝(2047행)까지를 글자 그대로 옮긴다. 필요한 이름은 journal_score_common과 기존 모듈(corporate_actions 등)에서 import한다. **score_decision_journal을 import하지 않는다**(순환 금지). portfolio_review_journal에서 무언가 필요하면 본체가 이미 가져오는 6개 이름 안에서만 가져온다.
3. score_decision_journal.py: 옮긴 정의를 지우고, 옮긴 **모든** 최상위 이름(공통·학습 둘 다, 밑줄 이름 포함)을 명시적 `from journal_score_common import (...)`·`from journal_score_learning import (...)`로 다시 내보낸다(`import *` 금지). `from journal_score_common import (...)`는 본체 맨 위 import 묶음(61행 SKILL_ROOT 자리보다 앞)에 둔다 — 64~66·85행 상수와 118행 기본값이 정의 시점에 SKILL_ROOT·REPO_ROOT·BENCHMARK_SYMBOL을 쓴다. 학습 모듈 import도 같은 묶음에 둔다. 새 모듈 2개에는 `from __future__ import annotations`와 필요한 표준 라이브러리 import를 둔다. _learning_block·_no_inputs·main은 본체에 남긴다 — _learning_block이 본체 전역 이름으로 score_learning 등을 불러야 233~236·961·983행 바꿔치기 시험이 계속 진짜로 작동한다. 본체가 portfolio_review_journal에서 가져오는 6개 이름 목록은 바꾸지 않는다(쓰지 않게 된 이름이 생겨도 남긴다, noqa 주석 허용).
4. test_score_learning.py는 두 곳만: ① 26행 아래 `import journal_score_learning as learning_module  # noqa: E402` 한 줄 추가 ② 1023·1033행 무렵 `original = scorer._day_units`와 `mock.patch.object(scorer, "_day_units", ...)`의 겨냥을 learning_module로 바꾼다(그 함수가 학습 모듈 안에서 불리므로). 다른 줄·단언·시험 개수는 그대로.
5. 새 시험 파일 manage-us-stock-strategy/tests/test_journal_score_modules.py(작은 파일, D04):
   (a) 새 모듈 2개가 ASCII이고, 쓰기 속성(write_text, write_bytes, rename, unlink, truncate, touch, mkdir)과 `write_json(`이 없다(test_decision_journal_cards.py 708~711행과 같은 AST 방식).
   (b) 새 모듈 2개가 portfolio_review_journal에서 그 6개 밖 이름을 가져오지 않고, apply_proposal·_atomic_write·build_proposal 같은 쓰기 이름이 소스에 없으며, auto_core로 시작하는 모듈과 score_decision_journal을 import하지 않는다.
   (c) 다시 내보내기: 옮긴 각 이름에 대해 `scorer.<이름> is <새 모듈>.<이름>`(옮긴 이름 목록을 시험에 적는다 — 옮기기 확인용, 이후 새 이름 추가는 막지 않게 '부분집합'으로 단언). 함께, 본체 AST의 최상위 def·대입 이름에 옮긴 이름이 하나도 없음을 단언한다(같은 값 상수를 본체에 다시 정의하면 `is`가 참이 될 수 있으므로 — 금지 동작 확인용 소스 검사, D06 허용 범위).
   (d) 기본 실행 경계: scorer와 journal_score_learning 양쪽의 score_learning·load_decision_days·find_previous_learning·load_learning_document에 가드를 걸고, --learning 없이 main을 돌리면 하나도 불리지 않음을 단언한다. 대조로, --learning을 붙이고 scorer.score_learning만 바꿔치기하면 그 mock이 1번 불림을 단언한다(본체 호출 자리가 살아 있다는 증거).
   (e) 동작 동일: 시험 안 작은 가짜 일지·종가로 --learning 실행 보고를 만들고, 학습 블록 키 집합과 render_learning 줄을 글자 기대값과 비교한다. 기대값은 옮기기 전 HEAD 코드로 한 번 돌려 얻은 값을 시험에 적고, 보고에 그렇게 얻었다고 적는다. 도우미는 `import test_score_learning as base`처럼 모듈째 가져오고, test_ 메서드가 있는 클래스를 이름으로 가져오지 않는다(시험 중복 방지).

## 시험
- 대상: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_journal_score_modules.py"`와 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_score_learning.py"` (builder-rules.md 6행 글자 그대로). 다른 채점기 시험(test_decision_journal_cards.py, test_score_ticket_outcomes.py, test_score_spy_history.py, test_journal_score_task_static.py, test_event_calendar.py)과 scripts 전체 ASCII 시험 test_v2_5_beginner_renderer.py도 같은 형식으로 한 번씩 돌린다. target_tests의 test_score_learning.py(1,065줄)는 이 작업이 고치는 파일이라 D04 예외다. 전체 시험은 돌리지 않는다(파이프라인이 한다).
- 시험 개수는 어느 파일에서도 줄이지 않는다. skip·expectedFailure·단언 완화 금지. 기존 시험 파일을 나누거나 시험을 옮기지 않는다.

## 지켜야 할 것
- 넣을 자리(D05): 새 코드는 위 새 모듈 2개에만. scripts/ 바로 아래, 하위 폴더 만들지 않음, 파일 전체 ASCII.
- 옮기기만: 함수 본문·상수 값·출력 글자·보고 키·순서를 바꾸지 않는다. 이름을 바꾸지 않는다. 리팩터링·정리·형식 바꾸기 금지(import 줄과 모듈 docstring만 새로 씀).
- 바꾸는 파일은 allowed_paths 6개뿐. auto_core_decide.py, test_auto_core_decide.py, portfolio_review_journal.py, run_journal_score.ps1은 바꾸지 않는다.
- 보고·주석에 권한 표지 이름을 글자 그대로 쓰지 않는다('권한 표지 줄 변경 없음'처럼 풀어 쓴다). 해시 값을 계산해 보고하라는 요구는 없다.
- 대상 시험 결과와 `git diff --stat`, `wc -l`(본체·새 모듈 2개)은 직접 돌린 출력 그대로 붙인다. '예상'·'미실행' 문장 금지.

## 보고 docs/claude/jscore-split-report.md
1. 모듈별 옮긴 이름 목록(개수 포함)과 본체에 남긴 학습 관련 이름(_learning_block·_no_inputs)과 이유.
2. 고친 기존 시험 줄(파일:행, 바꾸기 전·뒤 한 줄씩).
3. 새 시험 (a)~(e) 이름.
4. 각 대상 시험과 다른 채점기 시험 5개·test_v2_5_beginner_renderer.py의 'Ran … / OK' 줄, 시험 개수 비교(바꾸기 전 개수는 git stash 없이 HEAD 파일의 def test_ 수로 센다).
5. wc -l 출력(본체 2,151 → ?), git diff --stat 출력.

## 연결표
| 자료 | 읽는 점검 | 바뀌는 행동 | 끊김 알림 |
|---|---|---|---|
| 새 산출 없음 — 같은 채점 보고(workspace/outputs/journal-scores/, run_journal_score.ps1 26행이 같은 본체 파일을 실행) | 변화 없음 | 변화 없음 | 의도적 없음 — 옮기기만(사장 카드 '고칠 때 떼기 + 시범 1건', 2026-12-10) |

## Judge 확인 항목
1. 바뀐 파일이 allowed_paths 6개뿐이고, 권한 경로 파일·auto_core_decide.py는 바뀌지 않았다.
2. 옮긴 함수·상수의 본문이 글자 그대로다(옮긴 블록 diff가 이동만, import 줄·docstring 외 새 논리 없음).
3. journal_score_learning·journal_score_common이 score_decision_journal과 auto_core*를 import하지 않는다(순환 없음).
4. 본체가 옮긴 모든 이름을 명시적으로 다시 내보내고, `import *`가 없다. 새 시험 (c)가 이를 단언한다.
5. _learning_block이 본체에 남아 233~236·961·983행 바꿔치기 시험이 수정 없이 통과한다.
6. 기존 시험 수정은 test_score_learning.py의 import 1줄 + _day_units 겨냥(1023·1033행 무렵)뿐이고, 어느 파일도 def test_ 수가 줄지 않았으며 skip·단언 완화가 없다.
7. 새 모듈 2개에 '일지를 쓰지 않음'·ASCII 확인 시험(새 시험 (a)(b))이 있고 통과한다.
8. 본체가 portfolio_review_journal에서 가져오는 이름이 정확히 그 6개 그대로다(test_decision_journal_cards.py 697~711행 통과).
9. 보고에 대상 시험·다른 채점기 시험 5개·test_v2_5_beginner_renderer.py의 'Ran' 줄과 wc -l·git diff --stat이 실제 출력으로 있고, 본체 줄 수가 줄었다.
10. 보고·주석의 추가된 줄에 권한 표지 이름이 글자 그대로 없다.

```dev-run
{"task_id": "jscore-split", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 150, "builder_timeout_min": 90, "allowed_paths": ["manage-us-stock-strategy/scripts/score_decision_journal.py", "manage-us-stock-strategy/scripts/journal_score_common.py", "manage-us-stock-strategy/scripts/journal_score_learning.py", "manage-us-stock-strategy/tests/test_score_learning.py", "manage-us-stock-strategy/tests/test_journal_score_modules.py", "docs/claude/jscore-split-report.md"], "target_tests": ["test_journal_score_modules.py", "test_score_learning.py"], "commit_message": "refactor(score): move shared helpers and the learning block of score_decision_journal into journal_score_common and journal_score_learning (move only, names re-exported)"}
```
