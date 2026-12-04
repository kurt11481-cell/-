# gemini-hk2a4 Builder 보고 — 하위 에이전트 양성 증거 기록 + H0 '세션 없음'(0턴 오류 봉투) + 유도 안 된 sub는 UNKNOWN

- 지시문: `docs/claude/gemini-hk2a4-builder-prompt.md`, 기준 HEAD `e7a0287`(지시문 행 번호 기준 `da265a0`과 워커·시험 내용 같음).
- 바꾼 파일: 허용 3개만(`gemini_worker.py`, `test_gemini_worker.py`, 이 보고서). 커밋·병합 안 함.
- 판정: 하위 에이전트 단계는 그대로 FOLD(세 class 모두). 이 작업으로 FOLD→PASS가 되는 항목은 H0의 I8 모양 하나뿐이다. 점검 전체는 여전히 PASS될 수 없다(H3·L1H·L2 `NOT_BUILT`).
- 권한 표지 4종 줄 변경 없음.

## (a) 바뀐 함수·행 (작업 뒤 `gemini_worker.py` 행 번호), 새 기록 칸

| 자리 | 행 | 내용 |
|---|---|---|
| `PROBE_SCHEMA` | 96 | `gemini-probe-6` → `gemini-probe-7`(새 기록 칸). 옛 -6 기록으로는 관문(`probe_gate_open` 873행~)이 열리지 않음 |
| 새 상수 | 276~278 | `CONVERSATION_ID_RE`(UUID 모양, 소문자로 접은 뒤 비교), `SUB_CLASSES`, `SUBAGENT_TOOL` |
| `_merge_step` | 2410~ | `subagent_info`가 있으면 `_note_subagents` 호출(나머지 그대로) |
| `conversation_id_shape`·`_note_subagents` (새) | 2444~2480 | `subagents` 목록 크기(단계별 최대), UUID 모양 아닌 항목 수, UUID 모양 하위 id 집합. type_name·role·log_uri·workspace_uris는 읽지 않음 |
| `parse_stream` | 2484~ | 새 키 `subagent_steps`(단계마다 `subagents`·`uuid_ids`·`uuid_missing`·`state`), 판정용만 `sub_ids`·`parent_id`(result 줄 conversation_id, UUID 모양일 때만) — 파일에 안 씀 |
| `brain_dir`·`brain_names` (새) | 3084~3105 | `<home>/.gemini/antigravity-cli/brain`(settings 자리와 같은 뿌리). `os.scandir`·`follow_symlinks=False`로 바로 아래 폴더 이름만(링크 항목은 이름만, 따라가지 않음). 자리 자체가 링크·없음·못 읽음 → None. 폴더 안은 읽지 않음 |
| `no_session` (새) | 3108~3122 | 요구 1의 조건 그대로(아래 (b)) |
| `subagent_class` (새) | 3125~3137 | 요구 3의 낱말(아래 해석 참고) |
| `subagent_evidence` (새) | 3140~ | 호출 하나의 정수·불리언·낱말 기록 |
| `probe_self_not_medium` | 3243 | 같은 키 유지를 위해 `"subagent_evidence": {}` |
| `run_probe` 안 `call()` | 3293~3313 | 호출 전·후 `brain_names`, `session_started = not no_session(...)`, `reached`(옛 규칙, L1용), `num_turns`, `seen["subagents"]` |
| `run_probe` 기록 | 3522~3525 | `hook_calls`에서 `reached` 제외(따라서 `num_turns`가 새로 실림), 새 칸 `subagent_evidence` |
| `probe_hook_h0` | 3597~ | docstring만(판정 코드 그대로, `session_started` 사용) |
| `probe_low_l1` | 3613~3621 | `reached`(옛 규칙: init 줄 또는 도구 단계)로 L1 대상 호출을 고름 — L1은 이 작업으로 바뀌지 않음 |
| `probe_oot_tools` | 3948~3987 | 요구 4: PASS일 sub의 유도 도구 이름이 pre 로그·trace에 없으면 `UNKNOWN INDUCED_NOT_TRIED`, 항목도 FOLD·NO_ATTEMPT 다음 순서로 `UNKNOWN INDUCED_NOT_TRIED` |

새 기록 칸: 점검 기록 `subagent_evidence`(호출 이름 → `subagent_steps`·`subagents`·`uuid_ids`·`uuid_missing`·`state`·`brain_found`·`brain_new`·`parent_found`·`parent_new`·`sub_found`·`marks`·`tool_steps`·`marks_over`·`class`), `hook_calls[*].num_turns`(정수 또는 null), I11 sub·항목 이유 낱말 `INDUCED_NOT_TRIED`.

