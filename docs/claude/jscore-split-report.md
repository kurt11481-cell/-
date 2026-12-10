# jscore-split Builder 보고 (2026-12-10)

지시문: docs/claude/jscore-split-builder-prompt.md. 결정 일지 채점기(score_decision_journal.py)의 공통 도구와 학습 채점 덩어리를 새 모듈 2개로 **옮기기만** 했다. 함수 본문·상수 값·출력 글자는 바꾸지 않았다.

작업 기준: worktree HEAD `bf3390d`(지시문의 89f0487 뒤 문서 커밋들, 대상 파일의 마지막 변경은 a9e653a). 대상 파일은 지시문 그대로 2,151줄이었고 865행 구분 주석, 2047행 `return lines`, 2050행 `_learning_block`, 2074행 `_no_inputs`, 2080행 `main` 위치가 모두 맞았다.

옮기는 방법: 줄을 손으로 다시 쓰지 않고 `head -n N | tail -n +M`로 원본 바이트를 그대로 붙였다(CRLF 유지). 확인(직접 돌린 md5):
- journal_score_learning.py 22행~끝 = 원본 865~2047행: 둘 다 `05b74a858936dfe1c8389c2021e88e7b`
- journal_score_common.py 25~48행 = 원본 94~117행: 둘 다 `756cce64f31ea11d53454a4edf885b87`
- journal_score_common.py 49~131행 = 원본 178~260행: 둘 다 `a86613e5fbe3acece2801af1d140d240`
- journal_score_common.py 13~24행 = 원본 61·62·66·67·71·75·78·79·86·87·90·91행(한 줄씩 붙임)

본체 `git diff -U0` 묶음 머리: `-53,0 +54,21`(import 21줄 추가) 한 곳 외에는 모두 삭제만(`-61,2` `-66,2` `-71` `-75` `-78,2` `-86,2` `-90,2` `-96,22` `-178,85` `-865,1185`).

## 1. 옮긴 이름

### journal_score_common.py — 19개
- 상수 12: SKILL_ROOT, REPO_ROOT, PROTECTED_OUTPUT_PARENTS, REPORT_FILE, BENCHMARK_SYMBOL, MIN_SCORED_FOR_CONCLUSION, PRICE_SOURCE, PLACES, DECISION_FILE, DAY_FOLDER, COUNTERFACTUAL_GRADE, COUNTERFACTUAL_LABEL
- 함수 7: _decimal, _text, _moment, _split_suspect, _not_scorable, _score_horizon, _completed_sessions
- SKILL_ROOT 계산식 `Path(__file__).resolve().parents[1]`은 글자 그대로다. 같은 scripts 폴더라 값이 같다(test_score_learning.py 950행 시험이 scorer.REPO_ROOT 아래 보호 폴더 거절을 확인하고 통과).
- import: re, datetime/timezone, ROUND_HALF_EVEN/Decimal/InvalidOperation, Path, Any, portfolio_exposure의 SPLIT_GUARD_HIGH/LOW.

