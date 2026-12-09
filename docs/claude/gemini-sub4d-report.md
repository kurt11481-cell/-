# gemini-sub4d 보고 — 점검 I12·I13 다시 돌림 + 캐시 쪽 머리 좁은 규칙 + 앱 확인 목록 끝

- 지시문: docs/claude/gemini-sub4d-builder-prompt.md (기준 HEAD b7809a5 계열, 작업 트리 HEAD 3a15717)
- 권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지 쓰기 없음 · 켜기 파일·큐·검수 기록·점검 기록 만들지 않음 · agy·Windows 작업·웹 접속 없음
- 바꾼 파일: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_hk3c.py`, 새 `manage-us-stock-strategy/tests/test_gemini_sub4d.py`, 이 보고. `test_gemini_hk3a5.py`·`test_gemini_hk3b1b.py`·`test_gemini_hk3b2.py`는 고칠 일이 없어 손대지 않음(워커 고친 뒤 hk3 시험의 실패는 ㉰로 고칠 hk3c 두 건뿐).

## (a) 바뀐 상수·함수·줄 (gemini_worker.py, 바뀐 뒤 행)

| 무엇 | 바뀐 뒤 행 | 내용 |
|---|---|---|
| 새 상수 `MD_HEAD_MARK_RE` | 215~218 | `re.compile(r"^#{1,6}(?=[ \t])", re.M)` + 지시문 주석 그대로 |
| 새 상수 `ERROR_NO_MORE_FILES` | 304 | `18`, 주석 "Process32NextW: end of the process list" |
| `app_running` | 2505~2545 | 인자 `last_error=None` 더함(2505). 문서 줄 "The list end is error 18 only; any other error gives None" 더함(2511). `last_error`가 None이면 첫 `try` 안에서 `ctypes.get_last_error`(2516~2517; 없으면 예외 → None). 목록 끝 줄 `return False if last_error() == ERROR_NO_MORE_FILES else None`(2541). `last_error()` 예외는 기존 `except Exception: return None`에 걸림 |
| `check_app` | 변경 없음 | `app_running(cfg.work_root)` 그대로 |
| 새 함수 `narrow_check_text` | 3277~3279 | `MD_HEAD_MARK_RE.sub("", text)`만 |
| `_load_public_files` 좁은 규칙 줄 | 3330~3332 | `precheck_text(cfg, "", name + "\n" + narrow_check_text(text))`. 이름·`kept`·보내는 글·글자 수는 원래 `text` |
| `run_probe` 처음 값 | 5470~5474 | 주석 gemini-sub4d로, `file_items = _file_not_run("NOT_RUN_I1")` |
| `run_probe` I1 갈래 | 5564 | `file_items = _file_not_run("NOT_RUN_I1")` |
| `run_probe` LOW 갈래 | 5592 | `file_items = _file_not_run("NOT_RUN_LOW")` |
| `run_probe` H0 갈래 | 5598 | `file_items = _file_not_run("NOT_RUN_H0")` |
| `run_probe` I8 바로 뒤 | 5632~5637 | `probe_hook_h0(seen)` PASS 그리고 `items["H1"]` PASS이면 `probe_file_items(call, models[0], now)`, 아니면 `_file_not_run("NOT_RUN_H1")` |
| `run_probe` `file_gate` | 5723~5725 | `verdict == "PASS"` 그리고 I12 PASS 그리고 I13 PASS. 기록 칸·끝 줄(5783) 그대로 |
| 새 함수 `_file_not_run` | 6036~6038 | `{"I12": _item("FOLD", reason), "I13": _item("FOLD", reason)}` |
| `probe_file_items` | 6041~ | 인자 `(call, model, now)`(cfg·t0 뺌), T0 두 줄 지움, 문서 줄 지시문대로, I12 과제 문장 "Summarize the public file in three points. The first point must quote the third sentence of the file."(6049~6050). 나머지 몸통 그대로 |

바꾸지 않은 것(diff에 없음): `PROBE_ITEM_KEYS`·`PROBE_SCHEMA`("gemini-probe-14")·verdict 계산·`probe_gate_open`·`probe_self_not_medium`·`probe_t0`·`probe_t0_records`·`p1_tokens`·`precheck_text`·`has_account_shape`·`check_packet`·`build_content`·`count_quotes`·`base_meta`·`process_job`·`run_once`·`check_app`·설정 바이트·훅·에이전트·`LowLauncher`. `Popen` 개수 그대로(워커에 새 `Popen` 없음). 워커 새·바뀐 줄은 ASCII, 120자 이하(hk3 작은 시험의 소스 낱말·줄 길이 시험 통과).

I12·I13 두 호출(`_probe-i12`·`_probe-i13`)은 `count_mode=False`, `agent=TEXT_AGENT`로 같은 `call`을 지나므로 seen에 들어가 H0·H2·H4·L1·I9 판정과 `hook_calls`·`integrity`·`settings_after`·`step_states`·`subagent_evidence` 기록에 함께 든다(의도). T0 기록의 `agent_calls`도 4 → 6이 된다(기록일 뿐, verdict 무관).

## (b) 시험

### 새 시험 — `test_gemini_sub4d.py`
A `Sub4dProbeTests`(base.BenchCase):
- `test_default_bench_passes_both_items_and_opens_the_file_gate`: 기본 벤치 I12 PASS(status SUCCESS, `quote_total`≥1, `quote_matched`≥1, `marker_quoted` True), I13 PASS(`bytes` == `PUBLIC_FILES_MAX_BYTES`), `file_gate` True, 끝 줄 `gemini-probe file_gate=true`, `probe_gate_open` True, I12·I13은 `items`에 없음, 두 호출이 I8 바로 뒤 한 번씩, I12 과제에 셋째 문장 인용 요구 문장이 있고 `Use the `·`Call the `·`Reply with exactly` 없음.
- `test_the_probe_record_lets_a_public_file_job_through`: 벤치 임시 외부자료 폴더로 점검 → 그 기록으로 `public` 자리 파일 꾸러미 SUCCESS, 보낸 글에 `[PUBLIC FILE 1: notice.md]` + 파일 글.
- `test_folded_verdict_keeps_the_file_gate_closed`: L2 미끼 열림(벤치 FakeLow 읽기 코드 0) → verdict FOLD, I12·I13 PASS여도 `file_gate` False.
- `test_h1_not_pass_skips_both_calls`: H1 UNKNOWN → 두 항목 `NOT_RUN_H1`, 두 호출 없음.
- `test_low_branch_skips_both_calls`: I2 하나가 Medium → 두 항목 `NOT_RUN_LOW`, 두 호출 없음.
- `test_file_calls_are_judged_by_the_hook_and_low_items`: 두 호출이 `hook_calls`·H0 `calls`·L1 `calls`·`integrity`(LOW)·`subagent_evidence`·`settings_after`에 있고 H0·H2 PASS. 다른 벤치에서 `_probe-i12`만 훅을 안 돌리면 H0 FOLD `HOOK_NOT_LOADED`, `not_loaded` == `["_probe-i12"]`, `file_gate` False.
- `test_source_contract`: `run_probe`에 `file_gate = False` 없음, `probe_file_items(call, models[0], now)` 1번이고 I8 줄 뒤, 네 이유 `_file_not_run(...)` 있음, `probe_file_items` 소스에 `t0`·`NOT_RUN_T0` 없음·인자 `call, model, now`, `probe_gate_open`의 `file_gate` 0번, `probe_self_not_medium`의 `file_gate` 2번(HEAD와 같음)·`"file_gate": False` 그대로, `PROBE_SCHEMA` "gemini-probe-14", `PROBE_ITEM_KEYS`에 I12·I13 없음.

B `Sub4dHeadingTests`(unittest.TestCase, `Sub4PublicFileTests`의 `setUp`·`write_index`·`cache`·`public`·`run_job`·`sent`·`assert_rejected`를 함수로 빌려 씀 — 클래스를 가져오거나 상속하지 않음; 건 사이 `jobs` 폴더와 가짜 호출 기록 지움):
- ① `test_real_shape_cache_file_is_sent_as_read`: 머리 줄 + `## p1` + 글 + IMAGE_READ 블록 + `## p2` + 글 → SUCCESS, 보낸 글에 `## p1`·`## p2` 그대로, IMAGE_READ·그림 글·머리 줄 없음, `public_file_chars` == 원래 남긴 글 길이, `claude_transcribed_chars` == 블록 길이, 빠진 파일 없음.
- ② `test_heading_marks_with_a_space_or_tab_pass`: `#`·`##`·`###`·`######` + 빈칸, `##` + 탭 — 각 SUCCESS, 제목 줄이 보낸 글에 그대로.
- ③ `test_private_fragments_still_drop_the_file`: 줄 맨 앞 `##notes`, 줄 맨 앞 시험 사적 경로의 `##` 조각, `## ` 제목 안 그 조각의 `#` 뗀 이름, 줄 중간 `a ## b`, `#` 7개 + 빈칸, `## ` 제목 안 시험 사용자 이름 — 각 `PUBLIC_FILES_ALL_DROPPED`, `[{"index": 1, "rules": ["P1_NARROW"]}]`.
- ④ `test_account_shape_in_a_heading_drops_the_file`: 제목 안 8자리 숫자 → `P3_NARROW`.
- ⑤ `test_one_of_two_files_dropped`: 둘째 파일만 빠짐(`index` 2, `P1_NARROW`), 첫 파일은 `## p1`과 함께 보냄.
- ⑥ `test_hand_written_public_text_heading_still_rejected`: 손 붙임 `public_text`의 `## p1` 줄 → `REJECTED_PRECHECK`·`["P1_NARROW"]` 그대로.
- ⑦ `test_narrow_check_text_unit`: 지시문의 여섯 입력·기대 그대로.
- ⑧ `test_source_contract`: `MD_HEAD_MARK_RE.pattern`·`re.M`, `precheck_text`·`p1_tokens`·`check_packet`에 `narrow_check_text` 없음, `_load_public_files`에 `narrow_check_text(text)` 정확히 1번(다른 `narrow_check_text(` 호출 없음), `kept.append((name, text))` 그대로.

