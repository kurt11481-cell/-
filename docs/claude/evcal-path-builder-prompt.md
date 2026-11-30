---
id: evcal-path-builder-prompt
title: "개장 전 점검 0-1 '주문표 이벤트 노출'이 python -I 실행에서도 장 일정표를 읽게 — event_calendar.py가 자기 폴더를 경로에 넣고 불러오기 — evcal-path"
date: 2026-12-01
class: "general(표시 전용 도구 1개의 불러오기 경로와 그 시험, 코어·정책·주문 경로와 무관). 개발 큐 general: Builder → Judge → READY_TO_MERGE면 dev-merge"
source: "사장 지시 2026-12-01 08:06 KST '권장안 진행해줘'(사장실 스레드 '개장 전 일정표 경고 점검'). 원인: 개장 전 이벤트 점검 v1.3(예약 trig_015WVdwRscJ2tQqjPputAxsU) 11/30 09:20 ET 실행이 0-1단계를 지시문(docs/claude/scheduled-prompts/event-pre-open-calendar.txt 10행, -I 없음)과 달리 `python3 -I manage-us-stock-strategy/scripts/event_calendar.py ...`로 돌림(실행 기록 2026-11-30 14:20:44 UTC). -I는 스크립트 폴더를 sys.path에 넣지 않아 event_calendar.py:327의 늦은 `from run_portfolio_exposure_review import load_session_calendar`가 ModuleNotFoundError → 411~414행(412 호출·413 except)이 잡아 status SESSION_CALENDAR_UNAVAILABLE. 기록 workspace/outputs/pre-open/2026-11-30-events.md 18·36행(11/19도 같은 문구, 실행 기록 원문 미확인). 주문표 0건이라 실제 영향 없음"
authority: "권한 표지 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드·예약 지시문 쓰기 없음 · 비밀 파일 읽지 않음"
---

## 목표
- `event_calendar.py`를 `python3 -I`로 돌려도(스크립트 폴더가 sys.path에 없어도) 진짜 장 일정표 불러오기(`_default_session_loader`)가 같은 폴더의 `run_portfolio_exposure_review`를 찾게 한다.
- 방법은 저장소에 이미 있는 관례(`llm_pilot_srccheck.py:36` 등 `sys.path.insert(0, str(Path(__file__).resolve().parent))`)를 따르되, **모듈 맨 위가 아니라 늦은 불러오기 바로 앞에서만** 한다(시험이 `session_loader`를 넘길 때는 경로를 건드리지 않게).
- 출력 JSON 모양·status 값·문구·종료 코드는 바꾸지 않는다. 진짜 불러오기가 다른 이유로 실패하면 지금처럼 SESSION_CALENDAR_UNAVAILABLE(+reason)로 남는다.

## 바꿀 파일 (이 3개만)
- manage-us-stock-strategy/scripts/event_calendar.py — 작은 도우미 함수 1개 추가(예: `_script_dir_on_path() -> None`: `Path(__file__).resolve().parent`를 문자열로, sys.path에 없을 때만 0번에 넣음)와 `_default_session_loader`(326~330행) 안에서 불러오기 바로 앞에 그 호출 1줄. 그 밖은 바꾸지 않는다. 파일은 ASCII 그대로.
- manage-us-stock-strategy/tests/test_event_calendar.py — 파일 끝 `if __name__` 앞에 **새 시험 클래스 하나만** 추가. 기존 시험은 건드리지 않는다.
- docs/claude/evcal-path-report.md (새 파일, LF, 보고)

## 먼저 읽을 것 (고치지 않는다)
- `event_calendar.py` 1~40행(문서·불러오기), 326~331행(`_default_session_loader`), 393~420행(`main`의 loader 호출·실패 처리).
- `run_portfolio_exposure_review.py` 447~470행(`load_session_calendar` — 실행하지 않는다).
- `test_event_calendar.py` 20~25행(시험의 sys.path 넣기), 260~343행(main 시험·HygieneTests).

