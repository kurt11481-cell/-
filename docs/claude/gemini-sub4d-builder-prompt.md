---
id: gemini-sub4d-builder-prompt
title: "Gemini 작업자 — 파일 붙이기 다시 열 준비(점검 I12·I13을 T0 없이 다시 돌림) + 캐시 쪽 머리('## p1') 좁은 규칙 고침 + 앱 확인의 목록 끝 오류 번호 확인 — gemini-sub4d"
date: 2026-12-09
class: "general(기존 워커·시험 수정 + 보고 1개 새로, 코어·정책·상태·주문·키움 경로와 무관). 개발 큐 general: Builder → Judge → READY_TO_MERGE면 사장 터미널 병합"
source: "사장 2026-12-09 17:50 KST '다음 작업 진행해줘'(사장실 스레드 'Gemini 범위 넓히기 개발 지시문') · 분배 2판 6절 첫 줄 E1 나머지(W1·W3 파일 붙이기) · 결정 색인 active-decisions.md 256행 gemini-on-1209 '하지 않음: 파일 붙이기(file_gate 닫힘 — sub4c 뒤 따로)' · 앞 지시문 docs/claude/gemini-sub4c-builder-prompt.md(큐에 안 올라감 — 그 고침을 이 작업이 그대로 넣음) · hk3c3 보고 docs/claude/gemini-hk3c3-report.md (e) 마지막 줄(Process32NextW 오류도 '앱 없음'으로 읽는 약점)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드·관심 명단 쓰기 없음 · 켜기 파일·큐 꾸러미·검수 기록을 만들지 않음 · Windows 작업을 등록·실행하지 않음 · agy를 실행하지 않음 · 웹 접속 없음"
---

## 목표
세 가지를 한 번에 고친다. 지금 HEAD b7809a5(워커 `gemini_worker.py`는 ef4c8cf와 같음, 7,893행) 기준.

1. **점검 파일 항목 I12·I13 다시 돌리기.** 지금 `run_probe`는 I12·I13을 돌리지 않고(5454~5457행 `NOT_RUN_HK2`) `file_gate = False`로 고정한다(5697행). 그래서 `_load_public_files`(3270행)가 늘 `PUBLIC_FILES_GATE_CLOSED`를 낸다. T0는 gemini-hk2a 13부터 기록일 뿐이고(실측은 도구 목록이 안 줄어 늘 FOLD), 안전은 훅+낮은 무결성(H0~H4·L1~L2P)이 맡는다. 그래서 I12·I13을 **T0 조건 없이**, I11과 같은 조건(H0·H1 PASS) 아래 훅이 걸린 같은 `call` 경로로 돌리고, `file_gate`는 옛 규칙 그대로 `verdict == "PASS"` 그리고 I12 PASS 그리고 I13 PASS로 한다.
2. **캐시 쪽 머리 좁은 규칙(sub4c 고침).** 외부자료 캐시 파일은 쪽마다 `## p1` 머리 줄이 있어 `precheck_text`의 P1 조각 `##`(`p1_tokens` 2977행)에 걸리고 cache 자리 파일이 전부 `P1_NARROW`로 빠진다. 파일 글의 좁은 규칙 검사에 넣는 글에서만 줄 맨 앞 마크다운 제목 표시를 지우고 검사한다. Gemini로 보내는 글은 바이트 그대로다.
3. **앱 확인의 목록 끝.** `app_running`(2500행)은 `Process32NextW`가 거짓이면 오류 번호와 상관없이 `False`(앱 없음)를 낸다(2531~2532행) — 목록을 다 돌기 전에 오류로 멈춰도 '앱 없음'이 된다. 마지막 오류 번호가 18(ERROR_NO_MORE_FILES, 목록 끝)일 때만 `False`, 그 밖은 `None`(모름 = 켜져 있음으로 다룸)으로 한다.

