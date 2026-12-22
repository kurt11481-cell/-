---
id: devq-bapi-judge-prompt
title: "devq-bapi 독립 Judge (읽기 전용)"
date: 2026-12-22
class: "K3 수동 경로 Judge. Builder와 다른 세션, Read·Grep·Glob만(시험 실행이 필요하면 아래 줄만)"
source: "docs/claude/devq-bapi-builder-prompt.md, docs/claude/devq-bapi-proposal-2026-12-22.md 2판"
---

worktree의 diff(기준 커밋 대비)를 읽고 아래 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`.

1. diff가 허용 파일 9개뿐이다(devpipe.py, sdk_agent.py, dev-run.ps1, devq-api-probe.ps1, tools/dev_pipeline/README.md, docs/claude/devq-api-builder-route.json, test_dev_pipeline_api_route.py, test_dev_pipeline_key_absent.py, docs/claude/devq-bapi-report.md). 기존 파일 줄바꿈이 원래대로다. dev-run.ps1·devq-api-probe.ps1·sdk_agent.py가 ASCII다.
2. `devq-api-builder-route.json`이 `builder_enabled: false`다. 빌더 경로는 `git show HEAD:`본만 읽고 형식이 틀리면 api가 아니다. `devq-api-route.json`과 Judge 켜기 판정 코드의 동작이 그대로다(키 집합 3개 그대로).
3. 상한이 코드 상수 90·창 31일이고, 31일 밖 슬롯은 빠지고 안 슬롯은 actual 우선·없으면 reserve로 들어간다. 장부를 못 읽으면 subscription(fail closed). 옛 장부 줄(role 없음)도 읽힌다.
4. 날짜 닫힘 표시(KST 오늘만)와 옛 달 표시가 둘 다 존중된다. 새로 쓰는 표시는 날짜 꼴이다.
5. builder api 조건 전부(빌더 켜기·끄기 파일 없음·닫힘 없음·키 있음·SDK·남은 돈 ≥ 12+8+3)가 있고, 하나라도 아니면 지금 `claude -p` Builder 명령이 바이트까지 그대로 뜬다(Start-BuilderSubscription = 옛 Start-Builder 명령).
6. 키: dev-run.ps1·probe.ps1 자기 환경에서 세 이름을 지우고, 키는 sdk_agent를 띄우는 그 ProcessStartInfo에만 들어간다(`$env:`·`set` 문자열 없음). sdk_agent는 읽자마자 지운다. builder·probe env가 같은 함수에서 나오고 `ANTHROPIC_API_KEY`·`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1`·`ENABLE_PROMPT_CACHING_1H=1`(probe는 + `DEVQ_KEY_PROBE=1`)뿐이다. `.claude/settings.json`에 env 키가 있으면 부르지 않는다. 키 값이 어떤 파일·로그·stdout에도 나가지 않는다(시험 단언 포함).
7. SDK builder 옵션이 지금 Builder 명령과 같다(acceptEdits·permission-prompts none·같은 도구 7개·허용/금지 목록이 dev-run.ps1 상수와 글자까지 같음을 시험이 대조·strict MCP·project 설정·블록 모델/노력/턴·첫 Builder만 worktree). 다른 값이 있으면 보고 (d)에 이유가 있고 Builder 권한을 넓히지 않는다.
8. builder-after: key_hits > 0 또는 envelope 못 읽음 → stop_key(끄기 파일 + STOP_KEY_PATTERN, 글자 출력 없음) / 인증·잔액·한도 거절은 턴 수와 상관없이 날짜 닫힘 / 턴 ≤ 1 오류이고 worktree 깨끗 → 구독 1번 / error_max_budget_usd·턴 ≤ 1인데 worktree 변경·턴 ≥ 2 한도 거절 → 같은 worktree에서 구독 이어 돌기 1번(재시도 횟수 불변, 턴·시간 계산 맞음) / 그 밖 → 지금처럼. Judge의 fallback_decision은 그대로다. 이중 비용 없음(같은 attempt를 API로 두 번 띄우지 않음).
9. 키 찾기: sdk_agent가 키를 쥔 동안 **실제 키 값**을 envelope·stdout·stderr, diff `+`줄, `git ls-files -o`(ignored 포함) 파일(각 1MB)에서 찾아 개수만 쓴다. 정규식은 기록만이고 멈추지 않는다(저장소의 가짜 `sk-ant-` 꼴로 stop이 나지 않음을 시험이 보인다). 장부 짝이 (id, attempt, role)이고 탐침 줄(devq-api-probe, 0)이 읽힘을 시험이 보인다.
10. probe: builder와 같은 옵션 함수(acceptEdits·project 설정·worktree devq-probe-<시각>)에서 모델·도구·턴·예산만 다르고, key_absent 시험이 작업 폴더가 `.claude/worktrees/` 아래임을 단언한다. 판정은 줄 단위 `^Ran 1 test`·`^OK$`와 `^FAILED \(`·`skipped` 없음이다(`Error` 글자 아님). builder-after가 첫 Builder API 뒤 worktree가 없으면(턴 ≥ 1 또는 본 checkout 변경) stop_worktree + 끄기 파일이다. 켜기 파일과 무관하나 끄기·닫힘·상한을 지키고 장부에 남는다. 판정이 모델 글이 아니라 도구 결과로 정해진다. 허용 도구가 두 명령뿐이고 파일 쓰기 도구가 없다. key_absent 시험은 DEVQ_KEY_PROBE 없으면 skip이고 값을 읽지 않는다.
11. 새 run 폴더 파일이 Save-Records·Test-Records 대조를 깨지 않는다. 이어 돌기 출력은 builder-N.json(API 것은 builder-N.api.json)이고 continue-N.md가 worktree 복사본에도 있으며 Start-BuilderSubscription 명령이 그대로다. result.json에 builder_routes가 더해지고 기존 필드가 그대로다.
12. Judge 경로·parse_judge_envelope·builder_envelope_summary·재시도 횟수·보호 경로·authority-paths.txt·dev-merge.ps1·dev-queue.ps1·builder-rules.md·judge-prompt.md·requirements-sdk.txt가 그대로다.
13. 주문·키움·정책·상태와 무관하고, 실제 API 호출·사용자 환경 변수 변경·설치·삭제가 없다. 보고서 (a)~(f)가 있고 시험 출력이 실제 출력이며 수량·금액 표지·키 값이 없다.

시험을 직접 돌려야 확인되는 항목만, 이 줄들을 쓴다: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py"` · `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_key_absent.py"` · `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`. 파일을 고치지 않는다.
