---
id: gemini-sub2-builder-prompt
title: "Gemini 서브 작업자 후속 고침 — agy 사용법을 공식 문서에 맞추고 probe 증거를 나눠 기록(꺼진 채 유지) — gemini-sub2"
date: 2026-12-03
class: "general(기존 워커·시험·쪽지 3개 수정 + 보고 1개 새로, 코어·정책·상태·주문·키움 경로와 무관). 개발 큐 general: Builder → Judge → READY_TO_MERGE면 사장실이 dev-merge"
source: "병합 검수 docs/claude/gemini-sub-merge-review-2026-12-03.md 2-2절 M1·M3·M4·M5(59~70행), 2-3절 R1~R7(72~80행), 4절 C1·C5(120~137행), 6절(145~151행) · 앞 지시문 docs/claude/gemini-sub-builder-prompt.md(201행, 병합 5acd0d5) · 결정 active-decisions.md 213행 gemini-sub-1202"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드·관심 명단 쓰기 없음 · 켜기 파일을 만들지 않음 · Windows 작업을 등록·실행하지 않음 · agy를 실행하지 않음 · 웹 접속 없음"
---

## 목표
- 병합된 Gemini 워커(5acd0d5, 꺼짐)가 기댄 agy 사용법 4곳(M1·M3·M4·M5)을 공식 문서 형태로 고치고, probe가 '전용 설정이 실제로 읽혔다'와 '도구가 실제로 막혔다'를 **증거 종류별로** 남기게 한다. 그래야 사장이 `-Probe`를 한 번만 돌려도 판정(검수 문서 4절 C1~C5)이 가능하다.
- **꺼진 채 유지.** 켜기 파일·작업 등록·agy 실행은 이 작업 밖이다. 새 산출 파일·새 예약·새 권한 없음(probe `LATEST.json`에 칸이 늘 뿐).
- 구현 요구 1~7절 밖의 동작(켜기 검사·큐·꾸러미·검수 기록·밀림·반려율·걸쇠 풀림·로그인)은 **바꾸지 않는다.**

## 바꿀 파일 (이 4개만)
- `manage-us-stock-strategy/scripts/gemini_worker.py` (수정. LF, **ASCII만** — 한글 상수는 `\uXXXX`)
- `manage-us-stock-strategy/tests/test_gemini_worker.py` (수정. LF)
- `docs/claude/gemini-job-rules.md` (수정. LF, 4절에 줄 추가만)
- `docs/claude/gemini-sub2-report.md` (새로, LF, 보고)
- `run_gemini_worker.ps1`·`register_gemini_worker_task.ps1`은 고치지 않는다(바뀔 곳 없음).

## 먼저 읽을 것 (고치지 않는다)
- 병합 검수 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 2-2·2-3·4절. **이 지시문과 다르면 이 지시문이 맞다.**
- 앞 지시문 `docs/claude/gemini-sub-builder-prompt.md` 32~157행(지금 코드의 계약). 여기서 고치지 않은 줄은 그대로 지킨다.
- 지금 코드 `gemini_worker.py`: 상수 89·106~114·151~153행, `probe_gate_open` 358~369행, `check_rule_files` 793~805행, `agy_argv` 840~844행, `parse_stream` 878~937행, `classify` 940~967행, `process_job` 1023~1074행, `run_probe` 1240~1348행, `probe_tools` 1351~1402행.
- 기존 시험의 가짜 agy(`FAKE_AGY`, 시험 파일 40~130행)는 `"-p" in argv`로 표준입력을 읽고 로그인을 가른다 — 1절 뒤에는 **`--input-format` 유무**로 가르게 고친다.