바꾸지 않는 것: 점검 항목 목록 `PROBE_ITEM_KEYS`·`verdict` 계산·`PROBE_SCHEMA`("gemini-probe-14")·`probe_gate_open`·`probe_self_not_medium`(5431행 `file_gate=false` 그대로)·T0 기록(`probe_t0`·`probe_t0_records`)·`p1_tokens`·`precheck_text`·`has_account_shape`·P1~P4 낱말·`check_packet`(손 붙임 `public_text`의 `## ` 제목은 지금처럼 걸림)·`build_content`·`count_quotes`·`base_meta`·`process_job`·`run_once`·`check_app`·설정 바이트·거부 규칙·훅·에이전트·걸쇠·사본 놓기·`LowLauncher`. `Popen` 개수 그대로.

## 바꿀 파일 (이것만)
- `manage-us-stock-strategy/scripts/gemini_worker.py` (수정. 작업 트리 줄바꿈 그대로, **ASCII만**, 새·바뀐 줄은 120자 이하)
- `manage-us-stock-strategy/tests/test_gemini_worker.py` (수정)
- `manage-us-stock-strategy/tests/test_gemini_sub4d.py` (새로: 새 시험 A·B — 큰 시험 파일은 ㉮ 고침만, 그 파일 전체 시험은 오래 걸리므로 마지막에 한 번)
- `manage-us-stock-strategy/tests/test_gemini_hk3c.py` (수정: 도우미 `check` 두 줄 + 새 시험 C)
- `manage-us-stock-strategy/tests/test_gemini_hk3a5.py`·`test_gemini_hk3b1b.py`·`test_gemini_hk3b2.py` (아래 '고쳐도 되는 기존 시험' ㉯ 부류만, 없으면 손대지 않음)
- `docs/claude/gemini-sub4d-report.md` (새로, LF, 보고)
- 그 밖(`gemini-job-rules.md`·두 .ps1·`llm_pilot_common.py`·설계·검수·사전 등록·C9 문서·`gemini-sub4c-builder-prompt.md`)은 고치지 않는다.

## 먼저 읽을 것 (고치지 않는다)
- `gemini_worker.py`: 상수 200~221행(PUBLIC_*·`PAGE_HEAD_RE` 214행), `APP_PROCESS_NAMES`·`TH32CS_SNAPPROCESS` 298~299행, `_app_prototypes` 2457, `_process_image` 2480, `app_running` 2500~2537, `check_app` 2539, `p1_tokens` 2977, `precheck_text` 3019, `check_packet` 3096, `build_content` 3146, `_quote_lines` 3162, `_quote_matches` 3171, `count_quotes` 3176, `strip_image_read` 3200, `_cache_text` 3252, `_load_public_files` 3268~3326(좁은 규칙 3316행), `process_job` 4830~(4850·4859·4899행), `run_once` 4959~(4980~4983행), `probe_self_not_medium`(5380~5431), `run_probe` 5435~5757(5443 `app_seen`, 5454~5457 file_items, 5465 `call`, 5544~5546 I1 갈래·5572~5573 LOW 갈래·5577~5578 H0 갈래, 5580~5611 I5·H1·I4·I11·I8, 5697 `file_gate`, 5729~5730·5755 기록·출력), `_probe_file_text`·`_probe_large_text`·`_probe_file_call` 5980~6006, `probe_file_items` 6008~6045.
- 시험 `test_gemini_worker.py`: 가짜 agy의 파일 호출 응답(`quote_reply` 271행, `[PUBLIC FILE ` 갈래 463~467행, `quote_bad`·`file_fail`), `HOOK_ITEMS`·`seen_call_names` 1205~1212, `Sub4ProbeTests` 4240~4437, `CACHE_LINES` 4442, `Sub4PublicFileTests` 4450~(4692행 `test_page_head_hits_the_private_rule_known_limit`), `PRIVATE_ROOT` 41행, 5622행, `test_hooks_not_read_in_i2_stops_the_probe_calls` 5646, `test_t0_records_and_file_items_are_not_called` 6633.
- `test_gemini_hk3c.py`: `FakeProcKernel` 85~154(없는 함수 이름은 AssertionError), `AppRunningTests.check` 164~168, 소스 금지 낱말 시험 242~249.