## 지켜야 할 것
1. 허용 파일 3개 밖은 손대지 않는다. 모듈 맨 위(불러오기 줄)에 sys.path 조작을 넣지 않는다.
2. 시험에서 진짜 `_default_session_loader`·`load_session_calendar`를 부르지 않는다(운영 일정표·권한 스냅숏을 읽게 됨). 스크립트를 실제 저장소 자료에 대고 돌리지 않는다. 하위 프로세스(subprocess)·`python -c`·웹 접속·pip 설치 없음.
3. 시험은 sys.path·sys.modules를 바꿨으면 `try/finally`(또는 `unittest.mock.patch.object(sys, "path", ...)`)로 반드시 되돌린다.
4. 주문·키움·일지·원장·예약·정책·상태와 무관. git은 status·diff·log만. commit·push·병합 없음.
5. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 시험 (새 클래스 하나, 예: `ScriptDirOnPathTests`)
- (가) 스크립트 폴더를 뺀 sys.path 사본으로 바꿔 둔 상태에서 도우미를 부르면 sys.path[0]이 스크립트 폴더가 된다. 두 번 불러도 한 번만 들어간다(중복 없음).
- (나) 소스 계약(ast): `_default_session_loader` 본문에서 도우미 호출이 `run_portfolio_exposure_review` ImportFrom보다 앞 줄에 있다. 모듈 최상위 문장에는 `sys.path` 조작이 없다.
- (다) `session_loader`를 넘기는 기존 경로(`ec.main([...], session_loader=lambda now: CAL)`)는 sys.path를 바꾸지 않는다(호출 전후 sys.path 같음).
- 기존 HygieneTests(ASCII·파일 쓰기 없음·auto_core 불러오기 없음)는 그대로 통과해야 한다.
- Builder 시험 명령(이 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_event_calendar*.py"`. 전체 시험은 돌리지 않는다.

## 보고 docs/claude/evcal-path-report.md
- (a) 바꾼 줄(파일:행, 전·후)·추가 시험 이름 · (b) 시험 결과 마지막 3줄 · `git diff --stat`
- (c) 병합 뒤: 예약 지시문은 바꾸지 않는다. 다음 개장 전 점검(09:20 ET)부터 -I가 붙어도 0-1이 일정표를 읽는다. 첫 확인 = 병합 뒤 첫 개장일의 `workspace/outputs/pre-open/<날짜>-events.md` '## 오늘 주문표의 이벤트 노출' 줄에 SESSION_CALENDAR_UNAVAILABLE이 없음.
- (d) 확인 필요: 실행 세션이 -I를 다시 붙여도 다른 이유(권한 스냅숏 불러오기 실패 등)로 UNAVAILABLE이 나면 reason 글자로 구분된다(이번 고침 범위 밖).
- 수량·금액·URL·권한 표지 문자열을 적지 않는다.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| event_calendar.py 출력 JSON(파일 없음, 화면 출력만 — 새 산출 없음) | 예약 '개장 전 이벤트 점검(일정표) v1.3' 0-1단계, 평일 09:20 ET(`docs/claude/scheduled-prompts/event-pre-open-calendar.txt:10`) | 같은 예약이 status·tickets[].line·session.line_buy를 기록 '## 오늘 주문표의 이벤트 노출' 절에 옮김(`event-pre-open-calendar.txt:10`, 기록 형식 같은 파일 24행 7)) | 표시만 — 사장이 주문표 입력 전 이벤트 떠안음/피함을 봄. 판정·주문 입력 아님(`event_calendar.py:9-10` 'nothing here is a gate') | status가 OK가 아니면 기록 '## 확인 필요'에 줄이 생기고 주간 팀장회의가 그 줄 수를 셈(`event-pre-open-calendar.txt:24` 7) 형식 설명), 사장 첫 답의 어제 알림 요약이 읽음(프로젝트 지침 6절 ①) | 연결(기존과 같음 — 이번 고침은 끊김 원인 하나를 없앰) |

## Judge 확인 항목
1. diff가 허용 파일 3개뿐이고, 스크립트는 도우미 1개와 `_default_session_loader` 안 호출 1줄만 바뀌었다. 모듈 최상위에 sys.path 조작이 없다. 파일이 ASCII다.
2. 출력 모양·status 값·종료 코드·실패 처리(410~418행)가 바뀌지 않았다.
3. 새 시험이 진짜 일정표 불러오기·하위 프로세스를 쓰지 않고, sys.path를 되돌린다.
4. 새 실패 0. 보고서 (a)~(d) 있음.

```dev-run
{"task_id": "evcal-path", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 40, "builder_timeout_min": 25, "allowed_paths": ["manage-us-stock-strategy/scripts/event_calendar.py", "manage-us-stock-strategy/tests/test_event_calendar.py", "docs/claude/evcal-path-report.md"], "target_tests": ["test_event_calendar*.py"], "commit_message": "fix(event-calendar): put the script folder on sys.path right before the lazy session-calendar import so python -I runs still load it (evcal-path)"}
```
