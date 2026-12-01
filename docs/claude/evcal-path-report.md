---
id: evcal-path-report
title: "evcal-path Builder 보고 — event_calendar.py가 python -I에서도 장 일정표를 불러오게"
date: 2026-12-01
prompt: docs/claude/evcal-path-builder-prompt.md
class: general
---

## (a) 바꾼 줄

### manage-us-stock-strategy/scripts/event_calendar.py (CRLF·ASCII 유지)
- 326~330행 (새로 넣음): 도우미 `_script_dir_on_path() -> None`
  - 전: 없음
  - 후: `folder = str(Path(__file__).resolve().parent)`; `if folder not in sys.path: sys.path.insert(0, folder)`
- 334행 (`_default_session_loader` 안, 늦은 불러오기 바로 앞에 1줄 넣음)
  - 전: 333행 `def _default_session_loader(...)` 다음 줄이 곧바로 `from run_portfolio_exposure_review import load_session_calendar`
  - 후: 334행 `_script_dir_on_path()` → 335행 `from run_portfolio_exposure_review import load_session_calendar`
- 그 밖은 바꾸지 않았다. 모듈 최상위에 sys.path 조작 없음. `main`의 loader 호출·실패 처리(이전 410~418행 → 이제 418~426행; 내용 같음, 줄 번호만 +8),
  출력 JSON 모양·status 값·문구·종료 코드는 그대로다. 시험이 `session_loader`를 넘기면 도우미는 불리지 않는다.

### manage-us-stock-strategy/tests/test_event_calendar.py (CRLF 유지)
- 342~400행: 새 시험 클래스 `ScriptDirOnPathTests` 하나만 추가(파일 끝 `if __name__` 앞). 기존 시험·불러오기 줄은 그대로.
  - `test_helper_puts_the_script_folder_first_once` — (가) 스크립트 폴더를 뺀 sys.path 사본에서 도우미를 부르면 sys.path[0]이 스크립트 폴더, 두 번 불러도 1개, 나머지 순서 그대로.
  - `test_helper_runs_right_before_the_lazy_import_and_never_at_module_level` — (나) ast: `_default_session_loader` 안 도우미 호출 줄 < `run_portfolio_exposure_review` ImportFrom 줄(각 1개), 모듈 최상위 문장에 `sys.path` 없음, `sys.path`를 만지는 함수는 `_script_dir_on_path` 하나뿐.
  - `test_an_injected_session_loader_leaves_sys_path_alone` — (다) `ec.main([...], session_loader=lambda now: CAL)`가 sys.path(스크립트 폴더를 뺀 사본)를 바꾸지 않음, 종료 코드 0.
  - sys.path는 `unittest.mock.patch.object(sys, "path", ...)`로만 바꾸고 끝나면 되돌린다(`mock`은 새 클래스 안에서 불러옴 — 모듈 불러오기 줄 변경 없음). 진짜 `_default_session_loader`·`load_session_calendar`·하위 프로세스는 부르지 않는다. 임시 폴더만 쓴다.

## (b) 시험 결과

명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_event_calendar*.py"`

```
----------------------------------------------------------------------
Ran 21 tests in 0.168s

OK
```

기존 HygieneTests(ASCII·파일 쓰기 없음·auto_core 불러오기 없음) 통과. 전체 시험은 돌리지 않았다(지시문).

`git diff --stat` (보고서는 새 파일이라 미추적):

```
 manage-us-stock-strategy/scripts/event_calendar.py |  8 +++
 .../tests/test_event_calendar.py                   | 60 ++++++++++++++++++++++
 2 files changed, 68 insertions(+)
```

## (c) 병합 뒤

- 예약 지시문(docs/claude/scheduled-prompts/event-pre-open-calendar.txt)은 바꾸지 않는다.
- 다음 개장 전 점검(평일 09:20 ET)부터 실행 세션이 `-I`를 붙여도 0-1단계가 장 일정표를 읽는다.
- 첫 확인 = 병합 뒤 첫 개장일의 `workspace/outputs/pre-open/<날짜>-events.md` '## 오늘 주문표의 이벤트 노출' 줄에 SESSION_CALENDAR_UNAVAILABLE이 없음.

## (d) 확인 필요

- 실행 세션이 `-I`를 다시 붙여도 다른 이유(권한 스냅숏 불러오기 실패 등)로 UNAVAILABLE이 나면 `reason` 글자로 구분된다
  (`load_session_calendar`의 `SESSION_CALENDAR_UNAVAILABLE:<실패>` 등). 이번 고침 범위 밖.
- 이번 Builder는 실제 `python -I` 실행으로 확인하지 않았다(지시문 2: 하위 프로세스·실제 저장소 자료 실행 금지). 실제 확인은 (c)의 첫 개장일 기록으로 한다.

## 연결표

지시문의 연결표와 같다(새 산출 없음, 화면 출력만). 이번 고침은 ③ 예약 0-1단계 기록 줄의 끊김 원인 하나(`-I` 실행의 ModuleNotFoundError)를 없앤다.
