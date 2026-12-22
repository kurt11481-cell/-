---
id: advise-api-builder-prompt
title: "Fable 조언 API판(요청 파일 → 2분 작업 → Agent SDK Fable 5.2 읽기 전용) — advise-api Builder"
date: 2026-12-22
class: "K3 수동 경로(tools/ 보호 경로 포함). devq-bapi 병합 뒤에만 시작. 회사PC worktree Builder(Opus) → 별도 읽기 전용 Judge → 병합은 사장 PowerShell(꺼진 채)"
source: "docs/claude/advise-api-proposal-2026-12-22.md 2판 2절, 결정 api-credit-widen-1222(2026-12-22 01:31:48 KST 카드 B). 착수 승인 기록은 그 제안서 7절"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장 쓰기 없음 · API 키 값을 읽거나 출력하지 않음 · 켜지 않음(advise_enabled false로 병합) · 실제 API 호출·Windows 작업 등록·설치·사용자 환경 변수 변경 없음"
---

## 목표
스레드가 `docs/claude/_advise-inbox/<id>.json`을 두면, 새 Windows 작업(2분마다)이 검사 → 잘라낸 복사본 → Agent SDK로 `claude-fable-5-2`(Read·Grep·Glob만)를 1번 불러 `workspace/outputs/llm/advise/<id>/`에 답을 놓는다. 켜졌을 때만, 예산 안에서만. 개발 큐 상한·devpipe.py는 건드리지 않는다.

## 바꿀 파일 (이 9개만)
- manage-us-stock-strategy/scripts/llm_advise.py (새, LF)
- manage-us-stock-strategy/scripts/run_llm_advise.ps1 (새, ASCII)
- manage-us-stock-strategy/scripts/register_llm_pilots_task.ps1 (기존 — 작업 1개 추가, 원래 줄바꿈)
- manage-us-stock-strategy/scripts/llm_pilot_common.py (기존 — advise 예산·Fable 가격 줄만)
- docs/claude/llm-advise-route.json (새, LF) — `{"advise_enabled": false, "approved_ref": "", "approved_kst": ""}`
- tools/dev_pipeline/authority-paths.txt (기존 — 새 묶음 몇 줄)
- manage-us-stock-strategy/tests/test_llm_advise.py (새, LF)
- .gitignore (기존 — `docs/claude/_advise-inbox/` 한 줄만, 원래 줄바꿈)
- 보고 docs/claude/advise-api-report.md (새, LF) — 위와 별도로 허용

## 먼저 읽을 것
- docs/claude/advise-api-proposal-2026-12-22.md 전체(2절 ①~⑪, 4절).
- manage-us-stock-strategy/scripts/run_llm_pilots.ps1 전체(키 넘기기 55~61 — 단 `$env:`에 두는 방식은 따르지 않고 자식 ProcessStartInfo에만), register_llm_pilots_task.ps1 전체, llm_runner.py 60~120(HEAD 켜기 파일 읽기 방식), llm_pilot_common.py 18~72·296~356.
- tools/dev_pipeline/sdk_agent.py(take_key·redact·result_envelope — 같은 규칙을 따르되 tools/ 파일은 import하지 않고 llm_advise 안에 둔다).
- manage-us-stock-strategy/scripts/gemini_d2_common.py 675·694행 `p3_mark_hit`·`p3_narrow_hit`(import만, 고치지 않음 — 보호 경로).
- Agent SDK 사실은 devq-bapi-builder-prompt.md '먼저 읽을 것'과 같음. Fable 5.2: 모델 id `claude-fable-5-2`, effort low~max(high부터), $8/$40, 캐시 읽기 $0.20, 30일 보관 필수(ZDR 조직은 400).

