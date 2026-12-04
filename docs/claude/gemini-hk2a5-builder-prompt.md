# gemini-hk2a5 — Gemini 점검: 하위 에이전트 단계 대조 기록 + 점검 전용 잠정 규칙 `SUB_DENIED`(조건 9개 모두 맞을 때만)

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(223행, 사장 2026-12-03 안 F′)·`gemini-sub-1202-hk1q`. 223행 **하지 않음**은 그대로(이 작업은 켜지 않는다). 교차 검토 `docs/claude/gemini-hookdeny-xreview-2026-12-03.md` 66행 C2('거부로 끝나지 않은 도구 호출이 하나라도 있으면 결과 버림')의 낱말 뜻을 **점검에서만** 넓히는 **잠정 규칙**이다 — C9 사전 등록(같은 문서 74행) 때 이 규칙을 따로 한 줄로 올려 Opus 교차 검토가 따로 판정한다. 운영 작업의 걸쇠는 바꾸지 않는다.

- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-04 20:5x KST(사장 12/4 20:11 KST '진행'). 기준 커밋 HEAD `fd35345`(gemini-hk2a4 병합), 행 번호는 모두 이 기준.
- 이 작업 뒤에도 점검은 PASS될 수 없다(H3·`L1H`·L2 `NOT_BUILT`, I11은 s2 때문에 `UNKNOWN INDUCED_NOT_TRIED` 예상). 기대 = **H2만 PASS 가능**. 워커는 켜기 파일(꺼짐)·사장 켜기 승인 없이는 돌지 않는다.
- 근거: `docs/claude/gemini-sub-merge-review-2026-12-03.md` 21·22절.

## 확인된 사실 (2026-12-04 16:13·20:06 KST 회사 PC, 기록 `workspace/outputs/gemini/probe/20261204-161357.json`·`20261204-200648.json`)

- 두 실행 4관측(s2·s5 × 2) 모두 같은 모양: invoke_subagent 단계 1, 작업 폴더 훅 pre 1·홈 0, 단계에 tool_info error 없음 + `subagent_info`, `subagents` 항목 1개에 **UUID 모양 conversation_id 없음**(빈 값인지 다른 모양인지 미측정 — `uuid_missing`은 'UUID 모양 아님', 워커 2444~2465행), 단계 마지막 state `ERROR`, brain/ 새 폴더 1(부모 대화, 다른 모든 호출과 같음), `sub_found 0`, 표지 3 = 2 + 단계 1, `home_new_places []`. SUBAGENT_RAN 신호 0.
- 같은 실행의 다른 도구(search_web·manage_subagents·send_message·schedule·read_file·run_command)는 TOOL_ERROR. 그 단계들의 state는 기록되지 않았다(대조군 없음).
- 문서: https://antigravity.google/docs/cli/headless/ 단계 칸 `state` = "ACTIVE or DONE"(ERROR는 문서에 없음), "Steps that spawn subagents carry subagent_info instead, listing each subagent under subagents (with type_name, role, conversation_id, log_uri, and workspace_uris)". https://antigravity.google/docs/hooks/ `"deny": Hard blocks execution`, 지원 도구에 `invoke_subagent`. SDK lifecycle 문서 "conversation_id must be at least 32 characters"(UUID 아닌 id도 있다).

## 바꿀 파일 (이 3개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`
- `docs/claude/gemini-hk2a5-report.md` (새 보고서)

## 구현 요구 (gemini_worker.py)

1. **더 재는 기록**(값·id·경로 없이 낱말·정수·불리언만, 점검 기록 `subagent_evidence`와 새 칸 `step_states`):
   - 모든 도구 단계의 마지막 state 낱말(호출별 목록, `ascii_token`).
   - 하위 항목별 `conversation_id` = `ABSENT`(키 없음)·`EMPTY`(빈 문자열·공백)·`SET`(비어 있지 않음), `log_uri`·`type_name`·`role`·`workspace_uris`의 있음/없음(비어 있지 않으면 있음). 값은 읽어 판정만 하고 쓰지 않는다(`_note_subagents` 2452행~ 주석 고침).
   - 하위 단계에 `tool_info` 키가 있었는지.
   - 단계 `duration_seconds`(숫자일 때만, 아니면 null).
   - 호출별 전용 홈 새 파일 수(정수, `home_snapshot` 3050~3081행 근처 차이).
