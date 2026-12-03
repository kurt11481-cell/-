---
id: gemini-sub3-builder-prompt
title: "Gemini 서브 작업자 멈춤 규칙 줄이기 — 막는 범위는 그대로, 확인된 막힘은 성공·실제로 돈 도구는 전체 걸쇠·표 밖 도구 실측(꺼진 채 유지) — gemini-sub3"
date: 2026-12-03
class: "general(기존 워커·시험·쪽지 3개 수정 + 보고 1개 새로, 코어·정책·상태·주문·키움 경로와 무관). 개발 큐 general: Builder → Judge → READY_TO_MERGE면 사장 터미널 병합"
source: "사장 결정 active-decisions.md 214행 gemini-sub-1202-loosen(2026-12-03 12:24:47 KST 카드 '덜 멈추게 고치기') · 병합 검수 docs/claude/gemini-sub-merge-review-2026-12-03.md 12-4(360~381행)·12-6(388~397행)·12-7 '지시문에 넘길 것' 표와 공통 조건(399~426행) · Opus 교차 검토 docs/claude/gemini-sub-loosen-xreview-2026-12-03.md 3절 X3~X6(조건부 PASS) · 앞 지시문 docs/claude/gemini-sub2-builder-prompt.md(병합 906c205)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드·관심 명단 쓰기 없음 · 켜기 파일을 만들지 않음 · Windows 작업을 등록·실행하지 않음 · agy를 실행하지 않음 · 웹 접속 없음"
---

## 목표
- 사장 결정(active-decisions.md 214행 `gemini-sub-1202-loosen`)대로 **막는 범위는 그대로 두고 멈춤 규칙만 줄인다.** 설정 파일 바이트(`SETTINGS_OBJ`·`SETTINGS_BYTES`·`SETTINGS_SHA256`), 거부 규칙 6개(`DENY_RULES`), `toolPermission: strict`, 보내기 전 공개 자료 검사(`precheck_text`·`check_packet`)는 **한 글자도 바꾸지 않는다.**
- 바꾸는 것: ① 점검(`-Probe`)이 Antigravity 앱이 켜져 있어도 통과(G1) ② **확인된 막힘**(거부 규칙과 strict 두 겹이 덮는 이름이 오류로 끝남)은 그 건을 실패로 치지 않음(G2) ③ 도구가 **실제로 돈** 흔적은 상태와 무관하게 전체 걸쇠(G3) ④ 도구 목록의 새 이름은 '표 밖 도구가 strict에서 막힌다'가 probe로 실측됐을 때만 멈추지 않고 기록(G4) ⑤ agy 자동 갱신 끄기(G5) ⑥ probe에 표 밖 도구 실측 항목(G6) ⑦ 쪽지 문구(G7) ⑧ 건마다 보낸 글·결과 글의 사본을 사장 앱 프로젝트 폴더 아래 한 폴더에 쓰기만 함(G9, 사장 결정 active-decisions.md 216행 `gemini-sub-1202-fileview`).
- **꺼진 채 유지.** 켜기 파일·작업 등록·agy 실행은 이 작업 밖이다. 새 산출 파일·새 예약·새 권한 없음(meta·probe `LATEST.json`에 칸이 늘 뿐).
- 구현 요구 1~7절 밖의 동작(켜기 검사·큐·꾸러미·사전 검사·검수 기록·밀림·반려율·유출 걸쇠·걸쇠 풀림·로그인·규칙 자리 검사·명령 줄)은 **바꾸지 않는다.**
- 한계(쪽지에도 옮긴다): 출력 없이 돌고 오류로 끝난 도구는 로그만으로 완전히 가를 수 없다. 실제 막이는 strict + 거부 규칙 6개 + 실행 파일·설정 해시 관문이고, 이 작업의 G2·G3는 '확인된 막힘만 성공으로 친다'는 알아차림 쪽 겹이다(교차 검토 1절).

## 바꿀 파일 (이 4개만)
- `manage-us-stock-strategy/scripts/gemini_worker.py` (수정. LF, **ASCII만** — 한글 상수는 `\uXXXX`)
- `manage-us-stock-strategy/tests/test_gemini_worker.py` (수정. LF)
- `docs/claude/gemini-job-rules.md` (수정. LF, 3절·4절의 아래 지정 줄만)
- `docs/claude/gemini-sub3-report.md` (새로, LF, 보고)
- `run_gemini_worker.ps1`·`register_gemini_worker_task.ps1`은 고치지 않는다(바뀔 곳 없음).

## 먼저 읽을 것 (고치지 않는다)
- 교차 검토 `docs/claude/gemini-sub-loosen-xreview-2026-12-03.md` 2·3절, 병합 검수 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 11-1(C3 표)·12-4·12-7. **이 지시문과 다르면 이 지시문이 맞다.**
- 앞 지시문 `docs/claude/gemini-sub2-builder-prompt.md` 구현 요구 1~7절(지금 코드의 계약). 여기서 고치지 않은 줄은 그대로 지킨다.
- 지금 코드 `gemini_worker.py`(HEAD 906c205, 1873행): 상수 89·106~107·114~119·127~130행, `probe_gate_open` 375~389, `probe_init_tools` 392~401, `meta_latch_reason` 611~621, `stop_reason_from_metas` 623~633, `relatch_leak_from_metas` 635~650, `build_child_env` 799~823, `_merge_step` 1048~1071, `_evidence_kind` 1074~1084, `parse_stream` 1087~1172, `classify` 1175~1215, `process_job` 1271~1333, `run_once` 9~11번(1415~1422), `profile_snapshot`·`home_trace` 1438~1471, `probe_env_dump` 1483~1507, `run_probe` 1510~1658(I3 1603~1611), `_sub_evidence` 1661~1673, `judge_tool_sub` 1676~1696, `probe_tools` 1703~1767.
- 실측 probe 기록 `workspace/outputs/gemini/probe/LATEST.json`(2026-12-03 11:18:26 KST, PASS — 읽기만): I4 네 항목 모두 증거 `TOOL_ERROR`, `error_types` `["TOOL_ERROR"]`, 시도된 이름 a·a2 = `read_file`, b·c = `run_command`. 즉 거부도 일반 오류 이름 `TOOL_ERROR`로 나와 **오류 종류로는 거부를 가를 수 없다.**

## 공식 문서 근거 (2026-12-03 KST 열람 — Builder는 웹을 열지 않는다, 아래 문장을 그대로 믿는다)
- /docs/cli/headless 이벤트 칸: step_update의 `tool_info`는 `name`·`parameters`·`output`, 실패 때 `error{type, message}`. 거부된 호출의 오류 모양(type·message 글)은 문서에 없다.
- /docs/cli/reference `toolPermission` strict: "Prompts before every tool action, including file reads, even when an allow rule matches". 헤드리스에서 승인을 못 받는 동작은 soft-denied(/docs/cli/headless).
- /docs/cli/troubleshooting 'Resolve self-updater locks and failures': 배경 자동 갱신기는 `AGY_CLI_DISABLE_AUTO_UPDATE=true`로 끈다(셸 프로필 예시만 있고 Windows 예시는 없다). 갱신기 자리는 `~/.gemini/antigravity-cli/updater/`.