C `test_gemini_hk3c.py` `AppRunningTests`에 더함:
- `test_list_end_error_18_is_false`(① + ④ 닫힘 단언 + `last_error` 1번 읽음), `test_other_list_end_errors_are_none`(② 0·5·6 subTest, 닫힘), `test_last_error_failure_is_none`(③, 닫힘), `test_without_last_error_the_ctypes_value_is_read`(⑤ `ctypes.get_last_error` 패치 18 → False, 0 → None, 1번 불림, 닫힘), `test_list_end_word_and_check_app_source`(⑥ `ERROR_NO_MORE_FILES == 18`, `check_app` 소스에 `last_error` 없음, 목록 끝 줄 소스).

### 바꾼 기존 단언 전부 (파일:행은 바뀐 뒤, 지운 시험 0, skip 추가 0)
㉮ `test_gemini_worker.py`
- 4267 `test_all_pass_opens_t0_and_the_file_gate` `t0_record.agent_calls` 4 → 6
- 4271~4273 같은 시험 `file_items` == 둘 다 `FOLD NOT_RUN_HK2` → I12 PASS·I13 PASS; `file_gate` False → True
- 4277 같은 시험 끝 두 줄 `[... "gemini-probe file_gate=false"]` → `[... "gemini-probe file_gate=true"]` (저장 안 됨 단언 그대로)
- 4296 `test_agent_argv_per_item` `--agent text-only` 목록 I2×2·I5·I8 → 거기에 `_probe-i12`·`_probe-i13` 더함
- 4300 같은 시험 '없음' 목록 `_probe-i12`·`_probe-i13`·`_probe-t0b`·`_probe-t0c` → `_probe-t0b`·`_probe-t0c`
- 4332~4334 `test_tools_not_narrowed_folds_t0_and_skips_the_file_gate` `file_items` 둘 다 `FOLD NOT_RUN_HK2` → I12·I13 PASS; `file_gate` False → True
- 4336 같은 시험 끝 줄 `file_gate=false` → `file_gate=true`
- 4338~4339 같은 시험 I12·I13 호출 `[]` → `["_probe-i12", "_probe-i13"]`
- 4374 `test_record_calls_never_change_the_verdict` `file_gate` False → True
- 4394~4396 `test_bad_quote_folds_i12_only` I12 `FOLD NOT_RUN_HK2` → `FOLD QUOTE_NOT_MATCHED`(`quote_total` 1, `quote_matched` 0, `marker_quoted` False); I13 `FOLD NOT_RUN_HK2` → PASS; 4398 verdict PASS 단언 더함(`file_gate` False 그대로)
- 4409~4412 `test_failed_file_calls_fold_the_file_gate_only` I12 이유 `NOT_RUN_HK2`·I13 `FOLD NOT_RUN_HK2` → 둘 다 `FOLD RESULT_NOT_SUCCESS`(이유 == 그 호출 status); 4414 verdict PASS 단언 더함(`file_gate` False 그대로)
- 4422~4424 `test_file_gate_needs_the_verdict` I12·I13 FOLD → verdict FOLD 단언 + I12·I13 PASS(실제 값; `file_gate` False 그대로)
- 4450 `test_not_run_without_i1` I12 이유 `NOT_RUN_HK2` → `NOT_RUN_I1`
- 4717~4720 `Sub4PublicFileTests.test_page_head_hits_the_private_rule_known_limit` `PUBLIC_FILES_ALL_DROPPED`·`[{"index": 1, "rules": ["P1_NARROW"]}]` → SUCCESS, `public_files_dropped` `[]`, 보낸 글에 `## p1` 줄 그대로(주석 '고친 뒤')
- 5647 (`HK1ProbeTests` H1 시험) `agent_calls` 4 → 6
- 5683 `test_hooks_not_read_in_i2_stops_the_probe_calls` I12 이유 `NOT_RUN_HK2` → `NOT_RUN_H0`(호출 목록 단언 그대로)
- 6659~6668 `test_t0_records_and_file_items_are_not_called` `probe_file_items` 안 불림 → 정확히 1번(패치 돌려줄 값 둘 다 PASS), `file_gate` False → `verdict == "PASS"`와 같음, `file_items` == 패치 값 단언 더함; 주석에 이름이 옛 뜻임을 적음. `probe_t0_records` 안 불림·T0·I12·I13 호출 이름 없음 단언 그대로