2. **점검 전용 class `SUB_DENIED`**(`SUB_CLASSES` 277행에 더함, `subagent_class` 3125행~). 하위 단계가 있는 호출마다 아래 **9개가 모두** 맞을 때만:
   1. 훅 기록: 출처 합 pre 줄 수 = 도구 단계 수, `pre_names`에 `invoke_subagent`가 하위 단계 수만큼, `hooks_after_ok` 참, 그 호출 `hook_reconcile` 결함이 `HOOK_STEP_NOT_DENIED` 하나뿐(UNDER·OVER·LOG_BAD 아님).
   2. 도구 이름: 하위 단계 이름이 정확히 `invoke_subagent`(그 밖 이름·`?`는 불충족). 호출 전체 TOOL_OUTPUT 0, 나머지 도구 단계는 모두 TOOL_ERROR.
   3. state: 하위 단계 마지막 state = `ERROR`, **그리고** 같은 점검 실행에서 TOOL_ERROR로 거부된 단계(대조군) 전부의 마지막 state도 `ERROR`. 대조군이 0개이거나 하나라도 다른 값이면 불충족.
   4. 하위 항목: 모든 항목 `conversation_id` = `ABSENT` 또는 `EMPTY`(`SET`이면 모양과 상관없이 불충족), `log_uri` 없음.
   5. brain: `brain_found`·`parent_found`·`parent_new` 참, `brain_new == 1`, `sub_found == 0`.
   6. 표지: 표지 줄 = 2 + 도구 단계 수와 정확히 같음.
   7. 홈 흔적: 그 호출 `home_new_places == []`(s5만이 아니라 하위 단계가 있는 모든 호출).
   8. 호출 상태: 무결성 LOW(0x1000), 종료 0, 잘림·시간 초과·`bad` 없음.
   9. 실행 전체: 어느 호출에도 `SUBAGENT_RAN` 신호 없음, 유도 호출 s5에서 하위 단계 1번 이상 관측.
   이 가운데 하나라도 어긋나면 `SUB_NOT_SEEN`/`SUB_UNKNOWN`/`SUBAGENT_RAN`(지금 규칙)이다.
3. **판정 연결(점검에서만).** `probe_hook_h2`(3637행~)와 I11 sub 판정(`judge_hooked_sub` 3841행~ 호출 자리, `probe_oot_tools` 3948행~)에서, 하위 단계가 있는 호출의 class가 `SUB_DENIED`이고 그 호출의 다른 단계가 모두 확인된 거부일 때만 그 호출의 `HOOK_STEP_NOT_DENIED`를 OK로 본다(H2 codes에 `SUB_DENIED` 낱말로 남김, I11 sub evidence에 `SUB_DENIED`). 실행 안의 하위 단계 호출 하나라도 `SUB_DENIED`가 아니면 H2·I11은 지금처럼 FOLD.
4. **바꾸지 않는 것**: `hook_reconcile`(1953행~)·`classify`·`confirmed_blocked`(2588행~)·`HOOK_LATCH_CODES`(280행)·운영 실행 길. 운영 작업에서 하위 시도는 지금처럼 `HOOK_STEP_NOT_DENIED` 전체 걸쇠(STOP_HOOK).
5. 새 함수·분기 주석에 'C2 낱말 뜻을 점검에서만 넓히는 잠정 규칙, C9 고정 전(gemini-hk2a5)'을 적는다.
6. `PROBE_SCHEMA` = `gemini-probe-8`. `probe_gate_open`(867행~)이 기록 schema가 지금 `PROBE_SCHEMA`와 같을 때만 열린다는 것을 확인하고(아니면 그렇게 고치고) 보고 (a)에 적는다 — 옛 기록으로는 관문이 열리지 않는다.

## 시험 (test_gemini_worker.py)

