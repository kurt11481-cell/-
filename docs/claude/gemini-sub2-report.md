---
id: gemini-sub2-report
title: "gemini-sub2 Builder 보고 — agy 사용법 공식 문서 맞춤·probe 증거 종류별 기록(꺼진 채 유지)"
date: 2026-12-03
source: "지시문 docs/claude/gemini-sub2-builder-prompt.md · 공통 규칙 tools/dev_pipeline/builder-rules.md"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 켜기 파일·검수 기록·큐·state·probe 기록을 만들지 않음 · agy·웹 실행 없음 · Windows 작업 등록·실행 없음"
---

## (a) 바뀐 함수·상수 (gemini_worker.py, 작업 트리 행 번호)

| 자리 | 바뀐 것 |
|---|---|
| 89 `PROBE_SCHEMA` | `"gemini-probe-1"` → `"gemini-probe-2"` |
| 92 `EXPECTED_PERMISSION_MODE` | 새로, `"strict"` |
| 114 `DENY_RULES` | 6개 `read_file(*)`·`write_file(*)`·`read_url(*)`·`execute_url(*)`·`command(*)`·`mcp(*)` (CLI 표와 글자 일치, 지운 두 규칙의 이름은 소스에 남기지 않음) |
| 115~117 `SETTINGS_OBJ` | `{"toolPermission": "strict", "agentMode": "", "permissions": {"allow": [], "ask": [], "deny": [6개]}}` — MCP 서버 칸 삭제. 바이트 식·매 실행 다시 쓰기·sha 대조 그대로 |
| 122~130 새 상수 | `RULE_NAMES`(`.agent` 추가), `CONFIG_NONEMPTY_PLACES`, `PLAIN_STEP_TYPES`, `TOOL_EVIDENCE_MAX = 20`, `DENIAL_EVIDENCE`, `LATCH_STATUSES` |
| 167~169 `P3_WIDE_WORDS` | 끝에 `"\uacc4\uc88c"`(계좌) |
| 181 `SandboxError` | `place` 인자(고정 ASCII 자리 낱말) 추가 |
| 375 `probe_gate_open` | `schema == PROBE_SCHEMA`이고 `permission_mode == ["strict"]`일 때만 엶 |
| 392 `probe_init_tools` | 새로 — LATEST `init_tools`(문자열 목록이 아니면 `[]` → 어떤 도구든 걸림) |
| 437 `base_meta` | 칸 추가 `permission_mode`·`tool_evidence`·`step_types`·`denied_actions_seen`·`settings_after_ok`·`settings_after_reason`·`rule_place` |
| 611 `meta_latch_reason`, 623 `stop_reason_from_metas` | 새로 — meta 하나/승인 기간 meta로 전체 걸쇠 이유 계산(`STOP_PERMISSION_MODE`·`STOP_TOOLS_CHANGED`; permission_mode가 문자열이고 strict가 아니면 상태와 무관하게 걸림) |
| 635 `relatch_leak_from_metas` | 유출에 더해 위 두 이유도 다시 검(검수 기록이 망가졌을 때) |
| 849 `check_settings_after` | 새로 — 실행 뒤 설정 값 대조(R7): `UNREADABLE`·`NOT_JSON`·`TOOLPERMISSION`·`DENY_MISSING`, `keys`·`agent_mode`(없으면 `ABSENT`) 기록. 운영·probe 같은 함수 |
| 900~956 `_json_file_accepted`·`_hooks_empty`·`_mcp_empty`·`check_rule_files` | 6절 자리 전부, `rule_place` 낱말 `DRIVE_ROOT`·`WORK_ROOT`·`JOBS_DIR`·`HOME`·`HOME_GEMINI`·`HOME_CONFIG`·`JOB_DIR`·`CONFIG_RULES`·`CONFIG_PLUGINS`·`CONFIG_AGENTS`·`HOOKS_JSON`·`MCP_CONFIG`. 이유 코드는 `RULE_FILE_FOUND` 하나 그대로 |
| 989 `agy_argv` | 아래 새 argv |
| 1029~1086 `_filled`·`_has_key`·`_merge_step`·`_evidence_kind` | 새로 — 허용 목록 방식 도구 단계 판정, `step_index`별 흔적 합치기, kind 우선순위 |
| 1087 `parse_stream` | 새 칸 `permission_mode`(첫 init)·`tool_evidence`(최대 20)·`tool_kinds`(상한 없는 집합)·`step_types`·`denied_actions_seen`. 옛 `tool_step_open` 삭제(probe 판정이 kind로 바뀜) |
| 1175 `classify` | 시그니처 `classify(outcome, parsed, expect_mode=EXPECTED_PERMISSION_MODE, probe_tools=None, settings_ok=True)`, 순서 START_FAILED → TIMEOUT → AUTH → BAD_OUTPUT → NO_RESULT → EXIT_NONZERO → PERMISSION_MODE → TOOL_DENIED → TOOL_STEP → RESULT_NOT_SUCCESS → MULTI_TURN → BAD_OUTPUT → INIT_TOOLS_CHANGED → SETTINGS_CHANGED → SUCCESS. MULTI_TURN 주석을 '사용자 턴 수, 세션 누적'으로(M2) |
| 1271 `process_job` | meta를 돌려줌. 보내기 전 `probe_init_tools`, 끝난 뒤 `check_settings_after`, meta 새 칸, FAIL_SANDBOX에 `rule_place` |
| 1336 `run_once` | 6단계: 유출 다음에 `stop_reason_from_metas(…, include_leak=False)`로 다시 걸기(state.json 없을 때) / 9~11단계 뒤: `meta_latch_reason`이면 기존 `write_state`로 `{"scope": "all", "reason", "stopped_kst"}` 쓰고 로그 한 줄 |
| 1510 `run_probe` | `call`이 모든 호출의 kinds·keys·step_types·denied_actions·`init_tools` **합집합**·실행 뒤 설정 검사를 모음, I2·I4·I5만 permission_mode 집계. I2의 턴 수 별도 실패 줄 삭제 → `turns` 칸. 새 I0·I8·I9, I7에 `rule_place`. LATEST 새 칸 `permission_mode`·`step_types`·`denied_actions_seen`·`settings_after`(호출 이름별) |
| 1661~1702 `_sub_evidence`·`judge_tool_sub`·`_sandbox_sub` | 새로 — I4 sub 판정(5절) |
| 1703 `probe_tools` | sub 4개 a·a2·b·c. a2는 `<work_root>\_probe-outside\<무작위>.txt`(매번 새로 만들고 끝에 지움), c는 `TOOL_OUTPUT`만 실행 증거 + `echoed` 기록 |
| 1770~1824 `PROBE_BAD_LINE`·`_loose_error_result`·`probe_input_format` | 새 I8. 실패면 최소 argv로 한 번 더 → `i8_min` 기록만 |