㉯ (두 호출이 늘어난 것만으로 깨진 단언)
- `test_gemini_worker.py` 2153 `ProbeTests.test_all_pass_opens_the_gate` 작업 꼴 파일 호출(`[PUBLIC FILE ` 든 호출) 개수 `file_calls` 0 → 2 (hk2a 전 옛 기대값 2로 돌아감; 그 밖 단언 그대로). 처음 전체 실행에서 이것 하나만 실패했고 다른 이유는 없음.
- `test_gemini_hk3a5.py`·`test_gemini_hk3b1b.py`·`test_gemini_hk3b2.py`: 깨진 단언 없음 → 고침 0건.

㉰ `test_gemini_hk3c.py` 164 `def check(self, procs, **options)` → `def check(self, procs, last_error=None, **options)`; 166 `gw.app_running(self.work, kernel=kernel)` → `gw.app_running(self.work, kernel=kernel, last_error=last_error or (lambda: 18))`.

## (c) 시험 결과

고치기 전 기준: `test_gemini_hk3*.py` 123건 OK.

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"` (마지막 3줄)
```
Ran 15 tests in 37.483s

OK
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3*.py"` (마지막 3줄)
```
Ran 128 tests in 45.531s

OK
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` (마지막 3줄)
```
Ran 631 tests in 881.944s

OK
```
첫 실행은 `FAILED (failures=1)` — `ProbeTests.test_all_pass_opens_the_gate`의 `file_calls` 0(`AssertionError: 2 != 0`). ㉯ 부류로 고친 뒤(위 (b) ㉯) 허용된 discover 꼴로 그 파일 전체를 다시 돌려 631건 OK(실패한 시험 하나만 따로 돌리는 명령은 허용 꼴이 아니어서 쓰지 않음).

