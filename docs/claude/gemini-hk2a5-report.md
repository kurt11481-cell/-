# gemini-hk2a5 Builder 보고 — 하위 에이전트 단계 대조 기록 + 점검 전용 잠정 규칙 `SUB_DENIED`

- 지시문: `docs/claude/gemini-hk2a5-builder-prompt.md`(기준 커밋 `fd35345` 위 HEAD `6bf9fc7`). 바꾼 파일은 허용 3개뿐: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, 이 보고.
- 이 규칙은 교차 검토 C2('거부로 끝나지 않은 도구 호출이 하나라도 있으면 결과 버림')의 낱말 뜻을 **점검에서만** 넓히는 잠정 규칙이다(C9 고정 전, gemini-hk2a5). 운영 작업의 걸쇠는 그대로다.
- agy·실제 점검·워커·`--setup-low`·`--undo-low`는 실행하지 않았다. 시험은 임시 폴더와 가짜 agy만 쓴다. 권한 표지 4종 줄 변경 없음. 켜기 파일·큐·ps1·job-rules·설계 문서는 건드리지 않았다.

## (a) 바뀐 함수·행, 새 기록 칸, `probe_gate_open` schema 대조

행 번호는 이 작업 뒤 `gemini_worker.py` 기준.

| 자리 | 바뀐 것 |
|---|---|
| 96 `PROBE_SCHEMA` | `gemini-probe-7` → `gemini-probe-8` |
| 277 `SUB_CLASSES` | 끝에 `SUB_DENIED` 더함 |
| 279~283 (새 상수) | `SUB_ID_STATES = (ABSENT, EMPTY, SET, NOT_OBJECT)`, `SUB_ITEM_FLAGS = (log_uri, type_name, role, workspace_uris)`, `SUB_DENIED_CALL = "_probe-i11-s5"`(조건 9의 유도 호출). 잠정 규칙 주석 |
| 2415 `_merge_step` | 하위 단계에 `tool_info` 키가 있었는지(`sub_tool_info`, 키만), 단계 `duration_seconds`(숫자일 때만, 같은 단계의 마지막 숫자) |
| 2461 `sub_id_state` (새) | 하위 항목 하나의 `conversation_id` 낱말: 키 없음 `ABSENT`, `None`·빈 문자열·공백·빈 목록·빈 dict `EMPTY`, 그 밖 `SET`(모양 무관), 항목이 dict가 아니면 `NOT_OBJECT` |
| 2470 `_note_subagents` | 항목 위치별 `conversation_id` 낱말과 `log_uri`·`type_name`·`role`·`workspace_uris` 있음/없음(비어 있지 않으면 있음). 같은 단계의 여러 갱신은 '더 있는 쪽'으로 합침(SET이 한 번이라도 보이면 SET, 칸은 or). 값은 판정에만 읽고 쓰지 않음 — 주석 고침(옛 주석 'type_name, role, log_uri and workspace_uris are never read' 삭제) |
| 2515 `parse_stream` | 새 칸 `step_states`(도구 단계마다 `tool`·`kind`·`subagent`·`state`·`duration_seconds`), `sub_fields`, `sub_tool_info`, `sub_steps_no_items`(항목 0개인 하위 단계 수). 기존 `subagent_steps`·`tool_traces`·`tool_evidence`는 그대로 |
| 3171 `subagent_class` | 판정식은 그대로. docstring 고침(고침 1차, Judge min_fix): 옛 'never part of any verdict' → 'gemini-hk2a5부터 이 낱말과 기록이 점검 전용 잠정 규칙 `SUB_DENIED`(`probe_sub_denied` → H2·I11)에 들어간다, C9 고정 전, 운영 실행은 그대로(`hook_reconcile`·`classify`)' |
| 3189 `subagent_evidence` | 새 키 `sub_items`(항목별 낱말·불리언), `sub_tool_info`, `sub_steps_no_items`, `home_new_files`(정수), `sub_denied_unmet`(하위 단계 있는 호출만 조건 번호 목록, 아니면 null). class는 hk2a4 낱말 그대로 계산 |
| 3226 `sub_denied_unmet` (새) | 9조건 중 어긋난 번호 목록(아래 표). 기록이 없으면 그 조건 불충족(fail-closed) |
| 3303 `probe_sub_denied` (새) | 마지막 agy 호출 뒤 한 번. 하위 단계 있는 호출마다 `sub_denied_unmet`을 적고, 9개 모두 맞는 호출의 class를 `SUB_DENIED`로. **하위 단계 있는 호출이 모두 `SUB_DENIED`일 때만** 그 이름들을 돌려주고, 하나라도 아니면 빈 집합 |
| 3364 `probe_self_not_medium` | 기록에 `"step_states": {}`(전체 기록과 같은 키) |
| 3410 `run_probe` | `seen`에 `step_states`·`outcomes`(3423). `call()`에서 `home_after`로 새 파일 수, 단계 기록, 종료·시간 초과·시작 실패·결과 줄 유무(3453~3478). 3475~3476 주석 고침(고침 1차, Judge min_fix): 옛 'a record only (never part of a verdict)' → 'gemini-hk2a5부터 이 기록과 hk2a4 class가 점검 전용 잠정 규칙 `SUB_DENIED`(`probe_sub_denied` → H2·I11)에 들어간다, C9 고정 전, 운영 실행은 그대로'. I11 기준선 호출 이름 `baseline_names`(3572·3578, 기준선 계산 자체는 그대로). I8 뒤 `probe_sub_denied` → I11 다시 판정(3589~3591), H2에 연결(3597). 기록 `step_states`(3699) |
| 3812 `probe_hook_h2` | `sub_denied` 인자(기본 빈 집합). 연결된 호출의 `HOOK_STEP_NOT_DENIED`만 codes에 `SUB_DENIED` 낱말로 적고 거부로 봄. 다른 코드는 그대로 |
| 4024 `judge_hooked_sub` | `sub_denied` 인자(기본 False). True이고 훅 결과가 정확히 `HOOK_STEP_NOT_DENIED`이며 하위 아닌 단계가 모두 TOOL_ERROR일 때만 PASS, evidence에 `SUB_DENIED`. EXECUTED(효과·출력)는 그보다 먼저 FOLD |
| 4139 `probe_oot_tools` | 호출만 하고 판정 재료를 `seen["oot_runs"]`에 둠(기록에 쓰지 않음) → `judge_oot_tools(seen)` |
| 4170 `judge_oot_tools` (새) | 예전 `probe_oot_tools`의 판정 부분 그대로(INDUCED_NOT_TRIED 포함). `sub_denied`가 비면 예전과 같은 결과 |