## 구현 요구
1. **llm_advise.py** (`python manage-us-stock-strategy/scripts/llm_advise.py [--dry-run]`): 한 번 돌면 inbox에서 처리할 요청을 오래된 것부터 최대 1건 처리하고 끝(2분마다 다시 깸).
   - 켜기 판정: `git show HEAD:docs/claude/llm-advise-route.json`(작업 트리 아님) 형식 검사(키 집합 정확히 3개·bool·approved_ref `^card cmsg_[A-Za-z0-9]{20,} option [A-D] by user_01KuMGKfZu1SBYxtMmg4vAiH$`·approved_kst 꼴). 꺼짐이면 아무것도 읽지 않고 `ADVISE disabled`.
   - 건너뛰기(제안서 2절 ⑥ 전부): `<id>.cancel` · 만료 · 만료까지 남은 시간 < 17분 · `workspace/outputs/llm/advise/done/<id>` 또는 `started/<id>` · 끄기 파일 `workspace/outputs/llm/advise/_off` · 최근 31일 조언 예산(usage.jsonl pilot advise, 짝마다 actual 있으면 actual 없으면 reserve; 상수 `ADVISE_WINDOW_BUDGET_USD = 8`·`ADVISE_WINDOW_DAYS = 31`은 llm_advise.py 안) 남은 돈 < 2 · 그날 조언 닫힘 표시 `workspace/outputs/llm/advise/_closed-<KST YYYY-MM-DD>` · 지난 1시간 처리 4건 초과. 인증·잔액·한도 거절(401·403·429, 400+credit·limit)이면 그 표시를 쓴다.
   - 요청 검사(제안서 2절 ①②): 모르는 키·모델/노력/예산 키 거부, id·시각·크기·경로 규칙, 파일 이름·비밀 꼴, `p3_mark_hit`·`p3_narrow_hit`(question은 p3_mark_hit + 비밀 꼴). 걸리면 `workspace/outputs/llm/advise/<id>/rejected.json`(규칙 이름만)과 done 표시.
   - 복사본(③): `git archive`를 쓰지 않는다. 저장소 **밖** 임시 폴더(`tempfile.mkdtemp`)에 `paths` 파일만 같은 상대 경로로 놓기 — 작업 트리본이 HEAD와 다르면 작업 트리본, 아니면 `git show HEAD:<경로>`. 넣는 모든 파일이 검사(비밀 꼴·p3 두 함수) 통과여야 하고 하나라도 걸리면 요청 전체 rejected. 링크 거부. 끝나면(성공·실패·타임아웃 모두) 임시 폴더 지움.
   - 시작 표시(⑤, SDK 부르기 전): `workspace/outputs/llm/advise/started/<id>`와 usage.jsonl 예약 줄(pilot advise, kind reserve, cost = 그 건 max_budget)을 먼저 쓴다. 하드 타임아웃 15분 — 넘으면 claude.exe 프로세스 트리를 죽이고 `error timeout`(시험에선 짧은 값 주입). 끝나면 kind actual 줄.
   - 키: `INVESTV2_ANTHROPIC_API_KEY`를 읽자마자 프로세스 환경에서 지움(그리고 `ANTHROPIC_API_KEY`·`ANTHROPIC_AUTH_TOKEN`·`ANTHROPIC_BASE_URL`·`ANTHROPIC_CUSTOM_HEADERS`·`ANTHROPIC_PROFILE`·`INVESTV2_DEVQ_API_KEY`). 없으면 SDK를 부르지 않고 `no_key`.
   - SDK 옵션(④): `cli_path`(인자) · `model="claude-fable-5-2"` · `effort="high"` · `tools=["Read","Grep","Glob"]` · `disallowed_tools=["mcp__*"]` · `setting_sources=[]` · `strict_mcp_config=True` · `extra_args={"permission-prompts":"none"}` · `permission_mode="default"` · `hooks={"PreToolUse": [HookMatcher(matcher="Read|Grep|Glob", hooks=[경로 검사])]}` — 도구 입력의 `file_path`·`path`(Glob은 `pattern`의 절대 부분 포함)를 realpath로 풀어 tree 안이 아니면 `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", …}}`, 콜백 안 예외도 deny(0.2.188에 `on_failure`가 있으면 `"block"`도 줌, 없으면 보고 (e)) · `max_turns=40` · `max_budget_usd=min(4, 남은 예산)` · `cwd`=tree · `system_prompt={"type":"preset","preset":"claude_code","append":<코드 상수 조언 틀>}` · `env={"ANTHROPIC_API_KEY": 키, "CLAUDE_CODE_SUBPROCESS_ENV_SCRUB": "1"}`. 사용하는 SDK 판에서 `append` 키가 없으면 보고 (e)에 쓰고 가장 가까운 공식 방법을 쓴다.
   - 결과(⑤): `result.md`(result 글, 키 꼴 가림) · `envelope.json`(subtype·is_error·num_turns·total_cost_usd·duration_ms·api_error_status·kst_end·tree에 덮어쓴 파일 목록) · usage.jsonl 1줄(`append_usage`, pilot "advise", model "claude-fable-5-2", kind actual, cost_usd_est = total_cost_usd, 없으면 max_budget 값으로 셈 — fail closed) · done 표시.
   - stdout 한 줄 `ADVISE <id|-> <done|rejected|skipped|disabled|error> reason=…`. 키 값·question 원문을 로그에 쓰지 않는다.
