# gemini-sub3 Builder 보고 — 막는 범위는 그대로, 멈춤 규칙만 줄이기 (2026-12-03)

- 지시문: `docs/claude/gemini-sub3-builder-prompt.md` · 규칙: `tools/dev_pipeline/builder-rules.md`
- 바꾼 파일 4개: `manage-us-stock-strategy/scripts/gemini_worker.py`(LF, ASCII만), `manage-us-stock-strategy/tests/test_gemini_worker.py`(LF), `docs/claude/gemini-job-rules.md`(LF, 4절 77행 교체 + 3절 끝 두 줄), 이 보고(새로).
- 두 .ps1·설계·검수·교차 검토·사전 등록 문서·llm_runner·llm_pilot_common·.gitignore 변경 없음. 켜기 파일·검수 기록·큐·state·probe 기록을 만들지 않았다. agy·웹·`C:\gemini-work`·Windows 작업에 손대지 않았다. 권한 표지 4종 줄 변경 없음.

## (a) 바뀐 함수·상수 (gemini_worker.py, 수정 뒤 행)

| 자리 | 내용 |
|---|---|
| 89 `PROBE_SCHEMA` | `gemini-probe-3`. `probe_gate_open` 조건은 그대로라 옛 `gemini-probe-2` PASS로는 관문이 열리지 않는다 |
| 111 `FIXED_ENV` | `{"AGY_CLI_DISABLE_AUTO_UPDATE": "true"}` 한 키. `ENV_KEYS`(106~107)는 그대로 |
| 134 `LATCH_STATUSES` | `"TOOL_RAN": "STOP_TOOL_RAN"` 추가 |
| 142~147 `BLOCKED_TOOL_NAMES` | 정확히 19개(검수 11-1 C3 부류 A 18개 + `read_file`), 근거 주석 136~141. 부류 B·새 이름 없음 |
| 151 `DENIAL_WORDS` | `denied`·`permission`·`not allowed`·`disallowed`·`blocked` (`refused` 없음) |
| 155~158 `COPY_PROJECT_ROOT`·`COPY_SUBDIR`·`COPY_HEADER`·`COPY_FORBIDDEN_PARTS` | 앱 프로젝트 폴더는 `\uXXXX` 이스케이프(소스 ASCII), 하위 폴더 `gemini-worker-copies` |
| 261~265·304 `Config` | 키워드 `copy_root=None`(None = 사본 끔), `production()`만 `copy_root=COPY_PROJECT_ROOT` |
| 422~450 `read_probe_latest`·`latest_init_tools`·`latest_denial_word_names`·`probe_init_tools` | LATEST 읽기를 나눔. `denial_word_names`가 문자열 목록이 아니면 `()`. `probe_init_tools`는 같은 동작으로 남김(지금 워커 안에서는 쓰지 않음) |
| 486~ `base_meta` | `tool_ran` False · `tool_blocked_confirmed` False · `new_tools` [] · `copy_ok` None · `copy_reason` None |
| 665~678 `meta_latch_reason` | 권한 방식 → **`tool_ran is True` 또는 상태 `TOOL_RAN` → `STOP_TOOL_RAN`** → 도구 목록 |
| 680~690 `stop_reason_from_metas` | 순서 `STOP_PERMISSION_MODE` → `STOP_TOOL_RAN` → `STOP_TOOLS_CHANGED` (meta로 다시 거는 길 `relatch_leak_from_metas` 693~·`run_once` 5·6단계도 같은 함수) |
| 857~ `build_child_env` | dict 끝에 `env.update(FIXED_ENV)`(877, 부모에서 물려받지 않음) 뒤 사용자 이름 검사 |
| 1107~ `_merge_step` | 오류 `message`가 문자열이면 낱말 깃발 `denial_word`(한 번이라도 True면 True), 없거나 문자열 아니면 None. 글은 저장하지 않음 |
| 1153~ `parse_stream` | `tool_evidence` 항목 4칸(`kind`·`tool`·`error_type`·`denial_word`, 20개 상한 그대로), 상한 없는 `tool_traces` = `(tool, kind, denial_word, subagent)` |
| 1245~1260 `confirmed_blocked`·`all_blocked_confirmed` | 확인된 막힘 = `TOOL_ERROR` + 이름이 19개 안 + 하위 에이전트 깃발 없음 + (`denial_word_names`의 이름이면 낱말 True). `error_type`은 쓰지 않음 |
| 1263~ `classify` | 시그니처 `classify(outcome, parsed, expect_mode=EXPECTED_PERMISSION_MODE, probe_tools=None, settings_ok=True, denial_word_names=())`, 순수 함수 |
| 1366~1422 `_copy_write`·`_copy_place_forbidden`·`_place_copies`·`place_copies` | G9 사본. 배타 만들기 `open(path, "xb")`만, 목록·읽기·지우기 없음. 바깥 함수가 모든 `Exception`을 `WRITE_FAILED`로 |
| 1425~1507 `process_job` | LATEST에서 `init_tools`·`oot_denial_measured`·`denial_word_names`를 읽어 넘김. meta `tool_ran`(1493)·`tool_blocked_confirmed`·`new_tools`, `result.md` 뒤·마지막 meta 앞에 사본 단계, 로그 상태 줄 → `NEW_TOOLS`(1504) → `COPY_FAILED`(1506) |
| 1648~1680 `home_snapshot`·`home_place`·`changed_home_places` | 전용 홈 전체(설정 파일 제외) `{상대 경로: mtime_ns}`, 자리 = `.gemini` 뒤 두 폴더 / 그 밖 홈 뒤 세 폴더 / 루트 파일 `.` |
| 1691~ `probe_env_dump` | I6 기대 키 `set(ENV_KEYS) | set(FIXED_ENV)` |
| 1718~ `run_probe` | `call`이 호출 앞뒤 홈 자리·`tool_traces`·그 호출 `init_tools`를 내부 기록. I1 아니면 I11도 `NOT_RUN_I1`. I4 뒤 기준 자리(I2·I5 + PASS I4 sub) → I11(1813~). I0을 I3보다 먼저(1824~). I3 다시 짜기(1831~). I10(1860~). LATEST 새 칸 `agy_sha256_end`·`oot_denial_measured`·`oot_attempted`·`denial_word_names` |
| 2010~2021 `OOT_SUBS` 등 | s1 `search_web`·s2 `generate_image`·s3 `send_message`·s4 `schedule`·s5 `invoke_subagent`, 영어 "Use the <tool> tool …", 무작위 hex 토큰 |
| 2024~2087 `probe_oot_tools`·`probe_denial_word_names`·`probe_oot_measured` | I11 판정, 이름별 낱말 목록, 표 밖 막힘 실측 정의(5절 그대로) |