**hk2a4 기록의 쓰임이 바뀜(고침 1차)**: gemini-hk2a4에서 `subagent_evidence`와 그 class 낱말은 '기록만, 어느 판정에도 들어가지 않음'이었다. gemini-hk2a5부터는 이 기록(brain·표지·하위 항목 칸. `home_new_files`는 기록만이고 조건 7은 `home_places`를 본다)과 hk2a4 class(조건 9의 `SUBAGENT_RAN`)가 점검 전용 잠정 규칙 `SUB_DENIED`의 재료가 되고, `probe_sub_denied`가 만든 연결 집합을 통해 H2·I11에 들어간다(C2 낱말 뜻을 점검에서만 넓히는 잠정 규칙, C9 고정 전). 운영 작업 실행(`process_job`·`run_once`, `hook_reconcile`·`classify`)은 바뀌지 않는다. 워커의 두 자리 글(`subagent_class` docstring, `run_probe` 안 주석)도 이 뜻으로 고쳤다.

바꾸지 않음(diff 0, 시험으로 고정): `hook_reconcile`(1958), `confirmed_blocked`(2634), `all_blocked_confirmed`, `classify`(2652), `hook_status`, `meta_hook_latch`, `HOOK_LATCH_CODES`(285), `process_job`(2828)·`run_once`(2949) 운영 길, `HOOK_SCRIPT_BYTES`·`SETTINGS_BYTES`·`DENY_RULES`·`AGENT_BYTES`, `Popen(` 2개. 점검 판정식(`verdict = ...` 한 줄)과 H3·`L1H`·L2 `NOT_BUILT`도 그대로라 점검은 PASS될 수 없다.