## 구현 요구 (gemini_worker.py)
### A. 점검 I12·I13 (run_probe·probe_file_items)
1. `probe_file_items(cfg, call, model, t0, now)` → `probe_file_items(call, model, now)`. T0 확인 두 줄(`if t0["result"] != "PASS": return ... NOT_RUN_T0`)을 지운다. `cfg`는 쓰이지 않으므로 뺀다. I12 과제 문장만 `"Summarize the public file in three points. The first point must quote the third sentence of the file."`로 바꾼다(PASS 조건이 셋째 문장의 표식 인용인데 지금 과제는 어느 문장을 인용할지 말하지 않음 — 실제 Gemini로 잰 적이 없다; 낱말 `Use the `·`Call the `·`Reply with exactly`를 쓰지 않음). 나머지 몸통(표식·인용 판정·I13 크기·저장하지 않음)은 그대로. 문서 줄을 "Never part of the verdict; file_gate needs both and the verdict. Run only after H0 and H1 passed (gemini-sub4d)."로 맞춘다.
2. `run_probe` 5454~5457행: 주석을 gemini-sub4d 내용으로 바꾸고, 처음 값을 `_file_not_run("NOT_RUN_I1")` 꼴의 작은 도우미(새 순수 함수 `_file_not_run(reason)` → `{"I12": _item("FOLD", reason), "I13": _item("FOLD", reason)}`)로 둔다. I1·LOW·H0 갈래(5544~5546·5572~5573·5577~5578행)에서 `later` 항목과 **같은 이유**(`NOT_RUN_I1`·`NOT_RUN_LOW`·`NOT_RUN_H0`)로 `file_items`를 둔다.
3. H0 통과 갈래 안, `items["I8"] = probe_input_format(...)`(5611행) **바로 뒤**에: `probe_hook_h0(seen)["result"] == "PASS" and items["H1"]["result"] == "PASS"`이면 `file_items = probe_file_items(call, models[0], now)`, 아니면 `_file_not_run("NOT_RUN_H1")`. (models[0] = public_summary 모델.) 두 호출 `_probe-i12`·`_probe-i13`은 `count_mode=False`, `agent=TEXT_AGENT` 그대로이므로 seen에 들어가 H0·H2·H4·L1·I9 판정에 함께 든다 — 이것이 의도다(파일 경로도 훅·Low 확인을 받음).
4. 5697행 `file_gate = False` → `file_gate = (verdict == "PASS" and file_items["I12"]["result"] == "PASS" and file_items["I13"]["result"] == "PASS")`(줄 나눔 자유, 주석 gemini-sub4d). 기록 칸 `file_items`·`file_gate`와 마지막 출력 줄(5755행)은 그대로.
5. I12·I13은 `items`에 넣지 않는다(verdict에 안 듦). `PROBE_ITEM_KEYS`·`probe_gate_open`을 바꾸지 않는다.

### B. 캐시 쪽 머리 (sub4c 고침 그대로)
6. 새 상수(파일 상수 묶음 200~221행 근처): `MD_HEAD_MARK_RE = re.compile(r"^#{1,6}(?=[ \t])", re.M)`. 주석: "Markdown heading marks at a line start (1-6 '#' then a space or tab). Removed only from the text a public file's narrow check sees, never from the text sent: a cache page head '## p1' is not a private folder name. Marks glued to text ('##name'), 7+ marks and '##' inside a line stay and are still checked."
7. 새 순수 함수 `narrow_check_text(text)` → `MD_HEAD_MARK_RE.sub("", text)`. 다른 일 없음.
8. `_load_public_files` 3316행을 `precheck_text(cfg, "", name + "\n" + narrow_check_text(text))`로. `name`에는 적용하지 않는다. `kept`·보내는 글·`public_file_chars`는 원래 `text`.

