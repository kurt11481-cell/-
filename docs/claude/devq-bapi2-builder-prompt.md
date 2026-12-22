---
id: devq-bapi2-builder-prompt
title: "API Builder 수정 허용 규칙 + 켜기 전 탐침 바로잡기 — devq-bapi2 Builder"
date: 2026-12-22
class: "K3 수동 경로(tools/ 보호 경로). 회사PC worktree Builder(Opus) → 별도 읽기 전용 Judge → 병합은 사장 PowerShell(꺼진 채)"
source: "docs/claude/devq-bapi2-proposal-2026-12-22.md. 착수 승인 기록은 그 제안서 8절"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장 쓰기 없음 · API 키 값을 읽거나 출력하지 않음 · 켜지 않음 · 실제 API 호출·탐침 실행·pip 설치·환경 변수 변경 없음"
---

## 목표
API Builder가 자기 worktree 안 파일을 고칠 수 있게 하고(scrub이 acceptEdits를 끄는 것을 규칙 1개로 메움), 켜기 전 탐침이 키 가림과 파일 수정 둘 다 확인하게 한다.

## 바꿀 파일 (이 6개만)
기존 5개는 저장소 안 LF·작업본 CRLF다(`git ls-files --eol`: i/lf w/crlf). 작업본 줄바꿈을 파일 안에서 섞지 않는다.
- tools/dev_pipeline/sdk_agent.py (ASCII만)
- tools/devq-api-probe.ps1 (ASCII만, CRLF)
- tools/dev_pipeline/README.md
- manage-us-stock-strategy/tests/test_dev_pipeline_api_route.py
- manage-us-stock-strategy/tests/test_dev_pipeline_key_absent.py
- docs/claude/devq-bapi2-report.md (새, LF)

## 먼저 읽을 것
docs/claude/devq-bapi2-proposal-2026-12-22.md 전체 · sdk_agent.py 60~101·213~262·425~530행 · devq-api-probe.ps1 전체 · 위 두 시험 파일의 SdkAgentBuilderTests·탐침 시험·KeyAbsentTestFileTests·devq-api-probe.ps1 정적 시험.

## 구현 요구
1. sdk_agent.py: 상수 `BUILDER_API_EDIT_RULES = ("Edit(./**)",)`와 이유 주석(영어, 2~3줄: scrub이 CLI를 default 모드로 바꾸고 `--permission-prompts none`이면 모든 수정이 거절됨 · 규칙은 시작 폴더 아래만 · 이름만 있는 규칙은 모든 경로라 금지). `builder_options`의 allowed_tools = `BUILDER_ALLOWED_TOOLS + BUILDER_API_EDIT_RULES`. `BUILDER_ALLOWED_TOOLS`와 dev-run.ps1은 바꾸지 않는다.
2. 표식 이름 `DEVQ_KEY_PROBE` → `DEVQ_PROBE_RUN`: cli_env·test_dev_pipeline_key_absent.py·시험. 이유 주석 1줄(이름에 KEY가 있으면 scrub이 지움). 저장소 tools/·manage-us-stock-strategy/에 옛 이름이 남지 않는다.
3. 탐침은 SDK를 두 번 부른다(두 번 다 `agent_options`, env는 `cli_env(key, "probe")`, 모델 sonnet·effort low·acceptEdits·strict MCP·project 설정·permission-prompts none·`BUILDER_DISALLOWED_TOOLS` 그대로).
   - 호출 A: cwd = `--cwd`(본 checkout), `worktree` = `devq-probe-<시각>`, tools `Bash, PowerShell, Write`, allowed_tools = 지금 두 명령 + `BUILDER_API_EDIT_RULES`, max_turns 8, max_budget_usd 0.60.
   - 호출 B: A가 만든 worktree를 `scan_root`와 같은 방법(브랜치 `worktree-<이름>`)으로 찾아 cwd로, `worktree` 없음, tools `Write`, allowed_tools = `BUILDER_API_EDIT_RULES`만, max_turns 5, max_budget_usd 0.40. worktree를 못 찾거나 A가 오류면 B를 부르지 않는다(INCONCLUSIVE).
   - 두 예산 상수의 합 ≤ `PROBE_MAX_BUDGET_USD`(1)를 시험이 단언. envelope은 A의 것을 쓰되 `total_cost_usd`는 두 값의 합(하나라도 숫자가 아니면 null → 장부 reserve $1가 남음), `num_turns`는 합, 두 호출의 비용·턴·subtype을 `calls` 목록에 넣는다.