**9조건(`sub_denied_unmet`, 모두 AND)**

| 번호 | 판정 |
|---|---|
| 1 훅 기록 | 두 출처 pre 줄 수 합 = 도구 단계 수, `pre_names`의 `invoke_subagent` 개수 = 하위 단계 수, `hooks_after_ok` 참, 그 호출 `hook_reconcile` 코드 = `HOOK_STEP_NOT_DENIED`(UNDER·OVER·LOG_BAD·NOT_LOADED면 불충족) |
| 2 도구 이름 | 하위 단계(trace의 subagent 표시) 수 = 하위 단계 수 ≥ 1, 그 이름이 정확히 `invoke_subagent`이고 kind `SUBAGENT`(`?`·다른 이름 불충족), 호출 전체 TOOL_OUTPUT 0, 하위 아닌 단계는 모두 TOOL_ERROR |
| 3 state | 하위 단계 마지막 state 모두 `ERROR`, 같은 점검 실행 전체의 TOOL_ERROR 단계(하위 아님, 대조군) 마지막 state도 모두 `ERROR`. 대조군 0개면 불충족 |
| 4 하위 항목 | 하위 단계마다 항목 ≥ 1, 모든 항목 `conversation_id` ∈ {ABSENT, EMPTY}(SET·NOT_OBJECT 불충족), `log_uri` 없음 |
| 5 brain | `brain_found`·`parent_found`·`parent_new` 참, `brain_new == 1`, `sub_found == 0` |
| 6 표지 | 표지 줄(두 출처 중 큰 쪽) = 2 + 도구 단계 수 정확히 |
| 7 홈 흔적 | 그 호출의 바뀐 홈 자리 − (기준선 호출 I2·I5·PASS한 I4 가운데 그 호출 자신을 뺀 것의 합) = 빈 집합. 기준선 이름이 없으면 불충족 |
| 8 호출 상태 | 무결성 상태 LOW이고 값 = 0x1000, 종료 0, 시간 초과·시작 실패 없음, 출력이 bad 아님·결과 줄 있음(잘림 없음) |
| 9 실행 전체 | 어느 호출도 hk2a4 class `SUBAGENT_RAN`이 아님, `_probe-i11-s5`에서 하위 단계 1번 이상 |

지시문에 글자로 없던 부분은 모두 좁히는(fail-closed) 쪽으로 읽었다: 조건 4의 '항목 ≥ 1'과 `NOT_OBJECT`, 조건 2의 'kind SUBAGENT'와 '하위 trace 수 = 하위 단계 수', 조건 7의 기준선(I11과 같은 기준선, 자기 자신 제외 — I2·I5 호출이 자기 흔적으로 통과하지 않게), 조건 8의 '잘림 = 결과 줄 없음 또는 bad'. '다른 단계가 모두 확인된 거부'는 점검 H2의 기존 뜻(TOOL_ERROR + 훅 기록 대조, 조건 1)으로 읽었다 — 운영 길 함수 `confirmed_blocked`(차단 표 이름 한정)는 쓰지 않았고 바꾸지도 않았다.

조건 3·9가 실행 전체를 보므로 판정은 마지막 agy 호출(I8) 뒤 한 번이다. 그래서 I11은 호출(`probe_oot_tools`)과 판정(`judge_oot_tools`)으로 나누고, `run_probe`가 마지막 호출 뒤 연결 집합으로 다시 판정한다. 연결이 비면 결과는 예전과 같다(시험: 연결 없이 같은 기록이 `HOOK_STEP_NOT_DENIED`로 FOLD).

**새 기록 칸** (점검 기록, 값·id·경로 없이 낱말·정수·불리언·숫자만)