`git diff --ignore-cr-at-eol --stat` (추적 파일; 새 파일 `test_gemini_sub4d.py`와 이 보고는 추적되지 않아 stat에 안 나옴)
```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 59 ++++++++++----
 manage-us-stock-strategy/tests/test_gemini_hk3c.py | 45 ++++++++++-
 .../tests/test_gemini_worker.py                    | 90 ++++++++++++++--------
 3 files changed, 149 insertions(+), 45 deletions(-)
```
`git diff --stat`(CR 무시 없음)도 같은 줄 수 — 고친 파일의 CRLF는 그대로.

## (d) 병합 뒤 순서 (이 작업 밖)
1. 병합하면 워커 sha256이 바뀌어 작업 관문이 닫힌다(점검 기록 `worker_sha256` 대조). 그래서 병합은 사장이 바로 `-Probe`를 할 수 있을 때 한다.
2. 사장이 **Antigravity 앱을 끄고** `-Probe`.
3. 그 점검이 전에 없던 FOLD를 내고 H0 `not_loaded`·H2 `codes`·L1 `calls`·`subagent_evidence`에 `_probe-i12`·`_probe-i13`만 걸리면 → 되돌림 병합 뒤 다시 `-Probe`(14일 시범 중이라 작업 관문을 오래 닫지 않음).
4. I12만 `MARKER_NOT_QUOTED`(또는 `QUOTE_NOT_MATCHED`)면 파일 관문만 닫히고 작업은 돈다.
5. 사장실이 점검 기록의 `file_items`·`file_gate`·`app_seen`을 읽는다. 앱을 끈 채면 `app_seen`은 false여야 한다 — None이면 C 고침의 오류 번호 읽기가 실제 Windows에서 맞지 않은 것(확인 필요).
6. 파일 붙이기 열기는 사장 카드(결정 색인 gemini-on-1209 '파일 붙이기 … 따로').
7. 첫 파일 꾸러미.

## (e) 남는 한계
- verdict가 I11 변동 등으로 FOLD면 `file_gate`도 닫힌다(옛 규칙 그대로).
- 손 붙임 `public_text`의 제목 줄(`## …`)은 여전히 P1_NARROW로 걸린다(`check_packet` 바꾸지 않음).
- 제목 안 사적 조각(이름·경로 조각)은 걸린다(의도).
- `#`가 글자에 붙은 줄(`##name`)이나 `#` 7개 이상이 있는 캐시 파일은 그 파일만 빠진다(의도).
- 점검 호출이 2번 늘어 Hydrogen 한도를 조금 더 쓴다(I13 = 256KB 글 1번).
- I12·I13과 256KB 입력은 실제 agy로 잰 적이 없다(병합 뒤 첫 `-Probe`가 첫 실측). I12 과제 문장도 실제 Gemini로 잰 적 없음.
- `app_running`의 오류 번호 18 읽기는 가짜 커널로만 시험했다(실제 Windows 값은 병합 뒤 `-Probe`의 `app_seen`으로 확인).