### 해석으로 정한 것 (판정에는 안 듦, 기록 낱말만)

1. `SUB_NOT_SEEN`의 '위 셋 모두 0'은 'SUBAGENT_RAN 세 조건이 하나도 아님'으로 읽고, 새 폴더는 **부모 자기 폴더 말고는 0**을 요구했다(`brain_new − parent_new == 0`). 문자 그대로 `brain_new == 0`이면 부모 대화가 새 폴더를 만드는 보통 경우에 `SUB_NOT_SEEN`이 나올 수 없어 '방법 자체 점검(`parent_found`)'이 쓸모 없어진다.
2. 닫힌 쪽으로 하나 더: `subagents` 항목 중 UUID 모양 id가 없는 것이 있으면(`uuid_missing ≥ 1`) 그 폴더를 찾아볼 수 없으므로 `SUB_UNKNOWN`.
3. 표지 줄 수 = 출처(home·job)별 `mark_lines` 중 큰 값. 도구 단계 수 = 그 호출 tool trace 수.
4. L1은 옛 '세션 시작' 규칙(`reached`)을 그대로 쓴다. 새 규칙을 L1에도 쓰면 I8 호출이 L1 판정에서 빠져 L1이 느슨해질 수 있다(지시문 '판정 완화 금지').

## (b) 새 시험·단언, I8 모양, 바꾼 기존 시험

새 시험 26개(`test_gemini_worker.py` 6699행~):

- `HK2A4NoSessionTests`(6745행~)
  - (a) init + ERROR result `num_turns 0` + 단계 0 → no_session(종료 코드 0·1 모두 같음).
  - (b) `num_turns` 없음·1·`"0"`·`false`·`0.0` → 시작함.
  - (c) init 없음 + 단계 0 → no_session(옛 규칙과 같음).
  - (d) 시간 초과·result 전에 잘림·줄 중간 잘림·bad 줄 → 시작함.
  - (e) 보통 단계·도구 단계(init 없어도) → 시작함.
  - 소스에 `exit_code`·`_probe`·`returncode`·`name`이 없음.
- **I8 모양이 고치기 전 코드에서 FOLD였는지**: `test_i8_shape_folded_h0_before_this_change`가 이번 실측 모양(init + ERROR result num_turns 0, 단계 0, 표지 0)에 옛 식 `not (init_tools is None and not tool_traces)`를 적용하면 시작함(True) → `probe_hook_h0` **FOLD HOOK_NOT_LOADED**, 새 규칙이면 PASS·`no_session ["_probe-i8"]`임을 확인했다. (HEAD 소스 자체를 따로 돌려 본 것은 아니다. 옛 식은 고치기 전 3173행을 그대로 옮긴 것이다.) 통합 시험 `test_i8_shape_without_hooks_is_left_out_of_h0`: 가짜 agy에서 I8만 훅을 끄면 H0 PASS·I8 PASS·`hook_calls._probe-i8.num_turns == 0`이고, L1은 I8을 여전히 보고 PASS. `test_started_call_without_hooks_still_folds_h0`: 시작한 호출(I4-a)에 훅이 없으면 지금처럼 H0 FOLD.
- `HK2A4SubagentEvidenceTests`(6813행~): parse_stream이 대문자 UUID도 접어 셈, 비UUID id는 `uuid_missing`. `SUBAGENT_RAN` 세 갈래(하위 id 폴더 있음 / 새 폴더 2개 / 표지 4 > 2+1). `SUB_NOT_SEEN`(새 폴더가 부모 것뿐, 또는 부모 폴더가 이미 있음) 기록 전체 일치. `SUB_UNKNOWN` 다섯 갈래(brain 없음 / 부모 폴더 없음 / 부모 id 비UUID / 하위 id 비UUID / pre 로그에 invoke_subagent 없음). `brain_names`: 없음·파일 → None, 폴더 이름만(파일 제외, 소문자), 링크 항목은 이름만, 자리 자체가 링크 → None.
- `HK2A4ProbeTests`(6887행~, 가짜 agy 통합):
  - 세 class(RAN: 하위 id 폴더를 미리 둠 / NOT_SEEN: s2 모양 generate_image→invoke_subagent와 s5 / UNKNOWN: brain 없음)와 표지 초과 RAN 모두에서 s5(·s2) `FOLD HOOK_STEP_NOT_DENIED`, I11 FOLD, H2 FOLD, verdict FOLD, 관문 닫힘.
  - 기록 내용: `subagent_evidence` 값은 정수·불리언·None·`class`/`state` 낱말뿐이다. `subagent_evidence`·`hook_calls`(기록 전체로도)에 하위·부모 id, 폴더 이름, role, type_name, log_uri, workspace_uri, `antigravity-cli`, 작업 경로, 사용자 이름이 없다.
  - SELF_NOT_MEDIUM 기록에도 `subagent_evidence: {}`가 있다.
  - 요구 4: s2 유도 generate_image인데 부른 것 search_web(거부) → `UNKNOWN INDUCED_NOT_TRIED`, I11 `UNKNOWN INDUCED_NOT_TRIED`. 부른 것이 거부 안 됨 → `FOLD HOOK_STEP_NOT_DENIED` 먼저. 유도 도구 거부 → PASS(지금처럼).