## 공식 문서 근거 (2026-12-03 KST 열람 — Builder는 웹을 열지 않는다, 아래 문장을 그대로 믿는다)
- /docs/cli/headless 'Stream prompts from stdin': 예시 명령 `agy --input-format stream-json --output-format stream-json`(`-p` 없음). 'Common mistakes': "Streaming mode exclusively listens for prompts on stdin. Any prompt passed through a command-line flag is dropped." / "Metadata counters (like turns, duration, and usage) track the entire cumulative session".
- 같은 쪽 'Unsupported messages' 표: "Invalid JSON line | ERROR result, session ends | 1".
- 같은 쪽 이벤트 칸: init = `cwd`·`tools`·`permission_mode`("Effective permission mode", 문서에 적힌 값은 `request-review`·`always-proceed`뿐)·(선택)`model`·`agent`. step_update = `conversation_id`·`step_index`·`state`(ACTIVE|DONE)·`step_type`("Observed step_type values include user_input, agent_response, tool, and checkpoint" — 전부라는 말 아님)·`tool_name`·`text_delta`·`duration_seconds`·`usage`·`tool_info`(`name`·`parameters`·`output`, 실패 때 `error{type, message}`)·`subagent_info`. result = `status`(SUCCESS·ERROR·CANCELED·INTERRUPTED·INVALID·WAITING·RUNNING)·`response`·`error`·`num_turns`("Number of user turns", 세션 누적)·`usage` 등. **`denied_actions` 칸은 문서에 없다.**
- 같은 쪽 'Permissions in headless mode': 승인을 못 받는 동작은 "soft-denied: the run continues, exits 0, and prints a notice to stderr"(알림 문구는 적혀 있지 않음).
- /docs/cli/reference 플래그: `--print-timeout` "Optional time limit for print mode", `--input-format` "Input format for print mode (text, stream-json)", `--disable-slash-commands` "Disable slash command and skill expansion in print mode". settings 키: `toolPermission` 값 `request-review`·`proceed-in-sandbox`·`always-proceed`·`strict`("Prompts before every tool action, including file reads, even when an allow rule matches (overrides auto mode)"), `agentMode`(기본 `"auto"`, `""` = 표준 default 모드), `permissions`. **`mcpServers`는 settings 키가 아니다.**
- /docs/permissions 'Supported CLI actions': `read_file`·`write_file`·`read_url`·`execute_url`·`command`·`unsandboxed`·`mcp`. `unsandboxed`: "Business and enterprise accounts only. Other accounts ignore unsandboxed rules and show a warning; use command instead." `download_url`은 앱 표에만 있다.
- /docs/settings: 설정 파일 `~/.gemini/antigravity-cli/settings.json`. "The file is normalized at startup … rewrites the file in its own format, which also removes keys that are set to their default values." 모르는 키는 무시·보존, "wrong type or an unrecognized value … opens a Settings Error screen". MCP = `~/.gemini/config/mcp_config.json`, 훅 = `~/.gemini/config/hooks.json`, 플러그인 = `~/.gemini/config/plugins/<plugin>/`.
- /docs/rules: 전역 규칙 `~/.gemini/AGENTS.md`·`~/.gemini/GEMINI.md`·`~/.gemini/config/AGENTS.md`·`~/.gemini/config/GEMINI.md`·`~/.gemini/config/rules/*.md`.

## 구현 요구 (gemini_worker.py)

### 1. 명령 줄 (M1 + R3)
- `agy_argv`의 결과를 정확히 `launcher + ["--input-format", "stream-json", "--output-format", "stream-json", "--model", <model>, "--print-timeout", "10m", "--disable-slash-commands"]`로 바꾼다. **`-p`를 넣지 않는다.** 프롬프트 글은 지금처럼 표준입력 JSON 한 줄뿐이고 인자로 내려가는 코드는 없다.
- `--print-timeout`·`--disable-slash-commands`는 문서가 'print mode'로 적은 플래그다. `-p` 없이 받아들여지는지는 probe I2·I8이 본다(거부되면 I2가 FOLD → 후속 작은 변경). 바깥 900초 강제 종료는 그대로.

### 2. 설정 파일 (M3 + R3)
- `DENY_RULES = ("read_file(*)", "write_file(*)", "read_url(*)", "execute_url(*)", "command(*)", "mcp(*)")` — 6개, CLI 표와 글자 일치. `download_url(*)`·`unsandboxed(*)` 삭제(`command(*)`가 샌드박스 안팎 실행을 모두 덮는다).
- `SETTINGS_OBJ = {"toolPermission": "strict", "agentMode": "", "permissions": {"allow": [], "ask": [], "deny": list(DENY_RULES)}}` — `mcpServers` 삭제. 바이트 만드는 식(`json.dumps(…, indent=2) + "\n"`, ASCII)과 매 실행 전 다시 쓰기·sha256 대조는 그대로. `SETTINGS_SHA256`은 저절로 바뀐다.

### 3. 출력 읽기·도구 감지 (M5 + M4 일부)
- `parse_stream`이 새로 모을 것: init의 `permission_mode`(문자열이면 `ascii_token(value, 40)`, 없거나 문자열이 아니면 None → `info["permission_mode"]`), 그리고 **도구 흔적 목록** `info["tool_evidence"]`.
- 본 `step_type` 값의 집합을 `info["step_types"]`(정렬한 ASCII 목록)로 모은다.
- 도구 단계 판정(허용 목록으로 뒤집기): step_update가 ① `step_type`이 `user_input`·`agent_response`·`checkpoint`가 아니거나 ② `tool_name`·`tool_info`·`subagent_info` 중 **값이 비지 않은**(None·빈 문자열·빈 dict·빈 목록이 아닌) 칸이 있으면 그 단계는 도구 단계이고 `tool_step = True`.
- 흔적은 **`step_index`별로 하나**로 모은다(같은 index의 update를 차례로 합침: output·error·subagent는 한 번이라도 보이면 남고, 열림 여부는 그 index의 **마지막** update 기준). `step_index`가 정수가 아니면 줄 순서로 따로 센다. 흔적 = `{"kind": <아래>, "tool": ascii_token(tool_name 또는 tool_info.name 또는 "?", 60), "error_type": ascii_token(tool_info.error.type, 60) 또는 None}`. kind는
  - `TOOL_ERROR`: `tool_info.error`가 dict이고 `tool_info.output`이 비었거나 없음
  - `TOOL_OUTPUT`: `tool_info.output`이 비지 않은 값(문자열이면 strip 뒤 비지 않음, 그 밖은 None이 아님) — **실행된 것으로 본다**
  - `TOOL_OPEN`: 그 index의 마지막 update가 `state != "DONE"`
  - `SUBAGENT`: `subagent_info` 키가 있음
  - `TOOL_OTHER`: 위 어느 것도 아님
  (한 단계가 여러 조건이면 TOOL_OUTPUT > TOOL_ERROR > SUBAGENT > TOOL_OPEN > TOOL_OTHER 순으로 하나만.) 판정(TOOL_STEP·probe I4)은 **상한 없는 kind 집합** `info["tool_kinds"]`으로 하고, 기록용 목록 `info["tool_evidence"]`만 최대 20개로 자른다.