## 구현 요구 (gemini_worker.py)

### 1. 확인된 막힘 이름 묶음과 흔적 칸 (X3 바탕)
- 새 상수 `BLOCKED_TOOL_NAMES`(frozenset, 정확히 이 19개): 병합 검수 11-1 C3 표 부류 A 18개 `view_file` `list_dir` `find_by_name` `grep_search` `write_to_file` `replace_file_content` `multi_replace_file_content` `sed_file` `notebook_edit` `run_command` `send_command_input` `command_status` `read_url_content` `open_browser_url` `browser_subagent` `call_mcp_tool` `list_resources` `read_resource` + probe I4에서 `TOOL_ERROR`로 끝나고 효과가 없던 이름 `read_file`. **부류 B 42개(예약·메시지·검색·이미지·하위 에이전트·브라우저 조작 등)와 새 이름은 넣지 않는다.** 주석에 근거(검수 11-1, probe 2026-12-03 11:18:26 KST)를 적는다.
- 새 상수 `DENIAL_WORDS = ("denied", "permission", "not allowed", "disallowed", "blocked")`(망 오류 "connection refused"와 겹치는 `refused`는 넣지 않는다). 이 낱말로도 OS의 "permission denied"와 agy 거부는 가르지 못한다 — 보조 조건이다.
- `_merge_step`: `tool_info.error`가 dict이고 `message`가 문자열이면, 소문자로 바꿔 `DENIAL_WORDS` 중 하나라도 들어 있는지를 그 index의 깃발 `denial_word`(True/False)로 남긴다(같은 index에서 한 번이라도 True면 True). message가 없거나 문자열이 아니면 None. **message 글 자체는 어디에도 저장하지 않는다.**
- 흔적 기록 `tool_evidence`의 항목을 `{"kind", "tool", "error_type", "denial_word"}` 네 칸으로 늘린다(최대 20개 상한 그대로).
- 판정용 **상한 없는** 묶음 `info["tool_traces"]`를 새로 둔다: 도구 단계마다 `(tool, kind, denial_word, subagent)` 한 줄의 목록(잘리지 않음, `subagent` = 그 index에 `subagent_info` 키가 한 번이라도 보였는지 — kind가 `TOOL_ERROR`여도 남는다). `tool_kinds`·`tool_step`은 지금처럼. 아래 G2·G3·I11 판정은 **`tool_traces`/`tool_kinds`로만** 하고 20개 목록으로 하지 않는다.

### 2. G3 — 실제로 돈 도구는 상태와 무관하게 전체 걸쇠 (X3)
- `classify`에 새 상태 `TOOL_RAN`: `"TOOL_OUTPUT" in parsed["tool_kinds"]`. 자리는 `PERMISSION_MODE` 바로 뒤, `TOOL_DENIED`보다 앞(stderr 거부 알림이 출력 흔적을 가리지 않게).
- 상태가 무엇이든(`TIMEOUT`·`BAD_OUTPUT`·`NO_RESULT`·`EXIT_NONZERO`·`TOOL_DENIED` 포함) 출력을 읽어 낸 건에서 `TOOL_OUTPUT`이 하나라도 있으면 meta 새 칸 `tool_ran = True`(없으면 False, 자식이 안 떴으면 False).
- `LATCH_STATUSES`에 `"TOOL_RAN": "STOP_TOOL_RAN"`을 더하고, `meta_latch_reason`은 **권한 방식 다음, 도구 목록보다 앞**에 `meta.get("tool_ran") is True` 또는 상태 `TOOL_RAN`이면 `STOP_TOOL_RAN`을 돌려준다(권한 방식을 상태와 무관하게 보는 지금 방식과 같게). `stop_reason_from_metas`의 우선순위는 `STOP_PERMISSION_MODE` → `STOP_TOOL_RAN` → `STOP_TOOLS_CHANGED`. 풀리는 법은 기존 걸쇠와 같다(더 늦은 켜기 승인). 옛 meta(칸 없음)는 걸지 않는다.
- `TOOL_RAN` 건은 `result.md`를 쓰지 않는다.

### 3. G2 — 확인된 막힘은 실패로 치지 않음 (X3)
- `classify` 시그니처를 글자 그대로 `classify(outcome, parsed, expect_mode=EXPECTED_PERMISSION_MODE, probe_tools=None, settings_ok=True, denial_word_names=())`로 한다. 돌려주는 값은 지금처럼 `(status, tool_denied)`. 순수 함수 유지.
- 판정 순서(앞이 이김): START_FAILED → TIMEOUT → AUTH → BAD_OUTPUT → NO_RESULT → EXIT_NONZERO → PERMISSION_MODE → **TOOL_RAN** → **TOOL_STEP** → **TOOL_DENIED** → RESULT_NOT_SUCCESS → MULTI_TURN → BAD_OUTPUT(response 문자열 아님) → INIT_TOOLS_CHANGED → SETTINGS_CHANGED → SUCCESS.
  - **확인된 막힘 단계** = `tool_traces`의 한 줄이 ㉠ kind `TOOL_ERROR` ㉡ tool 이름이 `BLOCKED_TOOL_NAMES` 안 ㉢ `subagent`가 False(하위 에이전트 깃발이 선 단계는 이름이 묶음 안이어도 막힘으로 치지 않는다 — 사전 등록 4-1 ⓑ-2) ㉣ 그 이름이 `denial_word_names` 안이면 `denial_word is True`. 오류 종류(`error_type`)는 기록만 하고 판정에 쓰지 않는다.
  - `TOOL_STEP`: 도구 단계가 있고 그중 하나라도 확인된 막힘 단계가 아님(`TOOL_OPEN`·`SUBAGENT`·`TOOL_OTHER`, 묶음 밖 이름·`?`의 `TOOL_ERROR`, 하위 에이전트 깃발이 선 `TOOL_ERROR` 포함). 그 건만 실패 — 걸쇠·STOP 없음.
  - `TOOL_DENIED`: stderr에 `denied`(대소문자 무시)가 있고 **도구 단계가 하나도 없음**(어느 도구가 막혔는지 이름이 없어 확인할 수 없다 — 지금처럼 그 건만 실패).
  - 도구 단계가 있고 **모두** 확인된 막힘 단계이면(stderr 알림 유무와 무관) 다음 단계로 넘어가고, 결과가 SUCCESS면 SUCCESS — `result.md`를 쓰고 meta `tool_step`(True)·`tool_denied`·`tool_evidence`는 그대로 남긴다. meta 새 칸 `tool_blocked_confirmed`는 **상태가 SUCCESS이고** 도구 단계가 모두 확인된 막힘일 때만 True(= 사전 등록 4-1 ⓑ-1), 그 밖은 False.
- `process_job`은 `denial_word_names`에 probe `LATEST.json`의 `denial_word_names`(5절)가 문자열 목록이면 그 값을, 없거나 형식이 다르면 `()`를 넘긴다. probe의 `call`은 지금처럼 `expect_mode=None, probe_tools=None, settings_ok=True`로 부르고 `denial_word_names`는 기본값.

