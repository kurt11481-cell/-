# devq-bapi Builder 보고 (K3 수동 경로)

- 작업: docs/claude/devq-bapi-builder-prompt.md (근거 docs/claude/devq-bapi-proposal-2026-12-22.md 2판 2절·3절)
- 브랜치: worktree-devq-bapi (기준 3048497), worktree `.claude/worktrees/devq-bapi`
- 꺼진 채: `docs/claude/devq-api-builder-route.json` = builder_enabled false. 실제 API 호출·탐침 실행·pip 설치·사용자 환경 변수 변경·키움 호출 없음. 권한 표지 4종(주문 권한·수량 권한·실행 수량·결정 모드) 줄은 건드리지 않음.

## (a) 바꾼 파일과 `git diff --stat`

바꾼 파일 9개(허용 목록 그대로): tools/dev_pipeline/devpipe.py · tools/dev_pipeline/sdk_agent.py · tools/dev-run.ps1 · tools/devq-api-probe.ps1(새) · tools/dev_pipeline/README.md · docs/claude/devq-api-builder-route.json(새) · manage-us-stock-strategy/tests/test_dev_pipeline_api_route.py · manage-us-stock-strategy/tests/test_dev_pipeline_key_absent.py(새) · 이 보고서(새).

`git diff --stat 3048497` (이 보고서 파일은 자기 줄 수가 바뀌므로 빼고 셈 — 보고서는 새 파일 1개 더):

```
 docs/claude/devq-api-builder-route.json            |    1 +
 .../tests/test_dev_pipeline_api_route.py           | 1298 +++++++++++++++++++-
 .../tests/test_dev_pipeline_key_absent.py          |   28 +
 tools/dev-run.ps1                                  |  101 +-
 tools/dev_pipeline/README.md                       |   16 +-
 tools/dev_pipeline/devpipe.py                      |  411 ++++++-
 tools/dev_pipeline/sdk_agent.py                    |  467 ++++++-
 tools/devq-api-probe.ps1                           |  176 +++
 8 files changed, 2356 insertions(+), 142 deletions(-)
```

## (b) 시험 명령 출력 끝 3줄 (그대로)

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py"`

```
Ran 109 tests in 119.663s

FAILED (failures=1)
```

실패 1건은 `PickRouteTests.test_repository_switch_is_off`(기존 시험). 이 세션에서 고치기 전에 같은 명령으로 돌린 기준선(47개)에서도 이 1건이 실패했다. 3048497의 깨끗한 별도 worktree에서는 따로 돌려 보지 않았다 — 기존 실패, Judge 확인 필요. HEAD의 `docs/claude/devq-api-route.json`이 2026-11-25 사장 승인으로 `judge_enabled: true`라서 "꺼져 있어야 함" 단언이 맞지 않는다. 이 작업 범위(Judge 파일·Judge 시험 판정 불변) 밖이라 고치지 않았다. 새로 넣은 시험은 모두 통과.

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py"`

```
Ran 1 test in 0.000s

OK (skipped=1)
```

(DEVQ_KEY_PROBE가 없으니 skip이 맞다. 통과·실패 동작은 api_route 시험의 `KeyAbsentTestFileTests`가 환경을 바꿔 확인.)

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`

```
Ran 174 tests in 221.141s

