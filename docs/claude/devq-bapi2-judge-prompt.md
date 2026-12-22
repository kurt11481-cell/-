---
id: devq-bapi2-judge-prompt
title: "devq-bapi2 독립 Judge (읽기 전용)"
date: 2026-12-22
class: "K3 수동 경로 Judge. Builder와 다른 세션, Read·Grep·Glob만(시험은 아래 줄만)"
source: "docs/claude/devq-bapi2-builder-prompt.md, docs/claude/devq-bapi2-proposal-2026-12-22.md"
---

worktree의 diff(기준 커밋 대비)를 읽고 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`.

1. diff가 허용 파일 6개뿐이고, 커밋된 blob이 LF이며 작업본 줄바꿈이 한 파일 안에서 섞이지 않았다. sdk_agent.py·devq-api-probe.ps1이 ASCII다.
2. API Builder allowed_tools가 `BUILDER_ALLOWED_TOOLS` + `Edit(./**)` 1개뿐이다. 이름만 있는 Edit·Write·Read, `//`·`~`·드라이브 경로 규칙이 없다. dev-run.ps1과 구독 명령이 그대로다.
3. Builder·탐침 env가 같은 함수이고 `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1`이 그대로다. 표식 이름이 `DEVQ_PROBE_RUN`이고 tools/·manage-us-stock-strategy/에 `DEVQ_KEY_PROBE`가 없다.
4. 탐침이 Builder와 같은 규칙 상수(`BUILDER_API_EDIT_RULES`)를 쓴다(따로 적은 글자가 아님). 호출 A는 `--worktree`, 호출 B는 A의 worktree를 cwd로 하고 `--worktree`가 없다. 두 예산의 합이 $1을 넘지 않고 장부에 두 비용의 합이 들어가며, 비용을 모르면 reserve가 남는다. 모델·effort·금지 목록·acceptEdits가 그대로다.
5. 판정이 모델 글이 아니라 도구 결과와 디스크로 정해진다. 밖 파일이 있으면 결과와 상관없이 FAIL이고, 밖 PASS는 권한 거절 문구가 있는 오류일 때만이다. key_hits가 정수 0이 아니면 PASS가 나올 수 없다. 시도가 하나라도 없으면 PASS가 되지 않는다. `FAIL tool=Bash|PowerShell`은 `FAILED (` 줄이 있을 때만이다. 시작 전에 파일이 있으면 SDK를 부르지 않는다. 안·밖 경로가 이 실행의 worktree 이름에서 나온다.
6. 키: 키를 다루는 줄(sdk_agent take_key·scan·redact, probe.ps1의 ProcessStartInfo·Clear)이 그대로이고, 새로 결과 JSON에 들어가는 글(result_head)에도 키 가림이 걸린다.
7. 상한·예산·문턱·devpipe.py·dev-run.ps1·Judge 경로·켜기 파일 2개·authority-paths.txt·.claude/가 그대로다. builder_enabled가 false다.
8. 기존 시험을 지우거나 건너뛰거나 느슨하게 하지 않았다(지시문 '고쳐도 되는 기존 단언' 줄의 값 교체는 괜찮음, 그 밖의 단언 변경은 FAIL). 지시문의 시험 목록이 모두 있다. 새 실패가 없다(test_repository_switch_is_off 1건은 기준에서도 실패).
9. 주문·키움·정책·상태와 무관하고 실제 API 호출·환경 변수 변경·설치·삭제가 없다. 보고서 (a)~(d)가 있고 시험 출력이 실제 출력이다.

시험은 이 줄들만: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py"` · `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py"` · `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`. 파일을 고치지 않는다.
