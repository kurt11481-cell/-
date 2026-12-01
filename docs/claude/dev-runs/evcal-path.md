# dev-run evcal-path — READY_TO_MERGE

- 시각(UTC): 2026-11-30T23:15:18Z → 2026-11-30T23:41:47Z
- 기준 커밋(base): `4e3bdc1b1a9fd71cfefa062af6069a988923cebc` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 0
- 테스트: 기준선 Ran 4022 · 실패 4 → 변경 후 Ran 4025 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `6b45bf966fdc6bbf0a123d4553de5a7434bc38c2d76ad56be7d0f85c4b3b5ed4`
- Judge 파일 sha256: `dce63137d3a5ce638ec087361271938e64dfcec8021f53bd9f6c96b73f291b10`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 evcal-path`

## 바뀐 파일

- `docs/claude/evcal-path-report.md`
- `manage-us-stock-strategy/scripts/event_calendar.py`
- `manage-us-stock-strategy/tests/test_event_calendar.py`

## Judge 보고 원문 (1회차 PASS)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | 도우미 `_script_dir_on_path`(`manage-us-stock-strategy/scripts/event_calendar.py:326-330`)가 스크립트 폴더를 sys.path에 한 번만 넣습니다. 그 호출(`event_calendar.py:334`)은 늦은 불러오기(`event_calendar.py:335`) 바로 앞에 있습니다. 불러올 모듈과 그 모듈의 형제 불러오기는 모두 같은 scripts 폴더에 있습니다(`run_portfolio_exposure_review.py:29-44`). 하드코딩이나 남은 TODO는 없습니다. |
| G2 범위 | PASS | 바뀐 파일은 허용된 3개뿐입니다(`workspace/outputs/dev-runs/evcal-path/changed-files.txt:1-3`, 허용 목록 `task-prompt.md:58`). 스크립트는 도우미 1개와 호출 1줄만 바뀌었습니다(`diff.patch:9-17`). 시험은 새 클래스 하나만 `if __name__` 앞에 추가했습니다(`diff.patch:29-87`). |
| G3 주문·체결 추정 | PASS | 주문 경로, 키움 호출, 가격으로 체결을 추정하는 코드가 diff에 없습니다(`diff.patch:1-90`). |
| G4 정책·상태 쓰기·fail-closed | PASS | 새로 바꾸는 것은 프로세스 안의 sys.path뿐이고 파일 쓰기는 없습니다(`event_calendar.py:326-330`). 불러오기가 실패하면 지금처럼 예외를 잡아 SESSION_CALENDAR_UNAVAILABLE과 reason을 남깁니다(`event_calendar.py:419-426`, `event_calendar.py:376-380`). |
| G5 비밀 | PASS | .env, 토큰, 계좌 식별자를 읽거나 출력하는 코드가 없습니다(`diff.patch:1-90`). 보고서에도 URL이나 수량이 없습니다(`diff.patch:96-159`). |
| G6 시험 | PASS | 기존 시험은 그대로입니다(diff는 추가만 함, `diff.patch:25-28`). 새 동작 3가지는 각각 시험이 있습니다: (가) `test_event_calendar.py:354-363`, (나) `test_event_calendar.py:365-386`, (다) `test_event_calendar.py:388-399`. skip이나 expectedFailure는 없습니다. 새 실패는 0건입니다(`checks.json:85`). 대상 시험 21개는 OK입니다(`checks.json:90-96`). |
| G7 class | PASS | 주문 단계, 예산·상한, 대조 불변 조건, quantity_authority 중 바뀐 것이 없습니다. class는 general이고 class_reasons는 빈 목록입니다(`checks.json:61-62`). |
| G8 Judge 확인 항목 1 | PASS | 허용 파일 3개, 도우미 1개와 호출 1줄입니다(`event_calendar.py:326-334`). 모듈 최상위에는 sys.path 조작이 없습니다(`event_calendar.py:24-55`, ast 검사 `test_event_calendar.py:381-386`). ASCII는 HygieneTests가 확인합니다(`test_event_calendar.py:329-332`). |
| G8 Judge 확인 항목 2 | PASS | 출력 모양, status 값, 종료 코드, 실패 처리는 줄 번호만 8줄 밀렸고 내용은 같습니다(`event_calendar.py:417-431`). diff에서 바뀐 부분은 이것뿐입니다(`diff.patch:5-20`). |
| G8 Judge 확인 항목 3 | PASS | 진짜 일정표 불러오기나 하위 프로세스를 쓰지 않습니다. (다)는 session_loader를 주입하고(`test_event_calendar.py:396-397`), (나)는 소스만 파싱합니다(`test_event_calendar.py:366`). sys.path는 `mock.patch.object`로 바꾸고 끝나면 되돌립니다(`test_event_calendar.py:349-352`, `test_event_calendar.py:363`). |
| G8 Judge 확인 항목 4 | PASS | 새 실패는 0건입니다(`checks.json:85`). 시험 수는 기준선 4022에서 4025로 늘었고, 실패 4건은 기준선의 4건과 같은 것입니다(`checks.json:4-6`, `checks.json:70-80`). 보고서 (a)~(d)가 모두 있습니다(`diff.patch:105`, `diff.patch:124`, `diff.patch:145`, `diff.patch:151`). |
| G9 연결표 | PASS | 연결표 절이 있습니다(`task-prompt.md:45-49`). ②는 `event-pre-open-calendar.txt:10`을 가리키고, 그 줄은 0-1단계 event_calendar.py 실행이라 맞습니다. ③은 같은 파일 10행과 24행을 가리키고, 10행은 결과를 '오늘 주문표의 이벤트 노출' 절에 옮기라는 지시, 24행은 기록 형식이라 맞습니다(절 머리는 40행). ⑤는 24행을 가리키고, 그 줄에 주간 팀장회의가 '## 확인 필요' 줄 수를 센다고 적혀 있어 맞습니다. 이번 diff는 새 산출을 만들지 않습니다. |

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/event_calendar.py:326-335; manage-us-stock-strategy/scripts/run_portfolio_exposure_review.py:29-44"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/evcal-path/changed-files.txt:1-3; workspace/outputs/dev-runs/evcal-path/task-prompt.md:58; workspace/outputs/dev-runs/evcal-path/diff.patch:9-17"}, {"id": "G3", "result": "PASS", "evidence": "workspace/outputs/dev-runs/evcal-path/diff.patch:1-90"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/event_calendar.py:326-330; manage-us-stock-strategy/scripts/event_calendar.py:419-426"}, {"id": "G5", "result": "PASS", "evidence": "workspace/outputs/dev-runs/evcal-path/diff.patch:1-159"}, {"id": "G6", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_event_calendar.py:342-399; workspace/outputs/dev-runs/evcal-path/checks.json:85-96"}, {"id": "G7", "result": "PASS", "evidence": "workspace/outputs/dev-runs/evcal-path/checks.json:61-62"}, {"id": "G8", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/event_calendar.py:326-334; manage-us-stock-strategy/scripts/event_calendar.py:417-431; manage-us-stock-strategy/tests/test_event_calendar.py:349-399; workspace/outputs/dev-runs/evcal-path/checks.json:85; workspace/outputs/dev-runs/evcal-path/diff.patch:105-159"}, {"id": "G9", "result": "PASS", "evidence": "workspace/outputs/dev-runs/evcal-path/task-prompt.md:45-49; docs/claude/scheduled-prompts/event-pre-open-calendar.txt:10; docs/claude/scheduled-prompts/event-pre-open-calendar.txt:24; docs/claude/scheduled-prompts/event-pre-open-calendar.txt:40"}], "min_fixes": []}
```

판정에 영향은 없지만 두 가지를 알립니다.
- 지시문 `source`가 근거로 든 운영 기록 `workspace/outputs/pre-open/2026-11-30-events.md`는 이 worktree에 없습니다. 본 저장소 쪽 파일을 읽으려 했지만, 이 세션에는 승인할 화면이 없어서 작업 폴더 밖 읽기가 자동으로 막혔습니다. 원인 설명이 맞는지는 실제 기록과 대조하지 못했습니다. 이번 판정은 코드, 시험, checks.json만으로 했습니다.
- 보고서 (a)의 "전: 333행"은 고친 뒤의 줄 번호입니다. 고치기 전에는 326행이었습니다. 표기만 헷갈릴 뿐 고칠 대상은 아닙니다.

VERDICT: PASS

## 병합

- 병합 시각(UTC): 2026-12-01T00:17:21Z
- 병합 커밋: `0942b3e24a7971120488f8f6e7c376c45e0977a3` · 방식: ff

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/evcal-path/ 의 원본 기록입니다.)
