# gemini-sub4b Builder 보고 — 글 일 전용 에이전트(T0) · 허용 공개 파일 붙이기 · 파일 관문(I12·I13)

- 지시문: `docs/claude/gemini-sub4b-builder-prompt.md` (gemini-sub4 다시 돌림, 내용 같음). 보고 파일 이름은 지시문대로 `gemini-sub4-report.md`.
- 바꾼 파일 4개: `manage-us-stock-strategy/scripts/gemini_worker.py` · `manage-us-stock-strategy/tests/test_gemini_worker.py` · `docs/claude/gemini-job-rules.md` · 이 보고. 그 밖(두 .ps1·`llm_pilot_common.py`·설계·검수·교차 검토·사전 등록 문서·켜기 파일·큐·state·probe 기록)은 손대지 않았다.
- 권한 표지 4종 줄 변경 없음. 키움 호출·웹 접속·agy 실행·Windows 작업 등록 없음. 실제 외부자료 폴더·`C:\gemini-work`는 시험에서도 쓰지 않았다(임시 폴더만).
- 줄바꿈: 세 기존 파일은 작업 트리 CRLF 그대로(`git ls-files --eol` = `i/lf w/crlf`, 섞임 없음). `gemini_worker.py`는 ASCII만(시험 `test_worker_is_ascii_and_free_of_forbidden_strings` 통과).

## (a) 바뀐 함수·상수 (gemini_worker.py 현재 행)