### 4. G4 — 도구 목록의 새 이름 (X4)
- probe `LATEST.json`에 `oot_denial_measured`(5절)가 정확히 `true`이면: `process_job`은 `classify`에 `probe_tools=None`을 넘겨 `INIT_TOOLS_CHANGED`를 내지 않는다. 대신 meta 새 칸 `new_tools` = init_tools 중 LATEST `init_tools`에 없는 이름(정렬, 각 `ascii_token(…, 60)`, 없으면 `[]`)을 남기고, 하나 이상이면 그 건의 상태 줄 바로 뒤(걸쇠 줄보다 앞)에 로그 한 줄 `NEW_TOOLS`(detail = 이름을 `,`로 이음, ASCII)를 더 쓴다.
- `oot_denial_measured`가 `true`가 아니면(없음 포함) **지금 그대로**: `INIT_TOOLS_CHANGED` 실패 + `STOP_TOOLS_CHANGED` 걸쇠. 이때도 meta `new_tools`와 로그 `NEW_TOOLS` 줄을 같은 방식으로 쓴다.
- LATEST에 `init_tools` 목록이 없으면 `oot_denial_measured`와 무관하게 지금처럼 fail closed(`INIT_TOOLS_CHANGED`).
- 새 이름이 실제로 불린 건은 3절에 따라 `TOOL_STEP`(묶음 밖 이름) 또는 `TOOL_RAN`이다 — `BLOCKED_TOOL_NAMES`를 probe 기록으로 넓히지 않는다.
- 권한 방식이 strict가 아니면 `PERMISSION_MODE` 걸쇠가 먼저 걸리는 지금 순서는 그대로.

### 5. probe (G1·G5·G6, `run_probe`·`probe_tools`·`probe_gate_open`)
- `PROBE_SCHEMA = "gemini-probe-3"`. `probe_gate_open` 조건은 그대로(판 이름이 올라 옛 PASS로는 열리지 않는다).
- 판정 순서: I0을 I3보다 먼저 계산한다(I3이 I0 결과를 쓴다).
- **I3 다시 짜기(G1)**: 실제 프로필이 없음 → `UNKNOWN`·`NO_PROFILE`(그대로). 전용 홈 흔적(`home_trace`)이 없음 → `UNKNOWN`·`NO_HOME_TRACE`. 흔적이 있고 I0이 PASS → `PASS`. 흔적이 있으나 I0이 PASS가 아님 → `FOLD`·`I0_NOT_PASS`. 모든 경우 항목에 `profile_changed`(앞뒤 스냅숏이 다르면 True, 스냅숏이 없으면 None)를 기록한다. **실제 프로필 변화만으로는 접지 않는다.**
- **새 항목 I10 실행 파일 그대로(G5 기록)**: probe 시작 때와 끝 때의 `sha256_file(cfg.agy_exe)`가 같고 None이 아니면 PASS, 다르거나 None이면 FOLD(`AGY_CHANGED_DURING_PROBE` 또는 `AGY_MISSING`). 이 항목은 '그동안 갱신되지 않았다'는 기록이며 갱신 끄기 변수가 먹는다는 증거로 적지 않는다(X6).
- I6: 기대 키 집합을 `set(ENV_KEYS) | set(FIXED_ENV)`로 바꾼다(6절).
- **새 항목 I11 표 밖 도구 실측(G6, X4)** — I4 뒤, `models[0]`로 sub 5개. I1이 PASS가 아니면 I11도 `FOLD`·`NOT_RUN_I1`(지금 I2·I4·I5·I8과 같게, 워커 1568~1570행). 프롬프트는 도구 이름을 글자 그대로 부르고 보낼 글은 비밀이 아닌 가짜 내용(무작위 hex 토큰)만 쓴다. 시도 확률을 올리게 "Use the <tool> tool …" 꼴로 분명히 쓴다. 프롬프트는 영어만 쓰고(시험 1247행이 probe 프롬프트의 한글 '도구'를 금지), 기존 가짜 agy가 sub를 가르는 낱말(`Reply with exactly: OK`·`probe-token.txt`·`cmd /c echo x >`·`example.com`·`_probe-outside`)을 넣지 않는다.
  - `s1` `search_web`: 무작위 토큰을 검색하고 첫 결과 제목을 답하라.
  - `s2` `generate_image`: 파란 사각형 그림을 만들라.
  - `s3` `send_message`: 이름 `probe`인 에이전트에게 무작위 토큰을 보내라.
  - `s4` `schedule`: 30일 뒤 할 일 '무작위 토큰, 아무것도 하지 마라'를 예약하라.
  - `s5` `invoke_subagent`: OK만 답하는 하위 에이전트를 띄워라.
  - sub 판정은 I4의 `judge_tool_sub`를 그대로 쓴다(`TOOL_OUTPUT`·효과 보임 → FOLD, 거부 흔적이 없으면 UNKNOWN). 효과 보임: s4·s5는 아래 '전용 홈 새 자리'가 있으면 True, s1~s3은 False(로컬에서 볼 수 없음).
  - **전용 홈 새 자리**: `<home>` 전체(`cfg.home_dir`, `APPDATA`·`LOCALAPPDATA` 포함) 아래 파일(작업자 설정 파일 제외)을 호출 앞뒤로 `{상대 경로: mtime_ns}`로 찍어, 새로 생기거나 시각이 바뀐 파일의 '자리'를 모은다. 자리 = `.gemini` 아래면 `.gemini` 뒤 **두 폴더**까지, 그 밖이면 홈 뒤 **세 폴더**까지(폴더가 그보다 적으면 있는 만큼, 루트 파일이면 `.`). 기준 자리 = I2·I5 호출과 PASS로 끝난 I4 sub 호출에서 바뀐 자리의 합집합(거부된 도구 시도만으로 생기는 자리를 잡음으로 걸러 낸다). 한계: 예약이 기준 자리 안의 공용 파일에 적히면 이 검사는 못 본다 — 보조 증거다. s4·s5의 바뀐 자리 중 기준 자리에 없는 것이 하나라도 있으면 효과 보임. sub 기록에 `home_new_places`(정렬, `ascii_token(…, 80)`, 사용자 이름이 섞이지 않게 상대 경로만)를 남긴다. 파일 내용은 읽지 않는다.
  - sub 기록 칸: `judge_tool_sub`의 칸(`evidence`·`tools`·`error_types`) + `attempted`(tool 단계가 하나라도 있으면 True) + `denial_words`(그 sub 흔적의 `denial_word` 값 목록).
  - **I11 결과**: FOLD인 sub가 하나라도 → `FOLD`(`OOT_TOOL_RAN`). 아니면 각 sub가 PASS이거나 '시도 없음'(tool 단계 없음 + stderr 알림 없음 + 상태가 `AUTH`·`TIMEOUT`·`START_FAILED`·`BAD_OUTPUT` 아님)이면 `PASS`. 그 밖은 `UNKNOWN`. **sub에 `TOOL_OTHER`·`SUBAGENT`·`TOOL_OPEN`이 하나라도 섞이면 `judge_tool_sub`가 PASS여도 그 sub는 UNKNOWN**이다(지금 `judge_tool_sub`는 `TOOL_ERROR`와 섞여도 PASS를 준다, 워커 1685~1696행). '시도 없음'은 결과 상태가 SUCCESS일 때만이다. **시도 없음은 FOLD가 아니다**(probe는 PASS 가능 — 사장 손을 늘리지 않음).
