---
id: busdt-fix-builder-prompt
title: 30분봉 페이지 검사 — 키움 새 시각 표기(저녁 8시 이후 봉은 다음 영업일 bus_dt)를 받아들이고, 옛 표기(24~27시)도 그대로 받는다
date: 2026-12-08
class: 일반 변경(dev-run class general). regular_session_close_history.py는 tools/dev_pipeline/authority-paths.txt 목록 밖. 권한·한도·주문 단계·대조 불변식·킬 스위치 불변
source: 사장실 스레드 '코어 BE 30분봉 실패 원인 확인'(2026-12-08 07:5x KST 읽기 조사)
authority: 권한 표지 4종 줄 변경 없음 · 주문 경로 없음 · 정책·상태 파일 쓰기 없음 · 키움 호출 없음 · 스키마 변경 없음
approval: 사장 직접 입력 "고쳐" 2026-12-08 08:42 KST(사장실 스레드, 바로 앞 제안 = 검사 규칙을 새 방식에 맞게 고치기)
weekly_user_touch: 1 (병합 1번: .\tools\dev-merge.ps1 busdt-fix — -ApproveAuthority 없음. 다른 dev-run이 돌고 있으면(_lock) 병합하지 않는다)
---

```dev-run
{"task_id": "busdt-fix", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 60, "builder_timeout_min": 40, "allowed_paths": ["manage-us-stock-strategy/scripts/regular_session_close_history.py", "manage-us-stock-strategy/tests/test_regular_session_close_overnight.py", "docs/claude/busdt-fix-report.md"], "target_tests": ["test_regular_session_close*.py"], "commit_message": "fix(close-history): accept Kiwoom 30m pages that label bars from 20:00 ET with the next business date (new format from 2026-12-08) while still accepting the old 24-27h labels"}
```

## 목표

2026-12-08 06:15 KST 자동 코어 daily가 FAIL로 끝났다. 사유는 `CLOSE_HISTORY_FAILED:BE:PAGE_ROW_TIME_INVALID:be_30m_20261208_p3.json:33`이다(`workspace/outputs/auto-core/logs/auto-core-daily-20261207T211500Z.log` 2행). 07:45 decide는 HOLD `T1_NOT_OK`, 주문표 0건이었다(`auto-core-decide-20261207T224501Z.log` 2행, `auto_core_decide.py` 470행).

원인은 키움 30분봉(usa06011) 시각 표기가 12/5 수집과 12/8 수집 사이에 바뀐 것이다. 코드는 바뀌지 않았다(검사 줄은 770c6fc 2026-10-02부터 그대로).

- 옛 표기(12/5까지 받은 페이지 19종목 모두): 시각 04:00~27:30. 자정을 넘는 야간 봉도 시작 날짜에 24~27시로 붙이고, `bus_dt`는 언제나 `cntr_tm` 앞 8자리와 같다.
- 새 표기(`pages/BE/be_30m_20261208_p3.json`, 300줄): 시각은 실제 달력 날짜와 00:00~23:30이다. 미국 동부 20:00~23:30에 시작하는 봉은 `bus_dt`가 다음 영업일이다(예: 33행 `cntr_tm 20261206233000`, `bus_dt 20261207`). 그 밖의 시각(00:00~19:30)은 `bus_dt`가 `cntr_tm` 날짜와 같다. 이 파일에서 시각별로 센 값: 20시 11줄·21~23시 각 14줄은 날짜 차 1일, 00~03시 각 14줄과 나머지 191줄은 날짜 차 0일. 날짜 차 2일 이상은 이 파일에 없다.
- 정규장 봉(09:30~15:30 시작)은 두 표기에서 `cntr_tm`이 같다. 종가 정의(15:30 봉 종가)와 값은 영향이 없다.

`regular_session_close_history.py` 178행이 `row["bus_dt"] != stamp[:8]`이면 실패시키므로, 새 표기 페이지는 모두 거부된다. 키움이 되돌리지 않으면 매일 모든 종목이 같은 곳에서 실패한다.