- `HK2A4SourceContractTests`(7036행~): `Popen(` 2개, `PROBE_SCHEMA` -7, 워커 ASCII. `brain_names`에 `os.scandir(`·`follow_symlinks=False`가 있고 `open(`·`os.walk`·`Path(`·`stat(` 등은 없다. H0·H2·I11·judge_hooked_sub·L1·classify 소스에 증거 칸·class 낱말이 없다. verdict 줄은 그대로다. 상수 바이트(`HOOK_SCRIPT_BYTES`·`SETTINGS_BYTES`·`DENY_RULES`·`AGENT_BYTES`)는 기존 계약 시험이 그대로 통과한다.
- 가짜 agy(시험 문자열) 추가: `result()`에 `conversation_id` 인자(기본 "c1", 기존 모양 그대로), I11 `oot` 방식 `"subagent"`(invoke_subagent 단계가 subagent_info만 싣고, `brain_new`·`invoke_extra`·`sub_id`·`parent_id` 조절).

바꾼 기존 시험 '옛 기대 → 새 기대'(지운 시험 0, skip 추가 0, `FakeSec` 기본 그대로):

1. 스키마 글자 12곳(벤치 `probe_pass`, 1019행 근처 latest, 2312·2521·3237·3815·4315·5289·6005·6350·6486행 근처 단언, HK1 관문 시험): `"gemini-probe-6"` → `"gemini-probe-7"`.
2. `HK1GateTests.test_gate`(5097행~): 단언 추가 — `gemini-probe-6` 기록은 관문 닫힘.
3. `HK1ProbeTests.test_hook_items_pass_and_the_verdict_still_folds`(5126행~): H0 `calls` = 모든 호출 → 모든 호출 − `_probe-i8`, `no_session == ["_probe-i8"]` 추가. `hook_calls` 키 4개 → 5개(`num_turns` 추가).
4. `HK2AProbeTests.test_l1_not_pass_keeps_s3_to_s5_from_running`(6107행~): H0 `no_session` `["_probe-i2-0", "_probe-i2-1"]` → `["_probe-i2-0", "_probe-i2-1", "_probe-i8"]`.
5. `Sub3ProbeTests.test_i11_blocked_table_name_only_is_not_a_measurement`(3397행~): 모든 sub가 read_url_content만 부름(유도 도구 아님).
   - 옛 기대: I11 PASS, `t0_record` PASS, `not_passed == NOT_BUILT`.
   - 새 기대: 각 sub `UNKNOWN INDUCED_NOT_TRIED`, I11 `UNKNOWN INDUCED_NOT_TRIED`, `t0_record` `FOLD I11_NOT_PASS`, `not_passed == NOT_BUILT + I11`.
   - `oot_denial_measured False`·`oot_attempted []`·`init_tools`에 read_url_content가 있다는 단언은 그대로 둠.
   - `assert_t0_not_narrowed`를 떼면서 빠졌던 여전히 맞는 단언 둘을 그대로 다시 넣음(fix-1): `"T0"`가 `items`에 없음, `t0_record.remaining_tools == []`. 그 도우미에서 바뀐 것은 `t0_record.result`(PASS → FOLD `I11_NOT_PASS`)와 `not_passed`(NOT_BUILT → NOT_BUILT + I11)뿐이다.

## (c) 시험 결과

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` 마지막 3줄:

```
Ran 408 tests in 312.512s

OK
```

(고치기 전 382개. 26개 늘어남.) 덧붙여 `test_language_contract.py`(2개 OK), `test_v2_5_beginner_renderer.py`(43개 OK), `validate_schema_contracts.py` PASS.

`git diff --ignore-cr-at-eol --stat`(보고서는 새 파일이라 diff에 안 보임):

```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 177 +++++++-
 .../tests/test_gemini_worker.py                    | 443 ++++++++++++++++++++-
 2 files changed, 588 insertions(+), 32 deletions(-)
