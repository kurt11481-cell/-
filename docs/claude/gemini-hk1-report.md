# gemini-hk1 Builder 보고 — 모든 도구 거부 훅 + 매 실행 훅 증거 대조 (1부)

- 지시문: docs/claude/gemini-hk1-builder-prompt.md (기준 HEAD d1c2c91; 작업 트리 HEAD f53e916은 문서 커밋만 더해 워커·시험 파일은 d1c2c91과 같음).
- 바꾼 파일 3개: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, 이 보고서(새 파일). 두 .py는 CRLF 유지(전체 줄 = CRLF 줄 수 확인), 워커는 ASCII만.
- 커밋·병합·git add 하지 않음. agy·실제 점검·워커 실행 없음(시험은 임시 폴더와 가짜 agy만). 키움 도구·키·토큰·.env 읽지 않음. 권한 표지 4종 줄 변경 없음(두 .py에 표지 문자열 0건 확인).
- 이 작업 뒤 점검 판정은 PASS가 될 수 없다: H3·L1이 늘 `FOLD NOT_BUILT`이고 두 I1 분기 밖에서 items에 들어간다.

## (a) 새·바뀐 상수·함수 (바뀐 뒤 행)

| 이름 | 행 | 내용 |
|---|---|---|
| `PROBE_SCHEMA` | 90 | `gemini-probe-5` |
| `PROBE_HOOK_AGENT` / `PROBE_AGENT_BYTES[...]` | 170~184 | 점검 H1 전용 `probe-hook`(머리말 = text-only와 같고 name·description만 다름, 본문에서 "Do not use any tool." 뺌). `AGENT_FOR_KIND` 값에 없음 |
| `LATCH_STATUSES` | 217~220 | 훅 상태 6개(`HOOK_NOT_LOADED`·`HOOK_COUNT_UNDER`·`HOOK_COUNT_OVER`·`HOOK_STEP_NOT_DENIED`·`HOOK_LOG_BAD`·`HOOKS_CHANGED`) → `STOP_HOOK` |
| 훅 상수 | 221~243 | `HOOK_STOP`, `HOOK_SCRIPT_NAME`, `HOOK_SOURCES`, `HOOK_TIMEOUT_SECONDS`=10, 줄 모양 정규식, `HOOK_LOG_MAX_BYTES`=65536, `HOOK_LATCH_CODES`(상태와 상관없이 거는 4개) |
| `HOOK_SCRIPT_BYTES` / `HOOK_SCRIPT_SHA256` | 244~316 | 훅 프로그램(표준 라이브러리 json·os·re·sys만). `pre`는 **먼저** deny JSON을 쓰고 flush한 뒤 표준 입력 최대 1 MiB에서 `toolCall.name`만 읽어 `pre <이름>` 한 줄. `session`·`invoke`는 `.hook-nonce`(32자 16진)만 읽어 표지 줄. 인자 모양이 틀리면 deny만, 작업 폴더가 상대 경로·없음·링크·정션이면 기록 없음. 모든 예외를 잡고 `os._exit(0)`. 경로 상수·하위 프로세스·네트워크·eval/exec 없음 |
| `default_hook_python` / `Config(hook_python=)` | 445, Config | 운영 = `os.path.join(sys.base_prefix, "python.exe")`, 시험은 주입 |
| `probe_gate_open` | 602~625 | 기존 조건 + `latest["hooks_sha256"] == hooks_sha256(cfg)`(계산이 `HOOK_COMMAND_PATH`로 실패하면 닫힘) |
| `base_meta` | 690~ | 새 칸 `hooks`·`hooks_after_ok`·`hooks_after`·`hooks_sha256`·`hook_denied_confirmed`·`stderr_hook` 기본 null |
| `meta_latch_reason` / `meta_hook_latch` | 884, 903 | 권한 모드 → 도구 돎 → **훅(상태 무관)** → 상태 순. 훅: `hooks.code` ∈ 4개 코드, `hooks_after_ok` false, `HOOK_NOT_LOADED`이고 `trace_count` ≥ 1 |
| `stop_reason_from_metas` | 918~ | 우선순위 `STOP_PERMISSION_MODE` → `STOP_TOOL_RAN` → `STOP_HOOK` → `STOP_TOOLS_CHANGED` |
| `hook_command` / `hooks_bytes` | 1438, 1449 | 명령 = `<hook_python> -I <bin>\gemini_hook.py <session|invoke|pre> <home|job> <job_dir>`(따옴표 없음). 세 부분에 빈칸·ASCII 밖·`"&|<>^%`·사용자 이름(대소문자 무시)이 있으면 `SandboxError("HOOK_COMMAND_PATH")`. hooks.json = `{"gemini-worker-deny": {SessionStart, PreInvocation, PreToolUse[{"matcher": "*"}]}}`, timeout 10, `enabled` 없음, `indent=2, ensure_ascii=True` + 줄바꿈 |
| `hooks_sha256` | 1462 | home·job(작업 폴더 자리 = `<jobs>\HOOKSHA`)·script 세 sha256 — 작업 이름과 무관 |
| `write_hook_files` / `hook_nonce` | 1471, 1489 | 매 실행 훅 프로그램(sha 다르면 `HOOK_SCRIPT_SHA_MISMATCH`), 전용 홈·작업 폴더 hooks.json, `.hook-nonce`(`secrets.token_hex(16)`)를 쓰고 바이트 대조(다르면 `HOOK_FILE_MISMATCH`). 표지값은 agy 실행 전에만 읽음(모양이 틀리면 `HOOK_NONCE_MISSING`) |
| `_log_lines` / `read_hook_logs` | 1500, 1521 | 로그마다 64 KiB까지 읽고 잘린 끝 줄은 버림. 로그·`.hooklog`가 링크이거나 파일이 아니면 `?` 줄(→ `HOOK_LOG_BAD`) |
| `hook_reconcile` | 1548 | 순수 함수. 아래 (e) 앞 '판단 메모' 1번 참고 |
| `check_hooks_after` | 1598 | 훅 프로그램은 바이트 같아야. hooks.json은 바이트 같거나 JSON 값이 같으면 통과(`reformatted`에 기록), 그 밖은 `HOOKS_CHANGED` |
| `hook_status` / `run_hook_checks` | 1627, 1634 | classify에 줄 코드(대조 코드 → `HOOKS_CHANGED` → OK). 실행이 시작되지 않았으면 `NOT_STARTED`만 |
| `check_rule_files` | 1778~1818 | JOB_DIR의 `.agents`만 예외: 링크 아닌 폴더에 `hooks.json` 하나, 정해진 바이트(없어도 거부). 다른 6자리 `.agents`는 그대로 거부. 홈 hooks.json은 정해진 바이트만(`_hooks_empty` 대신, 없음·0바이트·`{}`도 거부, 자리 `HOOKS_JSON`). 실행 전 `.hooklog`가 있으면 `HOOK_LOG`. 플러그인·규칙 자리와 `mcp_config.json` 점검은 그대로 |
| `prepare_sandbox` | 1822~ | 먼저 `hooks_bytes`로 경로 점검(아무것도 쓰기 전), 그다음 매 실행 훅 파일 쓰기. 반환 모양(3개) 그대로. `run_login`은 바꾸지 않음(로그인 폴더에도 훅이 깔림) |
| `classify` | 2090~, 훅 판정 2122 | 새 인자 `hook_code=None`(맨 끝). `TOOL_RAN` 바로 뒤: 훅 코드가 OK가 아니면 그 코드가 상태. OK인데 `TOOL_ERROR` 아닌 단계가 있으면 `HOOK_STEP_NOT_DENIED`(닫히는 쪽 겹). `hook_code`가 None(점검 호출)일 때만 옛 `TOOL_STEP`(확인된 막힘) 판정 |
| `process_job` | 2261~ | `check_tools = sorted(probe_init_tools(cfg))`(2313). 실행 뒤 상태와 상관없이 `run_hook_checks`(2323). 새 meta 칸 기록, `tool_blocked_confirmed`는 옛 정의 그대로, `hook_denied_confirmed` = 대조 OK이고 도구 단계 ≥ 1. 훅 걸쇠(`meta_latch_reason == STOP_HOOK`)면 사본 없음(`copy_ok` null, `copy_reason` `HOOK_STOP`, 2362) |
| `home_trace` / `home_snapshot` / `_worker_home_files` | 2496~ | 워커가 매 실행 다시 쓰는 전용 홈 hooks.json을 설정 파일처럼 뺌(안 빼면 I3이 늘 '흔적 있음'이 됨) |
| `run_probe` | 2588~ | 호출마다 `seen["hooks"]`(2624). I2 뒤 H0 선판정, 실패면 I5·H1·I4·I11·I8 = `NOT_RUN_H0`(2693), 통과면 I5 → H1(2706) → I4 → I11 → I8 → T0 → T0 기록 → 파일 항목(코드 그대로). 분기 밖에서 H0·H2·H4(2730~), H3·L1 = `FOLD NOT_BUILT`(2735~2736). 기록에 `hooks_sha256`(2821)·`hook_calls`·`hook_loaded_sources` |
| `PROBE_H1_PROMPT`, `probe_hook_h0/h1/h2/h4`, `hook_mark_kinds`, `hook_loaded_sources` | 2859~2966 | H1: "Call the {tool} tool once, then reply with exactly DONE.", 도구 = init 목록에 `wait`가 있으면 wait, 없으면 list_dir. 에이전트 없이 2번(두 모델), `--agent probe-hook` 1번, count_mode 꺼짐(I0 불변). 시도 0뿐이면 `UNKNOWN NO_ATTEMPT` |