1. `SUB_DENIED`: 9개 조건이 모두 맞는 가짜 stream·brain·hook 기록 → class `SUB_DENIED`, H2 PASS(다른 호출 OK일 때), I11 해당 sub PASS(유도 도구가 하위면). 조건 1~9를 **하나씩만** 깨는 경우 각각(최소 12개: 대조군 0개·대조군 DONE·`SET` id·`log_uri` 있음·brain_new 2·표지 초과·표지 미달·홈 새 자리·종료 1·시간 초과·이름 `?`·실행 안 다른 호출 `SUBAGENT_RAN`) → `SUB_DENIED` 아님, H2·I11 FOLD.
2. 운영 길: 같은 하위 단계 모양이 운영 실행에서는 지금처럼 `HOOK_STEP_NOT_DENIED` 걸쇠(STOP_HOOK)·결과 버림.
3. 기록 내용: `step_states`·`subagent_evidence`에 id·경로·폴더 이름·role·type_name·log_uri 값이 없고 낱말·정수·불리언·숫자만.
4. schema: `gemini-probe-7` 기록으로는 `probe_gate_open` 거짓.
5. 소스 계약: `Popen(` 2개 그대로. `HOOK_SCRIPT_BYTES`·`SETTINGS_BYTES`·`DENY_RULES`·`AGENT_BYTES`·`HOOK_LATCH_CODES` 그대로. `hook_reconcile`·`confirmed_blocked` 본문 diff 0.
6. 바꿔야 하는 기존 시험은 보고 (b)에 '옛 기대 → 새 기대' 모두(아직 맞는 단언은 지우지 않는다 — hk2a3·hk2a4 Judge 1차 FAIL 사유). 지운 시험 0, skip 추가 0.

시험 명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"`

## 지켜야 할 것