### journal_score_learning.py — 97개(c3bd452의 개수와 같음)
- 상수 40: LEARNING_SCHEMA, PREREGISTRATION, GATE_HORIZONS, GATE_PRIMARY, PATH_SESSIONS, FLOOR_HORIZONS, FLOOR_PRIMARY, NEXT_FILL_WINDOW, BAND_RETURNS, BAND_HORIZON, BAND_UP, BAND_DOWN, BAND_PRIMARY, TRIGGER_HORIZONS, TRIGGER_PRIMARY, TAIL_SHARE, COVERAGE_MAX_UNSCORABLE, MUSEUM_HORIZON, REQ_LABELS, REQ5_GATE, REQ5_UNK_GATE, RESEARCH_GATE, REQUIREMENT_CELLS, DECISION_REQUIRED_KEYS, DECISION_DAY_FIRST_KEYS, S7_PATH_PREFIX, RREC1_DISPLAY_KEYS, DEFAULT_MUSEUM_PATH, DEFAULT_EPOCHS_PATH, MUSEUM_SCHEMA, EPOCHS_SCHEMA, MUSEUM_CATEGORIES, LEARNING_FAILED, REPORT_FOLDER, TICKET_DAY, KST_ZONE, NO_BENCHMARK, BUCKET_PRIMARY, SHOWN_FINDINGS, LEARNING_MESSAGES
- 함수 57: _dict, _kst_day, _iso_day, _learning_failed, load_decision_days, load_s7_reduce, load_learning_document, _folder_order, find_previous_learning, _plan_shape_reason, _eligibility, _day_row, _missing_row, _decision_rows, _epoch_context, _epoch_applies, _epoch, _learning_env, _gap, _cf, _path_20, _band_quantile, scenario_band, band_closes, _scored_values, _mean, _median, _quantile_decimal, _maybe_text, _combined, _shock_periods, _blocked_gate, _cell_gates, _has_req5, _day_units, _episodes, _rrec1_bundles, _ticket_day, _horizon_of, _next_fill, _spaced, _sell_floor, _ticket_band, _scenario_band_rows, _trigger_kinds, _bucket_items, _ratio, _bucket, _buckets, _overlap_summary, _museum_entry_errors, _museum, score_learning, failed_learning, _learning_tickets, learning_symbols, render_learning
- import: hashlib, json, math, re, date/datetime/timedelta/timezone, Decimal, Path, Any; corporate_actions의 STATUS_INVALID·STATUS_OK·adjust_closes·applicable_actions; journal_score_common의 14개(지시문 목록 그대로); portfolio_review_journal의 JOURNAL_ORDER_TICKET 1개(본체가 가져오는 6개 안). score_decision_journal과 auto_core*는 import하지 않는다(순환 없음). common은 learning을 import하지 않는다.
- 학습 덩어리가 본체 앞부분에서 쓰는 이름을 검색으로 다시 확인했다: 지시문의 14개 밖 본체 이름(check_output_root, load_inputs, score_journal 등)은 865~2047행 범위에 나오지 않는다.

### 본체 score_decision_journal.py
- 옮긴 116개 이름 전부를 `from journal_score_common import (...)`·`from journal_score_learning import (...)`로 명시적으로 다시 내보낸다(54~74행, `import *` 없음, 줄 끝 `# noqa: F401`). 둘 다 맨 위 import 묶음 안, event_calendar 다음·portfolio_exposure 앞(알파벳 순)에 있어서 82~84·98행 상수와 `load_reference_closes`의 기본값(BENCHMARK_SYMBOL)이 정의 시점에 이름을 찾는다.
- **본체에 남긴 학습 관련 이름**: `_learning_block`, `_no_inputs`(그리고 `main`). 이유: `_learning_block`이 본체 전역 이름으로 score_learning·load_decision_days·find_previous_learning·load_learning_document를 불러야 test_score_learning.py의 바꿔치기 시험(234~237행, 962·984행; 수정 전 233~236·961·983행)이 고치지 않고도 진짜로 작동한다. `_no_inputs`는 main만 쓰는 본체 입력 기본값이다. check_output_root도 write_report·_learning_block·main이 쓰므로 본체에 남겼다.
- portfolio_review_journal에서 가져오는 6개 이름 목록은 바꾸지 않았다.
- 표준 라이브러리 import 줄(hashlib, math, re, date, timedelta, ROUND_HALF_EVEN 등)과 `from portfolio_exposure import SPLIT_GUARD_HIGH, SPLIT_GUARD_LOW`는 이제 본체에서 안 쓰이는 것이 있어도 그대로 두었다(옮기기만, 정리 금지).
- 권한 표지 줄 변경 없음: 지운 줄·추가한 줄 모두에 해당 문자열이 없다(검색 확인, 본체에 남은 보고 키 줄은 손대지 않음).