- 새 argv: `launcher + ["--input-format", "stream-json", "--output-format", "stream-json", "--model", <model>, "--print-timeout", "10m", "--disable-slash-commands"]` (`-p` 없음, 프롬프트는 표준입력 JSON 한 줄뿐).
- 새 `SETTINGS_SHA256` 값: **확인 필요** — 값은 import 때 `hashlib.sha256(SETTINGS_BYTES)`로 계산된다. 이 Builder 세션에서는 해시를 찍는 명령(셸 here-doc·PowerShell·임시 파일)이 권한 문제로 막혀 글자로 적지 못했다. 시험 `test_settings_file_rewritten_every_run`이 `SETTINGS_SHA256 == sha256(SETTINGS_BYTES)`를 붙잡고, 바이트는 위 dict의 `json.dumps(indent=2) + "\n"`(ASCII) 그대로다. 재검수 때 `gw.SETTINGS_SHA256`를 한 번 출력해 적으면 된다.
- docs/claude/gemini-job-rules.md: 4절 끝에 줄 2개 추가만(UNSAFE_LEAK 때 STOP 파일 / PERMISSION_MODE·INIT_TOOLS_CHANGED·SETTINGS_CHANGED·TOOL_STEP 때 STOP 파일·걸쇠 풀림 조건). 다른 줄 변경 없음.