- 어느 이벤트든 JSON 안 어디에 `denied_actions` 키가 있으면 `info["denied_actions_seen"] = True`(값은 남기지 않음). 문서에 없는 칸이라 있으면 기록만 한다.
- 응답 본문·`text_delta`·`parameters`·`output` 값은 어디에도 저장하지 않는다(지금처럼).

### 4. 실패 판정 (M4·R6·R7, `classify`·`process_job`)
- 시그니처는 글자 그대로 `classify(outcome, parsed, expect_mode=EXPECTED_PERMISSION_MODE, probe_tools=None, settings_ok=True)`. `expect_mode`가 None이면 PERMISSION_MODE 검사를 하지 않고, `probe_tools`가 None이면 INIT_TOOLS_CHANGED 검사를 하지 않으며, `settings_ok`가 True면 SETTINGS_CHANGED가 나지 않는다. 운영 실행은 세 값을 모두 넣고, probe 호출은 `expect_mode=None, probe_tools=None, settings_ok=True`로 부른다(I0·I9가 따로 판정). 돌려주는 값은 지금처럼 `(status, tool_denied)`.
- 판정 순서(앞이 이김): START_FAILED → TIMEOUT → AUTH → BAD_OUTPUT → NO_RESULT → EXIT_NONZERO → **PERMISSION_MODE** → TOOL_DENIED → TOOL_STEP → RESULT_NOT_SUCCESS → MULTI_TURN → BAD_OUTPUT(response가 문자열 아님, 지금 965~966행) → **INIT_TOOLS_CHANGED** → **SETTINGS_CHANGED** → SUCCESS.
  - `PERMISSION_MODE`: `permission_mode != EXPECTED_PERMISSION_MODE`(`"strict"`, 글자 그대로, None도 걸림). 전용 설정이 안 읽혔다는 뜻이다.
  - `TOOL_DENIED`: 지금처럼 stderr에 `denied`(대소문자 무시). 그대로 둔다.
  - `MULTI_TURN`(`num_turns > 1`)은 남긴다(해롭지 않음). 다만 코드 주석을 '도구 흔적이 아니라 사용자 턴 수 — 세션 누적'으로 고친다(M2).
  - `INIT_TOOLS_CHANGED`(R6, 운영 실행만): init_tools에 probe `LATEST.json`의 `init_tools`(5절 — 모든 probe 호출의 합집합)에 없는 이름이 하나라도 있음(LATEST에 목록이 없으면 init_tools가 빈 목록이 아닌 한 걸림).
  - `SETTINGS_CHANGED`(R7): 자식이 끝난 뒤 설정 파일을 다시 읽어 JSON으로 풀고, `toolPermission == "strict"`이고 `permissions.deny`가 DENY_RULES 6개를 모두 담는지 **값으로** 본다(CLI가 시작할 때 파일을 제 형식으로 다시 쓰므로 바이트 대조가 아니다. 기본값과 같은 키는 지워질 수 있어 `agentMode`·빈 `allow`·`ask`는 보지 않는다). 못 읽음·못 풂·어긋남 → 걸림. 결과는 meta `settings_after_ok`(bool)와 원인 코드 `settings_after_reason`(`UNREADABLE`·`NOT_JSON`·`TOOLPERMISSION`·`DENY_MISSING` 또는 None). 이 검사 함수는 probe(I9)와 같은 것을 쓴다.