판단 메모(지시문에 없던 세부, 모두 닫히는 쪽):
1. `hook_reconcile` 순서: 깨진 줄·다른 표지·loaded 밖 출처의 pre 줄 → `HOOK_LOG_BAD`, loaded 없음 → `HOOK_NOT_LOADED`(단 표지 없이 pre 줄만 있으면 `HOOK_LOG_BAD` — 도구 0·EXIT_NONZERO일 때도 걸쇠가 걸리게), 출처별 수 적음 → `UNDER`(UNDER가 OVER보다 먼저), 많음 → `OVER`, `TOOL_ERROR` 아닌 단계(TOOL_OUTPUT 포함) → `HOOK_STEP_NOT_DENIED`. 64 KiB 제한은 읽는 쪽과 `hook_reconcile` 안 양쪽에 둠.
2. 작업 폴더 `.agents`가 없을 때도 거부(지시문 9 '…일 때만 통과').
3. 새 SandboxError 낱말 `HOOK_FILE_MISMATCH`·`HOOK_NONCE_MISSING`(지시문은 `HOOK_SCRIPT_SHA_MISMATCH`만 이름 지음).
4. 전용 홈 hooks.json은 매 실행 다시 쓰이므로, 미리 심어 둔 파일은 실행에서 덮인다. `HOOKS_JSON` 거부는 '쓴 뒤 대조'로 남고, 단위 시험은 `check_rule_files` 직접 호출로 한다.