2. **run_llm_advise.ps1**: run_llm_pilots.ps1과 같은 꼴(로그 `workspace\outputs\llm\advise\logs\<yyyyMMdd>.log`, ASCII), 단 키는 `$env:`에 두지 않고 python 자식 ProcessStartInfo에만 넣는다. claude.exe 위치는 devpipe가 찾는 방식과 같게(못 찾으면 `NO_CLI`로 끝).
3. **register_llm_pilots_task.ps1**: `InvestmentV2-LLMAdvise` = run_llm_advise.ps1, 2분 반복(하루), IgnoreNew, 실행 한도 20분, 기존 작업과 같은 사용자·숨김 설정. `InvestmentV2-LLMPilots`의 값은 바꾸지 않는다. 등록은 이 Builder가 하지 않는다.
4. **llm_pilot_common.py**: `PRICES["claude-fable-5-2"] = (8.00, 40.00)`, `CACHE_READ_MULT["claude-fable-5-2"] = 0.025`만(이름은 그 파일의 실제 상수 이름을 따름). 조언 예산은 여기 두지 않는다(보호 파일 llm_advise.py 안). 다른 값 불변.
5. **.gitignore**: `docs/claude/_advise-inbox/` 한 줄만 더한다(다른 줄 불변). run_llm_advise.ps1은 inbox에 `.json`이 없으면 python을 띄우지 않고 로그도 쓰지 않는다.
6. **authority-paths.txt**: 주석 1줄 + `manage-us-stock-strategy/scripts/llm_advise.py`·`run_llm_advise.ps1`·`register_llm_pilots_task.ps1`·`llm_pilot_common.py`·`manage-us-stock-strategy/tests/test_llm_advise.py`·`docs/claude/llm-advise-route.json`(파일의 실제 경로 꼴을 따름). 다른 줄 불변.

## 바꾸지 않는 것
llm_runner.py · llm-pilots-schedule.json · 기존 시범 스크립트 · InvestmentV2-LLMPilots 설정 · sdk_agent.py · dev-run.ps1 · devq-api 두 켜기 파일 · gemini_d2_common.py · fable-advisor 스킬 · CLAUDE.md.

## 시험
제안서 4절 목록 전부(test_llm_advise.py — 가짜 SDK·가짜 키·임시 git, 등록 스크립트는 글자 대조 정적 시험; 거절 닫힘·빈 inbox). 명령은 글자 그대로:
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_llm_advise.py"`
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_llm_pilot_common.py"`
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_llm_runner_task_static.py"`
전체 시험은 돌리지 않는다. 해시 값은 보고에 넣지 않는다.

## 보고 docs/claude/advise-api-report.md
(a) 바꾼 파일과 `git diff --stat` 출력 그대로 (b) 위 세 시험 명령의 출력 끝 3줄 그대로 (c) 구현 요구 1~6 각각 어디(파일:행) (d) 제안서와 다르게 한 곳과 이유 (e) SDK·CLI에서 확인 못 한 것은 '확인 필요' (f) 남은 한계(Fable 30일 보관 — 넣는 파일은 검사 통과한 `paths`뿐, 검사는 단어·꼴 기준이라 문장으로 쓴 보유 내용은 못 거름, 같은 Windows 계정의 의도적 읽기). 수량·금액 표지·키 값 없음. 권한 표지 4종 줄 변경 없음.