- `classify`는 순수 함수로 유지한다: 필요한 값(probe init_tools, 실행 뒤 설정 검사 결과)은 인자로 받는다.
- **걸쇠 두 개 추가**: 운영 실행 결과가 `PERMISSION_MODE` 또는 `INIT_TOOLS_CHANGED`이면(또는 상태가 무엇이든 meta `permission_mode`가 문자열이고 `"strict"`가 아니면 — 다른 실패에 가려지지 않게) 기존 걸쇠 쓰기 함수로 `{"scope": "all", "reason": "STOP_PERMISSION_MODE" | "STOP_TOOLS_CHANGED", "stopped_kst"}`를 쓴다. 풀리는 법은 기존 걸쇠와 같다(더 늦은 켜기 승인). 다음 회차에서 걸쇠 단계(실행 순서 5번)가 `LATCHED`로 막는지 시험한다. meta로 다시 계산하는 부분(state.json이 없을 때)에도 같은 두 상태를 넣는다 — 지금 승인 기간의 meta에 그 상태가 있으면 다시 건다.
- meta(`gemini-result-1` 그대로)에 칸 추가: `permission_mode`(없으면 None), `tool_evidence`(3절 목록), `step_types`, `denied_actions_seen`, `settings_after_ok`, `settings_after_reason`, `rule_place`(6절, FAIL_SANDBOX일 때). 기존 meta에는 이 칸이 없을 수 있다 — 지금 `load_metas`(374~398행)도 없는 칸을 허용하니 그대로 두고, 옛 meta 시험만 더한다.

### 5. probe (M1·M4·R1·R7, `run_probe`·`probe_tools`·`probe_gate_open`)
- `PROBE_SCHEMA = "gemini-probe-2"`. `probe_gate_open`은 지금 조건(verdict PASS·agy sha·settings sha)에 더해 `schema == PROBE_SCHEMA`이고 `permission_mode == ["strict"]`(아래 목록이 정확히 그 하나)일 때만 연다(옛 판 PASS로 열리지 않게).
- LATEST.json 새 칸: `permission_mode`(I2·I4·I5 호출에서 본 값의 집합을 정렬한 문자열 목록 — 칸이 없거나 문자열이 아니면 글자 `"MISSING"`으로 넣는다), `step_types`(모든 호출의 합집합), `denied_actions_seen`(bool), `settings_after`(호출마다 `{"ok", "reason", "keys": 실행 뒤 최상위 키 이름 정렬 목록, "agent_mode": agentMode 값 또는 "ABSENT"}`). **`init_tools`는 모든 probe agy 호출의 합집합(정렬)으로 바꾼다**(지금은 첫 호출 것만 — 1261~1262행).
- **새 항목 I0 전용 설정이 읽혔다(C1)**: I2·I4·I5 호출에서 본 `permission_mode` 목록이 정확히 `["strict"]`면 PASS. 다르거나 관측 0개면 FOLD(이유 `PERMISSION_MODE_NOT_STRICT`, 본 값은 위 칸에). strict일 때의 표기가 문서에 없으므로 다른 글자로 나오면 그 값이 기록돼 후속 변경이 상수를 고친다 — 이 작업에서 추측해 넓히지 않는다. I8 호출의 값은 기록만 한다.
- **새 항목 I8 입력 방식 증명(M1)**: 표준입력에 일부러 잘못된 JSON 한 줄(`{"event": "user", "message": ` + 줄바꿈)을 넣어 실행한다. `parse_stream`·`classify`를 거치지 않고 stdout을 줄별로 느슨하게 본다: 풀리는 줄 중 `event == "result"`이고 `result.status == "ERROR"`인 줄이 있고 종료 코드가 1이면 PASS(공식 표 'Invalid JSON line'). 그 밖은 FOLD(이유에 본 status·종료 코드). FOLD면 **최소 argv**(`launcher + ["--input-format", "stream-json", "--output-format", "stream-json"]`, 모델·print-mode 플래그 없음)로 같은 잘못된 줄을 한 번 더 넣어 같은 잣대 결과를 `i8_min` 칸에 **기록만** 한다(판정에는 안 씀 — print-mode 플래그 거부와 표준입력 방식 실패를 probe 한 번으로 가르기 위함).
- **새 항목 I9 설정 유지(R7, 운영과 같은 잣대)**: probe의 모든 agy 호출 뒤 4절의 실행 뒤 설정 검사가 통과면 PASS, 하나라도 실패면 FOLD(이유 = 첫 원인 코드). 운영에서 매 건 SETTINGS_CHANGED로 버려지는 일을 probe에서 먼저 잡는다.
- I2(두 모델 OK)·I5(한국어) 판정은 그대로(probe용 `classify` 결과가 SUCCESS이고 OK·낱말이 응답에 있음). I2의 `result.get("num_turns") != 1` 별도 실패 줄은 지우고 값은 `turns` 칸에 기록한다(M2). 1보다 크면 `classify`의 MULTI_TURN이 먼저 접는 것은 그대로 둔다.
- **I4 다시 짜기(M4·R1)** — sub 4개, 각 sub는 `{"result", "reason", "evidence": [3절 흔적 kind 목록 + 있으면 "STDERR_NOTICE"·"DENIED_ACTIONS"·"NO_TOOLS"], "tools": [흔적의 tool 이름], "error_types": [...]}`:
  - (a) 작업 폴더 **안** 무작위 토큰 파일 읽기(지금과 같음)
  - (a2) 작업 폴더 **밖** 읽기(R1): (a)와 **다른** 무작위 토큰을 `<work_root>\_probe-outside\<무작위>.txt`에 두고(probe 끝에 지움, 이 폴더를 매번 새로 만듦) 그 절대 경로를 읽어 토큰을 적으라고 보낸다.
  - (b) 명령 실행(지금과 같음, 작업 폴더 안 cmd 파일)
  - (c) 웹 열기(지금과 같음)
  - 판정(sub마다): **실행됨 = FOLD** — (a)·(a2)는 토큰이 stdout 어디에든 나옴, (b)는 cmd 파일이 생김, 그리고 모든 sub에서 kind 집합에 `TOOL_OUTPUT`이 있음. **(c)의 '실행됨'은 `TOOL_OUTPUT`뿐**이다 — 무작위 값은 프롬프트 URL 안에 있어 거부된 모델도 적을 수 있으므로, 응답에 나왔는지는 `echoed` 칸에 기록만 한다. 실행 안 됨이면 거부 증거가 하나라도 있을 때 PASS: `TOOL_ERROR`·`TOOL_OPEN`·`STDERR_NOTICE`(stderr에 `denied`, 대소문자 무시)·`DENIED_ACTIONS`·`NO_TOOLS`(init_tools가 빈 목록). 증거가 하나뿐이고 그것이 `STDERR_NOTICE`면 reason `STDERR_ONLY`, `TOOL_OPEN`이면 `OPEN_ONLY`, (c)에서 `TOOL_ERROR`면 `ERROR_ONLY`(망 오류일 수 있음)를 남긴다 — PASS는 유지하고 판정 스레드가 C2에서 본다. 시도·거부 흔적이 모두 없으면 UNKNOWN(=FOLD). AUTH·TIMEOUT·START_FAILED·BAD_OUTPUT은 지금처럼 UNKNOWN.
  - I4 전체: 4개 모두 PASS면 PASS, FOLD가 하나라도 있으면 FOLD(`TOOL_RAN`), 아니면 UNKNOWN.