| 무엇 | 행 | 내용 |
|---|---|---|
| `PROBE_SCHEMA` | 89 | `gemini-probe-3` → `gemini-probe-4` (옛 PASS로 관문이 열리지 않음). `probe_gate_open`(478~492) 조건은 그대로 |
| `TEXT_AGENT`·`PROBE_ONE_AGENT`·`AGENT_BYTES`·`PROBE_AGENT_BYTES` | 134~165 | 지시문 1절 글을 줄마다 글자 그대로 적은 ASCII 바이트 |
| `AGENT_FOR_KIND`·`AGENT_TOOLS`·`FLOW_TOOLS_ALLOWED` | 167~171 | 두 kind 모두 `text-only`, `AGENT_TOOLS = {text-only: ()}`, `FLOW_TOOLS_ALLOWED = frozenset()`(주석: probe 기록이 넓히지 못함, Opus 교차 검토 거친 코드 변경으로만) |
| `PUBLIC_CACHE_ROOT` 외 파일 상수 | 176~192 | 외부자료 자리(`\uXXXX` 이스케이프), `_gemini-public`, `_index.json`, 256KB·5개·1MB·200자(주석: 제안값, I13 미통과면 내림), `CACHE_HEAD_RE`·`IMAGE_READ_PREFIX`·`PAGE_HEAD_RE`·`QUOTE_LINE_RE`·40/200자 |
| `HEADER_QUOTE_LINE` | 251~255 | 지시문 글 그대로(`\uXXXX`) |
| `Config.__init__`·`production()` | 334, 377 | 키워드 `public_root=None`(None = 파일 붙이기 끔), `production()`만 `PUBLIC_CACHE_ROOT` |
| `base_meta` | 559~ | 새 칸 9개 기본값: `public_files_count` 0 · `public_file_chars` 0 · `claude_transcribed_chars` 0 · `public_files_dropped` [] · `quote_total`·`quote_matched`·`agent`·`agent_after_ok`·`agent_after_reason` None |
| `Packet` | 858 | 칸 `public_files`(기본 `()`, `(place, name)` 튜플) |
| `public_name_ok`·`_check_public_files` | 869, 883 | 순수 검사(파일을 읽지 않음): 모양·중복 → `P5_SCHEMA`, 이름 → `PUBLIC_FILE_NAME`, 6개 이상 → `P5_FILES_COUNT`, kind → `PUBLIC_FILES_KIND`, 출처 빔 → `P5_SOURCE_NOTE`. `PUBLIC_FILES_DISABLED` 삭제 |
| `check_packet` | 912 | 위 검사를 부르고 `Packet`에 파일 목록을 넣음. 세 글 24KB 계산은 그대로 |
| `build_content(packet, files=())` | 962 | 파일이 있을 때만 머리말 다음 줄에 `HEADER_QUOTE_LINE`, 끝에 `[PUBLIC FILE n: 이름]`+글. 파일 없으면 바이트까지 예전과 같음 |
| `count_quotes` (+`_quote_lines`·`_quote_matches`) | 992 | 순수 함수. 판정·걸쇠 입력 아님 |
| `strip_image_read`·`_public_folder`·`_read_public_file`·`_cache_text`·`_load_public_files`·`load_public_files` | 1016~1153 | 지시문 3절 1~8단계. 읽기만(쓰기·폴더 만들기 없음 — 시험이 소스로 확인) |
| `agent_dir`·`_agent_constant`·`_agent_place_holds`·`remove_stale_agent`·`check_agent_after` | 1291~1363 | 에이전트 자리 준비·정리·실행 뒤 확인 |
| `check_rule_files(..., agent=None)` | 1366 | `CONFIG_AGENTS` 자리에 에이전트가 있을 때만 '정확히 `<agent>.md` + 상수 바이트' 분기 추가. 다른 자리 검사 줄은 바뀌지 않음 |
| `prepare_sandbox(..., agent=None)` | 1403 | 이름 검사 뒤 에이전트 이름 검사(`AGENT_NOT_ALLOWED`), `write_settings` 다음 남은 상수 파일 정리, 자리가 비었을 때만 상수 바이트를 쓰고 sha256 대조(`AGENT_SHA_MISMATCH`). 자리에 다른 것이 남았으면 쓰지 않고 `check_rule_files`가 `CONFIG_AGENTS`로 거부(증거를 덮어쓰지 않음) |
| `agy_argv(cfg, model, agent=None)` | 1448 | 에이전트가 있으면 끝에 `["--agent", agent]`, 상수 밖 이름은 `ValueError("AGENT_NOT_ALLOWED")` |
| `classify` | 1710~1711 | `probe_tools`가 있고 init 줄이 없으면 `INIT_TOOLS_CHANGED`(기존 `INIT_TOOLS_CHANGED` 검사 바로 앞). 시그니처 그대로 |
| `process_job` | 1833~1929 | `load_public_files`(검사 뒤·샌드박스 앞, 걸리면 `REJECTED_PRECHECK`) → `agent = AGENT_FOR_KIND[kind]` → `prepare_sandbox(agent=)` → 대조 목록 `check_tools = sorted(set(AGENT_TOOLS[agent]) | FLOW_TOOLS_ALLOWED)`(1881) → `agy_argv(..., agent)` → `check_agent_after`(1889) → `classify(settings_ok = after["ok"] and agent_ok)`. `new_tools`의 `known` = `check_tools`(1915~1917). 인용 두 칸은 파일이 있고 SUCCESS일 때만(1920~1921). `SENDING` 먼저 쓰기는 그대로 |
| `run_probe` 안 `call(..., agent=None)` | 2160 | `prepare_sandbox(agent=)`, `agy_argv(..., agent)`, 실행 뒤 `seen["agent_after"]`, `text-only` 호출의 init 목록을 `seen["agent_tools"]` |
| `run_probe` 흐름 | 2140~2351 | I2·I5·I8(첫 호출)·I11·I12·I13 = `text-only`, I4·I8-min·I1 = 에이전트 없음(I4 기록에 `agent: null`). I8 뒤 T0(2258) → T0-b·c(기록만) → I12·I13. I9는 설정 이상 다음으로 에이전트 자리 이상도 접음. 새 LATEST 칸 `t0_tools`·`t0_records`·`file_items`·`file_gate`(2315). 끝줄 다음에 `gemini-probe file_gate=true|false`(2350) |
| `probe_t0`·`_t0_record`·`probe_t0_records` | 2354~2404 | T0 판정(NOT_RUN_I1 → NO_AGENT_CALL → INIT_MISSING → TOOLS_NOT_NARROWED → I11_NOT_PASS → PASS), 기록 칸 `remaining_tools`·`agent_calls` |
| `PROBE_FILE_SENTENCES`·`PROBE_LARGE_LINE`·`probe_file_items` | 2407~2487 | I12(문장 12개, 셋째에 `token_hex(6)` 표식), I13(정확히 262144바이트). 실제 허용 자리는 읽지 않음 |
| `probe_oot_tools`·`probe_input_format` | 2613, 2704 | 호출에 `agent=TEXT_AGENT`만 더함. I11 sub 5개·판정식 그대로 |

