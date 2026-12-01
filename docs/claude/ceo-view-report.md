---
id: ceo-view-report
title: "ceo-view Builder 보고 — ceo_view_extract.py 저장소 이식 + 시험"
date: 2026-12-01
source: "지시문 docs/claude/ceo-view-builder-prompt.md · 규칙 tools/dev_pipeline/builder-rules.md"
---

# ceo-view Builder 보고

## (a) 새 파일과 시범판과 다른 점
| 파일 | 줄 수 | 비고 |
|---|---|---|
| manage-us-stock-strategy/scripts/ceo_view_extract.py | 142 | 시범판(지시문 73~214행)과 같은 줄 수, 줄바꿈 LF, ASCII만 |
| manage-us-stock-strategy/tests/test_ceo_view_extract.py | 329 | 15개 시험, 임시 폴더와 지어낸 값만 씀 |

시범판과 다른 점은 둘뿐이다.
1. ASCII가 아닌 글자(한글, 원화 기호, 말줄임표)를 모두 `\uXXXX` 이스케이프로 바꿈. 정규식의 `r` 접두사는 그대로(re가 `\uXXXX`를 해석). 주석에는 ASCII가 아닌 글자가 없었다.
2. docstring Design 줄 끝에 `; dev-queue task ceo-view (docs/claude/ceo-view-builder-prompt.md)`를 더함(줄 수는 같음).

로직·필드 이름·순서·가림 규칙·종료 코드·표준 출력 형식은 바꾸지 않았다.
같다는 근거: 시험 `test_escaped_text_matches_pilot`이 스크립트의 LINES·STREAM_TO_LINE·TAGS와 정규식 5개의 원문(`\uXXXX`를 풀어서)을 지시문의 시범판 한글 원문과 글자 그대로 비교해 통과한다. meta 라벨 6개도 시범판 글자와 비교한다(`test_shape_rows_meta_and_sha`).
확인 필요: 이 세션에서는 `python -c` 같은 임의 명령이 승인 창 없이 막혀, 시범판 파일과 새 파일을 같은 입력으로 나란히 돌려 rows를 비교하지는 못했다. 위 글자 비교 시험과 줄 단위 눈 대조로 대신했다. Judge가 나란히 돌려 볼 수 있으면 더 확실하다.

## (b) 시험 결과
명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_ceo_view_extract*.py"`

```
Ran 15 tests in 0.072s

OK
```

지시문 시험 항목 대응:
- (가) `test_shape_rows_meta_and_sha`(rows id 순·필드 순서·meta 라벨 6개 순서·sha256이 파일 실제 값·code 본문·표준 출력), `test_board_missing_is_visible`(board 없으면 '확인 필요'), `test_default_now_is_kst`, `test_no_tasks_returns_2_and_writes_nothing`(빈 tasks·없는 폴더 → 2, 출력 파일 안 생김)
- (나) `test_wrapped_document_gives_same_rows`
- (다) `test_line_set_and_stream_fallback`
- (라) `test_done_date_and_guess`, `test_open_task_has_ask_next_and_no_done_date`
- (마) `test_mask_hides_money_and_quantities`, `test_mask_keeps_years_versions_ids_and_counts`, `test_cut_masks_collapses_and_truncates`, `test_free_text_fields_are_masked_in_rows`
- (바) `test_result_tag_and_recheck_date`
- (사) `test_source_hygiene`(ASCII, import는 최상위·표준 라이브러리만, 쓰기 모드 `open`은 `a.out` 한 곳, subprocess·socket·urllib·requests 등 없음)
- 그 밖: `test_escaped_text_matches_pilot`(이스케이프 충실도)

`git diff --stat`: 출력 없음(추적 중인 파일 변경 0). `git status --short`는 새 파일만 보인다:
```
?? manage-us-stock-strategy/scripts/ceo_view_extract.py
?? manage-us-stock-strategy/tests/test_ceo_view_extract.py
```
(이 보고 파일 docs/claude/ceo-view-report.md도 새 파일로 더해짐.) 허용 파일 3개 밖은 손대지 않았다. 전체 시험은 지시대로 돌리지 않았다.

## (c) 병합 뒤 할 일 (사장실이 함)
- 병합된 `manage-us-stock-strategy/scripts/ceo_view_extract.py`를 Library에 놓고, **그 Library 사본의** `sha256sum`을 docs/claude/ceo-view-refresh.md 1절의 sha256 줄에 적는다(회사PC 작업 폴더 사본은 줄바꿈 때문에 값이 다를 수 있음).
- 대시보드 meta의 '뽑은 스크립트 sha256' 줄도 다음 뽑기부터 그 새 값이 된다(시범판 값과 달라지는 것이 정상 — 파일 바이트가 바뀜).

## (d) 확인 필요
- 가림 규칙은 글자 규칙이라 새 표기(예: 다른 통화 기호, 단위 없는 금액을 낱말 뒤에 띄어 쓴 꼴)를 놓칠 수 있다.
- 시범판 동작 그대로 남긴 점 하나: 가림이 공백을 접기 **전에** 돌아서, 금액 낱말 뒤에 공백이 여럿이면 `[금액]` 대신 큰 수 규칙의 `[숫자]`로 가려진다(가려지기는 함). 시험 `test_cut_masks_collapses_and_truncates`가 이 동작을 고정한다. 바꾸려면 개발 큐로.
- 큰 수 규칙은 세 자리 이상만 본다. 두 자리 수는 가리지 않는다(주 30 미만, `수량` 뒤 수 제외 — 시범판과 같음).