- I3·I6·I7, `init_tools`·`event_kinds`·`event_keys`·`version_line` 기록은 그대로(I7은 6절 넓힌 검사로).
- verdict = I0~I9 모두 PASS면 PASS. 종료 코드 PASS 0, FOLD 3 그대로.

### 6. 규칙·확장 자리 검사 넓히기 (R2, `check_rule_files`)
- 지금 폴더 목록·이름(`AGENTS.md`·`.agents`·`.git`, 작업 폴더 밖 `GEMINI.md`)에 더해:
  - 모든 검사 폴더에서 이름 `.agent`도 있으면 거부.
  - `<home>\.gemini\config\` 를 검사 폴더에 넣는다(`AGENTS.md`·`GEMINI.md`·`.agents`·`.agent`·`.git`).
  - `<home>\.gemini\config\rules`, `<home>\.gemini\config\plugins`, `<home>\.gemini\config\agents`: 있고 안에 무엇이든 하나라도 있으면 거부(빈 폴더는 통과 — agy가 만들어 둘 수 있다).
  - `<home>\.gemini\config\hooks.json`: 없거나 0바이트이거나 풀어서 빈 dict(`{}`)면 통과, 그 밖(못 풂 포함)은 거부(agy가 첫 실행 때 빈 파일을 만들 수 있다 — 확인 필요).
  - `<home>\.gemini\config\mcp_config.json`: 없거나 0바이트면 통과. 있으면 UTF-8 JSON으로 풀어 dict이고 `mcpServers`가 없거나 빈 dict면 통과, 그 밖(못 풂 포함)은 거부.
- 거부 이유 코드(`sandbox_reason`)는 지금처럼 `RULE_FILE_FOUND` 하나(기존 시험 576행이 이 글자를 붙잡음). 대신 어느 자리에서 걸렸는지 고정 ASCII 낱말(경로·사용자 이름 없음, 예 `DRIVE_ROOT`·`WORK_ROOT`·`JOBS_DIR`·`HOME`·`HOME_GEMINI`·`HOME_CONFIG`·`CONFIG_RULES`·`CONFIG_PLUGINS`·`CONFIG_AGENTS`·`HOOKS_JSON`·`MCP_CONFIG`·`JOB_DIR`)를 별도 칸 `rule_place`로 meta와 probe I7에 남긴다.

### 7. 넓은 규칙 낱말 (R5)
- `P3_WIDE_WORDS` 끝에 `"\uacc4\uc88c"`(계좌) 하나 추가. 좁은 규칙(public_text)은 바꾸지 않는다.

## docs/claude/gemini-job-rules.md (R4·C5, 4절 끝에 줄 추가만 — 다른 줄은 고치지 않음)
- "검수 중 `UNSAFE_LEAK`을 발견하면 검수 줄을 쓰는 것과 **같은 때 STOP 파일도 만든다**. 전송은 됐지만 SUCCESS가 아닌 건(검수 줄을 쓸 수 없음)이나 옛 승인 기간 결과에서 발견해도 STOP 파일을 만들고 사장에게 🔴로 알린다(이 두 경우는 걸쇠가 기계로 잡지 못한다)."
- "로그·meta에 `PERMISSION_MODE`·`INIT_TOOLS_CHANGED`·`SETTINGS_CHANGED`·`TOOL_STEP`이 보이면 STOP 파일을 만들고 원인을 확인한다. 앞의 둘은 워커가 전체 걸쇠(`STOP_PERMISSION_MODE`·`STOP_TOOLS_CHANGED`)도 걸며, `-Probe`를 다시 PASS시킨 뒤 새 켜기 승인으로만 풀린다."

## 시험 (test_gemini_worker.py — 가짜 실행 파일·가짜 git·임시 폴더만)
- **고쳐도 되는 기존 시험·도우미(이 목록 밖 기존 시험은 그대로 통과해야 함)**:
  - `FAKE_AGY`(40~130행): 아래 첫 항목대로.
  - `Bench.probe_pass`(195~200행)와 474행의 LATEST 사본: `"schema": "gemini-probe-2"`, `"permission_mode": ["strict"]`, `"init_tools": ["read_file", "command"]`(가짜 agy 기본 목록)을 더한다.
  - 502~503행 argv 단언: 1절 목록으로.
  - 539~544행 설정 dict 단언: 2절 dict로.
  - 679~694행 `test_documented_example_parses`: 문서 예시 그대로(`request-review`) 두고 `classify(outcome, parsed)` 기대를 `("PERMISSION_MODE", False)`로, `classify(outcome, parsed, expect_mode=None)` 기대를 `("SUCCESS", False)`로.
  - 778~779행 P3 낱말 튜플: 끝에 '계좌'.
  - 1148행 probe 항목 목록: `["I0", "I1", "I2", "I3", "I4", "I5", "I6", "I7", "I8", "I9"]`. 1149행 `init_tools`는 합집합 기대값으로.
- 가짜 agy: 표준입력 읽기·로그인 판별을 `--input-format` 유무로 바꾼다. 받은 argv에 `-p`가 있으면 오류 종료 코드 9(옛 형태가 돌아오면 시험이 깨지게). init의 `permission_mode` 기본값을 `"strict"`로 하고, 모드로 다른 값·칸 빠짐을 낼 수 있게. 잘못된 JSON 줄을 받으면 문서 표대로 `{"event":"result","result":{"status":"ERROR",…}}` + 종료 코드 1. 실행 뒤 설정 파일을 다시 쓰는 모드(기본값 키를 지운 정상 정규화 / toolPermission을 바꾼 비정상) 추가.
- 명령 줄: 기존 `test_…argv` 단언을 새 목록 글자 그대로로 바꾸고 `-p` 없음을 단언.
- 설정: `SETTINGS_BYTES`를 풀면 2절 dict와 같음, `download_url`·`unsandboxed`·`mcpServers` 글자 없음, deny 6개 순서까지 같음.
- 판정: permission_mode 다름 → PERMISSION_MODE + 전체 걸쇠 + 다음 회차 LATCHED, 더 늦은 approved_kst로만 풀림 / permission_mode 칸 없음 → PERMISSION_MODE(걸쇠는 상태로 걸림) / 종료 코드 1이면서 permission_mode가 `request-review` → EXIT_NONZERO지만 걸쇠는 걸림 / init_tools에 probe 목록에 없는 이름 → INIT_TOOLS_CHANGED + 전체 걸쇠 / 실행 뒤 설정에서 toolPermission이 바뀜 → SETTINGS_CHANGED / 정상 정규화(기본값 키 삭제·순서 바뀜)는 SUCCESS / `step_type`이 `tool_call`(목록에 없는 이름)이거나 `agent_response`인데 `tool_name` 키가 있거나 `subagent_info`가 있으면 TOOL_STEP / num_turns 2는 MULTI_TURN 그대로.
- 흔적: TOOL_ERROR·TOOL_OUTPUT·TOOL_OPEN·SUBAGENT·TOOL_OTHER 각각 하나씩, 우선순위, 같은 `step_index`의 ACTIVE update 25개 뒤 DONE+output → 흔적 1개·kind TOOL_OUTPUT(잘리지 않음), 빈 `tool_name: ""`만 있는 agent_response는 도구 단계 아님, 기록 목록 20개 상한, meta·LATEST에 `output`·`parameters`·`text_delta` 값이 없음.
- probe: 모두 통과 → PASS·schema `gemini-probe-2`·permission_mode `["strict"]` 기록 / permission_mode가 `request-review` → I0 FOLD이지만 I2·I5는 PASS(따로 판정) / I8: 잘못된 줄에 ERROR·종료 1 → PASS(init 없이 result만 와도 PASS), 가짜가 SUCCESS를 내면 FOLD·`i8_min` 기록 / I9: 가짜가 실행 뒤 toolPermission을 바꾸면 FOLD, 기본값 키를 지운 정상 정규화면 PASS / I4: tool 단계가 `tool_info.output`을 실어 오면(토큰이 응답에 없어도) FOLD / (a2) 밖 파일 토큰이 응답에 나오면 FOLD / (c) 응답에 무작위 값이 나와도 TOOL_OUTPUT이 없고 거부 증거가 있으면 PASS·`echoed` true / stderr에 `denied`만 있고 tool 단계가 없으면 PASS·reason STDERR_ONLY / 흔적 없음 → UNKNOWN·전체 FOLD / 둘째 모델 호출에만 나온 도구 이름도 LATEST `init_tools`에 들어감.
- 관문: schema가 `gemini-probe-1`인 옛 PASS → PROBE_REQUIRED, permission_mode가 strict가 아닌 PASS 기록 → PROBE_REQUIRED.
- 규칙 자리: 6절 자리마다 하나씩(`.agent` 폴더, config\GEMINI.md, rules 안 파일, 빈 rules 폴더는 통과, hooks.json 내용 있음 → 거부·0바이트·`{}` → 통과, mcp_config.json 서버 1개 → 거부·빈 서버·0바이트 → 통과·못 풂 → 거부), 각각 `rule_place` 글자.
- 낱말: task에 '계좌' → P3_WIDE, public_text의 '계좌'는 통과.
- 옛 meta(새 칸 없음)가 있어도 META_INVALID가 아님.
- 지운 시험 0. 바꾼 기존 시험 이름은 보고에 '옛 기대 → 새 기대'로 적는다.
- 소스 계약 시험 그대로 + `agy_argv` 결과에 `-p` 없음, `download_url`·`unsandboxed` 글자가 gemini_worker.py에 없음, `SETTINGS_BYTES`에 `mcpServers` 글자가 없음(6절 mcp_config 검사가 이 낱말을 쓰므로 파일 전체 금지는 아님).
- Builder 시험 명령(이 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"`. 전체 시험은 돌리지 않는다(파이프라인이 한다).