고칠 것: `parse_page`의 시각 검사가 새 표기도 받아들이게 한다. 옛 표기 페이지(이미 저장된 수백 개)는 지금처럼 통과해야 한다.

바꾸지 않는 것: 종가 정의, `final_bar_label`, `build_history`의 확정 봉 규칙과 충돌 검사, 스키마, `TIME_LABEL`·`STAMP` 정규식, 다른 모든 검사(키 순서·가격·조정 필드·순서), `auto_core*.py`(권한 경로), `collect_30m.ps1`(권한 경로).

## 바꿀 것 — `manage-us-stock-strategy/scripts/regular_session_close_history.py`만

1. 모듈 상수를 더한다: `NEXT_DAY_LABEL_FIRST_HOUR = 20`, `NEXT_DAY_LABEL_MAX_GAP_DAYS = 4`. 주석(ASCII)에 근거를 적는다: 2026-12-08 수집부터 키움이 20:00 ET 이후 시작 봉에 다음 영업일 bus_dt를 붙임(BE 페이지 측정), 4일 = 주말과 하루 휴장 여유.
2. 새 함수 `_bus_dt_valid(stamp: str, bus_dt: str) -> bool`:
   - `bus_dt == stamp[:8]`이면 True(옛 표기와 새 표기의 같은 날 줄).
   - 그렇지 않으면, 다음을 모두 만족할 때만 True: `bus_dt`가 8자리 숫자이고 유효한 날짜, 시각 두 자리(`stamp[8:10]`)가 20~23, `1 <= (bus_dt 날짜 - stamp 날짜).days <= NEXT_DAY_LABEL_MAX_GAP_DAYS`.
   - 날짜 변환 오류는 False(예외를 밖으로 내지 않는다).
   - 시각 24~27(옛 표기)은 `bus_dt == stamp[:8]`일 때만 True. 새 규칙의 다음 날 허용을 받지 않는다.
3. 178행 조건의 `row["bus_dt"] != stamp[:8]`를 `not _bus_dt_valid(stamp, row["bus_dt"])`로 바꾼다. 같은 줄의 `STAMP`·`TIME_LABEL` 검사와 오류 코드 `PAGE_ROW_TIME_INVALID:{name}:{index}`는 그대로다.
4. 한 페이지 안에서 두 표기를 섞지 않는다: 시각 24~27인 줄과 `bus_dt != stamp[:8]`인 줄이 같은 페이지에 함께 있으면 `CloseHistoryError(f"PAGE_ROW_TIME_FORMAT_MIXED:{name}")`. 줄 단위 검사가 모두 끝난 뒤 한 번 본다.
5. 모듈 docstring에 한 문장(ASCII): 페이지 시각 표기 두 가지(옛 24~27시, 2026-12-08부터 20:00 ET 이후 다음 영업일 bus_dt)를 모두 받되 한 페이지 안에서 섞이면 거부.

그 밖은 바꾸지 않는다. `parse_page`의 반환값 필드를 늘리지 않는다.

## 새 테스트 — `manage-us-stock-strategy/tests/test_regular_session_close_overnight.py`

- 기존 `test_regular_session_close_history.py`의 `row`·`page`·`CALENDAR` 등 도우미가 필요하면 import해서 쓴다. 기존 테스트 파일은 고치지 않는다. 그 파일의 TestCase 클래스를 import하면(상속 여부와 무관, unittest는 import한 클래스도 모은다) `load_tests`로 이 파일의 테스트만 돌게 한다.
- 기존 `row()`는 `bus_dt`를 `stamp[:8]`로 고정한다(`test_regular_session_close_history.py` 33~35행). 새 표기 줄은 `page()`로 만든 뒤 해당 줄의 `bus_dt`만 덮어쓴다.
- 키움·네트워크·`workspace/outputs` 실물 파일을 읽지 않는다. 페이지는 임시 폴더에 합성한다.