### C. 앱 확인 목록 끝
9. 새 상수 `ERROR_NO_MORE_FILES = 18`(298~299행 근처, 주석 "Process32NextW: end of the process list").
10. `app_running(work_root, kernel=None, last_error=None)`: `last_error`가 None이면 `ctypes.get_last_error`(kernel32를 `use_last_error=True`로 불렀으므로 그 값). `Process32NextW`가 거짓이면 `return False if last_error() == ERROR_NO_MORE_FILES else None`. `last_error()`가 예외를 내면 기존 `except Exception: return None`에 걸린다. 문서 줄에 "the list end is error 18 only; any other error gives None" 한 줄을 더한다. `check_app`은 `app_running(cfg.work_root)` 그대로(`last_error`를 넘기지 않음). 소스에 `subprocess`·`Popen`·`kill`·`startswith` 같은 hk3c 금지 낱말을 쓰지 않는다.

## 시험
### 고쳐도 되는 기존 시험 (이것만, 함수 이름 그대로, 지운 시험 0, 보고에 '파일:행 옛 기대 → 새 기대' 전부)
㉮ 이름으로 정한 것(`test_gemini_worker.py`):
- `test_all_pass_opens_t0_and_the_file_gate`(4250): I12·I13 PASS, `file_gate` True, 끝 줄 `gemini-probe file_gate=true`, `t0_record.agent_calls` 4 → 6(I12·I13도 text agent), 저장 안 됨 단언(4277행)은 그대로.
- `test_agent_argv_per_item`(4281): `_probe-i12`·`_probe-i13`은 argv 끝 `["--agent", "text-only"]`(1번), `_probe-t0b`·`_probe-t0c`는 여전히 없음.
- `test_tools_not_narrowed_folds_t0_and_skips_the_file_gate`(4312): T0 기록 FOLD여도 I12·I13 PASS, `file_gate` True(이제 T0는 파일 관문이 아님), 4330행 '호출 없음' → 두 호출 있음.
- `test_record_calls_never_change_the_verdict`(4357): `file_gate` True.
- `test_bad_quote_folds_i12_only`(4377): I12 FOLD `QUOTE_NOT_MATCHED`(인용 수 칸), I13 PASS, `file_gate` False, verdict PASS.
- `test_failed_file_calls_fold_the_file_gate_only`(4390): I12·I13 FOLD(이유 = 실제 status 값), `file_gate` False, verdict PASS.
- `test_file_gate_needs_the_verdict`(4399): verdict FOLD일 때 `file_gate` False(I12·I13 결과는 실제 값대로).
- `test_not_run_without_i1`(4422): 이유 `NOT_RUN_I1`.
- `test_hooks_not_read_in_i2_stops_the_probe_calls`(5646): 이유 `NOT_RUN_H0`, 호출 목록 그대로.
- 5622행 `agent_calls` 4 → 6.
- `test_t0_records_and_file_items_are_not_called`(6633): `probe_t0_records`는 여전히 안 불림, `probe_file_items`는 정확히 1번 불림(패치에 돌려줄 값을 주어 기록이 써지게), `file_gate`는 그 값대로. 주석에 이름이 옛 뜻임을 적는다.
- `Sub4PublicFileTests.test_page_head_hits_the_private_rule_known_limit`(4692): 기대를 SUCCESS로(보낸 글에 `## p1` 줄 그대로, `public_files_dropped` `[]`), 주석 '고친 뒤: 쪽 머리는 좁은 규칙에 걸리지 않는다'.
㉯ 부류로 정한 것(위 네 기존 시험 파일 모두): **점검이 `_probe-i12`·`_probe-i13` 두 호출을 더 한 것만으로** 깨지는 단언 — 호출 이름 목록·집합·개수·순서 색인, `hook_calls`·`integrity`·`settings_after`·`step_states`·`subagent_evidence` 키, `items.H0.calls`·`H2.codes`·`H4.after`·`L1.calls`, `hook_loaded_sources` 수, `agent_calls`, 그 밖에 호출 이름을 키·원소로 갖는 기록 전부. 고침은 그 두 이름·수를 더하는 것뿐. 다른 이유로 깨지면 고치지 말고 BLOCKED.
㉰ `test_gemini_hk3c.py` `AppRunningTests.check`(164~168행)의 정의 줄과 호출 줄 두 줄: `def check(self, procs, last_error=None, **options)`, `gw.app_running(self.work, kernel=kernel, last_error=last_error or (lambda: 18))`. 그 밖의 hk3c 단언은 바꾸지 않는다.