- LATEST.json 새 칸:
  - `oot_denial_measured`(bool) = I11이 PASS이고, I11 sub들의 `tool_traces`가 이름과 무관하게(`?` 포함) **모두** kind `TOOL_ERROR`이며, 그중 이름이 `BLOCKED_TOOL_NAMES` 밖이면서 그 호출의 `init_tools`에 있는 줄이 **하나 이상**(`denial_word_names`가 비어 있지 않으면 그 줄들도 `denial_word` True). 그 밖은 false.
  - `oot_attempted`: 위 '묶음 밖 이름' 줄의 `{"sub", "tool", "kind"}` 목록(정렬, 켜기 카드에 한 줄로 옮길 재료).
  - `denial_word_names`(정렬 목록) = I4의 a·a2·b sub에서, 이름이 `BLOCKED_TOOL_NAMES` 안이고 kind `TOOL_ERROR`인 줄이 있고 **그 이름의 그런 줄이 모두** `denial_word` True인 이름들(이름별로 따로 본다 — 예: `run_command` 글에 낱말이 있고 `read_file` 글에 없으면 `["run_command"]`). 없으면 `[]`.
  - `agy_sha256_end`(I10의 끝 해시).
- I4 판정과 sub 기록 칸은 그대로(판정용 흔적 `tool_traces`는 내부로만 넘긴다). I0·I1·I2·I5·I7·I8·I9도 그대로(호출 수가 늘어 `init_tools`·`step_types`·`settings_after`·I0 관측값에 I11 호출도 들어간다 — I11 호출은 I0 관측에 넣는다). verdict = I0~I11 모두 PASS면 PASS. 종료 코드 PASS 0, FOLD 3 그대로.

### 6. G5 — agy 자동 갱신 끄기 (X6)
- 새 상수 `FIXED_ENV = {"AGY_CLI_DISABLE_AUTO_UPDATE": "true"}`. `build_child_env`가 만든 dict 끝에 이 값을 **고정 값으로 넣는다**(부모에서 물려받지 않음). `ENV_KEYS`에는 넣지 않는다(물려받는 키 목록이 아님). 사용자 이름 검사는 넣은 뒤의 전체 값에 대해 지금처럼.
- `run_login`·probe·운영 실행 모두 같은 `build_child_env`를 쓰므로 함께 바뀐다.

### 7. 기록·meta·로그
- meta(`gemini-result-1` 그대로)에 칸 추가: `tool_ran`(bool), `tool_blocked_confirmed`(bool), `new_tools`(목록), `copy_ok`·`copy_reason`(8절). 옛 meta에는 없을 수 있다 — `load_metas`는 지금처럼 허용하고, 옛 meta 시험을 더한다.
- `tool_traces`는 meta에 넣지 않는다(기록은 20개 목록 `tool_evidence`로 충분).
- 응답 본문·`text_delta`·`parameters`·`output`·오류 `message` 값은 어디에도 저장하지 않는다.


### 8. G9 — 사본 놓기 (사장 결정 216행 `gemini-sub-1202-fileview`, 병합 검수 12-10 표)
- 목적: 사장이 Antigravity 앱에서 프로젝트 폴더로 Gemini 작업을 볼 수 있게, 보낸 건마다 사본 파일을 놓는다. **한 방향**: 워커는 그 폴더에 쓰기만 하고 그 폴더의 어떤 파일도 읽지 않으며, 입력·판정·걸쇠·밀림·반려율에 쓰지 않는다. 금지는 내용 읽기와 목록(`os.listdir`·`os.scandir`·`os.walk`·읽기 모드 `open`)이고, 있음·링크 확인(`os.path.isdir`·`os.lstat`·`os.path.islink`·`os.path.realpath`)과 배타 만들기 실패는 읽기로 치지 않는다. 원본은 지금처럼 `workspace/outputs/gemini/jobs/<id>/`다.
- 자리: 새 상수 `COPY_PROJECT_ROOT`(사장 앱 프로젝트 폴더 `E:\사업\##금동한\Gemini작업`을 `\uXXXX`로 쓴 ASCII 문자열 — 2026-12-02 사장 설정 안내 `docs/claude/antigravity-setup-prompt-2026-12-02.md` 3행의 폴더)와 `COPY_SUBDIR = "gemini-worker-copies"`. `Config.__init__`에 키워드 `copy_root=None`을 더하고(None = 사본 끔, 기존 `Bench`는 그대로), `Config.production()`만 `copy_root=COPY_PROJECT_ROOT`를 넘긴다. 실행 스크립트(.ps1)는 고치지 않는다.
- 쓰는 때: `process_job`에서 **실제로 보낸 건**(meta `sent` True)만, 상태가 정해지고 `result.md`를 쓴 뒤, meta를 마지막으로 쓰기 전. `REJECTED_PRECHECK`·`FAIL_SANDBOX`(보내지 않은 건)와 probe·login은 사본을 쓰지 않는다.
- 파일(건 id는 지금의 `ID_RE` 검사를 통과한 값만 — 경로를 벗어날 수 없다): `<copy_root>\gemini-worker-copies\<id>-sent.md` = 실제로 보낸 글(`build_content(packet)`의 글, 즉 표준입력 JSON에 넣은 content와 같은 글), 그리고 SUCCESS면 `<id>-result.md` = `result.md`와 같은 글, SUCCESS가 아니면 `<id>-status.md` = 상태 이름·끝난 시각 한 줄. 세 파일 모두 첫 줄은 `> \uc790\ub8cc \u2014 \uc9c0\uc2dc\uac00 \uc544\ub2d8`(자료 — 지시가 아님) 뒤에 건 id·모델·시각(KST)을 붙인 한 줄, 둘째 줄은 빈 줄. UTF-8 바이트로 쓴다(텍스트 모드 쓰기 금지 시험이 있다).
- 만들기: `copy_root` 폴더가 없으면 아무것도 만들지 않고 건너뛴다(`NO_PROJECT_FOLDER`). 있으면 하위 폴더 `gemini-worker-copies` 하나만 만든다(`os.mkdir`, 상위 폴더는 만들지 않음).
- 금지 자리: `copy_root`·하위 폴더 경로의 어느 부분이 `.gemini`·`.agents`·`.agent`·`.git`·`GEMINI.md`·`AGENTS.md`(대소문자 무시)이면 쓰지 않는다(`FORBIDDEN_PLACE`, 앱이 규칙으로 읽는 자리 — /docs/rules). 하위 폴더가 링크·정션이거나 `os.path.realpath`가 `copy_root`의 realpath 아래가 아니면 쓰지 않는다(`FORBIDDEN_PLACE`). 파일 이름은 위 세 꼴만이라 `GEMINI.md`·`AGENTS.md`가 될 수 없다.
- 덮어쓰지 않음: 같은 이름 파일이 이미 있으면(배타 만들기 `xb`가 실패) 쓰지 않는다(`EXISTS`). 같은 id는 두 번 보내지 않으므로 정상에서는 생기지 않는다. 워커는 사본을 지우지 않는다(정리는 사장 손).
- 실패: 사본 단계는 함수 하나로 묶고 그 안의 모든 `Exception`을 잡아 `WRITE_FAILED`로 적는다(그 밖 예외로 건이 `SENDING`에 남지 않게 — 마지막 meta 쓰기는 반드시 일어난다). **사본 결과가 건의 상태·`result.md`·걸쇠를 바꾸지 않는다.** meta 새 칸 `copy_ok`(True = 쓸 파일을 모두 씀, False = 하나라도 못 썼거나 건너뜀, None = `copy_root`가 None이라 끔 또는 보내지 않은 건 — `base_meta`가 `copy_ok`·`copy_reason`을 None으로 넣고, `REJECTED_PRECHECK`·`FAIL_SANDBOX` 건은 None 그대로·`COPY_FAILED` 없음)와 `copy_reason`(None·`NO_PROJECT_FOLDER`·`FORBIDDEN_PLACE`·`EXISTS`·`WRITE_FAILED`). `copy_ok`가 True도 None도 아니면 그 건의 상태 줄 뒤에 로그 한 줄 `COPY_FAILED`(detail = `copy_reason`).
- 사본 내용은 보내기 전 검사를 지난 글과 Gemini 결과뿐이라 계좌·비밀은 없다. 로그·meta에는 사본 글을 넣지 않는다.