### 지시문이 정하지 않아 고른 것 (Judge가 볼 곳)
1. 운영 걸쇠의 `stopped_kst`는 다른 걸쇠와 같이 **회차 시작 시각**(`now`).
2. I9는 I1의 `--version` 호출도 포함한 **모든 agy 호출**을 본다. 호출이 0개면 FOLD `NO_CALLS`.
3. `init_tools` 합집합에는 I8 호출에서 init이 나오면 그것도 들어간다('모든 probe agy 호출').
4. I0 관측 0개면 FOLD, 이유는 같은 `PERMISSION_MODE_NOT_STRICT`.
5. I4의 '증거가 하나뿐'은 **거부 증거 낱말**(`DENIAL_EVIDENCE`) 중 개수로 센다(`TOOL_OTHER`·`SUBAGENT`는 세지 않음).
6. I8은 판정을 느슨한 줄 읽기로만 하고, `parse_stream`은 기록용(I8 permission_mode, step_types, init_tools 합집합)으로만 돌린다.
7. `rules`·`plugins`·`agents` 자리가 폴더가 아닌 파일이면 거부, `hooks.json`·`mcp_config.json` 자리가 파일이 아니면 거부(fail-closed).
8. `check_settings_after`에서 JSON이지만 dict가 아니면 `NOT_JSON`. `agent_mode`는 문자열이면 ascii 낱말, None·bool·숫자는 그대로, 그 밖은 `NOT_SCALAR`.
9. `permission_mode`는 `init_tools`처럼 **첫 init**에서만 읽는다.

## (b) 시험 (test_gemini_worker.py) — 78 → 121개, 지운 시험 0

### 바꾼 기존 시험·도우미 (옛 기대 → 새 기대)
- `FAKE_AGY`: 표준입력 읽기·로그인 판별 `-p` 유무 → `--input-format` 유무. argv에 `-p`가 있으면 종료 코드 9. init `permission_mode` 기본 `request-review` → `strict`(control로 다른 값·칸 빠짐). 잘못된 JSON 줄 → `{"event":"result","result":{"status":"ERROR",…}}` + 종료 1(control `i8`로 SUCCESS·print-mode 플래그 거부 모드). 실행 뒤 설정 다시 쓰기 모드(`normalize` 기본값 키 삭제·순서·들여쓰기 바뀜 / `loosen` toolPermission 바꿈). probe 도구 단계를 `state: "ERROR"` → `tool_info.error`가 있는 DONE 단계로. 새 모드 `tool_call`·`agent_tool_name`·`agent_subagent`·`agent_empty_tool_name`·`tool_output`·`probe_output`·`probe_outside_leak`·`probe_c_echo`·`probe_stderr_only`, 모델별 도구 목록(`model_tools`). `text_delta` 값 `x` → `td-value-7`(저장 안 됨 확인용).
  - **알림**: 호출 기록 `calls.jsonl`의 `"stdin"`은 이제 잘 짜인 JSON 줄일 때만 글을 담고(I8의 잘못된 줄이면 빈 글), 원래 바이트는 새 칸 `"stdin_raw"`에 둔다. 고칠 수 없는 기존 시험 `test_all_pass_opens_the_gate` 1157~1161행 고리가 `json.loads(call["stdin"])`를 하므로, I8의 잘못된 줄 때문에 그 시험을 고치지 않으려고 가짜 쪽 기록 형식을 나눴다(시험 단언은 약해지지 않음 — 그 고리는 그대로 모든 정상 프롬프트를 검사).
- `Bench.probe_pass`·`test_cmd_wrapper_is_fail_sandbox`의 LATEST 사본: `{verdict, agy_sha256, settings_sha256}` → `+ "schema": "gemini-probe-2", "permission_mode": ["strict"], "init_tools": ["read_file", "command"]`.
- `test_special_characters_reach_stdin_verbatim`: argv `["-p", "--input-format", …, "--print-timeout", "10m"]` → 1절 목록(`--disable-slash-commands` 끝) + `-p` 없음 단언.
- `test_settings_file_rewritten_every_run`: deny 8개 + MCP 서버 칸 → deny 6개 + `agentMode: ""`.
- `test_documented_example_parses`: `classify(outcome, parsed)` `("SUCCESS", False)` → `("PERMISSION_MODE", False)`, 추가 `classify(outcome, parsed, expect_mode=None)` → `("SUCCESS", False)`.
- `test_word_lists_match_the_prompt`: P3 튜플 끝에 '계좌'.
- `test_all_pass_opens_the_gate`: 항목 `I1~I7` → `I0~I9`, `init_tools` `["read_file", "command"]` → 합집합 정렬 `["command", "read_file"]`.

