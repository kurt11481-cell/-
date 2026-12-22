---
id: advise-api-judge-prompt
title: "advise-api 독립 Judge (읽기 전용)"
date: 2026-12-22
class: "K3 수동 경로 Judge. Builder와 다른 세션, Read·Grep·Glob만(시험 실행이 필요하면 아래 줄만)"
source: "docs/claude/advise-api-builder-prompt.md, docs/claude/advise-api-proposal-2026-12-22.md 2판"
---

worktree의 diff(기준 커밋 대비)를 읽고 아래 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`.

1. diff가 허용 파일 9개뿐이고(devpipe.py·test_dev_pipeline_api_route.py는 안 바뀜, .gitignore는 `_advise-inbox` 한 줄만)(advise-api-builder-prompt.md '바꿀 파일'), 기존 파일 줄바꿈이 원래대로다. ps1은 ASCII다. 기준 커밋이 devq-bapi 병합 뒤다.
2. `llm-advise-route.json`이 `advise_enabled: false`이고 켜기 판정이 HEAD본만 읽으며, 꺼짐이면 inbox도 읽지 않는다.
3. 건너뛰기(cancel·만료·남은 시간 < 17분·done·started·끄기 파일·31일 예산 < 2·그날 닫힘 표시·1시간 4건 초과·꺼짐)가 모두 있다. SDK를 부르기 **전에** started 표시와 reserve 줄을 쓰고, 하드 타임아웃 15분이 프로세스 트리를 죽이며, 강제 종료·크래시 뒤에도 같은 id를 다시 부르지 않음을 시험이 보인다(이중 지불 없음).
4. 요청 검사: 모르는 키·모델/노력/예산 키 거부, 경로 허용 접두어·`..`·절대·링크·제외 폴더, 파일 이름·비밀 꼴, `p3_mark_hit`·`p3_narrow_hit`를 import해 쓰고(새로 쓰지 않음) gemini_d2_common.py는 바뀌지 않았다. 걸리면 SDK를 부르지 않는다.
5. 복사본: 저장소 **밖** 임시 폴더에 검사를 통과한 `paths` 파일만 있다(`git archive`·폴더 통째 복사 없음, docs/claude 다른 파일·.git·workspace·.env·상태·일지·원장 없음). 하나라도 걸리면 요청 전체 거부. 끝나면(타임아웃 포함) 지운다.
6. SDK 옵션: claude-fable-5-2·high·Read/Grep/Glob만·mcp__* 금지·setting_sources 빈 목록·strict MCP·permission-prompts none·permission_mode default·max_turns 40·budget ≤ 4·cwd = tree. PreToolUse 훅이 tree 밖 경로(절대·`..`·링크)를 deny하고 콜백 오류도 deny임을 시험이 보인다. env는 키·SCRUB뿐. 쓰기·셸 도구가 없다.
7. 키: 읽자마자 지우고, ps1은 `$env:`에 두지 않고 자식 ProcessStartInfo에만 넣는다. 키 값·question 원문이 result·envelope·로그·stdout에 없다(시험 단언).
8. 예산: 조언 예산 상수(8·31일)가 보호 파일 llm_advise.py 안에 있고 최근 31일로 센다(달력 달 아님). usage.jsonl에 advise reserve·actual 줄이 남고, actual이 없으면 reserve(=max_budget)로 센다. llm_pilot_common에는 Fable 가격 줄만 더해졌고 다른 시범 값이 그대로다.
9. Windows 작업: 새 작업 2분·IgnoreNew·20분, 기존 InvestmentV2-LLMPilots 값 그대로(정적 시험).
10. 인증·잔액·한도 거절이면 그날 조언 닫힘 표시를 쓰고 다음 실행이 건너뛴다. 빈 inbox면 ps1이 python을 띄우지 않는다. devpipe.py는 바뀌지 않았다.
11. authority-paths.txt에 새 묶음(llm_advise.py·run_llm_advise.ps1·register_llm_pilots_task.ps1·llm_pilot_common.py·test_llm_advise.py·llm-advise-route.json)만 더해졌다.
12. 주문·키움·정책·상태와 무관하고, 실제 API 호출·작업 등록·설치·사용자 환경 변수 변경이 없다. 보고서 (a)~(f)가 있고 시험 출력이 실제 출력이며 수량·금액 표지·키 값이 없다.

시험을 직접 돌려야 확인되는 항목만, 이 줄들을 쓴다: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_llm_advise.py"` · `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_llm_pilot_common.py"` · `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_llm_runner_task_static.py"`. 파일을 고치지 않는다.