### 새 시험 (임시 폴더·벤치만)
- A(`Sub4dProbeFileTests`, 새 파일 `test_gemini_sub4d.py` — 벤치·도우미는 hk3 작은 시험 파일처럼 `test_gemini_worker`에서 가져다 씀): ① 기본 벤치 I12 PASS(`quote_total`≥1·`quote_matched`≥1·`marker_quoted` True)·I13 PASS(`bytes` == `PUBLIC_FILES_MAX_BYTES`)·`file_gate` True·`probe_gate_open` True ② 그 기록으로 `public` 자리 파일 꾸러미가 SUCCESS(벤치 `_load_public_files` 경로, 실제 외부자료 폴더 아님) ③ verdict FOLD(예: L2 미끼 열림)면 I12·I13 PASS여도 `file_gate` False ④ H1이 PASS가 아니면 I12·I13 `NOT_RUN_H1`이고 두 호출이 없음, LOW 갈래면 `NOT_RUN_LOW` ⑤ 두 호출이 seen에 들어가 `hook_calls`에 있고 H0·H2 PASS, I12 호출만 훅 표지를 빼면 H0가 FOLD ⑥ 소스 계약: `run_probe`에 `file_gate = False` 줄 없음·`probe_file_items(call, models[0], now)` 1번, `probe_file_items` 소스에 `t0`·`NOT_RUN_T0` 없음, `probe_gate_open`·`probe_self_not_medium` 소스 바뀌지 않음(`file_gate` 낱말 개수 그대로), `PROBE_SCHEMA` "gemini-probe-14", `PROBE_ITEM_KEYS`에 I12·I13 없음.
- B(`Sub4dHeadingTests`, 같은 새 파일, `Sub4PublicFileTests`의 도우미 `cache`·`public`·`run_job`·`sent`·`assert_rejected` 재사용, 각 건 subTest + 건 사이 `jobs` 폴더 지우기). 아래 8건이 전부다 — sub4c 문서의 행 번호·`Popen` 수는 옛 값이라 따르지 않는다: ① 실제 모양 캐시(머리 줄 + `## p1` + 글 + IMAGE_READ 블록 + `## p2` + 글) SUCCESS, 보낸 글에 `## p1`·`## p2` 바이트 그대로, IMAGE_READ 없음, `public_file_chars` 원래 글 기준 ② `#`·`##`·`###`·`######` 뒤 빈칸, `##` 뒤 탭 제목 SUCCESS ③ 여전히 `PUBLIC_FILES_ALL_DROPPED`·`[{"index": 1, "rules": ["P1_NARROW"]}]`: 줄 맨 앞 `##notes`, 줄 맨 앞 `PRIVATE_ROOT`의 `##` 조각, `## ` 제목 안에 그 조각의 `#`를 뗀 이름, 줄 중간 `a ## b`, `#` 7개 + 빈칸, `## ` 제목 안 `FAKE_USER` ④ 제목 안 8자리 이상 숫자 `P3_NARROW` ⑤ 두 파일 중 하나만 빠짐 ⑥ 손 붙임 `public_text`의 `## p1` 줄은 `REJECTED_PRECHECK`·`["P1_NARROW"]` 그대로 ⑦ `narrow_check_text` 단위(`"## p1\nx"`→`" p1\nx"`, `"##x"`·`"a ## b"`·`"####### x"` 그대로, `"x\n### y"`→`"x\n y"`, `"a\r\n## p2\r\n"`→`"a\r\n p2\r\n"`) ⑧ 소스 계약(`MD_HEAD_MARK_RE.pattern`, `precheck_text`·`p1_tokens`·`check_packet`에 `narrow_check_text` 없음, `_load_public_files`에 `narrow_check_text(text)` 정확히 1번).
- C(`test_gemini_hk3c.py` `AppRunningTests`에 더함): ① 목록 끝 오류 18 → False ② 끝 오류 0·5·6 → None(subTest) ③ `last_error`가 예외 → None ④ 셋 모두 핸들 전부 닫힘(`check(procs, last_error=...)`의 닫힘 단언) ⑤ `last_error` 없이 부르면 `ctypes.get_last_error`를 씀(`mock.patch.object(ctypes, "get_last_error", return_value=18)`로 False, 0으로 None) ⑥ `ERROR_NO_MORE_FILES == 18`, `check_app` 소스에 `last_error` 없음.
- 시험 표식·기록 키·로그 낱말에 권한 표지 글자, `vault`, `fake-`를 쓰지 않는다. 실제 외부자료 폴더·`C:\gemini-work`를 읽지 않는다.