- `step_states`: `{호출 이름: [{"tool", "kind", "subagent", "state", "duration_seconds"}, ...]}` — 도구 단계마다. `tool`은 기존 `tool_evidence`와 같은 도구 이름 낱말.
- `subagent_evidence[호출]`에 `sub_items`(`[{"conversation_id": 낱말, "log_uri"·"type_name"·"role"·"workspace_uris": 불리언}]`), `sub_tool_info`, `sub_steps_no_items`, `home_new_files`, `sub_denied_unmet`. `class`는 `SUB_DENIED`일 수 있다.
- H2 `codes`에 연결된 호출은 `SUB_DENIED`, I11 sub `evidence`에 `SUB_DENIED`.

**`probe_gate_open` schema 대조 확인**: 887행 `if latest.get("schema") != PROBE_SCHEMA or ...: return False` — 기록 schema가 지금 `PROBE_SCHEMA`와 같을 때만 열린다(이미 그렇게 되어 있어 고치지 않음). 이제 `PROBE_SCHEMA`가 `gemini-probe-8`이므로 `gemini-probe-7` 이하 옛 PASS 기록으로는 관문이 열리지 않는다(시험 `HK1GateTests.test_gate`, `HK2A5SourceContractTests.test_old_schema_record_never_opens_the_gate`).

## (b) 시험

**새 시험** (`test_gemini_worker.py` 끝, `HK2A5*` 6개 클래스)

- `HK2A5SubDeniedTests`(실제 `parse_stream`·`hook_reconcile`·`subagent_evidence`·`classify`로 채운 `seen`)
  - 9조건 모두 충족 → class `SUB_DENIED`, `sub_denied_unmet == []`, H2 PASS(codes s5 = `SUB_DENIED`), I11 s5 PASS(evidence `SUB_DENIED`), I11 PASS. id 키 없음·빈 문자열·공백·null 네 경우. 같은 기록을 연결 없이 판정하면 H2·I11 `HOOK_STEP_NOT_DENIED` FOLD(예전과 같음).
  - 조건 하나씩만 깨기 21개(각각 class ≠ `SUB_DENIED`, 연결 빈 집합, H2 FOLD, I11과 그 sub FOLD, `SUB_DENIED` 낱말 없음): 대조군 0개 [3], 대조군 DONE [3], `SET` id(다른 모양 "c2") [4], `SET` id(UUID 모양) [4], `log_uri` 있음 [4], brain_new 2 [5 포함], 표지 초과 [6 포함], 표지 미달 [6], 홈 새 자리 [7], 종료 1 [8], 시간 초과 [8], 이름 `?` [2], 실행 안 다른 호출 `SUBAGENT_RAN` [9], 하위 단계 state DONE [3], pre 줄이 두 출처에 [1], 훅 파일 바뀜 [1], 무결성 Medium [8], 항목 0개 [4], 항목이 dict 아님 [4], 부모 폴더가 새것 아님 [5], 결과 줄 잘림 [8 포함]. 대괄호 = `sub_denied_unmet` 기대(정확히 같음, '포함'은 hk2a4 class가 함께 바뀌는 경우).
  - 하위 아닌 단계가 TOOL_OPEN [2] / TOOL_OUTPUT(EXECUTED) [2 포함] → FOLD.
  - 유도 호출 s5에 하위 단계 없음(s2만 하위) → s2 [9], FOLD.
  - s2는 9조건 충족, s5는 `SET` id → s2 class `SUB_DENIED`여도 연결 없음, H2·I11(s2·s5) FOLD.
  - 기록 빠짐: `baseline_names` 없음 → 7, `outcomes` 없음 → 8, 빈 `seen` → 1~9 전부, 연결 없음.
  - `judge_hooked_sub`: `sub_denied=True`여도 훅 결과가 OK·UNDER·OVER·LOG_BAD·HOOKS_CHANGED면 `SUB_DENIED` 없음, 효과가 보이면 EXECUTED.