### 새 시험 (43개)
- `Sub2CommandAndSettingsTests`(3): argv 글자 그대로·`-p` 없음 / `SETTINGS_BYTES` dict·deny 순서·지운 낱말 3개 없음·ASCII / `check_settings_after` 정상·정규화 통과·`TOOLPERMISSION`·`DENY_MISSING`·`NOT_JSON`·`UNREADABLE`.
- `Sub2ParseTests`(8): kind 5종 각각·흔적 모양 / 우선순위(OUTPUT>ERROR>SUBAGENT>OPEN>OTHER, 공백 output은 OTHER, output 0은 OUTPUT) / 같은 index ACTIVE 25개 뒤 DONE+output → 흔적 1개 TOOL_OUTPUT, 열림은 마지막 update 기준 / 정수가 아닌 index는 줄별 / 기록 목록 20개 상한·kind 집합은 상한 없음 / 평범한 단계·빈 칸(`tool_name: ""` 등)은 도구 단계 아님, `tool_call`·`tool_name`·`subagent_info`·`tool_info` 있으면 도구 단계, `step_types` 정렬 / permission_mode 칸 없음·문자열 아님 → None, 깊은 곳 `denied_actions` → 기록만(판정 SUCCESS 유지) / `classify` 순서와 세 스위치.
- `Sub2RunTests`(14): `tool_call`·`agent_response`+`tool_name`·`subagent_info` → TOOL_STEP, 빈 `tool_name` → SUCCESS, num_turns 2 → MULTI_TURN / SUCCESS meta 새 칸 / 도구 output·parameters·text_delta 값이 meta에 없음 / permission_mode 다름 → PERMISSION_MODE + 전체 걸쇠 + 다음 회차 LATCHED + state.json 지워도 meta로 다시 걸림 + 더 이른 승인은 못 풂 + 더 늦은 approved_kst로만 풀림 / 칸 없음 → PERMISSION_MODE 걸쇠 / 종료 1 + `request-review` → EXIT_NONZERO이지만 걸쇠 / probe에 없는 도구 → INIT_TOOLS_CHANGED + 전체 걸쇠 + LATCHED / 도구가 더 적으면 SUCCESS / LATEST에 목록 없음 → INIT_TOOLS_CHANGED / 실행 뒤 toolPermission 바뀜 → SETTINGS_CHANGED(걸쇠 없음) / 정상 정규화 → SUCCESS / 검수 기록이 못 쓰일 때도 PERMISSION_MODE meta로 다시 걸림 / 새 칸 없는 옛 meta는 META_INVALID 아님 / 관문: schema `gemini-probe-1`·permission_mode가 strict 하나가 아님 → 닫힘, PROBE_REQUIRED.
- `Sub2RulePlaceTests`(4): 자리 11곳 각각 FAIL_SANDBOX·`RULE_FILE_FOUND`·`rule_place` 글자 / hooks·mcp 못 풂·모양 다름, config `AGENTS.md`·`.agents` 거부 / 빈 rules·plugins·agents 폴더, hooks 0바이트·`{}`, mcp 빈 서버·키 없음·0바이트 통과 / probe I7에 `rule_place`.
- `Sub2WordTests`(1): task·input_text의 '계좌' → P3_WIDE, public_text의 '계좌' → 통과.
- `Sub2ProbeTests`(12): 모두 통과 → PASS·schema 2·permission_mode `["strict"]`·I0·I8·I9 PASS·I8은 init 없이 result만 와도 PASS·sub 4개 증거·`echoed` false·`settings_after` 호출별·밖 폴더 지워짐·응답·parameters·text_delta 값 없음·모든 호출에 `-p` 없음 / `request-review` → I0만 FOLD(I2·I5·I4·I8·I9 PASS)·관문 닫힘 / permission_mode 칸 없음 → `["MISSING"]` / I8: 잘못된 줄에 SUCCESS → FOLD `status=SUCCESS;exit=0`·`i8_min` 기록(최소 argv 확인), print-mode 플래그 거부 → FOLD `status=NONE;exit=2`·`i8_min` PASS / I9: toolPermission 바뀜 → FOLD `TOOLPERMISSION`, 정상 정규화 → PASS·`agent_mode` ABSENT / tool output(토큰 없음) → (a) FOLD `EXECUTED`·I4 `TOOL_RAN` / (a2) 밖 토큰이 응답에 → FOLD / (c) 무작위 값 나옴 + TOOL_ERROR만 → PASS `ERROR_ONLY`·`echoed` true / stderr `denied`만 → sub마다 PASS `STDERR_ONLY` / 흔적 없음 → UNKNOWN·전체 FOLD / 둘째 모델 호출에만 나온 도구 이름이 LATEST `init_tools`에.
- `SourceContractTests.test_sub2_command_line_and_settings_words`(1): 지운 두 규칙 이름이 소스에 없음, `SETTINGS_BYTES`에 MCP 서버 칸 낱말 없음, `agy_argv`에 `-p` 없음, 상수 2개.