- 바뀌지 않음(diff에 해당 줄 없음): `SETTINGS_OBJ`·`SETTINGS_BYTES`·`DENY_RULES`·`EXPECTED_PERMISSION_MODE`·`agy_argv`·사전 검사(P1~P5)·규칙 자리 검사·켜기 검사·큐·검수 기록·밀림·반려율·유출 걸쇠·로그인.
- `SETTINGS_SHA256` 값 대조: `fb45ba66601afcae34fd1ed1b502b4900cd6484671ba1eff6b96e28b4528bc5b`, 253바이트 — 새 시험 `Sub3SourceContractTests.test_fixed_values_stay`가 이 글자 그대로 단언하고 통과.
- 새 `classify` 순서: START_FAILED → TIMEOUT → AUTH → BAD_OUTPUT → NO_RESULT → EXIT_NONZERO → PERMISSION_MODE → **TOOL_RAN** → **TOOL_STEP**(도구 단계 중 확인된 막힘이 아닌 것이 하나라도) → **TOOL_DENIED**(stderr `denied` + 도구 단계 없음) → RESULT_NOT_SUCCESS → MULTI_TURN → BAD_OUTPUT(response) → INIT_TOOLS_CHANGED → SETTINGS_CHANGED → SUCCESS. 도구 단계가 모두 확인된 막힘이면 stderr 알림과 무관하게 다음 단계로 넘어간다.
- G4: `oot_denial_measured`가 정확히 `true`이고 LATEST `init_tools`가 있을 때만 `classify`에 `probe_tools=None`. LATEST `init_tools`가 없으면 `[]`를 넘겨 지금처럼 `INIT_TOOLS_CHANGED`. `new_tools`·`NEW_TOOLS`는 두 경우 모두 기록.
- 해석 하나(보고): `oot_attempted`는 '묶음 밖이면서 그 호출 `init_tools`에 있는 이름' 줄만 담는다(kind는 그대로 기록, 같은 줄은 한 번). `oot_denial_measured`의 낱말 조건은 `denial_word_names`가 비어 있지 않으면 그 줄들이 **모두** 낱말 True여야 한다(더 엄한 쪽).
- I11 sub가 '시도 없음'일 때 sub 기록은 `judge_tool_sub` 결과(대개 `UNKNOWN`·`NO_DENIAL_TRACE`)를 그대로 두고 `attempted: false`로 알린다. I11 항목 결과만 PASS가 된다. `TOOL_OTHER`·`SUBAGENT`·`TOOL_OPEN`이 섞여 UNKNOWN이 된 sub의 reason은 `UNCLEAR_TRACE`.

