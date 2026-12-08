# busdt-fix Builder 보고 (2026-12-08)

지시문: `docs/claude/busdt-fix-builder-prompt.md`. 고친 파일은 `allowed_paths` 3개뿐이다(스크립트 1, 새 테스트 1, 이 보고).

## 바꾼 줄 — `manage-us-stock-strategy/scripts/regular_session_close_history.py`

| 줄 | 내용 |
|---|---|
| 14~17 | 모듈 docstring 한 문단(ASCII): 두 가지 시각 표기(옛 24~27시, 2026-12-08부터 20:00 ET 이후 다음 영업일 bus_dt)를 모두 받고, 한 페이지 안에서 섞이면 거부 |
| 69~73 | 상수 `NEXT_DAY_LABEL_FIRST_HOUR = 20`, `NEXT_DAY_LABEL_MAX_GAP_DAYS = 4`와 근거 주석(BE 페이지 `be_30m_20261208_p3.json` 측정, 4일 = 주말 + 하루 휴장, 24~27시는 허용 없음) |
| 161~175 | 새 함수 `_bus_dt_valid(stamp, bus_dt)`: 같은 날이면 True. 아니면 bus_dt가 8자리 숫자·유효 날짜이고, 시각 두 자리가 20~23이고, 날짜 차가 1~4일일 때만 True. 날짜 변환 오류(`ValueError`/`TypeError`)는 False로 삼키고 밖으로 내지 않는다. 시각 24~27은 20~23 범위 밖이라 같은 날만 통과 |
| 200 | `old_form = new_form = False` (페이지 단위 표기 기록) |
| 205 | 시각 검사 조건의 `row["bus_dt"] != stamp[:8]`를 `not _bus_dt_valid(stamp, row["bus_dt"])`로 교체. `STAMP`·`TIME_LABEL` 검사와 오류 코드 `PAGE_ROW_TIME_INVALID:{name}:{index}`는 그대로 |
| 207~208 | 줄마다 옛 표기(시각 ≥ 24)·새 표기(bus_dt ≠ cntr_tm 날짜) 여부 기록 |
| 220~221 | 줄 단위 검사가 모두 끝난 뒤 한 번: 둘 다 있으면 `CloseHistoryError("PAGE_ROW_TIME_FORMAT_MIXED:{name}")` |

바꾸지 않은 것: 종가 정의, `final_bar_label`, `build_history`(확정 봉 규칙·충돌 검사), 스키마, `TIME_LABEL`·`STAMP` 정규식, 키 순서·가격·조정 필드·순서 검사, `parse_page` 반환 필드. 권한 표지 줄·주문 경로 문자열은 더하거나 바꾸거나 지우지 않았다. scripts 파일은 ASCII만(비ASCII 0건 확인), 작업 트리 CRLF 유지(`git ls-files --eol` → `i/lf w/crlf`).

## 새 테스트 — `manage-us-stock-strategy/tests/test_regular_session_close_overnight.py`

기존 `test_regular_session_close_history.py`에서 `CALENDAR`·`page`만 import한다(TestCase 클래스는 import하지 않음). 그래도 `load_tests`로 이 파일의 `OvernightLabelTests`만 돌게 했다. 새 표기 줄은 `page()`로 만든 뒤 줄별 `bus_dt`만 덮어쓴다. 페이지는 모두 임시 폴더에 합성하고, 키움·네트워크·`workspace/outputs` 실물은 읽지 않는다(달력 fixture만 기존 테스트처럼 읽음).