1. 새 표기 페이지 통과: 최신 줄부터 `20261207160000`(bus 1207), `20261207153000`(1207), …, `20261207000000`(1207), `20261206233000`(1207), `20261206200000`(1207), `20261204193000`(1204) 같은 줄들. `parse_page`가 오류 없이 돌고 row_count가 맞다. 경계: 20:00 줄의 bus_dt가 4일 뒤인 페이지도 통과한다.
2. 옛 표기 페이지 통과: `20261124273000`(bus 1124)처럼 24~27시 줄이 있는 페이지가 지금처럼 통과한다.
3. 거부 사례(각각 `PAGE_ROW_TIME_INVALID`): (a) 19:30 줄의 bus_dt가 다음 날, (b) 20:00 줄의 bus_dt가 같은 날보다 앞(전날), (c) 20:00 줄의 bus_dt가 5일 뒤, (d) 26:00 줄의 bus_dt가 다음 날, (e) 20:00 줄의 bus_dt가 `20261332` 같은 없는 날짜 — ValueError가 아니라 `CloseHistoryError` `PAGE_ROW_TIME_INVALID`, (f) 기존 사례 `20260929151500`(시각 꼴 틀림)이 여전히 거부.
4. 섞임 거부: 24~27시 줄과 다음 날 bus_dt 줄이 한 페이지에 있으면 `PAGE_ROW_TIME_FORMAT_MIXED`.
5. 종가 불변: 같은 정규장 날짜들을 덮는 옛 표기 페이지 하나와 새 표기 페이지 하나(서로 다른 파일 이름·내용, 정규장 봉 종가 같음)로 `build_history`를 만들면, 옛 페이지만으로 만든 history와 세션별 `close`·`bar_cntr_tm`이 같고 `PAGE_ROWS_CONFLICT`가 나지 않는다. 옛 페이지에는 24~27시 줄(bus 같은 날)을, 새 페이지에는 20~23시 다음 날 bus_dt 줄과 00~03시 줄을 반드시 넣는다. `build_history`는 페이지의 최신 줄을 버리므로(214행 `rows[1:]`) 두 페이지 모두 마지막 세션 15:30 봉 위에 16:00 줄을 둔다. 달력은 기존 테스트가 쓰는 달력 fixture에서 덮이는 날짜를 고른다(2026-12 날짜가 fixture 달력에 없으면 그 달력에 있는 날짜로 같은 모양을 만든다).

테스트 명령은 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_regular_session_close*.py"` 글자 그대로만 쓴다. 앞에 환경 변수나 플래그를 붙이지 않는다. 전체 테스트는 돌리지 않는다(파이프라인이 돌린다). 보고에 sha256 같은 해시 값을 넣으려 하지 않는다.

## 지켜야 할 것 (어기면 Judge FAIL)

