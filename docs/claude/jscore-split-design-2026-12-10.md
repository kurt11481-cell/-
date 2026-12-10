# 결정 일지 채점기 나누기 — 설계 (모듈화 시범 1건, 2026-12-10)

부딪히는 결정: 없음(active-decisions.md에서 'journal_score'·'score_learning' 검색 0건, 2026-12-10 KST). 근거 결정: struct-1210(사장 12/10 17:24 KST 직접 입력), 사장 카드 '고칠 때 떼기 + 시범 1건'(12/10), 사장 카드 '3개로 나누기'(12/10 17:44 KST).
적용 규칙: docs/claude/ops-fixes.md D04·D05·D06, structure-guideline-2026-12-10.md 3절 A안.

## 1. 왜 이 파일인가
- 대상: manage-us-stock-strategy/scripts/score_decision_journal.py (2,151줄, 큰 파일 6개 중 하나 — structure-guideline 3절 표).
- 권한 경로 아님: tools/dev_pipeline/authority-paths.txt에 없음(12/10 확인).
- 해시 고정 아님: run_journal_score.ps1에 sha256·Hash 없음, 저장소에서 이 파일 sha256을 고정한 곳 없음(git grep, 12/10).
- 떼기 쉬운 한 묶음: '학습 채점' 덩어리(865~2047행, 최상위 정의 97개)가 한 커밋 c3bd452로 붙었고, 기본 실행(자동 코어가 부르는 --learning 없는 실행)은 이 코드에 닿지 않는다(866~871행 주석).
- 뺀 후보: run_manual_portfolio_analysis.py(키움 조회·권한 맥락), portfolio_decision_dashboard.py(권한 경로 36행), gemini_worker.py(12/23 시범 판정 뒤), devpipe.py(tools/ 수동 경로).

## 2. 모듈 경계 (사장 선택: 3개)
```
journal_score_common.py   ← 공통 계산 도구 (새 파일, 약 120줄)
   ↓ 둘 다 여기서 가져다 씀
journal_score_learning.py ← 학습 채점 (새 파일, 약 1,180줄)
   ↓ 본체가 이름을 다시 내보냄
score_decision_journal.py ← 본체: 실행(main)·카드/주문표 채점·보고 쓰기 (약 1,000줄로 줄어듦)
```
| 모듈 | 옮기는 것 | 남기지 않는 것 |
|---|---|---|
| journal_score_common | _decimal·_text·_moment·_split_suspect·_not_scorable·_score_horizon·_completed_sessions, 이들이 쓰는 상수(SKILL_ROOT·REPO_ROOT·PROTECTED_OUTPUT_PARENTS·REPORT_FILE·BENCHMARK_SYMBOL·MIN_SCORED_FOR_CONCLUSION·PRICE_SOURCE·PLACES·DECISION_FILE·DAY_FOLDER·COUNTERFACTUAL_GRADE·COUNTERFACTUAL_LABEL) | 파일 쓰기·write_json |
| journal_score_learning | 865~2047행(구분 주석부터 render_learning까지) | _learning_block·_no_inputs(본체에 남김), score_decision_journal import |
| score_decision_journal | 나머지 전부(check_output_root 포함) + _learning_block·_no_inputs + 옮긴 이름 전부 다시 내보내기 | — |

이렇게 가른 이유:
- 학습 덩어리가 본체 이름 14개를 쓴다(AST 분석 12/10). 공통 파일로 빼지 않으면 본체↔학습이 서로 import(순환).
- _learning_block을 본체에 남기는 이유: 시험이 본체 모듈의 score_learning·load_decision_days·find_previous_learning·load_learning_document를 바꿔치기해 "기본 실행은 학습 코드에 닿지 않는다"를 확인한다(test_score_learning.py 230~240행). 이 호출 자리가 본체에 있어야 그 안전 시험이 계속 진짜로 작동한다.
- 고칠 시험 1곳: test_score_learning.py 1023·1033행은 학습 모듈 안에서 불리는 _day_units를 바꿔치기한다 → 겨냥 모듈만 journal_score_learning으로 바꾸고 import 1줄을 더한다(시험 개수·단언 그대로).

## 3. 나중에 붙을 기능 (확장성)
- 사장 아이디어: 답 대기(12/10). 받으면 이 칸에 적는다.
- 후보(확인 필요, 기억 메모에서): 스윙 매매 채점, 종목 고르기 실력(pick-vs-qqq) 채점, 학습 항목 추가.
- 붙이는 자리 규칙: 새 채점 종류는 score_decision_journal.py에 덧붙이지 않고 journal_score_<종류>.py 새 모듈로 낸다. 공통 계산은 journal_score_common에서 가져다 쓴다. 본체는 플래그 하나와 호출 한 줄만 더한다. (이번 작업에서는 만들지 않는다 — 옮기기와 기능 추가를 섞지 않음, D05.)

## 4. 안전이 새 파일로 따라가게
- 지금 "채점기는 일지를 쓰지 않는다" 시험(test_decision_journal_cards.py 697~711행)과 ASCII 시험(같은 파일 778행, test_event_calendar.py 330행)은 본체 파일 글자만 본다. 새 파일 2개에도 같은 확인을 새 작은 시험 파일 test_journal_score_modules.py로 건다(D04·D06 — 금지 동작 확인용 소스 검사만).
- scripts 전체 ASCII 시험(test_v2_5_beginner_renderer.py 51~53행)이 새 파일도 자동으로 본다.

## 5. 성공 판정
대상 시험·전체 시험 새 실패 0, Judge PASS, 본체 줄 수 2,151 → 약 1,000, 기존 import(`import score_decision_journal as scorer`, auto_core_decide.py 1287~1289행)와 scorer.<이름> 접근 그대로.

## 6. 연결표
| 자료 | 읽는 점검 | 바뀌는 행동 | 끊김 알림 |
|---|---|---|---|
| 새 산출 없음 — 같은 보고(workspace/outputs/journal-scores/, 주간 run_journal_score.ps1) | 변화 없음 | 변화 없음 | 의도적 없음(옮기기만, 사장 카드 '고칠 때 떼기 + 시범 1건' 12/10) |

## 7. 되돌리는 법
병합 커밋 하나를 git revert하면 원래 한 파일로 돌아간다(새 파일 2개·시험 1개가 함께 빠짐).

## 8. 점검 기록
조언(Opus, 한도 경고로 Fable 대신) 8건 — 결론 바뀜 1(새 시험 (d) 가드 위치) · 정정 7 · 미반영 0. 원문 확인: 865행 구분 주석, 2047행 render_learning 끝, check_output_root 사용처 774·788·2058·2107행 (138k 토큰, 2분 45초)
