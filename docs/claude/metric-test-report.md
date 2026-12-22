# metric-test 보고 — 지표 정의 등록부 이름 대조 시험

결과: 시험 파일 1개를 새로 만들었고 대상 시험 22개가 모두 통과했다. 등록부에 적힌 이름은 모두 코드에 있다. scripts/ 코드와 등록부 표는 바꾸지 않았다. 권한 표지 줄 변경 없음.

## 1. 시험 목록
파일: `manage-us-stock-strategy/tests/test_metric_definitions.py`

| 항목 | 함수 | 보는 것 |
|---|---|---|
| (a) | `test_a_registry_names_exist_in_scripts` | 실제 등록부와 실제 scripts 폴더에서 문제 목록이 비어 있다. 실패하면 목록을 그대로 보인다 |
| (a) | `test_a_result_is_same_for_crlf_and_lf` | 등록부가 CRLF든 LF든 결과가 같다 |
| (b) | `test_b_known_ids_are_registered` | 9개 ID가 모두 있다(부분집합 단언) |
| (c) | `test_c_renamed_name_is_reported` | 이름 하나를 바꾸면 그 문제 1건만 나온다 |
| (c) | `test_c_renamed_file_is_reported` | 파일 이름을 없는 파일로 바꾸면 문제가 나온다 |
| (d) | `test_d_function_name_passes` | 이름이 함수로 있으면 통과 |
| (d) | `test_d_each_kind_of_name_passes` | 상수·클래스·인자·속성·키워드·dict 키 글자·상태 글자도 이름으로 센다 |
| (d) | `test_d_name_left_only_in_comment_and_docstring_is_reported` | 옛 이름이 주석·docstring 문장·f-string 조각에만 남으면 문제 |
| (d) | `test_d_name_only_in_other_rows_file_is_reported` | 다른 행의 파일에만 있으면 문제 |
| (d) | `test_d_every_dotted_part_is_checked` | 점으로 나눈 조각마다 본다 |
| (d) | `test_d_unparsable_script_is_reported` | 문법이 깨진 파일은 문제 |
| (e) | `test_e_missing_header` | 표 머리 줄 없음(빈 글 포함) |
| (e) | `test_e_missing_separator` | 머리 줄 아래 구분 줄 없음 |
| (e) | `test_e_zero_rows` | 행 0개 |
| (e) | `test_e_duplicate_id` | ID 겹침 |
| (e) | `test_e_empty_id` | ID가 빈 행 |
| (e) | `test_e_wrong_cell_count` | 칸 수가 4개나 6개 |
| (e) | `test_e_row_cut_off_by_blank_line` | 빈 줄로 표가 끊겨 뒤쪽 행이 빠짐 |
| (e) | `test_e_no_file_in_code_cell` | 코드 칸에 파일 없음 |
| (e) | `test_e_no_name_in_code_cell` | 코드 칸에 이름 없음 |
| (e) | `test_e_unpaired_backtick` | 백틱 짝이 안 맞음 |
| (e) | `test_e_no_code_cell` | '코드 없음' 칸은 건너뛰고, 그 칸에 `.py`가 있으면 문제 |

지시문에 없던 것을 더한 곳: 구분 줄 없음, 빈 ID, 표 밖 행, 백틱 짝, 문법이 깨진 파일, f-string 조각. 모두 이름이 조용히 검사에서 빠지거나 잘못 통과하는 길을 막는 것이다.

## 2. 이름을 일부러 바꿨을 때 나오는 문제 글
(c)는 통과하는 시험이라 실행 출력에는 문제 글이 찍히지 않는다. 시험이 단언하는 글자는 다음과 같다.

- `manage-us-stock-strategy/tests/test_metric_definitions.py:186` — 문제 목록 전체가 이 1건과 같다고 단언
  `MD-V6-HWM: 이름이 그 행의 파일에 없음: v6_account_gone`
- `manage-us-stock-strategy/tests/test_metric_definitions.py:192` — 문제 목록에 들어 있다고 단언
  `MD-V6-HWM: 파일이 없음: auto_core_rules_gone.py`

## 3. 실행 출력
`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_metric_definitions.py"`

```
......................
----------------------------------------------------------------------
Ran 22 tests in 1.482s

OK
```

`git diff --stat`

```
 docs/claude/metric-definitions.md | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

`git status --short`

```
 M docs/claude/metric-definitions.md
?? docs/claude/metric-test-report.md
?? manage-us-stock-strategy/tests/test_metric_definitions.py
```

줄바꿈: metric-definitions.md는 작업 폴더의 CRLF를 그대로 두었고, 새 파일 2개는 LF다(`git ls-files --eol`로 확인).

## 4. 못 잡는 것
- 이름은 그대로인데 뜻·값만 바뀐 경우.
- 등록부에 없는 지표. '규칙 원본'·'주의' 칸에 적힌 이름도 보지 않는다.
- 이름이 같은 파일의 다른 곳에 남은 경우. 예: 함수는 없어졌지만 같은 글자의 변수·dict 키·문자열이 남으면 통과한다. 한 행에 파일이 여러 개면 그중 어느 파일에 있어도 통과한다.