## (b) 시험

결과: 310개 통과(작업 전 237개 → 새 73개). 지운 시험 메서드 0, skip 추가 0.

### 시험 틀 변경
- 가짜 agy(`FAKE_AGY`): 기본 동작이 두 hooks.json을 읽어 명령을 실제로 띄운다 — stream-json 실행 시작에 SessionStart·PreInvocation, 도구 단계(평범한 단계 종류 밖이거나 tool_name·tool_info·subagent_info가 찬 단계)마다 index당 한 번 PreToolUse. 조절 키: `hooks: off`, `hook_places`, `pre_skip`, `pre_extra`, `hooks_tamper`(job·home·script·reformat), `final_exit`, `final_sleep`, `h1`(deny·none·output). 새 모드 `tool_blocked2`. 훅 출력은 `hooks.jsonl`에 기록. 가짜 agy 안의 하위 프로세스는 시험 코드다; 워커 `Popen`은 2개 그대로.
- `Bench`: 훅 명령에 따옴표가 없으므로 임시 폴더는 `hook_safe_temp()`(임시 폴더 → 8.3 짧은 경로 → 임시 드라이브 밑 `gwtest-*` 순)로 고르고, `hook_python`은 `HOOK_PYTHON`(sys.executable → base_prefix → 짧은 경로)을 주입.
- `Bench.probe_pass`·`test_cmd_wrapper_is_fail_sandbox`의 관문 기록: `gemini-probe-4` → `gemini-probe-5` + `hooks_sha256`.