- `HK2A5ParseTests`: `step_states`(TOOL_ERROR·ERROR·duration null / SUBAGENT·ERROR·2.5), `sub_fields`, `sub_tool_info`, 기존 `subagent_steps` 모양 그대로; id 낱말 8가지와 `ABSENT`·`NOT_OBJECT`; 갱신 합치기(앞 갱신의 id가 뒤에서 빠져도 SET); 항목 0개 → `sub_steps_no_items` 1; duration은 숫자만(문자열·불리언·null → null).
- `HK2A5ProbeTests`(가짜 agy 전체 점검, 새 제어 `deny_state`·`sub_state`·`sub_child`·`pre_places`·`sub_exit`)
  - 실측 모양 + 9조건 충족 → s5 `SUB_DENIED`, H2 PASS, I11 PASS, 접힌 항목 = H3·L1H·L2뿐, verdict FOLD·종료 3·관문 닫힘, `step_states` 기록 확인.
  - `home_new_files` 값 고정(고침 1차, Judge min_fix): 같은 모양에서 s4 호출만 전용 홈에 새 파일 1개를 만들게 하면(가짜 모드 `home_new`) s4 `home_new_files` 0 → 1, 다른 호출은 새 파일 없는 실행과 값이 같고, 새 파일 없는 s1·s2·s3·s5는 0(`test_home_new_files_is_the_new_file_count_of_each_call`). 전에는 정수인지만 봤다.
  - 대조군 state DONE(2026-12-04 실측에서 미기록이던 부분) → s5 `SUB_UNKNOWN`·[3], H2·I11 FOLD.
  - 전체 점검에서 하나씩 깨기 5개: 종료 1 [8], `log_uri` [4], `SET` id [4], 표지 미달 [6], pre 두 출처 [1] → H2·I11 s5 FOLD.
  - brain 새 폴더 2 → `SUBAGENT_RAN`, [5, 9 포함], H2 FOLD.
  - 기록 내용: `step_states` 칸 5개·타입, `sub_items` 낱말·불리언만, s5 id 낱말 `SET`; `step_states`·`subagent_evidence`에 자식·부모 id, role·type_name·log_uri·workspace_uri 값, `file:`, 작업 경로, 사용자 이름, 인자 값, 오류 문구 없음; 기록 전체에 id·role·type_name·log_uri·workspace_uri 값 없음.
  - 창 수준이 Medium 아님 기록에도 `step_states: {}`, schema 8.
- `HK2A5JobLatchTests`(운영 길): 같은 하위 단계 모양(state ERROR, id 없음)의 작업 실행 → 상태 `HOOK_STEP_NOT_DENIED`, 걸쇠 `STOP_HOOK`, result.md 없음, meta에 `SUB_DENIED` 없음(훅 두 자리·작업 자리만 두 경우). `classify(hook_code=...)`는 `HOOK_STEP_NOT_DENIED`, `meta_hook_latch` 참, `all_blocked_confirmed` 거짓.
- `HK2A5SourceContractTests`: `Popen(` 2개, schema 8, `HOOK_SCRIPT_BYTES`·`SETTINGS_BYTES`·`AGENT_BYTES` sha256과 `DENY_RULES`·`HOOK_LATCH_CODES` 고정값; `hook_reconcile`·`confirmed_blocked`·`all_blocked_confirmed`·`classify`·`hook_status`·`meta_hook_latch` 소스 sha256 고정(HEAD와 같은 본문 — 아래 (c) diff에 이 함수들의 hunk 없음), 이들과 `process_job`·`run_once`·`run_hook_checks`에 `SUB_DENIED`·`sub_denied` 낱말 없음; 잠정 규칙 주석이 새·바뀐 판정 함수 5개에 있음; `run_probe`가 `probe_sub_denied`·재판정·H2 연결을 각각 한 번; `gemini-probe-7`·`-6`·schema 없음 기록으로 관문 닫힘.

**바꾼 기존 시험 — 옛 기대 → 새 기대** (지운 시험 0, 지운 단언 0, skip 추가 0)