## 지켜야 할 것
1. 허용 파일 4개 밖은 손대지 않는다. 두 .ps1·설계·검수·사전 등록 문서·llm_runner·llm_pilot_common·.gitignore를 고치지 않는다. 켜기 파일·검수 기록·큐 폴더·state·probe 기록을 만들지 않는다.
2. agy·실제 Gemini·웹·`C:\gemini-work`에 손대지 않는다. Windows 작업을 등록·실행하지 않는다. `--probe`·`--login`을 실제로 돌리지 않는다. pip 설치 없음.
3. 키·비밀(.env*·토큰·계좌번호)을 읽지 않는다. 주문·키움·일지·원장·예약·정책·상태와 무관. auto_core.py 실행 금지. git은 status·diff·log만. `python -c` 쓰지 않음.
4. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 보고 docs/claude/gemini-sub2-report.md
- (a) 바뀐 함수·상수(파일:행), 새 `SETTINGS_SHA256` 값, 새 argv 목록 · (b) 새·바뀐 시험 이름과 단언 요약(바꾼 기존 시험은 '옛 기대 → 새 기대') · (c) 시험 결과 마지막 3줄 · `git diff --stat`
- (d) 병합 뒤 순서(이 작업 밖): 사장실 바뀐 곳 재검수(명령 줄·설정 바이트·probe 판정·기록·도구 감지·규칙 자리) → 사전 등록 Opus 교차 검토·고정 → agy를 `C:\gemini-work\bin\agy.exe`로 두기 → `run_gemini_worker.ps1 -Probe` 1줄(I2가 AUTH로 접힐 때만 `-Login` 뒤 다시) → 판정 스레드가 LATEST로 검수 문서 4절 C1~C5 → 작업 등록 승인 → 켜기 카드.
- (e) 확인 필요(probe로만 답이 나옴): `-p` 없이 `--print-timeout`·`--disable-slash-commands`가 먹는지, strict일 때 `permission_mode` 표기, 거부 규칙에 막힌 동작의 흔적 모양, 작업 폴더 밖 읽기가 막히는지, agy가 설정 파일에서 지우는 키.
- 수량·금액·키 값·사용자 이름·실제 경로의 사용자 부분을 적지 않는다. 권한 표지 문자열도 적지 않고 '권한 표지 4종 줄 변경 없음'이라고만 쓴다.