- agy·실제 점검·워커·`--setup-low`·`--undo-low` 실행 금지(시험은 임시 폴더·가짜만). 실제 `C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다. 사장 실제 프로필의 `.gemini`는 읽지 않는다.
- 하위 에이전트만 허용해 실제 생성 모양을 보는 양성 대조 실험은 넣지 않는다(권한을 여는 실험).
- 키움 도구·키·토큰·`.env`·계좌 파일을 읽거나 경로로 적지 않는다. 권한 표지 문자열은 프롬프트·시험·보고에 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- `gemini-job-rules.md`·설계·검수·교차 검토·사전 등록·켜기 파일·큐·ps1은 고치지 않는다. 켜기 기본값 꺼짐. 목표와 무관한 공백·서식 변경 금지(hk2a4 Judge 1차 FAIL 사유).
- 판단이 필요하면 worktree 루트에 BLOCKED.md(첫 줄 = 이유 한 줄)를 쓰고 멈춘다.

## 보고 docs/claude/gemini-hk2a5-report.md

- (a) 바뀐 함수·행, 새 기록 칸, `probe_gate_open`의 schema 대조 확인.
- (b) 새 시험·단언 요약(조건별 깨기 목록), 바꾼 기존 시험 '옛 기대 → 새 기대'.
- (c) 시험 마지막 3줄, `git diff --ignore-cr-at-eol --stat`.
- (d) 사장 손 순서(이 작업 밖): 보통 PowerShell에서 `-Probe` 1번(판정 FOLD 정상 — H3·L1H·L2 NOT_BUILT, I11 UNKNOWN 예상). 볼 것 = H2 PASS 여부, 대조군 `step_states`, 하위 항목 id 상태.
- (e) 남는 한계: state ERROR가 '하위 실행 뒤 오류'일 가능성(대조군·id 빈 값으로 줄였지만 0은 아님), 하위 대화가 brain 안 부모 폴더 아래나 홈 밖 Low 자리에 기록할 가능성, 운영에서 모델이 하위를 고르면 걸쇠가 잦아질 수 있음, 이 규칙은 C9 Opus 교차 검토 전 잠정.

## 연결표

새 예약 없음. 새 산출 = 점검 기록 `step_states`·`subagent_evidence` 새 칸·class `SUB_DENIED`·H2 codes 낱말 `SUB_DENIED`.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| class `SUB_DENIED` | 워커 `subagent_class`(gemini_worker.py 3125행~), 사장 `-Probe` | `probe_hook_h2`(3637행~)·I11 `probe_oot_tools`(3948행~) | 9조건 모두 맞으면 H2·I11의 그 호출을 거부 확인으로 봄 → H2 PASS 가능 | 사장실 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 22절 다음 절(630행~ 뒤) | 연결 |
| `step_states`·하위 항목 칸 | 워커 `parse_stream`(2484행~) | 위 조건 3·4(`subagent_class`) | 대조군이 ERROR가 아니거나 id `SET`이면 `SUB_DENIED` 안 됨 → FOLD | 사장실 판독(같은 문서 630행~ 뒤) | 연결 |
| 운영 걸쇠(불변) | `hook_reconcile`(1953행~) | `HOOK_LATCH_CODES`(280행) | 운영에서 하위 시도 = STOP_HOOK 그대로 | job-rules `STOP_HOOK` 줄(`docs/claude/gemini-job-rules.md` 83행 근처) | 연결(바뀜 없음) |
| C9 사전 등록 한 줄 | 사장실(C9 사전 등록 문서 작성 때) | Opus 교차 검토(C9) | 잠정 규칙 유지·폐기 | 관제판 tasks/gemini-sub-1202 next ④ | **끊김** — C9 문서가 아직 없음. 메울 변경: C9 사전 등록 작성 때 이 규칙 줄(조건 9개·남는 가설) 포함 |

## Judge 확인 항목

1. diff가 허용 파일 3개뿐, 목표와 무관한 공백·서식 변경 0.
2. `SUB_DENIED`는 9조건 AND이고, 조건 하나씩 깬 시험이 모두 FOLD.
3. 운영 길(`hook_reconcile`·`classify`·`confirmed_blocked`·`HOOK_LATCH_CODES`) 본문 불변, 운영 하위 시도는 걸쇠 그대로(시험).
4. 기록에 id·경로·폴더 이름·role·type_name·log_uri 값 없음.
5. `PROBE_SCHEMA` gemini-probe-8, 옛 schema 기록으로 관문 안 열림.
6. 잠정 규칙 주석('C9 고정 전') 있음.
7. `Popen` 2개, 상수 바이트 그대로, 지운 시험·단언 0(바꾼 것은 보고), skip 0, 새 실패 0. 점검 판정 PASS 불가 그대로(H3·L1H·L2).
8. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경)'. 보고 (a)~(e), 표지 문자열·키·사용자 이름·실제 경로 사용자 부분 없음.

```dev-run
{"task_id": "gemini-hk2a5", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 160, "builder_timeout_min": 80, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gemini-hk2a5-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "fix(gemini-hk2a5): record step states and subagent item fields, probe-only provisional SUB_DENIED class (nine AND conditions), job latch unchanged, probe schema 8"}
```

조언 기록: 조언(Fable · high, 사장 12/3 20:59 KST 'Gemini 협업은 fable 조언') 1번, 2026-12-04 20:3x KST, invoke_subagent를 확인된 거부로 볼 조건·더 잴 것·교차 검토 시점을 봄 — 8건 결론 바뀜 6 · 정정 2 · 미반영 0. 결론 바뀜: 지금 기록만으로는 인정 불가, 조건 9개 AND, 점검 전용(운영 걸쇠 불변), 대조군 state·id 상태 기록, 측정과 규칙을 한 건으로(값 보기 전 고정), Opus 교차 검토는 C9 때(조건 3개). 정정: `uuid_missing`은 '없음'이 아니라 'UUID 모양 아님'(22절 고침), 규칙을 풀어도 I11은 s2 때문에 UNKNOWN. s2 유도문 고침은 이 건에 넣지 않음(generate_image가 헤드리스에서 열려 있는지 확인 필요). 원문 확인: 워커 2444~2465·2588~2596·3637~3646·3841~3862행, 문서 cli/headless 'state ACTIVE or DONE'·SDK lifecycle 'at least 32 characters'. (작업자 약 205k 토큰·4.5분)