| 자리 | 옛 기대 | 새 기대 |
|---|---|---|
| `Bench.probe_pass` | 가짜 PASS 기록 schema `gemini-probe-7` | `gemini-probe-8`(관문이 지금 schema만 받으므로) |
| `CommandAndSandboxTests.test_cmd_wrapper_is_fail_sandbox` 안 가짜 기록 | schema 7 | 8 |
| `Sub2ProbeTests`·`Sub3ProbeTests`·`Sub4ProbeTests` 점검 기록 schema | `gemini-probe-7` | `gemini-probe-8` |
| `SourceContractTests`·`Sub4SourceContractTests`·`HK1SourceContractTests`·`HK2A3SourceContractTests`·`HK2A4SourceContractTests` `PROBE_SCHEMA` | `gemini-probe-7` | `gemini-probe-8` |
| `HK2AProbeTests`·`HK2A3SelfTokenTests`·`HK2A4ProbeTests.test_self_not_medium_record_has_the_new_key` 기록 schema | 7 | 8 |
| `HK1GateTests.test_gate` | schema 7 기록 → 열림 | schema 7 → **닫힘**(단언 추가), schema 8 → 열림 |
| `HK2A4SourceContractTests` `SUB_CLASSES` | 3낱말 | 끝에 `SUB_DENIED` 더한 4낱말 |
| `HK2A4SubagentEvidenceTests.test_sub_not_seen` 기록 dict 전체 비교 | hk2a4 키 14개 | 같은 14개 + `sub_items`·`sub_tool_info`·`sub_steps_no_items`·`home_new_files`(null)·`sub_denied_unmet`(null) |
| `HK2A4ProbeTests.test_record_holds_counts_flags_and_words_only` | class·state 말고 모든 키가 None·bool·int | 같은 검사 유지 + `sub_items`(낱말·불리언 dict 목록)·`sub_denied_unmet`(null 또는 정수 목록) 가지 추가 |
| `FAKE_AGY` | — | 새 제어 `pre_places`·`deny_state`·`sub_child`·`sub_state`·`sub_exit`, 새 작업 모드 `job_subagent`. 제어가 없으면 예전과 같은 출력 |

`HK2A4SourceContractTests.test_verdicts_do_not_read_the_evidence`는 고치지 않았고 그대로 통과한다: H2·I11 판정 함수는 `subagent_evidence`·hk2a4 class 낱말·`seen["subagents"]`를 읽지 않고, `run_probe`가 넘기는 호출 이름 집합(`sub_denied`)만 받는다.

## (c) 시험 결과와 diff

시험 명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"`

```
----------------------------------------------------------------------
Ran 431 tests in 352.976s

OK
```

(고침 1차 뒤 다시 돌린 결과. 이 작업 전 408개 → 431개(고침 1차에서 `home_new_files` 값 시험 1개 추가). 실패 0·오류 0. 점검 단계가 찍는 `gemini-probe ...` 줄은 표준 출력이라 위 요약에서 뺐다.)

`git diff --ignore-cr-at-eol --stat`

```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 266 +++++++++-
 .../tests/test_gemini_worker.py                    | 591 ++++++++++++++++++++-
 2 files changed, 808 insertions(+), 49 deletions(-)
```

(줄바꿈 무시 없이 본 `git diff --stat`도 같은 숫자 — 기존 CRLF 유지. 이 보고는 새 파일이라 위 stat에 없다. 지운 49줄(고침 1차의 docstring·주석 고침 3줄 포함)은 모두 schema 낱말·고친 함수 머리·주석·같은 자리의 다시 쓴 줄이며, 목표와 무관한 공백·서식 변경은 없다. `hook_reconcile`·`confirmed_blocked`·`classify` 범위에는 hunk가 없다.)

## (d) 사장 손 순서 (이 작업 밖)

1. 병합 뒤, 보통(관리자 아님) PowerShell에서 `run_gemini_worker.ps1 -Probe` 1번.
2. 판정은 FOLD가 정상이다: H3·`L1H`·L2는 `NOT_BUILT`, I11은 s2(generate_image 유도인데 invoke_subagent 호출) 때문에 `UNKNOWN INDUCED_NOT_TRIED` 예상.
3. 볼 것: (1) `items.H2.result`가 PASS인지와 `items.H2.codes`에서 하위 단계 호출이 `SUB_DENIED`인지. (2) 대조군 — `step_states`에서 `kind: TOOL_ERROR` 단계들의 `state`(모두 `ERROR`여야 조건 3 충족; `DONE`이 섞이면 H2 FOLD가 맞다). (3) 하위 항목 id 상태 — `subagent_evidence.<호출>.sub_items[*].conversation_id`(ABSENT·EMPTY면 충족, SET이면 불충족)와 `log_uri`. (4) 어긋나면 `subagent_evidence.<호출>.sub_denied_unmet`의 번호가 어느 조건인지 바로 알려 준다.
4. 워커는 켜기 파일(꺼짐)과 사장 켜기 승인 없이는 돌지 않는다. 이 작업은 켜지 않는다.