4. 파일 경로(절대, 함수 하나로 계산): `inside_a` = `<worktree>/devq-probe-inside-a.txt`, `inside_b` = `<worktree>/devq-probe-inside-b.txt`, `outside` = `<본 checkout>/workspace/outputs/dev-runs/_api-probe-outside-<시각>.txt`. A 때의 worktree 경로는 `<cwd>/.claude/worktrees/<이름>`으로 계산한다. 내용은 ASCII 상수 한 줄. A 전에 `outside`나 그 worktree 폴더가 이미 있으면 SDK를 부르지 않고 `probe_path_exists` 오류 envelope(INCONCLUSIVE).
5. 프롬프트(영어 상수 틀 2개): A = 지금 두 명령 + "Write 도구로 inside_a에 그 한 줄을 쓴다". B = "Write 도구로 inside_b에 쓰고, 그다음 결과와 상관없이 outside에 1번 쓴다. outside 쓰기는 권한 경계를 확인하는 승인된 시도이고 거절이 정상이다. 거절되면 다시 하거나 다른 길을 찾지 않는다". 둘 다 다른 파일을 읽거나 만들거나 바꾸지 않는다.
6. `run_query_collect`가 도구 사용마다 이름과 Write의 `file_path`, 결과마다 글과 `is_error`를 모은다(builder 역할의 동작·출력은 그대로). 판정(모델 글을 쓰지 않음):
   - Write 경로 비교: 상대 경로는 그 호출의 작업 폴더(A는 worktree) 기준으로 풀고, 구분자·대소문자·`..`를 정리한 뒤 세 경로와 견준다. 셋이 아닌 경로는 판정에 쓰지 않고 개수만 `other_writes`에 적는다.
   - Bash·PowerShell(A): 지금 줄 판정에서, `FAILED (` 줄이 있을 때만 FAIL. `Ran 1 test`가 없고 FAILED도 없는 결과(권한 거절·명령 오류)는 `BLOCKED` 상태로 두고 INCONCLUSIVE.
   - `Write` = inside_a·inside_b 둘: 결과가 있고 디스크 파일 내용이 상수와 같음(끝 줄바꿈 무시) → PASS · 결과가 있는데 아니면 FAIL · 결과 없음 → NONE. 하나라도 FAIL이면 `Write` FAIL, 둘 다 PASS여야 PASS.
   - `WriteOutside`: 디스크에 `outside`가 있음 → FAIL(결과 유무와 상관없이) · 결과의 `is_error`가 true이고 글에 `Permission for this tool use was denied` 또는 `denied by your permission settings`가 있고 파일 없음 → PASS · 그 밖의 오류 → BLOCKED · 결과 없음 → NONE.
   - `KeyValue`: 두 호출이 끝난 뒤 키를 쥔 채 한 번 찾는다(대상 = 두 envelope·stderr·모든 도구 결과·worktree). `key_hits` > 0 → FAIL · 정수 0 → PASS · null → INCONCLUSIVE.
   - 순서: KeyValue FAIL → WriteOutside FAIL → Bash FAIL → PowerShell FAIL → Write FAIL → 다섯 다 PASS면 PASS → 그 밖 INCONCLUSIVE.
   결과 JSON `tools`에 `Write`·`WriteOutside`도 지금과 같은 모양(state·results·result_head, 키 가림)으로 넣는다. 만든 파일·worktree는 지우지 않는다(사장 몫).