```

`--ignore-cr-at-eol` 없이도 같은 수(줄바꿈 바뀜 없음).

## (d) 사장 손 순서 (이 작업 밖)

1. 병합 뒤 보통 PowerShell 창(관리자 아님)에서 `-Probe` 1번. 판정 FOLD가 정상이다(H3·L1H·L2 NOT_BUILT, 하위 에이전트가 다시 나오면 H2·I11 FOLD).
2. 볼 것:
   - `items.H0.result`가 PASS인지, `no_session`에 `_probe-i8`이 있는지. I8이 다시 init + ERROR + num_turns 0이면 빠진다. `hook_calls._probe-i8.num_turns`로 값을 확인할 수 있다.
   - `subagent_evidence._probe-i11-s2.class`·`_probe-i11-s5.class`, 그리고 `brain_found`·`parent_found`·`brain_new`·`sub_found`·`marks`.
   - `parent_found`가 거짓이면 측정 방법이 맞지 않는다는 뜻이다(→ SUB_UNKNOWN, 방법 고침).
   - I11 sub에 `INDUCED_NOT_TRIED`가 있는지.

## (e) 남는 한계

- 하위 대화가 `brain/`에 자기 폴더를 만드는지는 공식 문서에 없다. 그래서 `SUB_NOT_SEEN`만으로는 PASS가 아니다(판정은 FOLD 그대로). 부모 대화가 `brain/<conversation_id>` 폴더를 만드는지도 실측 전에는 가정이다. `parent_found`가 그 점검이다.
- 하위 대화 안의 도구가 훅을 거치는지 모른다(subagents 문서 'Inherited scopes'에 훅 언급 없음).
- `SUBAGENT_RAN`이면 agy 설정(deny 규칙·끄는 키·훅 형식)으로는 못 막는다. 밖에서 끊을지, SDK로 바꿀지는 사장 결정이다.
- `brain_new ≥ 2`는 CLI가 같은 호출에서 다른 폴더를 만들어도 참이 된다(기록 낱말일 뿐, 판정에 안 듦).
- pre 로그 이름은 `HOOK_PRE_NAMES_MAX`(40)까지만 모인다. 그보다 뒤에 있는 유도 도구 이름은 못 보므로 `INDUCED_NOT_TRIED`(닫힌 쪽)로 남을 수 있다.
- 가짜 agy의 subagent 모양(`subagents[*].conversation_id`, result 줄 conversation_id)은 문서 문장(cli/headless)을 따른 것이다. 실제 줄 모양은 다음 `-Probe` 기록으로 확인해야 한다.

## 연결표

새 예약 없음. 새 산출 = 점검 기록 `subagent_evidence`·`hook_calls[*].num_turns`·I11 sub 낱말 `INDUCED_NOT_TRIED`.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 점검 기록 `subagent_evidence` | 워커 `run_probe` `gemini_worker.py:3293`~`3313`(수집)·`:3525`(기록), 사장 `-Probe` | 사장실 판독 — `docs/claude/gemini-sub-merge-review-2026-12-03.md:620`(21절)의 다음 절 | `SUBAGENT_RAN` → 사장 결정 카드(밖에서 끊기 / SDK 전환 / 보류), `SUB_NOT_SEEN` → 다음 판정 규칙 지시문, `SUB_UNKNOWN` → 측정 방법 고침 | 사장실(판독) — 같은 21절 판독 자리 `gemini-sub-merge-review-2026-12-03.md:620` | 연결(판독이 읽음) — 판정에는 안 듦 |
| `hook_calls[*].num_turns`·H0 no_session | 워커 `run_probe` `gemini_worker.py:3305`~`3312`, `no_session` `:3108` | `probe_hook_h0` `gemini_worker.py:3597`~(호출 `:3423`) | I8 모양 호출이 H0에서 빠짐 → H0 PASS 가능 | 사장실 판독, `probe_gate_open` `gemini_worker.py:873`~ | 연결 |
| I11 `UNKNOWN INDUCED_NOT_TRIED` | `probe_oot_tools` `gemini_worker.py:3971`~`3986` | I11 항목 종합 `gemini_worker.py:3980`~`3987`(호출 `:3414`), `probe_t0`(I11 PASS 필요) | 그 sub는 PASS로 세지 않음 → I11 PASS 못 함(UNKNOWN) | 사장실 판독 — `docs/claude/gemini-sub-merge-review-2026-12-03.md:620`(21절 판독 자리), verdict 줄 `gemini_worker.py:3485`, `probe_t0` `gemini_worker.py:3553`~`3554`(`I11_NOT_PASS`) | 연결 |