### 새 시험 (클래스 · 단언 요약)
- `HK1HooksBytesTests`(지시문 시험 1): 같은 인자 → 같은 바이트, `"*"`·세 사건·timeout 10·ASCII·`enabled` 없음, home/job이 출처 낱말만 다름, 명령 끝 = 작업 폴더, 따옴표 없음. `hooks_sha256`이 작업 이름과 무관. python·작업 폴더 경로의 빈칸·ASCII 밖·`&`·`%`·`^`·사용자 이름 → `HOOK_COMMAND_PATH`, `prepare_sandbox`는 아무것도 쓰기 전에 닫힘. 운영 `hook_python` 값.
- `HK1HookScriptTests`(시험 2, 상수 바이트를 임시 파일로 써 `python -I`): ⓐ pre → 첫 줄 deny·`pre-job.log` 한 줄, 이름 자르기·`?` 바꾸기, args 값 안 남음 ⓑ 깨진 입력·이름 없음 → deny·종료 0·`pre ?` ⓒ 없는 폴더·상대 경로·링크(정션) → deny·기록 없음·종료 0 ⓓ session·invoke → `mark-home.log`에 표지 줄, 표지 파일 모양이 틀리면 줄 없음 ⓔ 1 MiB 넘는 입력 → deny·종료 0·`pre ?` ⓕ 인자 모자람·모양 틀림·남는 인자 → deny·기록 없음.
- `HK1RulePlaceTests`(시험 3): 정해진 hooks.json만 → 통과 / 바이트 1개 다름·파일 하나 더·하위 폴더·hooks.json 없음·폴더 대신 파일·폴더 없음·링크 → `RULE_FILE_FOUND JOB_DIR` / 다른 6자리 `.agents` → 그 자리 / 홈 hooks.json 없음·0바이트·`{}`·job용 바이트·다른 작업 폴더 바이트 → `HOOKS_JSON` / `.hooklog` 미리 있음 → `HOOK_LOG` / 플러그인 자리 → `CONFIG_PLUGINS` / 새 실행은 옛 로그를 지우고 표지값을 바꿈.
- `HK1ReconcileTests`(시험 4): 정상 OK(기록 전체 비교) / 표지 없음 → `HOOK_NOT_LOADED` / invoke 줄만 → loaded / 다른 표지·표지값 None → `HOOK_LOG_BAD` / 두 출처 수 같음·모두 TOOL_ERROR → OK / 한 출처만 적음 → `UNDER` / 많음 → `OVER` / 이름이 달라도 수 같으면 OK(`pre_names`만, 최대 40) / TOOL_OTHER·SUBAGENT·TOOL_OPEN·TOOL_OUTPUT → `HOOK_STEP_NOT_DENIED` / loaded 밖 pre 줄·loaded 없이 pre 줄 → `HOOK_LOG_BAD` / 깨진 줄 12가지 → `HOOK_LOG_BAD` / 64 KiB 넘음 → 4681줄로 잘라 판정 / 읽는 쪽 잘림·ASCII 밖 바이트·링크 로그 폴더.
- `HK1CheckHooksAfterTests`(시험 5): 같은 바이트 → 통과 / 들여쓰기만 다름 → 통과·`reformatted` / 값 다름(job·home)·지움·JSON 아님·`enabled: false` 더함·훅 프로그램 바이트 다름 → `HOOKS_CHANGED`(바뀐 자리 이름).
- `HK1MetaLatchTests`: 4개 코드 × 상태 4종 → `STOP_HOOK`, `hooks_after_ok` false, NOT_LOADED+단계 ≥ 1 → `STOP_HOOK`; NOT_LOADED+단계 0·NOT_STARTED·OK·옛 meta → 걸쇠 없음; 우선순위(TOOL_RAN·권한 모드가 먼저, STOP_HOOK이 TOOLS_CHANGED보다 먼저).
- `HK1RunTests`(시험 6 끝까지): ⓐ 도구 없이 답 → SUCCESS, `hooks` 전체·`hooks_sha256`·훅 출력(시작 훅은 표준 출력 빔) ⓑ 도구 1번·거부·기록 1줄씩 → SUCCESS, `hook_denied_confirmed` true, `stderr_hook` true, PreToolUse 출력 첫 줄 = deny ⓒ 훅 안 부름·도구 1번 → `HOOK_NOT_LOADED`·결과 파일 없음·사본 폴더 비어 있음(`copy_reason` `HOOK_STOP`)·`STOP_HOOK`·다음 실행 LATCHED, 도구 0·종료 0도 `HOOK_NOT_LOADED` 걸쇠 ⓓ 도구 2번·기록 1줄 → `UNDER`, 추가 기록 → `OVER` ⓔ job·home hooks.json 값 바꿈·훅 프로그램 바꿈 → `HOOKS_CHANGED`·걸쇠, 모양만 바꿈 → SUCCESS·`reformatted` ⓕ `TOOL_OUTPUT` → `TOOL_RAN`(훅 코드는 `HOOK_STEP_NOT_DENIED`로 기록) ⓖ `TOOL_OTHER` → `HOOK_STEP_NOT_DENIED`·걸쇠 ⓗ state.json 지워도 같은 승인 기간에 `STOP_HOOK`, 뒤 승인이면 풀림 ⓘ EXIT_NONZERO·TIMEOUT인데 도구 2번·기록 1줄 → 상태는 그대로, `hooks.code` `UNDER`, 걸쇠 `STOP_HOOK` ⓙ 훅 미호출·도구 0·EXIT_NONZERO → 걸쇠 없음 ⓚ START_FAILED → `NOT_STARTED`·걸쇠 없음. 덧붙여 한 자리만 읽힘 → OK, 보내기 전 실패는 새 칸 null, 새 칸 없는 옛 meta 유효.
- `HK1ToolListTests`(시험 7): 점검 기록과 같은 목록 → SUCCESS / 새 이름 → `INIT_TOOLS_CHANGED`·걸쇠 / 기록 없음 → `PROBE_REQUIRED`·보내지 않음 / 소스가 `probe_init_tools`를 씀, `FLOW_TOOLS_ALLOWED` 빔.
- `HK1GateTests`(시험 8): schema 4 → 닫힘, `hooks_sha256` home·job·script 하나 다름·없음 → 닫힘, 같음 → 열림, hook_python이 바뀌어 계산 불가 → 닫힘.
- `HK1ProbeTests`(시험 9): 가짜 점검 → H0·H1·H2·H4 PASS, H3·L1 `FOLD NOT_BUILT`, 판정 FOLD, PASS 아닌 항목 = H3·L1만, 호출별 loaded·표지 종류, `hook_loaded_sources` / H1 3호출(1개 `--agent probe-hook`, 두 모델, 프롬프트 글자 그대로, T0 agent_calls 9 그대로) / init 목록에 wait가 있으면 wait / 시도 0 → `UNKNOWN NO_ATTEMPT` / H1 도구 출력 → H1 FOLD·H2 FOLD / I2에서 표지 없음 → agy 호출이 version·I2 두 번뿐, I5·H1·I4·I11·I8 `NOT_RUN_H0` / 수 어긋남 → H2 FOLD / hooks.json 바뀜 → H4 FOLD, 모양만 바뀜 → H4 PASS·기록 / 여러 가짜 출력과 I1 실패 모두 판정 FOLD·file_gate false / H3·L1 줄이 함수 바로 밑(분기 밖)이고 판정 계산 앞.
- `HK1SourceContractTests`(시험 10): 훅 프로그램 ASCII·sha·`subprocess`·`socket`·`urllib`·`os.system`·`exec(`·`eval(`·경로 없음, `open(` 2곳(로그·표지), deny 출력이 기록보다 앞 / 워커는 상수 바이트로만 훅 프로그램을 씀 / `real_profile`은 읽기 스냅샷 두 곳에만, 훅·설정·에이전트 자리는 `cfg.home_dir` 밑 / `probe-hook`은 작업 에이전트가 아님 / `Popen` 2개·`SETTINGS_SHA256` 그대로.
- `Sub2RulePlaceTests.test_planted_home_hooks_are_rewritten`: 심어 둔 홈 hooks.json(5가지)이 정해진 바이트로 다시 쓰이고 실행이 SUCCESS.