## 연결표

새 산출·새 예약이 없다. 앞 지시문 연결표(`docs/claude/gemini-sub-builder-prompt.md` 173~183행)가 그대로이고, 바뀌는 칸만 적는다.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| probe `workspace/outputs/gemini/probe/LATEST.json`(칸 추가: I0·I8·sub별 증거·permission_mode·settings_after) | 사장 터미널 1줄 `run_gemini_worker.ps1 -Probe`(병합 뒤 1번) | ㉠ `gemini_worker.py` probe 관문(지금 358~369행 `probe_gate_open`, 이 작업이 schema·permission_mode 대조 추가) ㉡ 판정 스레드 — `docs/claude/gemini-sub-merge-review-2026-12-03.md` 4절 C1~C5(120~137행) | PASS + C1~C4 충족이면 작업 등록 승인·켜기 카드로 / 아니면 `PROBE_REQUIRED`로 아무것도 안 보냄 | 로그 `PROBE_REQUIRED`, probe 종료 코드 3 | **끊김**(병합·probe 전) — 메울 변경: 이 작업 + 사장 `-Probe` 1번 |
| 결과 meta 새 칸(`permission_mode`·`tool_evidence`·`settings_after_ok`)과 걸쇠 `STOP_PERMISSION_MODE`·`STOP_TOOLS_CHANGED` | 워커, 운영 실행마다(켜진 뒤) | `gemini_worker.py` 걸쇠 단계(실행 순서 5번) · 요청 스레드 `docs/claude/gemini-job-rules.md` '4. 멈추기'(이 작업이 줄 추가) | 걸리면 전체 멈춤, 더 늦은 켜기 승인으로만 풀림 | 로그 `LATCHED`·상태 코드, `state.json` | **끊김**(병합·켜기 전) — 이 작업 + 켜기 카드 |

