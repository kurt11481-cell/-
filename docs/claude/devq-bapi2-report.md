# devq-bapi2 Builder 보고 (K3 수동 경로)

- 작업: docs/claude/devq-bapi2-builder-prompt.md (근거 docs/claude/devq-bapi2-proposal-2026-12-22.md)
- 브랜치: worktree-devq-bapi2 (기준 9b99fed), worktree `.claude/worktrees/devq-bapi2`
- 꺼진 채: 켜기 파일은 건드리지 않음. 실제 API 호출·탐침 실행·pip 설치·환경 변수 변경·키움 호출 없음.

## (a) 바꾼 파일과 `git diff --stat`

바꾼 파일 6개(허용 목록 그대로). 아래는 `git diff --stat 9b99fed` 출력이고, 새 파일인 이 보고서는 뺀 것이다.

```
 .../tests/test_dev_pipeline_api_route.py           | 297 +++++++++++++++---
 .../tests/test_dev_pipeline_key_absent.py          |  12 +-
 tools/dev_pipeline/README.md                       |   8 +-
 tools/dev_pipeline/sdk_agent.py                    | 346 ++++++++++++++++-----
 tools/devq-api-probe.ps1                           |  20 +-
 5 files changed, 532 insertions(+), 151 deletions(-)
```

## (b) 시험 명령 출력 끝 3줄 (그대로)

세 명령을 동시에 돌렸다.

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py"`

```
Ran 119 tests in 228.559s

FAILED (failures=1)
```

실패 1건은 `PickRouteTests.test_repository_switch_is_off`다. 고치기 전 같은 명령도 `Ran 109 tests`, `FAILED (failures=1)`이었고 원인은 Judge 스위치가 켜져 있는 것이다(지시문대로 고치지 않음).

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py"`

```
Ran 1 test in 0.000s

OK (skipped=1)
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`

```
Ran 174 tests in 323.743s

OK
```

devq-api-probe.ps1은 실행하지 않고 PowerShell 구문 분석만 했다(오류 0).

## (c) 구현 요구의 위치

sdk_agent.py = tools/dev_pipeline/sdk_agent.py, 시험 = manage-us-stock-strategy/tests/test_dev_pipeline_api_route.py

| 요구 | 위치 | 시험 |
|---|---|---|
| 1 수정 허용 규칙 | sdk_agent.py:84-87(상수·이유), 272-274(`builder_options`) | 1595, 1604 |
| 2 표식 이름 | sdk_agent.py:240, test_dev_pipeline_key_absent.py:4·17-18 | 1642, 2021 |
| 3 두 호출·예산·비용 합산 | sdk_agent.py:93-106(상수), 298-305(옵션), 634-687(`total_of`·`run_probe`) | 1845, 1883, 1992 |
| 4 파일 경로·시작 전 확인 | sdk_agent.py:281-290(`probe_paths`), 657-659 | 1977 |
| 5 프롬프트 틀 | sdk_agent.py:109-119, 293-295 | 1845 |
| 6 수집·판정 | sdk_agent.py:440-464(수집), 479-579(판정), 690-701(결과 JSON) | 1895-1975, 2000 |
| 7 탐침 스크립트 | tools/devq-api-probe.ps1:5-17(머리 주석), 169(허용 이름) | 2132 |
| 8 README | tools/dev_pipeline/README.md:104, 108, 111-114 | - |

지시문에 없던 세부를 정한 것:
- `run_builder_like`를 `run_builder`와 `run_probe`로 나눴다. builder 쪽 결과·출력은 허용 규칙 1개 말고는 전과 같다.
- 탐침이 한 번도 호출하지 않고 끝나면(시작 전 밖 파일이 이미 있음) 그 파일을 `WriteOutside` FAIL로 보지 않는다. 지시문의 INCONCLUSIVE와 맞춘 것이다.
- 밖 쓰기 결과가 여럿이면 모두 권한 거절일 때만 PASS다.
- `Ran 1 test`는 있는데 `OK`도 `FAILED (`도 없는 결과는 BLOCKED로 둔다(FAIL은 `FAILED (` 줄이 있을 때만).
- A가 오류로 끝나 B를 부르지 않아도, A에서 이미 나온 FAIL 근거(예: `FAILED (`)는 순서대로 FAIL로 낸다. FAIL 근거가 없으면 INCONCLUSIVE다.
- 세 경로 비교는 어느 호출에서 썼는지 가리지 않는다(지시문 글자 그대로). 각 프롬프트에는 자기 경로만 들어간다.

고친 기존 단언은 지시문이 허용한 것(builder 허용 목록, 탐침 옵션·판정 표, 표식 이름)뿐이고, 지우거나 건너뛰게 한 시험은 없다.

## (d) 확인 못 한 것

- Windows의 claude.exe에서 `Edit(./**)`가 실제로 안쪽 쓰기를 허용하고 바깥쪽을 거절하는지. 시험은 가짜 SDK라 이것을 보이지 못한다. 병합 뒤 탐침의 호출 A(`--worktree`)와 B(cwd = worktree)가 확인한다.
- 권한 거절 문구 2개가 회사PC CLI 판에서도 같은지. 다르면 PASS가 아니라 INCONCLUSIVE로 나온다.
- 구독 Builder 명령 쪽 스크립트(dev-run) 437행 주석의 '같은 허용 목록'은 API Builder의 규칙 1개만큼 낡았다. 행 번호와 주석 내용은 지시문에서 옮긴 것이다(이 세션에서 그 행을 직접 열지 않음). 차이는 README 108행에 적었다.