OK
```

1차 커밋(7d972dc)에서는 `StaticScriptTests.test_builder_command_constants`(test_dev_pipeline.py:1934)가 실패했다(`' --worktree ' + $Id` 글자가 dev-run.ps1에 2번 — Start-BuilderApi가 같은 줄을 하나 더 가짐). 2차 커밋에서 두 함수가 함께 쓰는 `Get-WorktreeArgument`(dev-run.ps1:356)로 그 줄을 한 곳에 두어 고쳤다(구독 명령의 글자는 그대로). 이 수정은 자동 안전 검사가 막았다가 사장이 그 명령 한 번을 직접 허락해 넣었다.

## (c) 구현 요구 1~14 위치 (worktree 커밋 기준 파일:행)

1. 상한·창: devpipe.py:124~126(`DEVQ_API_WINDOW_CAP_USD` 90, `DEVQ_API_WINDOW_DAYS` 31; 월 상수 삭제) · 장부 읽기 devpipe.py:1513 · 슬롯 짝 devpipe.py:1537 `spend_slots` · 창 합계 devpipe.py:1555 `window_spend`.
2. 날짜 닫힘: devpipe.py:1454 `kst_day` · 공통 문 devpipe.py:1562 `api_common_gate`(off_file → closed_today → 옛 달 표시 closed_month → no_key → no_sdk → 장부) · 쓰기 devpipe.py:1749 `write_closed_today`(route-fallback devpipe.py:2375, builder-after devpipe.py:2406이 씀).
3. 빌더 켜기 파일: devpipe.py:130~131(경로·키 집합) · devpipe.py:1483 `read_builder_route_config`(`git show HEAD:`만, Judge와 같은 검사). Judge 읽기 함수 `read_route_config`는 그대로.
4. pick-route --role builder: devpipe.py:1582 `pick_route`(빌더 켜기 파일 → 공통 문 → 바닥 3 → 12+8+3 미만 `builder_reserve` → api 12.00). 출력 줄 devpipe.py:2327.
5. api-spend-record role: devpipe.py:2336 `cmd_api_spend_record`(role 키, builder는 builder-N.api.json 먼저 devpipe.py:1696, probe는 `--repo --id devq-api-probe --attempt 0 --envelope`) · 인자 등록 devpipe.py:2926~2931 · 짝 (id, attempt, role) devpipe.py:1537.
6. sdk_agent.py: role sdk_agent.py:49 · 예산 상한 sdk_agent.py:65~67 · Builder 도구 목록 sdk_agent.py:71~84 · env 함수 sdk_agent.py:213 `cli_env` · 옵션 함수 sdk_agent.py:222 `agent_options`(builder 250, probe 259) · settings env 검사 sdk_agent.py:274 · worktree 찾기 sdk_agent.py:311 · 키 값 찾기 sdk_agent.py:334 `tree_targets`, 360 `scan_for_key` · 탐침 판정 sdk_agent.py:427 `tool_result_state`, 440 `probe_judgement` · 실행 sdk_agent.py:472 `run_builder_like` · 탐침 결과 파일 sdk_agent.py:516 · 인자 sdk_agent.py:583 · 출력 sdk_agent.py:611 `main`. judge 경로(build_options·build_envelope·출력 줄)는 그대로.
7. dev-run.ps1: Start-Builder dev-run.ps1:361(pick-route → reserve → Start-BuilderApi → actual → builder-after → ok/fallback/continue/stop_worktree/stop_key/그 밖) · 구독 명령 그대로 dev-run.ps1:420 `Start-BuilderSubscription` · API 시작 dev-run.ps1:442 `Start-BuilderApi`(키는 그 한 ProcessStartInfo에만) · `--worktree` 줄 한 곳 dev-run.ps1:356 `Get-WorktreeArgument` · 멈춤 전달 dev-run.ps1:566(수정 회차), 638(1회차).
8. builder-after: 판정 devpipe.py:1803 `builder_after_decision` · 남은 턴·분 devpipe.py:1793 `continue_limits` · 실행 devpipe.py:2406 `cmd_builder_after` · 이어 돌기 문구 devpipe.py:139 · 등록 devpipe.py:2935.
9. 키 값 찾기 시험: test_dev_pipeline_api_route.py:1569 `SdkAgentBuilderTests`(envelope 글·diff `+`줄·새 파일·ignored 파일 각각 1건, 문맥 줄 0건, 가짜 꼴은 pattern만).
10. result.json `builder_routes`: devpipe.py:1716 `builder_routes`, devpipe.py:2635.
11. 기록 대조: RECORD_ORDER devpipe.py:101 불변 · 시험 test_dev_pipeline_api_route.py:1466 `BuilderRoutesAndRecordsTests.test_new_run_files_do_not_touch_the_record_check`.
12. 탐침 스크립트: tools/devq-api-probe.ps1 전체(176행; probe-gate 127, reserve 135, 키는 145행 자식에만, actual 152, 결과 줄 170~176) · devpipe `probe-gate` devpipe.py:1606, 2398, 2939.
13. test_dev_pipeline_key_absent.py 전체(28행, 시험 1개).
14. README: tools/dev_pipeline/README.md:94~98(Judge 절 31일 창·날짜 닫힘·role 장부), 104~110(Builder 경로 절, 탐침 사용법 포함).

시험 위치: test_dev_pipeline_api_route.py:1065 이후 새 클래스 13개(WindowTests, DayClosureTests, BuilderPickRouteTests, SpendRoleTests, ProbeGateTests, BuilderAfterTests, BuilderRoutesAndRecordsTests, SdkAgentBuilderTests, SdkAgentProbeTests, KeyAbsentTestFileTests, DevRunBuilderStaticTests, ProbeScriptStaticTests, StartBuilderCopyTests).

## (d) 지금 Builder 명령과 SDK 옵션이 다른 곳과 이유

- 같은 것: claude.exe, 프롬프트 한 줄, 모델·effort, tools(Read,Edit,Write,Grep,Glob,Bash,PowerShell), 허용·금지 목록(시험이 dev-run.ps1 배열과 글자까지 대조), acceptEdits, permission-prompts none, max-turns, strict MCP, setting-sources project, 1회차 `--worktree <id>`, 시간 한도.
- 다른 것:
  - 출력: 구독은 `claude -p --output-format json`, API는 SDK 메시지에서 sdk_agent가 같은 키의 envelope을 만든다(+ route·api_error_status·kst_end·key_hits·key_pattern_hits). devpipe가 그대로 읽게 하려는 것.
  - 예산: API만 `max_budget_usd` 12(코드 상수). 구독에는 해당 없음.
  - 환경: API CLI는 부모 환경 위에 `ANTHROPIC_API_KEY`·`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1`·`ENABLE_PROMPT_CACHING_1H=1`(SDK가 env를 덮어씀). 구독은 키 이름이 지워진 dev-run 환경만.
  - stderr: 구독은 cmd 재지정, API는 SDK stderr 콜백 → 키·키 꼴 가린 뒤 builder-N.api.err.
  - system_prompt: SDK 기본이 비어 있어 `claude_code` preset을 명시(CLI 기본과 같게).
  - 시작 전 검사: API만 `.claude/settings.json`의 env 블록이 있으면 시작하지 않음(SDK env를 덮을 수 있음).
  - 끝난 뒤: API만 키 값 찾기와 builder-after(이어 돌기·구독 1번 다시·멈춤).
  - python 프로세스는 본 checkout에서, CLI는 `--cwd`(Judge API와 같은 방식).
  - `--worktree <id>` 글자는 두 명령이 함께 쓰는 `Get-WorktreeArgument` 한 곳에서 만든다(test_dev_pipeline.py가 1번만 있기를 확인). 구독 명령의 글자는 전과 같다.

## (e) 확인 필요 (SDK 0.2.188에서 실제 실행으로 보지 못한 것 — 탐침으로 확인)

- `extra_args`의 `worktree`·`permission-prompts`가 SDK 실행에서도 CLI 플래그로 먹는지: 확인 필요. 탐침 시험이 cwd에 `/.claude/worktrees/`가 있는지 단언한다.
- `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1`이 Bash·PowerShell 도구 자식에서 키 이름을 지우는지: 확인 필요(탐침 시험이 바로 이것).
- `ENABLE_PROMPT_CACHING_1H`의 효과(비용): 확인 필요. 판정에는 쓰지 않음.
- 예산 도달 시 ResultMessage subtype `error_max_budget_usd`: 문서로만 확인, 실제 관찰 없음.
- ResultMessage의 `api_error_status` 속성: 없으면 getattr로 None(닫힘 판정은 상태 없음 → 닫지 않음).
- project 설정의 훅이 SDK 실행에서 구독과 같게 도는지: 확인 필요.
- SDK 메시지의 ToolUseBlock·ToolResultBlock 이름·필드: types.py에서 확인, 실제 도구 결과 글의 줄 모양(Windows PowerShell 감싸기 포함)은 탐침에서 확인.

## (f) 남은 한계

- 훅 자식 프로세스(문서상 '대부분' scrub)와 같은 Windows 계정의 다른 프로세스 환경·사용자 변수 저장소를 일부러 읽는 길은 탐침으로도 확인·차단 못 한다. 방어선은 전용 키·Console workspace 월 한도·자동 충전 꺼짐.
- 키 값 찾기는 찾은 트리(worktree, 없으면 cwd)의 추가된 diff 줄과 untracked 파일 앞 1MB만 본다. 트리 밖에 쓴 파일은 보지 않는다(acceptEdits·permission-prompts none이라 밖 쓰기는 거절됨). ignored 파일이 많으면 시간이 걸릴 수 있다. 트리를 못 읽으면 key_hits 없음 → stop_key(닫힌 쪽).
- 1회차 worktree가 없을 때 "본 checkout이 바뀌었나"는 Builder 직전 스냅샷(main-before.json, docs/claude 밖 추적 파일 상태 + 감시 폴더)과 비교한다. 본 checkout에 새 untracked 파일만 생긴 경우는 잡지 못한다(기존 STOP_MAIN_TOUCHED 검사와 같은 범위).
- 탐침이 만든 worktree(devq-probe-<시각>)는 사장이 지운다.
- 시험 중 발견해 고친 결함: sdk_agent builder role이 오류 envelope을 파일에 쓰지 않던 문제(쓰지 않으면 builder-after가 envelope 없음 → stop_key로 경로를 꺼 버림). 이제 오류여도 쓴다(sdk_agent.py:637).
- 기존 실패 시험 1건(위 (b), test_repository_switch_is_off)은 그대로.
- `Get-WorktreeArgument`가 Start-Builder 앞 설명 주석과 Start-Builder 사이에 들어가 그 주석이 이 함수 위에 놓였다(동작 무관, 자리만 어긋남).
- 수량·금액 표지·키 값 없음. 권한 표지 4종 줄 변경 없음.