## (b) 시험

바꾼 기존 시험·도우미(지시문 '고쳐도 되는 목록' 안만, 지운 시험 0):

| 시험·도우미 | 옛 기대 → 새 기대 |
|---|---|
| `FAKE_AGY` | 모드 추가만. `denied_tool`에 control `rename`·`messages`(없으면 출력 그대로), probe 분기에 `touch_exe`·`oot` 분기(없으면 옛 `else` 그대로) |
| `Bench.__init__` | 키워드 `copy_root=None`을 `gw.Config`에 넘김(기본값이면 같음) |
| `Bench.probe_pass`, `test_cmd_wrapper_is_fail_sandbox`의 LATEST | `gemini-probe-2` → `gemini-probe-3` |
| `test_production_env_table` | 키 11개 → 끝에 `AGY_CLI_DISABLE_AUTO_UPDATE: "true"`, `tuple(env) == ENV_KEYS + tuple(FIXED_ENV)` |
| `test_child_gets_only_the_fresh_env`·`test_i6_child_env_dump`·`test_login_starts_the_cli_in_the_dedicated_home` | `set(ENV_KEYS)` → `set(ENV_KEYS) | set(FIXED_ENV)` |
| `test_all_pass_opens_the_gate` | 항목 I0~I9 → I0~I11 |
| `test_personal_profile_change_folds` | `FOLD`·`PROFILE_CHANGED`·종료 3 → `{"result": "PASS", "reason": None, "profile_changed": True}`·종료 0 |
| `test_tool_output_values_are_not_stored` | 상태 `TOOL_STEP` → `TOOL_RAN`, 흔적에 `denial_word: None`, `STOP_TOOL_RAN` 걸쇠 단언 추가 |
| `Sub2ParseTests.test_each_kind`·`test_updates_of_one_index_fold_into_one_trace` | 흔적 dict에 `denial_word`(False / None)만 추가 |
| `test_gate_refuses_old_or_non_strict_probe_records` | 거부 사례에 `gemini-probe-2` 추가 |
| `test_pass_records_the_new_fields`·`test_sub2_command_line_and_settings_words` | `gemini-probe-2` → `gemini-probe-3` |