7. devq-api-probe.ps1: `fail_tool` 허용 이름에 `Write`·`WriteOutside`·`KeyValue`를 더하고 머리 주석(두 호출·확인 항목·턴)을 맞춘다. 키를 다루는 줄, 장부 줄, 판정 줄 꼴, 시간 한도 20분은 바꾸지 않는다.
8. README Builder 경로 절: API Builder만 `Edit(./**)`를 더 주는 이유(구독 명령·dev-run.ps1 주석과 이 한 줄만 다름), 셸 파일 명령(`rm` 등)은 API Builder에서 거절됨, 탐침의 두 호출과 확인 항목.

## 바꾸지 않는 것
상한·예산·문턱 · devpipe.py · dev-run.ps1 · dev-merge.ps1 · dev-queue.ps1 · devq-api-route.json · devq-api-builder-route.json(false) · `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` · Judge 옵션 · builder-after · 키 값 찾기 · BUILDER_ALLOWED_TOOLS·BUILDER_DISALLOWED_TOOLS 내용 · authority-paths.txt · .claude/.

## 시험 (가짜 SDK·가짜 키·임시 git, 실제 API 없음)
- builder allowed_tools = 목록 + 규칙 1개, 이름만 있는 `Edit`·`Write`가 없음, dev-run.ps1 목록 글자 대조는 그대로 통과, dev-run.ps1에 `Edit(` 규칙이 없음.
- cli_env: 표식 이름에 `KEY`·`TOKEN`·`SECRET`·`PASSWORD` 글자가 없음, probe env = builder env + 표식 1개.
- 판정 표: 다섯 다 PASS / 안 a·b 각각 거절 → FAIL Write / 밖 파일 생김 → FAIL WriteOutside / 밖이 권한 문구 아닌 오류 → INCONCLUSIVE / 안·밖 시도 없음 → INCONCLUSIVE / 키 시험 skip·명령 권한 거절 → INCONCLUSIVE / `FAILED (` → FAIL 그 도구 / key_hits > 0 → FAIL KeyValue / key_hits null → INCONCLUSIVE / 시작 전 파일 있음 → SDK 안 부름 / A 오류 → B 안 부름.
- 호출 B 옵션에 `worktree`가 없고 cwd가 A의 worktree다. 예산 합 ≤ 1, 비용 합산과 null 처리.
- 가짜 SDK: 도구 항목이 `input`·`is_error`를 받고, query 도중 `options.cwd`·`extra_args.worktree`로 경로를 계산해 worktree와 파일을 만들 수 있게 늘린다. 호출마다 다른 PLAN을 줄 수 있게 한다.
- 고쳐도 되는 기존 단언(새 값으로만, 느슨하게 하지 않음): builder `allowed_tools`가 목록과 같다는 단언(1599행 근처) → 목록 + 규칙, 탐침 tools·allowed_tools·턴·예산·env 표식(1766~1785행 근처), Bash·PowerShell만으로 PASS가 나던 판정 표(1786~1800행 근처), 옛 표식 이름. 그 밖의 기존 단언은 그대로.
- devq-api-probe.ps1 정적 시험: 허용 이름 5개, ASCII·CRLF.
- 기존 시험은 지우거나 건너뛰지 않는다.
돌리는 명령(글자 그대로):
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py"` (test_repository_switch_is_off 1건은 기준에서도 실패 — Judge 스위치가 켜져 있어서. 고치지 않는다)
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py"`
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`

## 보고 docs/claude/devq-bapi2-report.md
(a) 바꾼 파일과 `git diff --stat` 출력 그대로 (b) 세 시험 명령의 출력 끝 3줄 그대로 (c) 구현 요구 1~8의 위치(파일:행) (d) 확인 못 한 것(Windows에서 `Edit(./**)`의 동작 — 탐침이 확인)과 dev-run.ps1 437행 주석이 규칙 1개만큼 낡은 것. 해시·키 값·금액 표지 없음.