## 2. 고친 기존 시험 줄 (test_score_learning.py만)
| 파일:행(수정 뒤) | 전 | 뒤 |
|---|---|---|
| test_score_learning.py:27 | (없음) | `import journal_score_learning as learning_module  # noqa: E402` |
| test_score_learning.py:1025 | `        original = scorer._day_units` | `        original = learning_module._day_units` |
| test_score_learning.py:1034 | `        with mock.patch.object(scorer, "_day_units", side_effect=flaky):` | `        with mock.patch.object(learning_module, "_day_units", side_effect=flaky):` |

그 밖의 줄·단언·시험 개수는 그대로다(`git diff --stat`: 5줄 = +3 −2).

## 3. 새 시험 manage-us-stock-strategy/tests/test_journal_score_modules.py (7개)
- (a) `NewModuleSafetyTests.test_new_modules_are_ascii_and_have_no_write_path` — 두 새 모듈을 ASCII로 디코드, AST 쓰기 속성(write_text, write_bytes, rename, unlink, truncate, touch, mkdir) 0, `write_json(` 0.
- (b) `NewModuleSafetyTests.test_new_modules_import_no_journal_writer_no_scorer_and_no_auto_core` — portfolio_review_journal에서 가져오는 이름이 6개의 부분집합, apply_proposal·apply_proposal_entries·_atomic_write·build_card_proposal·build_user_decision_proposal·build_proposal이 소스에 없고 속성도 없음, score_decision_journal·auto_core*를 import하지 않음, common이 learning을 import하지 않음.
- (c) `ReExportTests.test_every_moved_name_is_the_same_object_in_the_scorer` — 옮긴 이름 목록(19·97개, 중복 없음)이 각 새 모듈 최상위 이름의 부분집합이고, 각 이름에 `scorer.<이름> is <새 모듈>.<이름>`.
- (c) `ReExportTests.test_the_scorer_defines_none_of_the_moved_names_and_uses_no_star_import` — 본체 AST 최상위 def·대입 이름에 옮긴 이름 0개, `import *` 0개, 본체가 두 새 모듈에서 가져오는 이름이 옮긴 116개를 모두 포함.
- (d) `LearningRunTests.test_the_default_run_reaches_no_learning_code_in_either_module` — scorer와 journal_score_learning 양쪽의 4개 진입점에 같은 가드, --learning 없이 main → 코드 0, 보고에 learning 없음, 가드 호출 0.
- (d) 대조 `LearningRunTests.test_the_learning_run_calls_the_scorer_entry_point` — --learning에 scorer.score_learning만 바꿔치기 → mock 1회 호출, 그 반환이 보고에 실림.
- (e) `LearningRunTests.test_a_learning_run_matches_the_output_recorded_before_the_move` — 가짜 decision.json 3개(S[11]·S[12]·S[31])와 종가로 --learning 실행, 학습 블록 키 22개, render_learning 3줄(화면 출력에서도 같은 순서), 학습 블록 JSON(sort_keys) sha256 `ae1a85b5ff3e60b0b8b3a1361e47399a27c143e12307951f55d05539737ec813`를 글자 기대값과 비교.
  - 기대값을 얻은 방법: 옮기기 전(작업 트리 = HEAD bf3390d, 대상 파일 미수정) 같은 시나리오를 시험 파일 임시판으로 두 번 돌려 출력(CODE 0, KEYS, LINES, SHA)을 받았고 두 번 sha가 같았다. 그 값을 시험에 적었다.
  - 도우미는 `import test_score_learning as base`로 모듈째 가져오고, 시험 클래스는 test_ 메서드가 없는 `base.CliCase`를 상속한다(시험 중복 없음).
- 새 시험 파일은 새 파일이라 LF 줄바꿈이다. 새 .py 모듈 2개는 CRLF·ASCII다(`file`: "ASCII text executable, with CRLF line terminators").