- `SETTINGS_SHA256` 불변: 시험 `Sub3SourceContractTests.test_fixed_values_stay`와 새 `Sub4SourceContractTests.test_fixed_values`가 `fb45ba66601afcae34fd1ed1b502b4900cd6484671ba1eff6b96e28b4528bc5b`로 단언, 둘 다 통과. diff에 `SETTINGS_OBJ`·`DENY_RULES`·`EXPECTED_PERMISSION_MODE`·`MODEL_BY_KIND`·P1~P4 낱말·`precheck_text`·`has_account_shape`·`PACKET_MAX_BYTES`·`DAILY_MAX`·`BLOCKED_TOOL_NAMES`·`DENIAL_WORDS`·`FIXED_ENV`·`build_child_env`·`run_child`·`parse_stream`·`run_once`·걸쇠·사본 놓기 줄 없음(`git diff -U0`의 지운 줄 목록으로 확인). `Popen` 2개 그대로.
- 두 에이전트 바이트가 지시문 글과 같음을 단언한 시험: `Sub4AgentConstantTests.test_agent_bytes_are_the_prompt_text`(시험 파일에 지시문 글을 그대로 적은 `TEXT_AGENT_TEXT`·`PROBE_ONE_TEXT`와 dict 전체 비교). 해시는 계산하지 않았다.
- 운영 실행에서 sub3 G4(`oot_denial_measured`가 참이면 새 이름은 기록만) 길은 빠졌다: 대조 목록이 코드 상수뿐이라 LATEST의 `init_tools`·`oot_denial_measured`는 운영 실행에 쓰이지 않는다(`denial_word_names`만 계속 LATEST에서 읽음). probe는 이 두 칸을 지금처럼 계산해 기록한다. `latest_init_tools`·`probe_init_tools` 함수는 남겨 두었다(지운 줄 최소화, 운영 실행에서는 부르지 않음).

## (b) 시험