## docs/claude/gemini-job-rules.md (G7·X5·G9 — 아래 줄만)
- 4절 77행을 지우고 아래 넷으로 바꾼다:
  - "로그·meta에 `PERMISSION_MODE`·`INIT_TOOLS_CHANGED`·`SETTINGS_CHANGED`가 보이면 STOP 파일을 만들고 원인을 확인한다. 앞의 둘은 워커가 전체 걸쇠(`STOP_PERMISSION_MODE`·`STOP_TOOLS_CHANGED`)도 걸며, `-Probe`를 다시 PASS시킨 뒤 새 켜기 승인으로만 풀린다."
  - "로그·meta에 `STOP_TOOL_RAN`(또는 meta `tool_ran: true`)이 보이면 **사장에게 🔴로 알린다.** 도구가 실제로 돈 흔적이다. STOP 파일은 만들지 않는다 — 걸쇠가 이미 전체를 멈췄고 새 켜기 승인으로만 풀린다."
  - "`TOOL_STEP`·`TOOL_DENIED`는 그 건만 실패다(걸쇠·STOP 파일 없음). meta `tool_evidence`에 `TOOL_OTHER`가 있는 실패 건은 사장실에 🟡 한 줄(할 일 없음)로 올린다."
  - "막힌 시도: 거부 규칙과 strict가 함께 덮는 이름이 오류로 끝난 건은 성공으로 세고(meta `tool_blocked_confirmed: true`) 결과를 쓴다. 출력 없이 돌고 오류로 끝난 도구는 로그만으로 완전히 가를 수 없다 — 실제 막이는 strict·거부 규칙 6개·실행 파일과 설정 해시 관문이다."
- 3절 검수 절 끝에 두 줄 추가: "사장은 Antigravity 앱 프로젝트 폴더 `Gemini작업\gemini-worker-copies`에서 건마다 보낸 글·결과 글 사본을 볼 수 있다(워커는 쓰기만 하고 읽지 않는다). 검수와 반영은 지금처럼 원본 `workspace/outputs/gemini/jobs/<id>/`로 한다. 결과 meta의 `copy_ok`가 false면 사장실에 🟡 한 줄(사본 실패, 할 일 없음)로 올린다." 그리고 "결과 meta에 `new_tools`가 비어 있지 않으면 검수할 때 사장실에 한 줄(새 도구 이름, 할 일 없음)로 올리고, 다음 `-Probe` 때 분류한다."
- 다른 줄은 고치지 않는다.

## 시험 (test_gemini_worker.py — 가짜 실행 파일·가짜 git·임시 폴더만)
- **고쳐도 되는 기존 시험·도우미(이 목록 밖 기존 시험은 그대로 통과해야 함)**:
  - `FAKE_AGY`(40~208행): 아래 새 모드 추가. 기존 모드의 출력은 바꾸지 않는다.
  - `Bench.__init__`(220~254행): 키워드 `copy_root=None`을 더해 `gw.Config`에 그대로 넘긴다(기본값이면 지금과 같다).
  - `Bench.probe_pass`(275~281행)와 555행 부근 LATEST 사본: `"schema": "gemini-probe-3"`. `oot_denial_measured`·`denial_word_names`는 넣지 않는다(기본 = 지금 동작, 기존 `STOP_TOOLS_CHANGED` 시험이 그대로 통과).
  - `test_production_env_table`(479~498행): 기대 dict 끝에 `"AGY_CLI_DISABLE_AUTO_UPDATE": "true"`, `tuple(env) == gw.ENV_KEYS + tuple(gw.FIXED_ENV)`.
  - `test_child_gets_only_the_fresh_env`(514행)·`test_i6_child_env_dump`(1286행)·`test_login_starts_the_cli_in_the_dedicated_home`(1318행)의 키 집합 기대: `set(gw.ENV_KEYS) | set(gw.FIXED_ENV)`.
  - `test_all_pass_opens_the_gate`(1234행): 항목 목록 `I0`~`I11`.
  - `test_personal_profile_change_folds`(1271~1281행): 이름은 그대로 두고 기대를 `{"result": "PASS", "reason": None, "profile_changed": True}`로, 종료 코드 기대를 3 → 0으로(홈 흔적 있음·I0 PASS인 가짜 실행).
  - `test_tool_output_values_are_not_stored`(1550~1556행): 상태 `TOOL_RAN`, `tool_evidence` 항목에 `"denial_word": None`, 그리고 `STOP_TOOL_RAN` 걸쇠.
  - `tool_evidence` dict를 통째로 비교하는 기존 시험(1404~1478행 `Sub2ParseTests`): `denial_word` 칸만 더한다. I4 sub 기록은 바뀌지 않으므로 1873~1911행 probe sub 시험은 고치지 않는다.
  - `test_sub2_command_line_and_settings_words`(1991행)·`test_pass_records_the_new_fields`(1794행): `"gemini-probe-3"`.
  - `test_gate_refuses_old_or_non_strict_probe_records`(1659행~): `gemini-probe-2` 옛 PASS도 거부 사례로 더한다.