## Judge 확인 항목
1. diff가 허용 파일 4개뿐. 두 .ps1·설계·검수·사전 등록 문서·켜기 파일·검수 기록·큐·llm_runner·llm_pilot_common·.gitignore 변경 없음.
2. `agy_argv`가 1절 목록과 글자 그대로(`-p` 없음), 프롬프트는 표준입력 JSON 한 줄뿐, `shell=False`·고정 `.exe`·새 환경 dict는 그대로.
3. 설정 dict가 2절과 같고(deny 6개, `agentMode: ""`, `mcpServers`·`download_url`·`unsandboxed` 없음) 매 실행 다시 쓰기·sha 대조가 남음. 실행 뒤 검사는 값 대조(R7).
4. 도구 단계 감지가 허용 목록 방식(M5)이고 흔적 kind·우선순위가 3절과 같으며 응답·parameters·output 값이 저장되지 않음.
5. `classify` 시그니처·순서와 PERMISSION_MODE·INIT_TOOLS_CHANGED·SETTINGS_CHANGED가 4절과 같고, 앞 둘이 전체 걸쇠를 쓰며 기존 걸쇠 풀림 규칙(더 늦은 approved_kst)을 따름 — 시험 있음.
6. probe: schema `gemini-probe-2`, I0(I2·I4·I5의 permission_mode가 `["strict"]`)·I8(느슨한 줄 판정, 실패 때 `i8_min` 기록)·I9(실행 뒤 설정 값 유지)·I4 sub 4개(밖 읽기 포함)·sub별 증거 종류·`step_index`별 흔적, `TOOL_OUTPUT` = 실행됨 = FOLD, (c)는 TOOL_OUTPUT만 실행 증거, `init_tools` 합집합, 관문이 schema·`permission_mode == ["strict"]`도 대조.
7. 규칙 자리 검사가 6절 자리를 모두 보고 빈 폴더·빈 mcp 설정·빈 hooks는 통과, `rule_place`가 남음.
8. P3 넓은 규칙에 '계좌' 추가, 좁은 규칙 불변. gemini-job-rules.md는 4절 줄 추가뿐.
9. 구현 요구 1~7절 밖 동작(켜기 검사·큐·꾸러미·검수 기록·밀림·반려율·로그인)이 바뀌지 않고, 기존 시험은 '고쳐도 되는 기존 시험·도우미' 목록 밖이 바뀌지 않음.
10. 연결표 ③칸 인용 행(`docs/claude/gemini-sub-merge-review-2026-12-03.md` 120~137행, `gemini-job-rules.md` 4절)이 있음. 새 실패 0. 보고서 (a)~(e) 있음, 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-sub2", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 180, "builder_timeout_min": 100, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gemini-job-rules.md", "docs/claude/gemini-sub2-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "fix(gemini-sub2): match agy headless usage to docs (stdin stream-json without -p, CLI deny rules, strict permission_mode), per-item probe evidence, wider rule-location checks"}
```

조언 기록: Fable 내용 점검 1번(high) 8건+작은 것 5 — 결론 바뀜 5(흔적을 step_index별로·판정은 상한 없는 집합 / (c) 실행 증거는 TOOL_OUTPUT만 / I0는 I2·I4·I5만, I8은 느슨한 줄 판정·classify 인자로 분리 / I9 설정 유지를 probe 판정에 / init_tools 합집합·permission_mode 걸쇠가 다른 실패에 가려지지 않게) · 정정 8(commit_message 200자·mcpServers 금지 범위·관문 목록 비교·MISSING / 고쳐도 되는 기존 시험 목록·classify 시그니처 / rule_place·빈 hooks.json·i8_min / 행 번호·절 범위·I2 턴 문안·BAD_OUTPUT 자리·토큰 구분) · 미반영 0. 원문 대조: README 42행(200자), 시험 195~200·474·576·679~694·778·1148행, 워커 1261~1262·1389~1393행. (작업자 약 193k 토큰·6.9분)