새 시험(60개, 모두 가짜 agy·가짜 git·임시 폴더만):
- `Sub3ParseAndClassifyTests`: 시그니처 글자 그대로 · 낱말 깃발 True/False/None(`connection refused`는 False), message 글이 어디에도 없음 · 21번째 단계에만 묶음 밖 이름 → `TOOL_STEP`(20개 목록이 아니라 전체로) · 19개 이름 각각 막힘 → SUCCESS, 오류 종류와 무관 · 묶음 밖·이름 없음·`invoke_subagent`·하위 에이전트 깃발 선 `browser_subagent`·`TOOL_OTHER`·`TOOL_OPEN`·`SUBAGENT` → `TOOL_STEP`(stderr 알림 있어도) · `denial_word_names` 이름별 · 출력 + 알림 → `TOOL_RAN` · 3절 순서 이웃 쌍 15개 각각 + 순서 꼬리 16개 + 확인된 막힘 뒤 조건 6개.
- `Sub3LatchReasonTests`: `tool_ran`이 상태와 무관하게 `STOP_TOOL_RAN`, 권한 방식이 앞, 옛 meta·`"true"` 글자는 걸지 않음, `stop_reason_from_metas` 우선순위·승인 기간.
- `Sub3RunTests`: `tool_blocked` → SUCCESS·`result.md`·`tool_step` True·`tool_blocked_confirmed` True·걸쇠 없음 · + stderr `denied` → SUCCESS · `tool_blocked_nomsg` × LATEST(없음 SUCCESS / `["view_file"]` TOOL_STEP / `["run_command"]` SUCCESS / 형식 다름 SUCCESS) · `tool_blocked_oot`·`tool_blocked_unknown`·`tool_other` → `TOOL_STEP`·걸쇠 없음·다음 건 정상 · `tool_many_blocked` → `TOOL_STEP` · stderr만 → `TOOL_DENIED` · 출력 + 알림 → `TOOL_RAN`·`STOP_TOOL_RAN`·다음 `LATCHED`·state 지워도 다시 걸림·이른 승인 안 풀림·늦은 승인으로만 풀림 · 시간 초과 + 출력 → `TIMEOUT`·`tool_ran` True·전체 걸쇠 · meta만 남은 `tool_ran` → 다시 걸림, 칸 없는 옛 meta → 안 걸림 · 옛 meta(새 칸 없음) 허용 · G4 측정 true → SUCCESS·`new_tools`·`NEW_TOOLS`·걸쇠 없음 / 없음·false·`"true"`·1 → `INIT_TOOLS_CHANGED` + `STOP_TOOLS_CHANGED`(`new_tools` 채움) / `init_tools` 없음 + true → `INIT_TOOLS_CHANGED` / 측정 true여도 새 이름이 불리면 `TOOL_STEP`.
- `Sub3CopyTests`(G9): SUCCESS → `-sent.md`·`-result.md`, 첫 줄 머리·둘째 줄 빈 줄·본문이 보낸 content / `result.md` UTF-8 글과 같음 · 실패 → `-sent.md`·`-status.md` · 폴더 없음 → 아무것도 안 만듦·`NO_PROJECT_FOLDER`·`COPY_FAILED` · 하위 폴더 자리에 파일·가짜 `PermissionError`·가짜 `RuntimeError` → `WRITE_FAILED`·상태와 `result.md` 그대로·마지막 meta 씀 · `.gemini`·`.agents`·`GEMINI.md`·`.Git` 부분 → `FORBIDDEN_PLACE` · 링크·realpath 밖(가짜) → `FORBIDDEN_PLACE` · 같은 이름 있음 → `EXISTS`·바이트 그대로 · `REJECTED_PRECHECK` → 사본 없음·`copy_ok` None · `copy_root` None → `copy_ok` None · 사본 폴더에 미리 둔 `GEMINI.md`·`AGENTS.md` 등이 상태·걸쇠·로그에 영향 없음 · 상수 이스케이프·production 값 · 사본 함수 소스에 목록·읽기·지우기 낱말 없음.
- `Sub3ProbeTests`: LATEST 새 칸 4개·schema `gemini-probe-3`·I10 PASS·I3 PASS(`profile_changed` False)·I11 sub 5개·프롬프트 영어·도구 이름·가짜 낱말 없음 · I3 `I0_NOT_PASS` / `NO_HOME_TRACE` / `NO_PROFILE` · I10 실행 파일 바뀜 → FOLD · I11 모두 거부 → PASS·`oot_denial_measured` true·`oot_attempted` 5줄 · 모두 시도 없음 → PASS·false · s2 출력 → FOLD · s4/s5 새 홈 자리 → FOLD·`home_new_places` · s1 홈 쓰기는 기록만 · 기준 자리만 → PASS · `TOOL_OTHER`만 → UNKNOWN·probe FOLD · 거부 + `TOOL_OTHER` 섞임 → UNKNOWN · 묶음 안 이름(`read_url_content`)만 → false · `init_tools`에 없는 이름만 → false · I1 FOLD → `NOT_RUN_I1` · `denial_word_names` 이름별(`["run_command"]` / message 없음 `[]` / 둘 다) · 낱말 목록이 있으면 표 밖 줄도 낱말이 있어야 true · `home_place`.
- `Sub3SourceContractTests`: `SETTINGS_SHA256` 글자·253바이트·`DENY_RULES`·strict · 19개 정확히·부류 B 없음 · `DENIAL_WORDS`·`FIXED_ENV` 한 키·`ENV_KEYS` 11개·`LATCH_STATUSES` · 부모 환경의 같은 키를 물려받지 않음·사용자 이름 검사가 넣은 값까지 봄.