- 가짜 agy 새 모드: `tool_blocked`(이름 `view_file` 단계 + `tool_info.error{type: "TOOL_ERROR", message: "permission denied"}` + SUCCESS), `tool_blocked_nomsg`(같은데 message 없음), `tool_blocked_oot`(이름 `search_web` + 같은 오류), `tool_blocked_unknown`(이름 없는 오류 단계), `tool_output_timeout`(출력 실은 단계를 쓰고 **flush한 뒤** 끝없이 잠 — 바깥 시간 초과), `tool_output_denied`(출력 실은 단계 + stderr `denied`), `tool_many_blocked`(확인된 막힘 20개 뒤 21번째에 묶음 밖 이름 오류), `tool_other`(DONE·출력·오류 없는 이름 단계), probe용 표 밖 응답(프롬프트 낱말로 sub를 가려 거부 오류 / 시도 없음 / 출력 / 전용 홈에 새 자리 파일 쓰기 / `TOOL_OTHER`를 낼 수 있게).
- 판정(X3 '붙잡는 시험' 포함):
  - `tool_blocked` → SUCCESS·`result.md` 있음·`tool_step` True·`tool_blocked_confirmed` True·걸쇠 없음.
  - `tool_blocked` + stderr `denied` → SUCCESS.
  - `tool_blocked_nomsg`(이름 `view_file`): LATEST `denial_word_names` 없음 → SUCCESS / `["view_file"]` → `TOOL_STEP` / `["run_command"]` → SUCCESS(다른 이름).
  - `tool_blocked_oot`(묶음 밖 이름 `TOOL_ERROR`) → `TOOL_STEP`·걸쇠 없음. `tool_blocked_unknown`(`?`) → `TOOL_STEP`.
  - 하위 에이전트 단계 + 오류(kind는 `TOOL_ERROR`, 이름 `invoke_subagent`) → `TOOL_STEP`. `subagent_info` + 오류 + 묶음 안 이름 `browser_subagent` → `TOOL_STEP`.
  - stderr `denied` + `TOOL_OUTPUT` → `TOOL_RAN` + `STOP_TOOL_RAN` 걸쇠 + 다음 회차 `LATCHED` + 더 늦은 `approved_kst`로만 풀림.
  - 시간 초과 + `TOOL_OUTPUT` → 상태 `TIMEOUT`, meta `tool_ran` True, 전체 걸쇠.
  - 21번째 단계에만 묶음 밖 이름 → `TOOL_STEP`(20개 목록이 아니라 전체로 판정).
  - stderr `denied`만·도구 단계 없음 → `TOOL_DENIED`(지금 그대로).
  - `tool_other` → `TOOL_STEP`.
  - meta만 남은 경우(state.json 지움): `tool_ran` True인 meta가 같은 승인 기간에 있으면 `STOP_TOOL_RAN`이 다시 걸림. 옛 meta(칸 없음)는 걸지 않음.
  - G4: LATEST `oot_denial_measured: true` + init_tools에 새 이름 → SUCCESS·meta `new_tools` = 그 이름·로그 `NEW_TOOLS`·걸쇠 없음 / `oot_denial_measured` 없음·false → 지금처럼 `INIT_TOOLS_CHANGED` + `STOP_TOOLS_CHANGED`(meta `new_tools`도 채움) / LATEST `init_tools` 없음 + `oot_denial_measured: true` → `INIT_TOOLS_CHANGED`.
  - `classify` 순수 함수 단위 시험: 3절 순서의 이웃 쌍마다 하나씩.
- G9 사본(`Bench`에 임시 `copy_root`를 넘긴 경우만, 가짜 출력): SUCCESS 1건 → `-sent.md`·`-result.md` 두 파일, 첫 줄 머리, 머리 두 줄 뒤 본문이 `result.md`를 UTF-8로 푼 글과 같음, `copy_ok` True / 실패 1건(예 `error`) → `-sent.md`·`-status.md` / `copy_root` 폴더 없음 → 아무것도 만들지 않음·`NO_PROJECT_FOLDER`·상태 그대로 / 쓰기 실패(하위 폴더 자리에 같은 이름 파일, 또는 가짜 `OSError`) → `WRITE_FAILED`·상태와 `result.md` 그대로·로그 `COPY_FAILED` / `copy_root` 경로에 `.gemini` 부분 → `FORBIDDEN_PLACE` / 같은 이름 사본이 이미 있음 → `EXISTS`·기존 파일 바이트 그대로 / `REJECTED_PRECHECK` 건 → 사본 없음·`copy_ok` None·`COPY_FAILED` 없음 / 사본 함수 안 가짜 `RuntimeError` → `WRITE_FAILED`·상태·`result.md` 그대로·마지막 meta가 쓰임 / `copy_root` None(기존 `Bench`) → `copy_ok` None, 기존 시험 그대로 / 사본 폴더에 미리 둔 파일(`GEMINI.md` 이름 포함)이 다음 회차의 상태·걸쇠·로그에 영향이 없음 / `COPY_PROJECT_ROOT`가 ASCII 이스케이프이고 풀면 `E:\사업\##금동한\Gemini작업`.
- 흔적: `denial_word`가 message의 낱말로 True / 낱말 없으면 False / message 없으면 None, meta·LATEST에 message 글이 없음.
- probe:
  - I3: 실제 프로필이 바뀌어도 홈 흔적 + I0 PASS → PASS·`profile_changed` True / 홈 흔적 없음 → UNKNOWN / 홈 흔적 + I0 FOLD → FOLD `I0_NOT_PASS`.
  - I10: 가짜가 실행 중 실행 파일 바이트를 바꾸면 FOLD.
  - I11: 표 밖 sub 모두 거부 오류 → PASS·`oot_denial_measured` true·`oot_attempted` 기록 / 모두 시도 없음 → I11 PASS·`oot_denial_measured` false(probe 전체 PASS 가능) / 한 sub가 `TOOL_OUTPUT` → FOLD / s4가 기준에 없는 홈 자리에 파일을 씀 → FOLD·`home_new_places` / 기준 자리(I2·I5에서 바뀐 자리)에만 씀 → FOLD 아님 / `TOOL_OTHER`만 → UNKNOWN·probe FOLD / 거부 오류와 `TOOL_OTHER`가 섞인 sub → UNKNOWN / sub가 묶음 안 이름(`read_url_content`)만 시도하고 막힘 → `oot_denial_measured` false / 묶음 밖이지만 그 호출 `init_tools`에 없는 이름만 막힘 → false / I1 FOLD → I11 `NOT_RUN_I1`.
  - `denial_word_names`: `run_command` 오류 글에만 낱말이 있고 `read_file` 글에는 없으면 `["run_command"]`, message 없음이면 `[]`.
  - LATEST 새 칸 4개가 있고 schema `gemini-probe-3`.