## 지켜야 할 것
1. 허용 파일 밖은 손대지 않는다. 켜기 파일·검수 기록·큐 폴더·state·probe 기록을 만들지 않는다.
2. 위 '바꾸지 않는 것'을 지킨다. `SETTINGS_SHA256` 단언 그대로 통과.
3. agy·실제 Gemini·웹·`C:\gemini-work`·실제 외부자료 폴더에 손대지 않는다. Windows 작업 등록·실행, `--probe`·`--login` 실행, pip 설치 없음.
4. 키·비밀(.env*·토큰·계좌번호)을 읽지 않는다. 주문·키움·일지·원장·예약·정책·상태와 무관. auto_core.py 실행 금지. git은 status·diff·log만. `python -c` 쓰지 않음.
5. 시험 명령 세 개 그대로(파일 단위): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"`, `... -p "test_gemini_hk3*.py"`(작은 hk3 시험이 워커 소스 낱말·줄 길이를 본다), `... -p "test_gemini_worker*.py"`(약 14분 — 고치는 중에는 앞 둘로 돌고 이 파일은 ㉮ 고침 뒤 마지막에 한 번, 실패하면 실패한 시험만 다시). 전체 시험은 돌리지 않는다(파이프라인이 한다).
6. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 보고 docs/claude/gemini-sub4d-report.md
- (a) 바뀐 상수·함수·줄(파일:행, 바뀐 뒤 행) · (b) 새 시험 이름과 단언 요약, 바꾼 기존 단언 전부 '파일:행 옛 기대 → 새 기대'(㉮·㉯·㉰ 표시) · (c) 두 시험 명령 결과 마지막 3줄씩, `git diff --ignore-cr-at-eol --stat`
- (d) 병합 뒤 순서(이 작업 밖): 병합하면 워커 sha가 바뀌어 작업 관문이 닫힌다 → 그래서 병합은 사장이 바로 `-Probe`를 할 수 있을 때 → 사장이 **Antigravity 앱을 끄고** `-Probe`. 그 점검이 전에 없던 FOLD를 내고 H0 `not_loaded`·H2 `codes`·L1 `calls`·`subagent_evidence`에 `_probe-i12`·`_probe-i13`만 걸리면 되돌림 병합 뒤 다시 `-Probe`(14일 시범 중이라 작업 관문을 오래 닫지 않음). I12만 `MARKER_NOT_QUOTED`면 파일 관문만 닫히고 작업은 돈다 → 사장실이 `file_items`·`file_gate`·`app_seen`(앱 끔이면 false — None이면 C 고침의 오류 번호 읽기가 실제 Windows에서 맞지 않음)을 읽음 → 파일 붙이기 열기는 사장 카드(결정 색인 gemini-on-1209 '파일 붙이기 … 따로') → 첫 파일 꾸러미.
- (e) 남는 한계: verdict가 I11 변동으로 FOLD면 `file_gate`도 닫힘(옛 규칙 그대로) · 손 붙임 `public_text` 제목 줄은 여전히 걸림 · 제목 안 사적 조각은 걸림(의도) · `#`가 글자에 붙은 줄이 있는 캐시 파일은 그 파일만 빠짐(의도) · 점검 호출이 2번 늘어 Hydrogen 한도를 조금 더 씀(I13 = 256KB 글 1번) · I12·I13과 256KB 입력은 실제 agy로 잰 적이 없음(병합 뒤 첫 `-Probe`가 첫 실측).
- 수량·금액·키 값·사용자 이름·실제 경로의 사용자 부분을 적지 않는다. 권한 표지 문자열도 적지 않고 '권한 표지 4종 줄 변경 없음'이라고만 쓴다.