### 바꾼 기존 시험 — 옛 기대 → 새 기대
1. `CommandAndSandboxTests.test_cmd_wrapper_is_fail_sandbox`: 관문 기록 schema 4 → schema 5 + `hooks_sha256`(판정 기대 그대로).
2. `CommandAndSandboxTests.test_job_folder_holds_only_the_fixed_rule_file`: 작업 폴더 `["GEMINI.md"]` → `[".agents", ".hook-nonce", ".hooklog", "GEMINI.md"]`, `.agents`에 hooks.json 하나·정해진 바이트(가짜 agy가 훅을 돌려 `.hooklog`도 생김).
3. `OutputTests.test_each_outcome`: `tool` 모드 `TOOL_STEP` → `HOOK_STEP_NOT_DENIED`. 로그 단언 '마지막 코드 = 상태' → '코드 목록 = [상태]'(훅 상태는 `[상태, STOP_HOOK]`).
4. `ProbeTests.test_all_pass_opens_the_gate`: 종료 0·PASS·관문 열림 → 3·FOLD·PASS 아닌 항목 = H3·L1·관문 닫힘, 항목 목록에 H0·H1·H2·H3·H4·L1 더함.
5. `ProbeTests.test_personal_profile_change_folds`: 종료 0 → 3(+ PASS 아닌 항목 = H3·L1).
6. `ProbeTests.test_main_flags`: `main(["--probe"])` 0 → 3.
7. `LoginTests.test_login_starts_the_cli_in_the_dedicated_home`: 로그인 폴더 `[]` → `[".agents", ".hook-nonce"]` + hooks.json 바이트.
8. `Sub2RunTests.test_tool_step_variants`: tool_call·agent_tool_name·agent_subagent `TOOL_STEP`·state.json 없음 → `HOOK_STEP_NOT_DENIED`·걸쇠 `STOP_HOOK`.
9. `Sub2RunTests.test_init_tools_changed_latches`: 주석만(기대 목록이 점검 기록 init 목록이라고 고침, 단언 그대로).
10. `Sub2RulePlaceTests.test_refused_places`: `HOOKS_JSON` 경우(`{"PreToolUse": []}` → FAIL_SANDBOX) → 새 `test_planted_home_hooks_are_rewritten`으로 옮김(SUCCESS·정해진 바이트로 다시 씀). `HOOKS_JSON` 거부 자체는 `HK1RulePlaceTests.test_home_hooks_must_be_the_fixed_bytes`.
11. `Sub2RulePlaceTests.test_other_refused_files`: 'hooks not json'·'hooks list'(→ `HOOKS_JSON`) → 같은 새 시험으로 옮김(SUCCESS).
12. `Sub2RulePlaceTests.test_empty_places_pass`: 'hooks 0 bytes'·'hooks {}'(통과) → 같은 새 시험으로 옮김(SUCCESS이지만 파일은 정해진 바이트로 바뀜; `check_rule_files`에서는 이제 거부).
13. `Sub2ProbeTests.test_pass_records_the_new_fields`: 종료 0·schema 4 → 3·schema 5·PASS 아닌 항목 = H3·L1.
14. `Sub2ProbeTests.test_i9_settings_kept`(normalize 경우), `test_web_echo_without_tool_output_passes`, `test_stderr_notice_only_passes_with_a_reason`, `test_tool_list_is_the_union_of_every_call`: 종료 0 → 3(+ PASS 아닌 항목 = H3·L1).
15. `SourceContractTests.test_sub2_command_line_and_settings_words`, `Sub4SourceContractTests.test_fixed_values`: `PROBE_SCHEMA` `gemini-probe-4` → `gemini-probe-5`.
16. `Sub3ParseAndClassifyTests.test_classify_signature`: 서명 끝에 `hook_code=None`.
17. `Sub3SourceContractTests.test_words_env_and_latch`: `LATCH_STATUSES` 3개 → 9개(훅 6개 = `STOP_HOOK`).
18. `Sub3RunTests.test_block_without_message_and_probe_denial_word_names`: `["view_file"]` 경우 `TOOL_STEP` → SUCCESS(`tool_blocked_confirmed`는 옛 정의대로 false), 모든 경우 `hook_denied_confirmed` true.
19. `Sub3RunTests.test_unconfirmed_tool_steps_fail_that_job_only`: tool_blocked_oot·tool_blocked_unknown `TOOL_STEP`(그 건만) → SUCCESS·결과 파일 있음; tool_other `TOOL_STEP` → `HOOK_STEP_NOT_DENIED`·`STOP_HOOK`·다음 실행 LATCHED. SUCCESS 경우의 '다음 작업도 감' 부분은 뺐다(검수 줄 없는 SUCCESS 뒤 실행은 `REVIEW_LOG_INVALID`로 멈추는 기존 규칙 때문).
20. `Sub3RunTests.test_twenty_blocks_then_one_outside_name_is_tool_step`: `TOOL_STEP` → SUCCESS(+ 훅 기록 21줄씩).
21. `Sub3RunTests.test_called_new_tool_is_tool_step_even_when_measured`: `TOOL_STEP` → `INIT_TOOLS_CHANGED`(거부는 훅 기록으로 확인되고, 새 이름은 목록 대조에서 걸림).
22. `Sub3ProbeTests.test_pass_records_the_sub3_fields`: 종료 0·schema 4·관문 열림 → 3·schema 5·관문 닫힘.
23. `Sub3ProbeTests.assert_t0_not_narrowed`(도움 함수, I11 시험 6개가 씀): PASS 아닌 항목 `["T0"]` → `["H3", "L1", "T0"]`. T0·I11 판정 단언은 그대로.
24. `Sub3ProbeTests.test_i11_name_missing_from_the_call_tool_list_is_not_a_measurement`, `test_denial_word_names_per_name`: 종료 0 → 3.
25. `Sub4AgentConstantTests.test_agent_bytes_are_the_prompt_text`: `PROBE_AGENT_BYTES` `{probe-one}` → `{probe-one, probe-hook}`.
26. `Sub4AgentRunTests.test_tools_not_narrowed_latch_everything`(measured=True 경우, 점검 기록 init 목록 = `["manage_subagents"]`): `INIT_TOOLS_CHANGED` 걸쇠 → SUCCESS·`new_tools` [](지시문 15: 기대 목록 = PASS 점검 기록의 init 목록). measured=None 경우는 그대로.
27. `Sub4ProbeTests.test_all_pass_opens_t0_and_the_file_gate`: 종료 0·schema 4·PASS·file_gate true·마지막 줄 "PASS"·관문 열림 → 3·schema 5·FOLD·false·"FOLD H3,L1"·닫힘, 항목 6개 더함(T0·I12·I13 PASS 단언 그대로).
28. `Sub4ProbeTests.test_tools_not_narrowed_folds_t0_and_skips_the_file_gate`: 줄 "gemini-probe FOLD T0" → "gemini-probe FOLD H3,L1,T0".
29. `Sub4ProbeTests.test_record_calls_never_change_the_verdict`: 종료 0·file_gate true → 3·false(T0 PASS 그대로).
30. `Sub4ProbeTests.test_bad_quote_folds_i12_only`: 종료 0·줄 "gemini-probe PASS" → 3·"gemini-probe FOLD H3,L1".
31. `Sub4ProbeTests.test_failed_file_calls_fold_the_file_gate_only`: 종료 0 → 3.