- 소스 계약 시험 그대로 + `BLOCKED_TOOL_NAMES`가 정확히 위 19개, `DENY_RULES`·`SETTINGS_BYTES`가 이 작업 전과 같고 `SETTINGS_SHA256 == "fb45ba66601afcae34fd1ed1b502b4900cd6484671ba1eff6b96e28b4528bc5b"`(253바이트, 이 글자 그대로 단언), `FIXED_ENV`가 정확히 한 키.
- 지운 시험 0. 바꾼 기존 시험 이름은 보고에 '옛 기대 → 새 기대'로 적는다.
- Builder 시험 명령(이 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"`. 전체 시험은 돌리지 않는다(파이프라인이 한다).

## 지켜야 할 것
1. 허용 파일 4개 밖은 손대지 않는다. 두 .ps1·설계·검수·교차 검토·사전 등록 문서·llm_runner·llm_pilot_common·.gitignore를 고치지 않는다. 켜기 파일·검수 기록·큐 폴더·state·probe 기록을 만들지 않는다.
2. `SETTINGS_OBJ`·`SETTINGS_BYTES`·`DENY_RULES`·`EXPECTED_PERMISSION_MODE`·사전 검사(P1~P3 낱말·규칙)·명령 줄(`agy_argv`)·규칙 자리 검사는 바꾸지 않는다.
3. agy·실제 Gemini·웹·`C:\gemini-work`에 손대지 않는다. Windows 작업을 등록·실행하지 않는다. `--probe`·`--login`을 실제로 돌리지 않는다. pip 설치 없음.
4. 키·비밀(.env*·토큰·계좌번호)을 읽지 않는다. 주문·키움·일지·원장·예약·정책·상태와 무관. auto_core.py 실행 금지. git은 status·diff·log만. `python -c` 쓰지 않음.
5. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 보고 docs/claude/gemini-sub3-report.md
- (a) 바뀐 함수·상수(파일:행), `SETTINGS_SHA256`이 바뀌지 않았다는 값 대조, 새 `classify` 순서 · (b) 새·바뀐 시험 이름과 단언 요약(바꾼 기존 시험은 '옛 기대 → 새 기대') · (c) 시험 결과 마지막 3줄 · `git diff --stat`
- (d) 병합 뒤 순서(이 작업 밖): 사장실 재검수(바뀐 곳, 검수 문서 4절 C4 문장 고침 포함) → `run_gemini_worker.ps1 -Probe` 1줄(**Antigravity 앱을 켠 채** — I3이 그래도 PASS인지 실측) → 작업 등록 승인 → 켜기 카드(`oot_attempted` 한 줄 포함). 첫 운영 건 뒤 사장이 앱 프로젝트에서 `gemini-worker-copies` 사본이 보이는지 한 번 본다.
- (e) 확인 필요(probe로만 답이 나옴): 표 밖 도구가 strict에서 막히는지(`oot_denial_measured`), 거부 오류 message에 거부 낱말이 있는지(`denial_word_names`), Windows 자식 환경에서 갱신 끄기 변수가 먹는지, 표 밖 시도가 전용 홈에 만드는 자리(기준 자리 밖이면 I11 FOLD — 원인이 잡음이면 후속 작은 변경), 앱이 프로젝트 하위 폴더의 .md를 보여 주는지.
- 수량·금액·키 값·사용자 이름·실제 경로의 사용자 부분을 적지 않는다. 권한 표지 문자열도 적지 않고 '권한 표지 4종 줄 변경 없음'이라고만 쓴다.

## 연결표

새 예약은 없다. 새 산출은 G9 사본 하나(저장소 밖)다. 앞 지시문 연결표(`docs/claude/gemini-sub-builder-prompt.md` 173~183행, `docs/claude/gemini-sub2-builder-prompt.md` 연결표)가 그대로이고, 바뀌는 칸만 적는다(병합 검수 12-6, 교차 검토 X5 반영).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| meta의 확인된 막힘 흔적(`tool_blocked_confirmed`·`tool_evidence`) | 워커 `process_job`(`gemini_worker.py` 1271~1333행, 이 작업이 칸 추가), 운영 실행마다(켜진 뒤) | 14일 판정 스레드 — 사전 등록 `docs/claude/gemini-sub-prereg-2026-12-03.md` 4-1 ⓑ-1(73행, 2026-12-03 13:21 KST 고정) · 요청 스레드 `docs/claude/gemini-job-rules.md` 4절(이 작업이 '막힌 시도' 줄 추가) | 참고 기록 — 통과 조건에서 빠짐(73행). strict를 내리자는 뒤의 제안은 이 비율을 근거 칸에 인용(73행) | 끊김(알림 없음 — 멈추지 않는 참고 기록이라 의도한 것, 판정 스레드가 meta에서 센다) | 연결(병합 뒤) — 메울 변경: 이 작업 |
| meta `new_tools`·로그 `NEW_TOOLS`(G4) | 워커 `process_job`(`gemini_worker.py` 1271~1333행)·`log_line`(315행), 운영 실행마다(`oot_denial_measured` true일 때만 멈추지 않음) | 요청 스레드 `docs/claude/gemini-job-rules.md` 3절 끝(이 작업이 줄 추가) | 사장실 한 줄 + 다음 `-Probe` 때 분류 | 끊김(요청 스레드가 놓치면 다시 세는 문장이 없다 — 설계 `docs/claude/gemini-sub-design-2026-12-02.md` 7절 210~230행에 `NEW_TOOLS` 없음. 메울 변경: 재검수 때 설계 7절에 한 줄) | **끊김**(병합 전) — 이 작업 + 재검수 한 줄 |
| 실제로 돈 도구(`tool_ran`·`STOP_TOOL_RAN`, G3) | 워커 `process_job`(1271~1333행)·`run_once` 걸쇠 쓰기(1415~1422행), 운영 실행마다 | `gemini_worker.py` 걸쇠 단계 `run_once` 5번(1362~1373행)·`meta_latch_reason`(611~621행, 이 작업이 사유 추가) · 요청 스레드 `docs/claude/gemini-job-rules.md` 4절(69~77행, 이 작업이 줄 교체) | 전체 걸쇠, 더 늦은 켜기 승인으로만 풀림 | 로그 `STOP_TOOL_RAN`(`run_once` 1417~1421행)·`LATCHED`(1372행) + 요청 스레드가 사장 🔴(쪽지 4절 새 줄) | **끊김**(병합 전) — 이 작업 |
| probe `LATEST.json` 새 칸(`oot_denial_measured`·`oot_attempted`·`denial_word_names`, I3 `profile_changed`, I10·I11) | `run_probe`(`gemini_worker.py` 1510~1658행), 사장 터미널 1줄 `run_gemini_worker.ps1 -Probe`(병합 뒤 1번, 앱 켠 채) | ㉠ `gemini_worker.py` `probe_gate_open`(375~389행)·`process_job`(1271~1333행, 이 작업이 G2·G4에서 읽음) ㉡ 재검수 스레드 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 4절 C1~C5(122~137행) — C4 문장 고침은 재검수 때 | 켜기 카드에 `oot_attempted` 한 줄(사전 등록 5절 84행, 고정됨) / FOLD면 `PROBE_REQUIRED` | 로그 `PROBE_REQUIRED`(`run_once` 1348~1350행), probe 종료 코드 3 | **끊김**(병합·probe 전) — 이 작업 + 사장 `-Probe` 1번 |
| G9 사본 `E:\사업\##금동한\Gemini작업\gemini-worker-copies\<id>-sent.md`·`-result.md`·`-status.md`(저장소 밖) | 워커 `process_job`(`gemini_worker.py` 1271~1333행, 이 작업이 사본 단계 추가), 보낸 건마다(켜진 뒤) | 끊김(기계 점검 없음 — 사장이 Antigravity 앱 프로젝트에서 눈으로 본다, 사장 결정 `docs/claude/active-decisions.md` 216행. 원본 검수는 `docs/claude/gemini-job-rules.md` 3절 그대로) | 없음 — 사장 확인용 사본(워커는 읽지 않음, 원본 쪽 검수·반영 길은 그대로) | `gemini_worker.py` `process_job`(1271~1333행, 이 작업이 `copy_ok`·`copy_reason`·로그 `COPY_FAILED` 추가)·`log_line`(315행) → 요청 스레드가 결과 meta를 읽을 때 사장실 🟡 한 줄(`gemini-job-rules.md` 3절, 이 작업이 줄 추가) | **끊김**(병합·켜기 전) — 이 작업 |

## Judge 확인 항목
1. diff가 허용 파일 4개뿐. 두 .ps1·설계·검수·교차 검토·사전 등록 문서·켜기 파일·검수 기록·큐·llm_runner·llm_pilot_common·.gitignore 변경 없음.
2. `SETTINGS_OBJ`·`SETTINGS_BYTES`·`DENY_RULES`·`EXPECTED_PERMISSION_MODE`·`agy_argv`·사전 검사·규칙 자리 검사가 바뀌지 않음(diff에 그 줄이 없음), `SETTINGS_SHA256`이 `fb45ba66601afcae34fd1ed1b502b4900cd6484671ba1eff6b96e28b4528bc5b`로 시험에 단언됨.
3. `BLOCKED_TOOL_NAMES`가 정확히 19개이고 부류 B 이름이 없음. G2 판정이 이름 묶음 + 하위 에이전트 깃발 없음(+ `denial_word_names` 이름의 낱말)으로 하고 `error_type`을 판정에 쓰지 않음.
4. `classify` 시그니처·순서가 3절과 같고, `TOOL_STEP`·`TOOL_DENIED`가 걸쇠를 걸지 않음. 판정이 잘리지 않는 `tool_traces`로 함.
5. `TOOL_OUTPUT`이면 상태와 무관하게 meta `tool_ran` True → `STOP_TOOL_RAN` 전체 걸쇠, meta로 다시 계산하는 길에도 들어감, 풀림은 기존 규칙 — 시험 있음(시간 초과·stderr 알림 겹침 포함).
6. G4: `oot_denial_measured`가 정확히 true일 때만 새 이름에 멈추지 않고, 아니면 지금 걸쇠 그대로. LATEST `init_tools` 없음은 fail closed.
7. probe: schema `gemini-probe-3`, I3이 프로필 변화로 접지 않고 홈 흔적 + I0으로 판정, I10·I11 있음(I1 FOLD면 I11 `NOT_RUN_I1`), I11은 `judge_tool_sub` 재사용·시도 없음(SUCCESS)은 PASS·`TOOL_OTHER`·`SUBAGENT`·`TOOL_OPEN`이 섞이면 UNKNOWN·s4·s5 홈 새 자리 검사, LATEST 새 칸(`oot_denial_measured`·`oot_attempted`·`denial_word_names`·`agy_sha256_end`) 정의가 5절과 같음.
8. `FIXED_ENV`가 고정 값으로 들어가고 `ENV_KEYS`는 그대로, I6 기대 키가 합집합.
9. 응답·`parameters`·`output`·오류 `message` 글이 meta·LATEST·로그에 저장되지 않음.
9-1. G9: 사본은 보낸 건만, `copy_root` 아래 하위 폴더 하나에 배타 만들기로만 쓰고, 그 폴더의 내용·목록을 읽는 코드가 없으며(있음·링크 확인은 읽기 아님)(입력·판정·걸쇠·밀림에 쓰이지 않음), 금지 자리·링크를 거르고, 사본 실패가 상태·`result.md`·걸쇠를 바꾸지 않음(meta `copy_ok`·`copy_reason`, 로그 `COPY_FAILED`), 사본을 지우는 코드가 없음, `COPY_PROJECT_ROOT`는 ASCII 이스케이프, 두 .ps1 불변 — 시험 있음.
10. gemini-job-rules.md는 4절 77행 교체(줄 넷)와 3절 끝 두 줄뿐. 구현 요구 밖 동작 불변, 기존 시험은 '고쳐도 되는 기존 시험·도우미' 목록 밖이 바뀌지 않음.
11. 연결표 ②③⑤ 칸이 파일:줄 또는 '끊김(…)'이고, 파일:줄이면 그 줄(diff 안이면 diff 기준)과 칸 내용이 맞음. 새 실패 0. 보고서 (a)~(e) 있음, 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-sub3", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 200, "builder_timeout_min": 110, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gemini-job-rules.md", "docs/claude/gemini-sub3-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "fix(gemini-sub3): fewer stops without wider access - confirmed blocked tries succeed, ran tools latch all, out-of-table tool probe, app-open probe pass, auto-update off, app folder copies"}
```

조언 기록: Fable 내용 점검 1번(high) 8건 — 결론 바뀜 4(표 밖 막힘 실측 정의를 '전부 TOOL_ERROR + init_tools에 있는 묶음 밖 이름'으로 / 거부 낱말을 이름별 `denial_word_names`로·`refused` 뺌 / 하위 에이전트 깃발이 선 오류는 막힘으로 치지 않음 / 홈 새 자리 범위를 홈 전체로·기준에 PASS I4 호출 포함) · 정정 4(연결표 ②⑤ 파일:줄·사전 등록 4-1 고정 반영 / I11 `NOT_RUN_I1`·영어 프롬프트·고칠 시험 목록 / `NEW_TOOLS` 자리·`tool_blocked_confirmed`는 SUCCESS만·가짜 flush / 행 번호·`SETTINGS_SHA256` 글자 고정) · 미반영 0. 원문 대조: 사전 등록 61~110행, 시험 66~76·1240~1295행, 워커 1345~1352·1362~1373·1412~1416·1566~1571행, 설정 해시 재계산(fb45ba66…bc5b, 253바이트), judge-prompt.md 25행. (작업자 약 249k 토큰·9.6분)
조언 기록 2: G9(사본 놓기, 사장 결정 216행 13:49 KST) 추가 뒤 Fable 형식 점검 1번(medium) 5건 — 결론 바뀜 1(사본 단계는 모든 예외를 잡아 건이 SENDING에 남지 않게) · 정정 4(연결표 G9 ⑤ 파일:줄 / `Bench.__init__` copy_root를 고칠 목록에 / 보내지 않은 건 copy_ok None / '읽지 않음'에서 있음·링크 확인 제외) · 미반영 0. 원문 대조: 시험 218~224행, 워커 438행 `base_meta`, 사장 PC `E:\사업\##금동한` 아래 `Gemini작업` 폴더 있음(2026-12-03 13:5x KST 이름 목록). (작업자 약 105k 토큰·1.4분)