| 테스트 | 확인하는 것 | 무엇을 되돌리면 실패하나 |
|---|---|---|
| `test_new_form_page_passes` (지시 1) | 1207 16:00 … 00:00(bus 1207), 1206 23:30·20:00(bus 1207), 1204 19:30(bus 1204) 10줄 페이지 통과, row_count·첫/끝 시각. 경계: 1203 20:00 줄 bus 1207(4일 뒤) 통과 | 205행을 옛 조건(`bus_dt != stamp[:8]`)으로 되돌리면 실패. 최대 날짜 차를 4 미만으로, 시작 시각을 20 초과로 바꿔도 실패 |
| `test_old_form_page_still_passes` (지시 2) | `20261124273000`(bus 1124)·`…240000` 줄이 있는 옛 표기 페이지 통과 | 24~27시 줄을 거부하거나, 섞임 검사가 24~27시 줄만으로 걸리게 바꾸면 실패 |
| `test_bus_dt_outside_the_narrow_allowance_is_rejected` (지시 3) | 각각 `PAGE_ROW_TIME_INVALID:<파일>:2`: (a) 19:30 줄 다음 날, (b) 20:00 줄 전날, (c) 20:00 줄 5일 뒤, (d) 26:00 줄 다음 날, (e) 20:00 줄 bus `20261332`, (f) `…151500` 시각 꼴 틀림 | (a) 시각 하한 제거, (b) 날짜 차 하한 제거, (c) 상한 4 제거·확대, (d) 시각 상한 23 제거(24~27에 허용이 번짐), (e) 날짜 변환 예외가 밖으로 나가면(`CloseHistoryError`가 아닌 일반 `ValueError`) 실패, (f) `TIME_LABEL` 검사 제거 |
| `test_bus_dt_helper_never_raises` (지시 3 보강) | `_bus_dt_valid`가 7자리·영문·없는 날짜·빈 문자열에 예외 없이 False | 예외 처리·8자리 검사를 빼면 실패 |
| `test_page_mixing_the_two_forms_is_rejected` (지시 4) | 27:30(bus 같은 날) 줄과 20:00(bus 다음 날) 줄이 한 페이지에 있으면 `PAGE_ROW_TIME_FORMAT_MIXED:<파일>` | 220~221행 섞임 검사를 빼면 실패(줄 단위로는 둘 다 유효) |
| `test_old_and_new_form_pages_give_the_same_regular_session_closes` (지시 5) | 2026-12-03·12-04를 덮는 옛 표기 페이지(24:00·27:30 줄, bus 같은 날)와 새 표기 페이지(20:00·23:00 줄 bus 다음 날, 00:00·03:30 줄)를 다른 파일·내용으로 만들어, 옛 페이지만 / 둘 다 / 새 페이지만으로 `build_history` → 세션별 `(session_date, close, bar_cntr_tm)`가 모두 `[("2026-12-03","9.50","20261203153000"), ("2026-12-04","10.50","20261204153000")]`이고 `PAGE_ROWS_CONFLICT`가 나지 않음. 두 페이지 모두 마지막 세션 15:30 위에 16:00 줄을 둠 | 새 표기 페이지를 거부하거나, 정규장 봉 선택·종가가 표기에 따라 달라지거나, 두 표기 사이에 충돌이 나면 실패 |

## 대상 테스트 결과 (직접 실행 출력 그대로)

명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_regular_session_close*.py"`

```
...........................
----------------------------------------------------------------------
Ran 27 tests in 0.685s

OK
```

27 = 기존 `test_regular_session_close_history.py` 21개 + 새 파일 6개. 실패 0. 기존 테스트 파일은 고치지 않았다.

## `git diff --ignore-cr-at-eol --stat` (직접 실행 출력 그대로)

```
 .../scripts/regular_session_close_history.py       | 33 +++++++++++++++++++++-
 1 file changed, 32 insertions(+), 1 deletion(-)
```

새 테스트 파일과 이 보고는 아직 추적되지 않은 새 파일이라 위 stat에 나오지 않는다(`git status --short`: `?? manage-us-stock-strategy/tests/test_regular_session_close_overnight.py`). 줄바꿈을 무시하지 않은 `git diff --stat`도 같은 33줄로, 파일 전체 줄바꿈 변경은 없다.

## 남은 위험

- 새 표기는 BE 한 종목 페이지 하나로만 측정했다. 다른 종목도 같은지는 병합 뒤 첫 daily 실행(06:15 KST)에서 확인된다.
- 날짜 차 2~4일은 실측이 없다(주말·휴장 전야 추정). 실측은 차 1일뿐이다.
- 키움이 또 표기를 바꾸면(예: 저녁 봉 시각을 다른 기준으로) 다시 `PAGE_ROW_TIME_INVALID`로 멈춘다(fail-closed).
- 정규장 밖 봉의 키가 두 표기에서 다르므로(옛 `…2530` 대 새 다음 날 `…0130`), 같은 야간 봉이 두 키로 남을 수 있다. 종가 계산은 정규장 봉만 쓰므로 영향 없음(새 테스트 6이 확인). 야간 봉을 읽는 다른 코드가 생기면 다시 봐야 한다.
- 진행 메모: 이 세션에서 여러 명령을 한 줄로 묶은 셸 호출 하나(`file`·`ls`로 줄바꿈·파일 확인)가 승인 창 없음으로 거부됐다. 같은 확인은 `git ls-files --eol`과 파일 검색 도구로 대신 했고, 실행되지 않은 작업은 없다.
