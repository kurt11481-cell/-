# dev-run busdt-fix — READY_TO_MERGE

- 시각(UTC): 2026-12-08T03:10:07Z → 2026-12-08T04:18:43Z
- 기준 커밋(base): `2a6367a95d2b56af630abe5e8513cb1944eb5e3d` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 0
- 테스트: 기준선 Ran 4753 · 실패 4 → 변경 후 Ran 4759 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `7ca92a744513d86b9eb8368605bb4711eb5e05bfd4f548af5d12302e175aee3a`
- Judge 파일 sha256: `276792ef5b4679e07996536b4af8703d6dc1527db16de073a253f582d6fb48e9`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 busdt-fix`

## 바뀐 파일

- `docs/claude/busdt-fix-report.md`
- `manage-us-stock-strategy/scripts/regular_session_close_history.py`
- `manage-us-stock-strategy/tests/test_regular_session_close_overnight.py`

## Judge 보고 원문 (1회차 PASS)

## 판정: 병합해도 됩니다 (PASS, class_ok true)

키움의 새 30분봉 시각 표기를 받아들이도록 고친 내용이 지시문대로 들어갔습니다. 옛 표기 페이지도 지금처럼 통과합니다. 대상 테스트 27개(기존 21개 + 새 6개)가 모두 통과했고, 전체 테스트의 실패 4건은 작업 전과 같아서 새로 생긴 실패는 없습니다(checks.json). 권한 표지 줄, 주문 경로, 정책·상태 파일 쓰기는 없습니다. 다음 단계는 사용자가 `.\tools\dev-merge.ps1 busdt-fix`(-ApproveAuthority 없이)를 실행하는 것입니다. 병합 뒤 첫 06:15 daily 실행에서 BE 말고 다른 종목도 같은 표기로 통과하는지 확인됩니다.

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | `regular_session_close_history.py:161-175`에 `_bus_dt_valid`가 새로 생겼습니다. 같은 날이면 통과하고, 아니면 8자리 날짜이면서 20~23시이고 날짜 차가 1~4일일 때만 통과합니다. 날짜 변환 오류는 예외 없이 False입니다. `:205`가 이 함수로 바뀌었고, 섞인 표기는 `:207-208`에서 표시해 `:220-221`에서 거부합니다. 상수는 `:69-73`, 설명 문장은 `:15-17`에 있습니다. 빈 껍데기, 하드코딩, TODO는 없습니다 |
| G2 범위 | PASS | `changed-files.txt:1-3`의 세 경로가 모두 허용 경로 안입니다. 스크립트 diff는 설명 문장·상수·함수·`parse_page` 검사만 바꿨고 다른 변경은 없습니다(`diff.patch:5-76`) |
| G3 주문·체결 추정 | PASS | 주문 경로 문자열 7종과 권한 표지 단어를 diff 전체에서 검색해 0건입니다. 키움 호출이나 가격으로 체결을 추정하는 코드도 없습니다 |
| G4 정책·상태 쓰기 / fail-closed | PASS | 새 코드는 파일을 쓰지 않습니다. 허용 범위 밖이면 `PAGE_ROW_TIME_INVALID`(`:205-206`), 표기가 섞이면 `PAGE_ROW_TIME_FORMAT_MIXED`(`:220-221`)로 실패합니다 |
| G5 비밀·계좌 | PASS | `.env`·토큰·계좌를 읽지 않습니다. 테스트는 임시 폴더에 페이지를 합성합니다(`test_regular_session_close_overnight.py:46-59`) |
| G6 단언 약화·새 동작 테스트 | PASS | 기존 테스트 파일은 고치지 않았고 skip이나 expectedFailure도 없습니다. 새 동작은 모두 테스트가 있습니다: 새 표기 통과와 4일 경계(`overnight.py:64-71`), 옛 표기(`:73-76`), 거부 사례 a~f(`:78-92`), 보조 함수가 예외를 내지 않음(`:94-98`), 섞임 거부(`:100-106`), 종가 불변(`:108-133`). 다른 파일의 테스트가 섞여 돌지 않게 `load_tests`를 뒀습니다(`:136-138`). `new_failures`는 빈 배열이고 `EXPECTED_FAILURES_INCREASED`도 없습니다(`checks.json:100`) |
| G7 class | PASS | 주문 단계·예산·상한·대조 불변식·정지 스위치와 quantity_authority 줄에 변경이 없습니다(`checks.json:77-78` class general, class_reasons 없음) |
| G8-1 diff 범위·금지 변경 | PASS | 위 G2·G3·G4와 같습니다 |
| G8-2 다음 날 허용 범위 | PASS | `:170`은 20~23시만, `:175`는 날짜 차 1~4일만 허용합니다. 24~27시와 00~19시는 `:164`(같은 날)로만 통과합니다. 테스트 (a)·(d)(`overnight.py:81,84`)가 이를 확인합니다 |
| G8-3 섞인 표기 거부 | PASS | `:220-221`, 테스트 `overnight.py:100-106` |
| G8-4 옛 표기 결과 동일 | PASS | 기존 파일의 테스트 21개(test_ 함수 21개를 직접 셌습니다)가 이번 실행 27개에 포함돼 통과했습니다(`checks.json:105-113`) |
| G8-5 섞어 build해도 종가 동일 | PASS | `overnight.py:108-133`: 옛 페이지만 / 둘 다 / 새 페이지만으로 만든 결과가 모두 같은 (session_date, close, bar_cntr_tm)이고 충돌도 없습니다 |
| G8-6 대상 테스트 통과 | PASS | `checks.json:105-113`: ran 27, 실패 0 |
| G8-7 / G9 연결표 | PASS | `register_auto_core_task.ps1:25`(06:15 daily), `:86`(화~토), 기준 커밋 `regular_session_close_history.py:58`(TIME_LABEL)·`:177-179`(시각 검사, diff 기준), `auto_core.py:22`(격리 설명), `:158`(격리 사유), `:337-345`(build_history → `CLOSE_HISTORY_FAILED`), `:648-655`(isolated), `auto_core_decide.py:470`(`T1_NOT_OK`), `auto-core-alert.txt:37`(알림 ②). 모두 직접 열어 표의 내용과 맞는 것을 확인했습니다 |

병합을 막지 않는 작은 점이 두 가지 있습니다.
- 보고서는 설명 문장 위치를 14~17행이라고 적었지만, 실제로 추가된 줄은 15~17행입니다.
- 지시문에 적힌 연결표 줄 번호는 변경 전 파일 기준입니다. 새 파일에서는 TIME_LABEL이 62행, 시각 검사가 204~206행으로 옮겨졌습니다.

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/regular_session_close_history.py:161-175,205,207-208,220-221"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/busdt-fix/changed-files.txt:1-3"}, {"id": "G3", "result": "PASS", "evidence": "workspace/outputs/dev-runs/busdt-fix/diff.patch:1-292 (order-path and authority-marker grep 0 hits)"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/regular_session_close_history.py:205-206,220-221"}, {"id": "G5", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_regular_session_close_overnight.py:46-59"}, {"id": "G6", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_regular_session_close_overnight.py:64-138; workspace/outputs/dev-runs/busdt-fix/checks.json:100"}, {"id": "G7", "result": "PASS", "evidence": "workspace/outputs/dev-runs/busdt-fix/checks.json:77-78"}, {"id": "G8", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/regular_session_close_history.py:164,170,175,220-221; manage-us-stock-strategy/tests/test_regular_session_close_overnight.py:78-133; workspace/outputs/dev-runs/busdt-fix/checks.json:105-113"}, {"id": "G9", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/register_auto_core_task.ps1:25,86; manage-us-stock-strategy/scripts/auto_core.py:22,158,337-345,648-655; manage-us-stock-strategy/scripts/auto_core_decide.py:470; docs/claude/scheduled-prompts/auto-core-alert.txt:37; diff.patch:16,52-63"}], "min_fixes": []}
```

VERDICT: PASS

## 병합

- 병합 시각(UTC): 2026-12-08T04:23:02Z
- 병합 커밋: `d5cbe6cab4458c7a0093553ffd03d8d34b90bbe2` · 방식: ff

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/busdt-fix/ 의 원본 기록입니다.)