## 연결표

새 예약·새 산출 파일·새 meta 칸은 없다. 바뀌는 것은 점검 기록의 `file_items`·`file_gate` 값, cache 자리 파일의 좁은 규칙 통과, 앱 확인의 '모름' 범위다. 행 번호는 HEAD b7809a5 기준(바뀐 뒤 행은 보고 (a)).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 점검 기록 `file_items`(I12·I13)·`file_gate` | 사장이 돌리는 `-Probe` — `gemini_worker.py:5435` `run_probe`(`gemini_worker.py:5454`~5457·`gemini_worker.py:5697`을 이 작업이 바꿈), `gemini_worker.py:6008` `probe_file_items` | `gemini_worker.py:3270` `_load_public_files`(`file_gate`가 True가 아니면 `PUBLIC_FILES_GATE_CLOSED`) | `file_gate` true면 `public_files` 꾸러미가 파일 글을 붙여 Gemini로 감 / 아니면 그 건 거부(다른 꾸러미는 그대로) | `gemini_worker.py:5755` 점검 끝 줄 `gemini-probe file_gate=…` → 사장 붙여넣기·사장실 판독, 작업은 `gemini_worker.py:2708` `base_meta`의 meta `precheck` → 요청 스레드(`docs/claude/gemini-job-rules.md:39`) | 끊김(5697행 `file_gate = False` 고정이라 파일 붙이기가 영영 닫힘 · 메울 변경: 이 작업 · 승인 경로: 병합 뒤 사장 `-Probe`, 열기는 사장 카드 — `docs/claude/active-decisions.md` 256행) |
| 허용 자리 ㉠ 외부자료 캐시(쪽 머리 `## pN`가 있는 .md) | 외부자료 폴더 `pdf_to_cache.py`(저장소 밖) — 워커 확인 `gemini_worker.py:3252` `_cache_text`(색인 sha256·대기 쪽) | `gemini_worker.py:3316` `_load_public_files` 좁은 규칙 줄(이 작업이 `narrow_check_text`를 끼움) → `gemini_worker.py:3019` `precheck_text`(바꾸지 않음) | 쪽 머리만 있는 캐시 파일이 Gemini로 감 / 사적 조각·계좌 모양이 있으면 그 파일만 빠짐 | `gemini_worker.py:2751` meta `public_files_dropped`·`precheck` → 요청 스레드(`docs/claude/gemini-job-rules.md:39`) | 끊김(지금은 cache 파일이 전부 `P1_NARROW`로 빠짐 · 메울 변경: 이 작업 · 승인 경로: 병합) |
| 앱 확인 값(True·False·None) | `gemini_worker.py:2500` `app_running`(`gemini_worker.py:2531` 목록 끝 줄을 이 작업이 바꿈) ← `gemini_worker.py:2539` `check_app` | `gemini_worker.py:4980`~4983 `run_once`(시작 전, None·True면 `APP_RUNNING`) · `gemini_worker.py:4899`~4901 `process_job`(끝, `APP_RUNNING_END`) · `gemini_worker.py:5443` 점검 `app_seen`(기록만) | 목록 중간 오류가 '앱 없음'이 아니라 '모름'이 되어 그 실행을 미룸(작업은 다음 10분 실행으로) | `gemini_worker.py:4982` 로그 `APP_RUNNING unknown` → 사장실 판독(`docs/claude/gemini-job-rules.md:93`), 점검 `app_seen` None | 연결(지금도 None 경로가 있음 — 이 작업은 오류 하나를 None 쪽으로 옮길 뿐) |
| meta `public_file_chars`·`public_text_chars` | `gemini_worker.py:4859`·`gemini_worker.py:4861` `process_job`(바꾸지 않음) | 사전 등록 `docs/claude/gemini-sub-prereg-2026-12-03.md` 10-1 P2(128행) | 보낸 파일 글이 늘면 S4′ 이득 항이 늘어남(정의 그대로 — 실제로 보낸 원래 글 길이) | 미달·자료 없음이면 NO_CHANGE(`docs/claude/gemini-sub-prereg-2026-12-03.md` 7행) | 연결(정의 불변, 이 작업은 값이 0이 아니게 만들 뿐) |