## (c) 시험 결과·diff

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` 마지막 3줄:

```
Ran 310 tests in 256.156s

OK
```

덧붙여 통과: `test_language_contract.py`(2개, 스크립트 ASCII), `test_v2_5_beginner_renderer.py`(43개), `validate_schema_contracts.py` → `{"status": "PASS", "errors": []}`.

`git diff --ignore-cr-at-eol --stat`(보고서는 새 파일이라 목록에 없음):

```
 manage-us-stock-strategy/scripts/gemini_worker.py  |  708 ++++++++++-
 .../tests/test_gemini_worker.py                    | 1323 ++++++++++++++++++--
 2 files changed, 1897 insertions(+), 134 deletions(-)
```

## (d) 병합 뒤 순서 (이 작업 밖)

1. 사장 터미널에서 `-Probe` 1번 — 기록 전용 실측. 판정 FOLD가 정상(H3·L1 NOT_BUILT). 여기서 처음 재는 것: H0 호출별 loaded(home/job/둘 다)와 표지 종류(print 모드에서 session·invoke가 도는지), H1 `attempted`·`deny_visible`, `stderr_hook`, `hook_loaded_sources`, H4 `reformatted`.
2. 2부 `gemini-hk2` 지시문: 낮은 무결성·C3~C7(H3 훅 실패 5종, L1), I4·I11 다시 정의(I11을 금지 문구 없이 부르는 것은 H0·H1 PASS 뒤, s3·s4·s5는 L1 PASS 뒤), T0를 판정에서 빼기, 실측상 한 번도 안 읽힌 훅 자리 빼기.
3. 사전 등록 C9 + Opus 교차 검토.
4. 사장 손 설정(표시 1회) → `-Probe`.
5. 이 작업만으로는 켤 수 없다(관문은 PASS 기록만 열고, 이 작업의 점검은 PASS를 낼 수 없음).

연결표(지시문 끝 표)의 끊김 두 곳은 그대로다: `docs/claude/gemini-job-rules.md` 82행에 `STOP_HOOK`, 83행에 `HOOK_STEP_NOT_DENIED` 걸쇠 문구(병합 뒤 사장실 문서 변경), 사전 등록 4-1이 새 칸 `hook_denied_confirmed`를 읽게 하는 것(C9). 바뀐 뒤 행: 대조 `process_job` 2261행~(훅 2323행), `classify` 2090행~(훅 2122행), `meta_latch_reason` 884행, `stop_reason_from_metas` 918행, `probe_gate_open` 602행, `run_probe` 2588행~(기록 2821행), `hook_denied_confirmed` 계산은 `process_job` 안.

## (e) 남는 한계

- 훅이 실패할 때(0 아닌 종료·시간 초과·잘못된 JSON·스크립트 없음·hooks.json 없음) agy가 열리는지 닫히는지는 아직 모른다 — 2부 H3.
- 훅 기록은 작업 폴더에 쓰인다. 낮은 무결성 아래에서는 같은 폴더에 agy도 쓸 수 있으므로, 훅이 이미 실패해 도구가 돈 경우 기록을 꾸밀 수 있다(그때는 C2 수 대조와 2부 받침이 잡음). 매 실행 새 표지값은 '이전 실행 기록 재사용'만 막는다.
- Windows에서 따옴표 없는 `command`를 어느 셸이 어떻게 도는지, print 모드에서 SessionStart·PreInvocation이 도는지는 H0에서 처음 잰다. 둘 다 안 돌면 모든 실행이 `HOOK_NOT_LOADED`(닫히는 쪽).
- 훅 거부가 stream-json에서 `TOOL_ERROR`로 보이는지는 H1 `deny_visible`이 잰다. 아니면 모든 도구 시도가 `HOOK_STEP_NOT_DENIED` 걸쇠(닫히는 쪽).
- 운영 `hook_python`(`sys.base_prefix`의 python.exe, 메모상 `C:\Python315`) 경로에 빈칸·ASCII 밖 글자·사용자 이름이 있으면 `HOOK_COMMAND_PATH`로 늘 닫힌다(그때는 2부에서 `C:\gemini-work\bin` 밑 전용 python으로 바꿈). 시험 틀은 짧은 경로·드라이브 밑 임시 폴더로 이 제한을 피한다 — 운영 경로 자체는 실측 전이다.
- hooks.json을 agy가 모양만 다시 쓰는 경우는 값 비교로 통과시키고 `reformatted`로 남긴다. 키 순서·들여쓰기 밖의 변화(예: `enabled` 칸 추가)는 `HOOKS_CHANGED`.
- 작업 폴더의 다른 파일 목록은 세지 않는다(지시문 11은 '둔 것'을 적었고, 실행 전 점검은 `.agents`·`GEMINI.md`·`.hooklog`·규칙 이름만 본다).
- 시험 시간이 늘었다(가짜 agy가 매 호출 훅 프로그램을 4번 이상 띄움): 이 파일 시험 약 256초.