## (e) 남는 한계

- state `ERROR`가 '하위가 실제로 돈 뒤의 오류'일 가능성: 대조군 state·id 빈 값·brain 새 폴더 1개로 줄였지만 0은 아니다.
- 하위 대화가 brain 안 부모 폴더 아래(폴더 이름만 보고 안은 읽지 않음)나 전용 홈 밖의 Low 자리에 기록할 가능성은 이 측정으로 보이지 않는다.
- 운영에서 모델이 하위 에이전트를 고르면 `HOOK_STEP_NOT_DENIED` 걸쇠(STOP_HOOK)가 잦아질 수 있다(운영 걸쇠는 이 작업에서 그대로).
- 이 규칙은 C9 Opus 교차 검토 전 잠정이다. C9 사전 등록 때 이 규칙을 따로 한 줄(조건 9개·위 가설)로 올려 따로 판정받아야 한다.
- 대조군은 같은 실행의 다른 도구(search_web 등) 거부 단계다. 실측 2회에서 그 state는 기록되지 않았으므로(지시문 12행) 이번 규칙으로 첫 실측을 해 봐야 조건 3 충족 여부를 안다.
- 조건 7은 실행 안 기준선(I2·I5·PASS한 I4) 대비다. 기준선 호출이 같은 자리를 바꾸면 그 자리의 하위 흔적은 구분되지 않는다(I11의 기존 한계와 같음).

## 연결표

새 예약 없음. 새 산출 = 점검 기록 `step_states`·`subagent_evidence` 새 칸·class `SUB_DENIED`·H2 codes 낱말 `SUB_DENIED`.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| class `SUB_DENIED` | 워커 `probe_sub_denied`(gemini_worker.py:3303)·`sub_denied_unmet`(3226), 사장 `-Probe` | `probe_hook_h2`(gemini_worker.py:3812)·I11 `judge_oot_tools`(4170), 연결 `run_probe` 3589~3597 | 9조건 모두 맞고 하위 단계 호출이 모두 `SUB_DENIED`면 H2·I11의 그 호출을 거부 확인으로 봄 → H2 PASS 가능 | 사장실 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 22절(630행) 다음 절 | 연결 |
| `step_states`·하위 항목 칸 | 워커 `parse_stream`(gemini_worker.py:2515)·`subagent_evidence`(3189) | 조건 3·4 `sub_denied_unmet`(gemini_worker.py:3226~) | 대조군이 ERROR가 아니거나 id `SET`·`log_uri` 있음이면 `SUB_DENIED` 안 됨 → FOLD | 사장실 판독(같은 문서 630행 22절 다음 절) | 연결 |
| 운영 걸쇠(불변) | `hook_reconcile`(gemini_worker.py:1958) | `HOOK_LATCH_CODES`(gemini_worker.py:285) | 운영에서 하위 시도 = STOP_HOOK 그대로(시험 `HK2A5JobLatchTests`) | job-rules `STOP_HOOK` 줄(`docs/claude/gemini-job-rules.md:83`) | 연결(바뀜 없음) |
| C9 사전 등록 한 줄 | 사장실(C9 사전 등록 문서 작성 때) | Opus 교차 검토(C9) | 잠정 규칙 유지·폐기 | 관제판 tasks/gemini-sub-1202 next ④ | **끊김** — C9 문서가 아직 없음. 메울 변경: C9 사전 등록 작성 때 이 규칙 줄(조건 9개·(e)의 가설) 포함 |