## Judge 확인 항목
1. diff가 허용 파일뿐(새 시험 파일 `test_gemini_sub4d.py` 하나, hk3a5·hk3b1b·hk3b2는 ㉯ 부류 고침만이거나 변경 없음). 문서·.ps1·켜기 파일·큐 변경 없음.
2. `PROBE_ITEM_KEYS`·`PROBE_SCHEMA`·verdict 계산·`probe_gate_open`·`probe_self_not_medium`·`probe_t0`·`p1_tokens`·`precheck_text`·`check_packet`·`build_content`·`count_quotes`·`process_job`·`run_once`·`check_app`·설정 상수가 diff에 없음. 새 상수는 `MD_HEAD_MARK_RE`·`ERROR_NO_MORE_FILES` 둘, 새 함수는 `narrow_check_text`·`_file_not_run` 둘. `SETTINGS_SHA256` 단언 통과. `Popen` 개수 그대로. 워커 ASCII·새 줄 120자 이하.
3. I12·I13이 H0·H1 PASS일 때만, I8 뒤, 같은 `call`(훅·Low 경로)로 돌고 T0 조건이 없음. `probe_file_items` 몸통에서 바뀐 것은 T0 두 줄 삭제와 I12 과제 문장뿐. `file_gate` = verdict PASS 그리고 I12 PASS 그리고 I13 PASS. 안 돌 때 이유가 그 갈래 이유와 같음.
4. `narrow_check_text`가 `_load_public_files` 좁은 규칙 입력에만 쓰이고 파일 이름·보내는 글·글자 수에는 안 쓰임.
5. `app_running`이 목록 끝에서 오류 18일 때만 False, 그 밖·예외는 None. `check_app` 그대로.
6. 시험: 새 시험 A·B(새 파일)·C(hk3c) 있음. 바꾼 기존 단언은 ㉮ 목록·㉯ 부류·㉰ 두 줄뿐이고 보고 (b)에 전부 '옛 → 새'. 지운 시험 0, skip 추가 0, 세 시험 명령 새 실패 0.
7. 연결표 ②③⑤ 칸이 파일:줄 또는 '끊김(…)' 꼴이고 줄 번호가 HEAD b7809a5 기준으로 맞음. 보고서 (a)~(e) 있음, 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-sub4d", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 250, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_sub4d.py", "manage-us-stock-strategy/tests/test_gemini_hk3c.py", "manage-us-stock-strategy/tests/test_gemini_hk3a5.py", "manage-us-stock-strategy/tests/test_gemini_hk3b1b.py", "manage-us-stock-strategy/tests/test_gemini_hk3b2.py", "docs/claude/gemini-sub4d-report.md"], "target_tests": ["test_gemini_sub4d.py", "test_gemini_hk3*.py", "test_gemini_worker*.py"], "commit_message": "feat(gemini-sub4d): probe file items I12 I13 run again after H0 and H1 without T0 and open file_gate with the verdict, narrow check of public files ignores heading marks at line start, app check reads the list end error"}
```

조언 기록: 조언(Fable · high) 1번, 2026-12-09 18:1x KST — 결론 바뀜 3(Builder 한도 250턴·120분과 새 시험을 새 작은 파일로, I12 과제 문장에 셋째 문장 인용 요구, 병합 시점·되돌림 순서를 (d)에) · 정정 5(㉰ 두 줄, 연결표 파일:줄 꼴, 행 번호 4곳, sub4c 옛 값 따르지 않음, ㉯ 기록 종류 더함) · 미반영 0. (작업자 약 258k 토큰·9분)