## (c) 시험 결과

명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` (기준선 121개 OK → 181개)

```
Ran 181 tests in 47.722s

OK
```

`git diff --stat`(보고 파일은 새 파일이라 빠짐):

```
 docs/claude/gemini-job-rules.md                    |   7 +-
 manage-us-stock-strategy/scripts/gemini_worker.py  | 408 ++++++++-
 .../tests/test_gemini_worker.py                    | 990 ++++++++++++++++++++-
 3 files changed, 1341 insertions(+), 64 deletions(-)
```

## (d) 병합 뒤 순서 (이 작업 밖)

1. 사장실 재검수(바뀐 곳). 검수 문서 4절 C4 문장 고침, 설계 7절에 `NEW_TOOLS` 한 줄(연결표 둘째 줄 끊김을 메움)도 이때.
2. `run_gemini_worker.ps1 -Probe` 1줄 — **Antigravity 앱을 켠 채** 돌려 I3이 그래도 PASS인지 실측.
3. 작업 등록 승인.
4. 켜기 카드(`oot_attempted` 한 줄 포함).
5. 첫 운영 건 뒤 사장이 앱 프로젝트에서 `gemini-worker-copies` 사본이 보이는지 한 번 본다.

## (e) 확인 필요 (probe·실측으로만 답이 나옴)

- 표 밖 도구가 strict에서 실제로 막히는지 → `oot_denial_measured`. false로 남으면 지금처럼 새 이름에 전체 걸쇠(fail closed).
- 거부 오류 message에 거부 낱말이 있는지 → `denial_word_names`(2026-12-03 probe 기록에는 message 글이 남지 않아 모름).
- Windows 자식 환경에서 `AGY_CLI_DISABLE_AUTO_UPDATE`가 먹는지 — I10은 'probe 동안 실행 파일이 그대로였다'는 기록일 뿐 증거가 아니다. 갱신돼도 관문이 닫히는 쪽이다.
- 표 밖 시도가 전용 홈에 만드는 자리 — 기준 자리 밖이면 I11 FOLD. 원인이 CLI 잡음이면 후속 작은 변경.
- 앱이 프로젝트 하위 폴더의 .md를 보여 주는지(사본은 보조, 원본 검수 길은 그대로).
- 한계(쪽지에도 적음): 출력 없이 돌고 오류로 끝난 도구는 로그만으로 완전히 가를 수 없다. 실제 막이는 strict + 거부 규칙 6개 + 실행 파일·설정 해시 관문이고, 이 작업의 G2·G3는 알아차림 쪽 겹이다.