## 4. 시험 결과 (직접 돌린 출력)
명령은 모두 `python -m unittest discover -s manage-us-stock-strategy/tests -p "<파일>"`.

| 파일 | 결과 | HEAD def test_ | 지금 def test_ |
|---|---|---|---|
| test_journal_score_modules.py (대상, 새 파일) | `Ran 7 tests in 0.116s` / `OK` | 0(없음) | 7 |
| test_score_learning.py (대상) | `Ran 52 tests in 0.197s` / `OK` (옮기기 전 HEAD: `Ran 52 tests in 0.401s` / `OK`) | 52 (`git show HEAD:… \| grep -c "def test_"`) | 52 |
| test_decision_journal_cards.py | `Ran 36 tests in 1.188s` / `OK` | 36 | 36 |
| test_score_ticket_outcomes.py | `Ran 14 tests in 0.099s` / `OK` | 14 | 14 |
| test_score_spy_history.py | `Ran 10 tests in 0.542s` / `OK` | 10 | 10 |
| test_journal_score_task_static.py | `Ran 5 tests in 0.002s` / `OK` | 5 | 5 |
| test_event_calendar.py | `Ran 21 tests in 0.176s` / `OK` | 21 | 21 |
| test_v2_5_beginner_renderer.py | `Ran 43 tests in 1.173s` / `OK` | 43 | 43 |

test_score_learning.py 밖의 6개 시험 파일은 이 작업에서 바뀌지 않아(git status에 없음) HEAD 개수 = 지금 개수다. skip·expectedFailure·단언 완화 없음. 전체 시험은 돌리지 않았다(파이프라인 몫).

## 5. wc -l · git diff --stat (직접 돌린 출력)
```
$ wc -l manage-us-stock-strategy/scripts/score_decision_journal.py manage-us-stock-strategy/scripts/journal_score_common.py manage-us-stock-strategy/scripts/journal_score_learning.py
   868 manage-us-stock-strategy/scripts/score_decision_journal.py
   131 manage-us-stock-strategy/scripts/journal_score_common.py
  1204 manage-us-stock-strategy/scripts/journal_score_learning.py
  2203 total
```
본체 2,151 → 868줄.

```
$ git diff --stat
 .../scripts/score_decision_journal.py              | 1325 +-------------------
 .../tests/test_score_learning.py                   |    5 +-
 2 files changed, 24 insertions(+), 1306 deletions(-)

$ git status --short
 M manage-us-stock-strategy/scripts/score_decision_journal.py
 M manage-us-stock-strategy/tests/test_score_learning.py
?? docs/claude/jscore-split-report.md
?? manage-us-stock-strategy/scripts/journal_score_common.py
?? manage-us-stock-strategy/scripts/journal_score_learning.py
?? manage-us-stock-strategy/tests/test_journal_score_modules.py
```
(새 파일 3개 + 보고는 추적 전이라 `git diff --stat`에 나오지 않는다. git add는 Builder 금지.)

바뀐 파일은 allowed_paths 6개뿐이다. auto_core_decide.py, test_auto_core_decide.py, portfolio_review_journal.py, run_journal_score.ps1, 권한 경로 파일은 건드리지 않았다. 커밋·병합 없음.

## 작업 중 메모
- 이 보고 파일 자리는 작업 중 원본 본체의 임시 사본(자르기 원본)으로 한 번 쓰였고, 마지막에 이 보고로 덮어썼다(allowed_paths 안에서만 작업하려고).

## 연결표
| 자료 | 읽는 점검 | 바뀌는 행동 | 끊김 알림 |
|---|---|---|---|
| 새 산출 없음 — 같은 채점 보고(workspace/outputs/journal-scores/, run_journal_score.ps1 26행이 같은 본체 파일을 실행) | 변화 없음 | 변화 없음 | 의도적 없음 — 옮기기만(사장 카드 '고칠 때 떼기 + 시범 1건', 2026-12-10) |