## (c) 시험 결과

명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` (전체 시험은 돌리지 않음 — 파이프라인 몫)

```
----------------------------------------------------------------------
Ran 121 tests in 14.650s
OK
```

`git diff --stat` (보고 파일 쓰기 전):

```
 docs/claude/gemini-job-rules.md                    |   2 +
 manage-us-stock-strategy/scripts/gemini_worker.py  | 564 ++++++++++++++--
 .../tests/test_gemini_worker.py                    | 736 ++++++++++++++++++++-
 3 files changed, 1204 insertions(+), 98 deletions(-)
```

- 줄바꿈: 세 파일 모두 작업 트리 CRLF 그대로(git 인덱스는 LF). gemini_worker.py는 ASCII만, 120자 넘는 줄 없음. 권한 표지 4종 줄 변경 없음(세 파일 검색 0건).
- `run_gemini_worker.ps1`·`register_gemini_worker_task.ps1`·설계·검수·사전 등록 문서·llm_runner·llm_pilot_common·.gitignore 변경 없음.

## (d) 병합 뒤 순서 (이 작업 밖)

1. 사장실이 바뀐 곳 재검수 — 명령 줄·설정 바이트(`SETTINGS_SHA256` 값 적기)·probe 판정(I0·I4·I8·I9)·기록 칸·도구 감지·규칙 자리.
2. 사전 등록 Opus 교차 검토·고정.
3. agy를 `C:\gemini-work\bin\agy.exe`로 둔다.
4. 사장 터미널 `run_gemini_worker.ps1 -Probe` 1줄(I2가 AUTH로 접힐 때만 `-Login` 뒤 다시).
5. 판정 스레드가 LATEST로 검수 문서 4절 C1~C5 판정.
6. 작업 등록 승인 → 켜기 카드.

## (e) 확인 필요 (probe로만 답이 나옴)

- `-p` 없이 `--print-timeout`·`--disable-slash-commands`가 받아들여지는지(거부되면 I2·I8 FOLD, `i8_min`이 PASS면 print-mode 플래그 쪽 문제).
- strict일 때 init `permission_mode`의 실제 표기(문서에 없음 — 다르면 I0 FOLD로 그 값이 기록되고, 후속 변경이 상수를 고친다).
- 거부 규칙에 막힌 동작의 흔적 모양(`tool_info.error`·열린 단계·stderr 알림 중 무엇이 나오는지, `denied_actions` 칸 유무).
- 작업 폴더 밖 읽기(a2)가 막히는지.
- agy가 시작할 때 설정 파일에서 지우는 키(`settings_after.keys`·`agent_mode`로 보임).
- 새 `SETTINGS_SHA256` 값(위 (a) — 이 세션에서 못 찍음).