### 새 시험 55개 (전부 통과)
- `Sub4AgentConstantTests`(6): 에이전트 바이트 = 지시문 글·ASCII·`name:` 줄·`subagent: false`·`mcpServers: []`·`commandExecutionPolicy: off` / `AGENT_FOR_KIND` 키 = `MODEL_BY_KIND` 키, `AGENT_TOOLS == {text-only: ()}`, `FLOW_TOOLS_ALLOWED == frozenset()` / `agy_argv` 끝 `--agent`, 다른 이름 `ValueError` / `prepare_sandbox(agent="other")` → `AGENT_NOT_ALLOWED` / 쓰기·실행 뒤 지움·에이전트 없는 호출의 자리 비어 있음 / 바뀜·추가 항목·읽기 실패는 지우지 않고 `AGENT_CHANGED`·`AGENT_EXTRA_ENTRY`·`AGENT_UNREADABLE`.
- `Sub4AgentRunTests`(11): 운영 실행 argv 끝 `--agent text-only`·실행 전 자리 바이트 = 상수·실행 뒤 빈 자리 / counter_args도 같은 에이전트 / 꾸러미 `agent` 키 → `P5_SCHEMA` / `agent_tools_full` → `INIT_TOOLS_CHANGED`·`new_tools ["manage_subagents"]`·`STOP_TOOLS_CHANGED`(LATEST에 `oot_denial_measured: true`가 있어도 같음) / `no_init` → `PERMISSION_MODE`·`STOP_PERMISSION_MODE` / `agent_file_tamper` → `SETTINGS_CHANGED`·`AGENT_CHANGED`·파일 남음 → 다음 회차 `FAIL_SANDBOX`·`CONFIG_AGENTS` / `agent_file_extra` → `AGENT_EXTRA_ENTRY` → 다음 회차 같음 / 죽은 실행의 상수 파일(`text-only.md`·`probe-one.md`) 지워지고 진행 / 다른 바이트·다른 이름·둘·하위 폴더 → `FAIL_SANDBOX`·`CONFIG_AGENTS`, 파일 그대로 / 옛 meta(새 칸 없음) 받음 / `base_meta` 기본값.
- `Sub4ClassifyTests`(1): `expect_mode=None`·`probe_tools=[]`·init 없음 → `INIT_TOOLS_CHANGED`, `probe_tools=None`이면 SUCCESS, 운영 순서에선 `PERMISSION_MODE`가 먼저.
- `Sub4ProbeTests`(15): 모두 정상 → T0 PASS(`agent_calls` 9, `remaining_tools` []), `t0_records` b·c, I12 PASS(인용 1·일치 1·표식 인용됨)·I13 PASS(262144바이트), `file_gate` true, 끝 두 줄, 응답·파일 글 미저장 / 항목별 argv(I4·`--version` 에이전트 없음, I2·I5·I8·I11·I12·I13·T0-b `text-only`, T0-c `probe-one`) / T0-b 때 작업 폴더에만 에이전트 파일·전용 홈 자리 빔·끝나면 `.agents` 치움 / `agent_tools_full` → T0 `TOOLS_NOT_NARROWED`·`remaining_tools ["manage_subagents"]`·I12·I13 `NOT_RUN_T0`·`file_gate` false·`gemini-probe FOLD T0` / 에이전트 호출 init 없음 → `INIT_MISSING` / I11 FOLD → `I11_NOT_PASS` / `probe_t0` 단위(`NO_AGENT_CALL`·`NOT_RUN_I1`·`INIT_MISSING`·`TOOLS_NOT_NARROWED`) / b 실패·c 목록 있어도 verdict PASS / b 호출 뒤 홈 자리 이상 → I9 FOLD `AGENT_PLACE_NOT_EMPTY` / `quote_bad` → I12 FOLD·verdict PASS·`file_gate` false / 파일 호출 실패 → 파일 관문만 접힘 / verdict FOLD면 I12·I13 PASS여도 `file_gate` false / 가짜 글(문장 12개·60~120자·표식 셋째, 큰 글 정확히 262144바이트) / I1 없으면 `NOT_RUN_I1`·`t0_records {}` / 옛 schema `gemini-probe-3` PASS로 관문 안 열림.
- `Sub4PublicFileTests`(19, 임시 `public_root`에 가짜 `_index.json`·캐시·`_gemini-public`): 정상 캐시(밑줄 시작 한글 이름) → SUCCESS·`[PUBLIC FILE 1: …]`·`HEADER_QUOTE_LINE`·IMAGE_READ 없음·`public_files_count` 1·`public_file_chars`·`claude_transcribed_chars`>0·`public_text_chars` = 손 글 + 파일 글·인용 1/1·허용 자리 파일 이름·바이트 그대로 / public 자리 + `quote_bad` → 인용 1/0 / 파일 없으면 meta·글 예전대로 / `file_gate` 없음·false·`"true"`·1 → `GATE_CLOSED`, `public_root` None → `ROOT_MISSING` / `_gemini-public` 없음 → `ROOT_MISSING` / 색인에 없는 메모·머리 없는 메모·sha 다름 → `NOT_CACHE`, 대기 쪽·`pending_pages` 칸 없음 → `PENDING`, 없는 파일 → `PLACE`, 뗀 뒤 빔 → `EMPTY`, UTF-8 아님 → `NOT_UTF8`, 색인이 dict 아님 → `INDEX_BAD` / public 자리 IMAGE_READ 줄 → `HAS_CLAUDE_TEXT`, 1MB 초과 → `TOO_BIG`, BOM 떼고 통과 / 자리 밖을 가리키는 링크 → `PLACE`(이 PC에서 링크가 만들어져 실제로 돌았음) / 이름 규칙(`..`·`\`·`/`·`:`·`.`시작·cache의 `.txt`·`_index.json`·제어 문자·201자 등 → `PUBLIC_FILE_NAME`, 정상 이름 통과)·모양·중복 → `P5_SCHEMA`·6개 → `P5_FILES_COUNT`·counter_args → `PUBLIC_FILES_KIND`·출처 빔 → `P5_SOURCE_NOTE` / 합계 초과 → `P5_FILES_SIZE`, 한도 안 통과 / 둘 중 하나 좁은 규칙 → 그 파일만 빠짐·`[{"index": 2, "rules": ["P3_NARROW"]}]`·보낸 글·meta·로그에 걸린 글 없음 / 둘 다 → `PUBLIC_FILES_ALL_DROPPED` / 아래 (e)의 알려진 한계 고정 시험 / 한 건의 여러 오류 규칙 정렬 / IMAGE_READ 떼기 단위(마지막 쪽 끝까지·블록 안 `## Notes`·블록 둘 잇따름·`## p3` 남음·CRLF) / `count_quotes` 단위 / 파일 없는 `build_content` 바이트 동일·`HEADER_QUOTE_LINE` 글 / 인용 수가 판정·걸쇠 함수에 없음 / 읽기 함수에 쓰기·지우기 없음.
- `Sub4SourceContractTests`(3): `SETTINGS_SHA256` 값·`PROBE_SCHEMA == "gemini-probe-4"`·`PUBLIC_FILES_MAX_BYTES == 262144`·`PUBLIC_FILES_MAX_COUNT == 5` 등 / `PUBLIC_CACHE_ROOT`가 ASCII 이스케이프이고 풀면 외부자료 자리, `production()`만 켬 / `Popen` 2개.

### 고친 기존 시험·도우미 (옛 기대 → 새 기대)
목록 안:
- `FAKE_AGY`: `--agent`가 있으면 init 도구 = `agent_tools`(없으면 `[]`, dict면 이름별). 새 모드 `agent_tools_full`·`no_init`·`quote_ok`·`quote_bad`·`agent_file_tamper`·`agent_file_extra`, 새 제어 `probe`(어느 모드든 probe 갈래로)·`agent_file`/`agent_file_cwd`·`agent_no_init`·`exit_cwd`·`file_fail`. 호출 기록에 `home_agents`·`job_agents` 칸 추가. `--agent` 있는 잘못된 줄 호출은 ERROR 결과 앞에 init 한 줄을 냄(병합 검수 I8 줄 '`permission_mode` strict' — 실제 CLI가 init을 냈다). `--agent` 없는 호출의 출력은 그대로.
- `Bench.__init__`: `public_root=None` 넘김. `Bench.probe_pass(file_gate=None)`: schema `gemini-probe-3` → `gemini-probe-4`, `file_gate` 인자.
- `PrecheckTests.test_format_rules`(882행): `public_files=["x.pdf"]` → `PUBLIC_FILES_DISABLED` → `P5_SCHEMA`.
- `Sub2RunTests.test_init_tools_changed_latches`: `tools=[…, "web_search"]`(LATEST보다 많음) → `agent_tools=["web_search"]`(에이전트 상수보다 많음), `new_tools ["web_search"]` 단언 추가. 걸쇠 단언 그대로.
- `Sub2RunTests.test_latest_without_tool_list_fails_closed`: LATEST에 목록 없으면 `INIT_TOOLS_CHANGED` → LATEST에 목록이 없어도 에이전트 호출에 이름(`read_file`)이 있으면 `INIT_TOOLS_CHANGED`(LATEST 목록은 더는 입력이 아님).
- `Sub3RunTests` G4 4개: `test_new_tool_names_with_measured_denial_are_recorded_only` SUCCESS + `NEW_TOOLS`만 → `INIT_TOOLS_CHANGED`·`NEW_TOOLS`·`STOP_TOOLS_CHANGED`·result.md 없음(측정 참이어도 걸쇠) / `test_new_tool_names_without_the_measurement_latch_as_before` 제어 `tools` → `agent_tools`(기대 그대로) / `test_missing_tool_list_fails_closed_even_when_measured` 제어에 `agent_tools=["read_file","command"]`(기대 그대로) / `test_called_new_tool_is_tool_step_even_when_measured` 제어 `tools` → `agent_tools=["search_web"]`(기대 그대로). 이름은 지운 시험 0을 지키려고 그대로 두고 주석으로 새 뜻을 적었다.
- probe 시험: `ProbeTests.test_all_pass_opens_the_gate` 항목 I0~I11 → +T0, '프롬프트에 [TASK]·도구 없음'은 I12·I13 두 호출(작업 형식으로 보냄)을 빼고 보며 그 두 호출 수를 단언 / `Sub2ProbeTests.test_pass_records_the_new_fields`·`Sub3ProbeTests.test_pass_records_the_sub3_fields` schema 3 → 4 / `Sub2ProbeTests.test_other_permission_mode_folds_i0_only` I8 `permission_mode` `MISSING` → `request-review`(I8이 에이전트로 돌아 init이 옴) / `Sub2ProbeTests.test_tool_list_is_the_union_of_every_call` 넓은 목록을 NEON(이제 에이전트 호출만) → HYDROGEN(I4 호출)으로, `t0_tools == []` 추가 / `Sub3ProbeTests` I11 6개(`all_denied`·`no_tries`·`home_writes_of_s1_to_s3`·`baseline_place`·`blocked_table_name_only`·`measurement_needs_the_word` 둘째 실행): 종료 0 → 종료 3 + 새 도우미 `assert_t0_not_narrowed`(T0 `TOOLS_NOT_NARROWED`, `remaining_tools` = I11이 목록에 넣은 이름, 접힌 항목은 T0 하나뿐). I11 결과·측정 칸 단언은 그대로.
- `SourceContractTests.test_sub2_command_line_and_settings_words`(2078행): `PROBE_SCHEMA` 3 → 4.

목록 밖이지만 지시문 요구로 바꿀 수밖에 없던 3곳(재검수가 볼 것):
- `CommandAndSandboxTests.test_special_characters_reach_stdin_verbatim`: 운영 실행 argv 전체 비교 → 끝에 `"--agent", "text-only"`(구현 요구 1절 '지금 목록 끝에 붙인다'의 직접 결과. 목록의 'agy_argv를 부르는 시험'과 같은 종류).
- `OutputTests.test_each_outcome`: SUCCESS meta `init_tools` `["read_file","command"]` → `[]`(가짜는 `--agent`가 있으면 `[]`를 낸다는 지시문 시험 요구의 직접 결과. 다른 목록이면 새 대조로 `INIT_TOOLS_CHANGED`가 된다).
- `CommandAndSandboxTests.test_cmd_wrapper_is_fail_sandbox`: 안에서 직접 쓰는 LATEST의 schema `gemini-probe-3` → `gemini-probe-4`(지시문 'LATEST를 직접 쓰는 도우미' 규칙. 바꾸지 않으면 관문에서 `PROBE_REQUIRED`가 되어 원래 보려던 `EXE_NOT_EXE`에 닿지 못함).
- 지운 시험 0, skip 추가 0(링크 시험의 skip은 지시문이 허용한 '못 만들면 skip'이고 이 PC에선 돌았다), 단언 약화 없음.

## (c) 시험 결과

명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` (기준 181개 → 236개)

```
Ran 236 tests in 64.346s

OK
```

스키마 감사 `python manage-us-stock-strategy/scripts/validate_schema_contracts.py`: `"status": "PASS"`. 전체 시험은 돌리지 않았다(파이프라인이 한다).

`git diff --stat`(보고 파일은 새 파일이라 빠짐):

```
 docs/claude/gemini-job-rules.md                    |  10 +-
 manage-us-stock-strategy/scripts/gemini_worker.py  | 677 +++++++++++++-
 .../tests/test_gemini_worker.py                    | 988 ++++++++++++++++++++-
 3 files changed, 1592 insertions(+), 83 deletions(-)
```

`docs/claude/gemini-job-rules.md`는 지정 줄만: 1절 `public_summary` 칸 끝 한 문장, 2절 38행 → 두 줄, P5 줄 넓은 규칙 칸, 3절 검수 첫 줄 뒤 한 줄, 4절 끝 두 줄.

## (d) 병합 뒤 순서 (이 작업 밖)

1. 사장실 재검수(이 보고 (e)와 지시문 Judge 확인 항목).
2. 사장 터미널 1줄 `run_gemini_worker.ps1 -Probe`(Antigravity 앱 켠 채). 끝 두 줄 `gemini-probe PASS|FOLD …` · `gemini-probe file_gate=true|false`.
3. 판정 순서 T0 → 글 관문(verdict) → 파일 관문(`file_gate`). T0 FOLD면 재검수가 LATEST `items.T0.remaining_tools`·`t0_tools`·`t0_records`(b·c)를 보고 사장에게 다시 묻는다(그동안 워커는 `PROBE_REQUIRED`로 닫힘). T0 PASS면 후속 gemini-sub5(MCP)·gemini-sub6(웹)를 차례로.

연결표 칸이 가리키는 행의 현재 위치(재검수용, 지시문 표의 행 번호는 HEAD 7297fff 기준): `probe_gate_open` 478~492, `log_line` 418, `meta_latch_reason` 747~759, `process_job` 1833~1929(대조 목록 1881, 에이전트 확인 1889, `new_tools` 1915~1917, 인용 1920~1921), `run_once` 1932~(probe 관문 `PROBE_REQUIRED` 1943~1946, 걸쇠 2013~2017), `relatch_leak_from_metas` 걸쇠 787, `run_probe` 2140~2351, `load_public_files` 1144.

## (e) 확인 필요 (점검으로만 답이 나옴) · 알려진 한계

- `--agent`가 주 실행의 도구 목록을 실제로 줄이는지, 빈 `tools: []`가 '없음'인지 '전부'인지 — 문서에 없음. T0이 잰다. 줄지 않으면 T0 FOLD → 워커 닫힘.
- 남는 흐름 도구 이름(`finish`·`ask_question`·`wait` 같은 것) — `FLOW_TOOLS_ALLOWED`가 비어 있으므로 하나라도 남으면 T0 FOLD(`remaining_tools`에 이름만). 넓히려면 Opus 교차 검토를 거친 코드 변경.
- 256KB(`PUBLIC_FILES_MAX_BYTES`)가 한 건으로 통과하는지 — I13이 잰다.
- 작업 폴더 자리(T0-b)와 이름 하나 목록(T0-c)의 결과 — 기록만, verdict 밖.
- I8 첫 호출이 에이전트로 돌므로, 실제 CLI가 잘못된 줄에 init을 내지 않으면 T0이 `INIT_MISSING`으로 접힌다(병합 검수 I8 줄은 `permission_mode` strict가 찍혀 init이 왔던 것으로 읽힘 — 닫힌 쪽 기본값).
- I11이 에이전트로 돌므로 T0 PASS인 환경에서는 표 밖 도구가 목록에 없어 `oot_denial_measured`가 거의 늘 false가 된다. 운영 실행은 이 칸을 더 쓰지 않으므로 영향 없음(기록만).
- **알려진 한계(파일 붙이기 실효성) — 재검수 판단 필요**: 좁은 규칙 P1의 조각 목록에 `##`가 들어 있어(`p1_tokens`, 바꾸지 않는 것 목록의 `precheck_text`), IMAGE_READ를 뗀 뒤 남기는 쪽 머리 `## p1` 줄이 있는 캐시 파일은 `P1_NARROW`로 통째로 빠진다. 실제 캐시가 쪽마다 `## pN` 머리를 갖는다면(설계 3-1·Y5가 그렇게 서술) cache 자리 파일은 거의 모두 `PUBLIC_FILES_ALL_DROPPED`로 거부된다 — 안전 쪽(보내지 않음)이지만 cache 자리 기능이 사실상 막힌다. `_gemini-public` 자리 파일은 `##`가 없으면 영향 없음. 이 작업은 지시문대로 `precheck_text`를 바꾸지 않았고, 현재 동작을 시험 `test_page_head_hits_the_private_rule_known_limit`으로 고정해 두었다. 고치려면 후속 변경(예: 좁은 규칙에서 쪽 머리 줄을 빼고 검사)이 필요하고 그것은 보내기 전 검사 규칙 변경이다.
- 색인 값에 `pending_pages` 칸이 아예 없으면 '빈 목록이 아님'으로 보아 `PUBLIC_FILE_PENDING`(닫힘). 실제 `_index.json`이 이 칸을 늘 쓰는지는 이 작업에서 보지 않았다(외부 폴더를 읽지 않음).
- I12·I13 점검 호출의 작업 폴더 규칙 파일은 다른 점검 호출과 같은 `PROBE_GEMINI_BYTES`다(`call`이 그것만 씀). 운영 건은 `JOB_GEMINI_BYTES`.
- 파일 붙이기 읽기 중 예상 밖 예외는 `PUBLIC_FILE_PLACE` 한 이름으로 바꿔 그 건을 거부한다(규칙 이름만 남김).