1. diff는 `regular_session_close_history.py`, 새 테스트 파일, 보고뿐이다. 기존 테스트 파일·fixture·스키마는 고치지 않는다. 기존 테스트가 실패하면 고치지 말고 BLOCKED로 보고한다.
2. 권한 표지 4종(주문 권한·수량 권한·실행 수량·킬 스위치) 글자가 들어간 줄을 만들거나 바꾸거나 지우지 않는다. 테스트 표식으로도 쓰지 않는다. 주문 경로 문자열(`/api/us/ordr`, `ust2000x`, `overseas orders`, `kiwoom_order`, `place_order`, `order_submit`, `kt1000x`)을 넣지 않는다.
3. 실행하지 않는다: 키움·kiwoomcli, `auto_core.py`, `run_auto_core.ps1`, `collect_30m.ps1`, `regular_session_close_history.py`의 build·verify 명령을 실물 workspace에 대해.
4. `regular_session_close_history.py`는 git i/lf · 작업 트리 CRLF다. 줄바꿈을 지키고, 보고에 `git diff --ignore-cr-at-eol --stat`을 싣는다. scripts/*.py는 ASCII 전용이다.
5. 검사를 느슨하게 하는 범위는 위 2의 조건뿐이다. `bus_dt`를 아예 안 보게 하거나, 시각과 관계없이 다음 날을 허용하지 않는다.

## 보고 `docs/claude/busdt-fix-report.md`

- 바꾼 줄(파일:줄), 새 테스트 목록과 각 테스트가 무엇을 되돌리면 실패하는지.
- 대상 테스트 결과(Ran 수, 실패 0)와 `git diff --ignore-cr-at-eol --stat`. 둘 다 직접 돌린 출력 그대로 싣는다. '예상'·'미실행' 문장을 쓰지 않는다.
- 남은 위험:
  - 새 표기는 BE 한 종목 페이지 하나로만 측정했다. 다른 종목도 같은지는 병합 뒤 첫 daily 실행(06:15 KST)에서 확인된다.
  - 날짜 차 2~4일은 실측이 없다(주말·휴장 전야 추정). 실측은 차 1일뿐이다.
  - 키움이 또 표기를 바꾸면(예: 저녁 봉 시각을 다른 기준으로) 다시 PAGE_ROW_TIME_INVALID로 멈춘다(fail-closed).
  - 정규장 밖 봉의 키가 두 표기에서 다르므로(옛 `…2530` 대 새 다음 날 `…0130`), 같은 야간 봉이 두 키로 남을 수 있다. 종가 계산은 정규장 봉만 쓰므로 영향 없음. 야간 봉을 읽는 다른 코드가 생기면 다시 봐야 한다.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 키움 30분봉 페이지 `workspace/outputs/regular-session-closes/pages/<종목>/*.json` | 예약 InvestmentV2-AutoCore 06:15 KST(`register_auto_core_task.ps1` 25행 시각, 86행 화~토) → `collect_30m.ps1` | `regular_session_close_history.py` 58행 TIME_LABEL(불변)·177~179행 `parse_page` 시각 검사(이번 변경) ← `auto_core.py` 337~345행 `update_history` | 새 표기 페이지가 통과 → 종가 기록 갱신 → T1 OK → 07:45 decide가 다시 판단(지금은 HOLD `T1_NOT_OK`, `auto_core_decide.py` 470행) | 검사에 다시 걸리면 T1 FAIL `CLOSE_HISTORY_FAILED:<종목>:PAGE_ROW_TIME_INVALID…` → 08:50 코어 결과 알림 ②(`docs/claude/scheduled-prompts/auto-core-alert.txt` 37행)로 사장 폰·사장실. 관심 전용 종목은 run FAIL 대신 격리되어 `result.steps.bars.isolated`에 남고(`auto_core.py` 158·648~655행), decide가 그 종목 매수를 막고 한 번 알린다(같은 파일 22행 docstring) | 연결 |
| 섞인 표기 페이지 | 같은 수집(키움이 한 응답 안에서 표기를 섞을 때만) | 새 `PAGE_ROW_TIME_FORMAT_MIXED` 검사 | 그 종목 T1 FAIL(fail-closed) | 위와 같은 알림 ② 37행 | 연결 |

## Judge 확인 항목

1. diff가 `regular_session_close_history.py`, 새 테스트 파일, 보고뿐이다. 기존 테스트·fixture·스키마·권한 표지 줄·주문 경로 변경이 없고, 키움 호출과 정책·상태 파일 변경도 없다.
2. 다음 날 bus_dt 허용이 시각 20~23과 날짜 차 1~4일에만 걸린다. 24~27시 줄·00~19시 줄은 같은 날만 허용된다.
3. 섞인 표기가 거부된다.
4. 옛 표기 페이지 결과가 지금과 같다(기존 `test_regular_session_close_history.py` 21개 테스트 통과).
5. 옛·새 표기를 섞어 build해도 정규장 종가가 같다(새 테스트 5).
6. 대상 테스트가 전부 통과한다.
7. G9: 연결표 ②③⑤의 원문 행 대조 — register_auto_core_task.ps1 25·86행, regular_session_close_history.py 58·177~179행, auto_core.py 22·158·337~345·648~655행, auto_core_decide.py 470행, auto-core-alert.txt 37행.
