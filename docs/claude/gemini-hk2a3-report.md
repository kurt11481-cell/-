# gemini-hk2a3 Builder 보고 — 작업 폴더 훅 자리 매 실행 보통 표시 빼기 + 보통 창 시험

- 지시문: `docs/claude/gemini-hk2a3-builder-prompt.md` (기준 커밋 `dbb6c7e`, 작업 트리 HEAD `339215d`)
- 바꾼 파일: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, 이 보고서. 그 밖 0.
- 권한 표지 4종 줄 변경 없음. agy·실제 점검·워커·`--setup-low`·`--undo-low`는 돌리지 않았다(시험은 임시 폴더·가짜, 실측 ⑤만 실제 Windows 함수).
- 점검은 여전히 PASS될 수 없다(H3·L1H·L2 `NOT_BUILT` 그대로, `PROBE_SCHEMA` = `gemini-probe-6` 그대로). 켜기 파일·큐·ps1·job-rules는 건드리지 않았다.

## 고침 1 (fix-1, Judge min_fixes 4건)

1. 시험 추가 `HK2ASetupLowTests.test_refused_take_back_is_counted_on_the_result_line`: HOME·JOBS·TMP 표시 뒤 CONFIG에서 `set_label` 실패, 되돌리기 `remove_label`이 HOME·TMP에서 거부 → 끝줄 `gemini-setup-low FAIL SET_FAILED place=CONFIG undo_left=2`(끝이 ` undo_left=2`), 로그 끝도 `_undo_left=2`, 거부된 두 곳 표시 남음·JOBS만 지워짐, 모두 거부면 `undo_left=3`. 대상 행 `gemini_worker.py` 4033~4034(고침 전 4031~4032).
2. `test_job_place_labels_are_set_and_checked`에 지웠던 단언 `get_label(job/GEMINI.md) == (RID_LOW, 1, ACE_INHERITED)`를 되살림(지운 단언 0).
3. 모듈 머리 주석(`gemini_worker.py` 233~237행): 명시 보통 표시는 전용 홈 config 자리에만 있고, 작업 폴더 `.agents`는 상속 Low 그대로이며 매 실행 전후 바이트·목록·링크 대조로 지킨다고 고침. 코드 변경 0.
4. 연결표 ③·⑤를 원문 행(`gemini-sub-merge-review-2026-12-03.md:217`, `gemini-job-rules.md:83`·`:88`·`:89`) 또는 '끊김(메울 변경)'으로 다시 씀.

**행 번호 주의:** 아래 (a)~(e)와 연결표의 `gemini_worker.py` 행 번호는 고침 전 기준이다. 고침 3에서 머리 주석이 2줄 늘어 236행 뒤는 모두 +2다(지금 행: `check_rule_files` 정의 2213, `run_once` 정의 2857, `run_setup_low` 정의 3999, `undo_left` 줄 4034).

## (a) 바뀐 함수·행 (작업 트리 기준 행), 실측 ⑤ 값

| 요구 | 함수(행) | 바뀐 것 |
|---|---|---|
| 1 | `write_hook_files`(1863~) | `cfg.sec.set_label` 두 줄과 주석 삭제. 주석은 '표시를 걸지 않는 이유'로 바꿈 |
| 1 | `job_hooks_place_fault`(2073~)·`_job_place_shape_fault`(2054~)·`_job_hooks_place_ok`(2088~) | `label_ok` 조건 삭제. 링크 거부·`os.listdir == ["hooks.json"]`·바이트 대조는 그대로이고, 어느 갈래에서 걸렸는지 낱말(`LINK`·`LIST`·`BYTES`)을 돌려준다. `_job_hooks_place_ok`는 그 위의 얇은 감싸개로 남김(지시문이 이름으로 부름) |
| 1 | `check_hooks_after`(1998~) | `job_label` 갈래 삭제. `config_label`(2028행)은 그대로. **추가:** 작업 폴더 `.agents`가 링크이거나 목록이 `hooks.json` 하나가 아니면 `job` 변경으로 본다(2015행) — 아래 '지시문과 다르게/더 한 것' 1 |
| 2 | `run_setup_low` 안 `undo_done`(4029~4033) | 되돌리기 `remove_label` 반환을 버리던 줄을 셈으로 바꿈. 되돌리기 실패가 있으면 결과 줄 끝에 ` undo_left=n`(없으면 줄 그대로) |
| 3 | `SandboxError`(430~) | 새 칸 `detail`(기본 None) |
| 3 | `check_rule_files`(2224행) | JOB_DIR `.agents` 실패 때 `SandboxError("RULE_FILE_FOUND", place, detail=<갈래>)` |
| 3 | `base_meta`(998행)·`process_job`(2776행) | meta `rule_detail` 기본 null, 샌드박스 실패 때 갈래 낱말 |
| 3 | `run_probe` I1(3210행)·I7(3321~3322행) | I7은 늘 `rule_detail`(통과 때 null). I1은 갈래 낱말이 있을 때만 `rule_place`·`rule_detail`을 붙임(없으면 예전 모양 그대로) |
| 4 | `WinSec.__init__`(562~564행)·`WinSec.self_integrity`(699~) | kernel32 `GetCurrentProcess` 의사 핸들로 `process_integrity`를 읽음(닫을 필요 없음) |
| 4 | `SELF_NOT_MEDIUM`(1790행)·`self_not_medium`(1793~) | 표시 층이 없으면(다른 OS) False → 기존 `LOW_UNSUPPORTED` 길이 먼저. 그 밖에는 값이 정수 0x2000이 아니면(높음·Low·None·읽기 예외·bool·문자열) True |
| 4 | `run_once`(2862행) | STOP 파일 다음, 켜기 파일 읽기 전에 확인. 로그 `SELF_NOT_MEDIUM` 한 줄, 반환 0(다른 닫힘 상태와 같음), 걸쇠 없음 |
| 4 | `PROBE_ITEM_KEYS`(3075행)·`probe_self_not_medium`(3079~)·`run_probe`(3129행) | STOP 파일 다음 확인. agy 0·샌드박스 폴더 0·훅·설정 파일 0. 점검 기록(전체 기록과 같은 키, 모든 항목 `FOLD SELF_NOT_MEDIUM`, `low_labels`는 읽기만)과 로그 `PROBE_SELF_NOT_MEDIUM`만 씀, 반환 3 |
| 4 | `run_login`(3930행) | STOP 파일 다음 확인. 로그 `LOGIN_SELF_NOT_MEDIUM`, 화면 `gemini-login FAIL SELF_NOT_MEDIUM`, 반환 3, 프로세스 0 |
| 4 | `run_setup_low`·`run_undo_low` | 자기 토큰 확인 없음(관리자 창이어야 하므로) |

**실측 ⑤** (`HK2A3RealMeasureTests`, 2026-12-04 이 Builder 창, 판정 없이 기록, 두 폴더 모두 시스템 드라이브 루트에 만들고 끝에 지움, 표시는 걸지 않음):

| 항목 | 값 |
|---|---|
| `os.mkdir` 기본으로 만든 폴더의 `can_relabel` | **False** |
| `tempfile.mkdtemp` 폴더의 `can_relabel` | **True** |
| 시험을 돈 창의 자기 무결성 | **0x2000** (보통) |

→ 지시문 15행 '확인 필요'가 풀림: 같은 보통 창이라도 `mkdtemp` 폴더(소유자 전용 권한)에서는 표시를 바꿀 수 있고, 드라이브 루트 상속 권한으로 만든 폴더(운영 폴더와 같은 방식)에서는 못 바꾼다. hk2a 실측 시험이 `mkdtemp` 폴더에서 돌아 이번 실패를 못 잡은 이유와 맞는다.

### 지시문과 다르게/더 한 것 (Judge가 볼 곳)

1. **실행 뒤 확인에 작업 폴더 목록·링크 대조 추가.** 지시문 시험 2는 '바이트 1개 다름·파일 추가·`.agents` 링크는 여전히 `RULE_FILE_FOUND`(갈래 낱말)·`HOOKS_CHANGED`'를 요구한다. 고치기 전 `check_hooks_after`는 바이트만 보았으므로(파일 추가·`.agents` 링크는 `job_label`로만 잡히던 자리) 표시 확인을 빼면 이 둘이 실행 뒤에 빠진다. 그래서 실행 뒤 확인이 실행 전 확인과 같은 목록·링크 조건(`_job_place_shape_fault`)을 함께 쓰게 했다. 다시 쓴 형식 허용(`reformatted`)은 그대로. 영향: agy가 실행 중 `.agents`에 다른 파일을 만들면 `HOOKS_CHANGED` → `STOP_HOOK` 걸쇠(닫히는 쪽). 그런 동작이 있는지는 실측이 없다 — 점검 H4(같은 함수)가 먼저 FOLD로 보여 준다.
2. 설정 되돌리기(`undo_done`)의 반환 버림 줄을 셈으로 바꿨다(요구 2·Judge 3 '반환을 버리는 줄 0'을 모듈 전체로 맞춤). 성공 길 출력은 그대로.
3. 점검이 보통이 아닐 때 '아무것도 쓰지 않음'은 샌드박스·훅·설정·agy 기준이다. 점검 기록 2개(시각 파일·`LATEST.json`)와 로그 한 줄은 쓴다 — 연결표 ①행이 사장실이 `probe/LATEST.json`을 읽는다고 적었고, 판정 FOLD라 관문은 닫힌 채다.

## (b) 시험

**'보통 창' 기본 가짜가 고치기 전 코드에서 실패함 — 확인함.** 시험 쪽만 먼저 바꾸고(가짜 기본 거부, 벤치 설정 표시는 `put`, 설정·되돌리기 시험만 관리자) 워커는 손대지 않은 채 돌린 결과: `Ran 363 tests`, `FAILED (failures=184, errors=51)`. 실패 원인 = `check_rule_files`의 JOB_DIR `.agents` 갈래에서 `RULE_FILE_FOUND`(실측 I1 `FOLD RULE_FILE_FOUND`·I7 `rule_place JOB_DIR`와 같은 자리). 워커를 고친 뒤 381개 전부 통과.

새 시험 19개(고침 1에서 `HK2ASetupLowTests.test_refused_take_back_is_counted_on_the_result_line` 1개 더함, 위 '고침 1' 1. 지운 시험 0, skip 추가 0 — `git diff -U0`에서 `-  def test_` 줄 0):

- `HK2ALabelCheckTests.test_job_place_faults_keep_their_branch_word`: 바이트 1개 다름 → `BYTES`, 파일 추가·파일 삭제 → `LIST`, `.agents` 링크 → `LINK`. 넷 다 `RULE_FILE_FOUND`·`JOB_DIR`·갈래 낱말, 실행 뒤 `HOOKS_CHANGED ["job"]`. 링크 대상 폴더는 그대로.
- `HK2ALabelCheckTests.test_job_place_fault_in_a_run_and_in_the_probe`: 운영 실행 meta `FAIL_SANDBOX`·`rule_place JOB_DIR`·`rule_detail BYTES`, agy 0, 걸쇠 없음. 점검 I1 `{FOLD, RULE_FILE_FOUND, JOB_DIR, BYTES}`, I7 같은 낱말.
- `HK2ALabelCheckTests.test_job_place_label_change_during_a_run_is_not_judged`: 실행 중 작업 폴더 표시만 바뀌면 `SUCCESS`.
- `HK2A3SelfTokenTests`(7): 운영 0x3000·None·0x1000·0x4000·True·"0x2000" → 로그 `SELF_NOT_MEDIUM` 하나, 작업 폴더·표시·상태·jobs 변화 0, 켜기 파일 안 읽음, agy 0, 패킷 남음. 그 뒤 0x2000이면 `SUCCESS` / 읽기 예외도 닫힘 / 0x2000 운영은 예전과 같고 자기 읽기 1번 / 점검 0x3000·None(`main(["--probe"])`) → 반환 3, 기록 키 = 전체 점검 기록 키, 모든 항목 `FOLD SELF_NOT_MEDIUM`, 새 산출은 `logs`·`probe`뿐, 관문 닫힘 / 로그인 0x3000·None → 반환 3, 프로세스 0 / 설정·되돌리기는 0x3000에서도 0, 자기 읽기 0 / 표시 층 없음 → `LOW_UNSUPPORTED` 길(운영 `PROBE_REQUIRED`, 점검 I1 `LOW_UNSUPPORTED`)이 먼저.
- `HK2A3MediumWindowTests`(3): 가짜 기본이 거부(False)·`can_relabel` False·시도 기록 / 보통 창에서 운영 `SUCCESS`·점검 FOLD는 `NOT_BUILT` 3개뿐(I1·I7 PASS, `low_labels` 5곳 OK), 표시 변경 시도 0 / 고치기 전 길(작업 폴더 표시 걸기)이 이 창에서 거부됨을 보임.
- `HK2A3SourceContractTests`(4): `cfg.sec.set_label(`·`cfg.sec.remove_label(`가 있는 최상위 함수 = {`run_setup_low`, `run_undo_low`}, 그 밖 0 / 모듈 전체에서 `cfg.sec.*` 호출을 문장으로 버리는 줄 0(AST) / 작업 폴더 함수들에 `label_ok(`·`cfg.sec.` 없음, `check_hooks_after`의 `label_ok(`는 config 하나, `job_label` 0, `check_low_labels`·`low_label_state` 그대로 / `Popen(` 2개, `HOOK_SCRIPT_SHA256`·`SETTINGS_SHA256`·`DENY_RULES`·`AGENT_BYTES`·`PROBE_SCHEMA` 고정값 그대로 / 자기 확인이 켜기 파일·`prepare_sandbox` 앞, 설정·되돌리기에는 없음.
- `HK2A3RealMeasureTests.test_real_5_relabel_right_by_folder_kind_and_own_level`: 실측 ⑤(위 값).

**가짜 바꿈:** `FakeSec(admin=False)` 기본 — `set_label`·`remove_label`은 False를 돌려주고 `refused`에 기록, `can_relabel` False, 새 `put()`(벤치가 예전 관리자 설정 결과를 놓는 것, 워커 호출 아님), 새 `self_integrity()`(기본 0x2000, `self_rid`로 주입).

**바꾼 기존 시험 '옛 기대 → 새 기대':**

| 시험 | 옛 기대 | 새 기대 |
|---|---|---|
| `Bench.__init__` | 설정 표시를 `sec.set_label`로 걺 | `sec.put`(보통 창 가짜는 거부하므로) |
| `CommandAndSandboxTests.test_cmd_wrapper_is_fail_sandbox`(1016행) | `bench.sec.set_label(path, LOW_FILE)` | `bench.sec.put(...)` |
| `CommandAndSandboxTests.test_work_root_under_repository_fails`(1141행) | `self.b.sec.set_label(...)` | `self.b.sec.put(...)` |
| `HK2ALabelCheckTests.test_gate_needs_the_record_and_the_current_labels` | `set_label(jobs, LOW_DIR)`로 되살림 | `put(...)` |
| `HK1CheckHooksAfterTests.test_changes` "job removed" | `["job", "job_label"]` | `["job"]` |
| `HK2ALabelCheckTests.test_job_place_labels_are_set_and_checked`(이름 유지) | `.agents`·`hooks.json`에 명시 보통 표시가 걸림, 표시를 지우거나 Low로 바꾸면 `RULE_FILE_FOUND`·`["job_label"]` | 표시 걸기 시도 0, `.agents`·`hooks.json`은 상속 Low만, `GEMINI.md` 상속 Low 단언은 그대로 둠(고침 1에서 되살림), `check_rule_files` 통과·`check_hooks_after` OK, 명시 표시(Low·보통)를 놓아도 판정 안 함. config 표시 삭제 → `["config_label"]`는 그대로 |
| `HK2ALabelCheckTests.test_labels_changed_during_a_run_latch` | 경우 "job place": 실행 중 `.agents` 표시 Low → `HOOKS_CHANGED ["job_label"]`·`STOP_HOOK` | 경우 "job place bytes"(실행 중 `hooks.json` 바이트 변경)·"job place entry"(실행 중 파일 추가) → `HOOKS_CHANGED ["job"]`·`STOP_HOOK`. "config" 경우 그대로 |
| `HK2ASetupLowTests.setUp` | (가짜 기본이 늘 성공) | `self.b.sec.admin = True`(관리자 창) |
| `HK2ASetupLowTests.test_undo_removes_the_explicit_labels` | 실행 뒤 새 작업 `.agents`에 표시 있음, `unlabelled=8` | 표시 없음(`assertNotIn`), `unlabelled=6`(대상 5 + 예전 `.agents` 1) |

## (c) 시험 마지막 3줄, diff 통계

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"`:

```
Ran 382 tests in 294.109s

OK
```

(고침 1 뒤 다시 돈 값. 고침 전은 `Ran 381 tests in 293.206s` OK.) 고침 1 뒤 `test_language_contract.py` 2개 OK.

(실측 ⑤ 줄 `measure5 os_mkdir=False mkdtemp=True self=0x2000`은 표준 오류로 한 줄 나옴.) 함께 돈 것: `test_language_contract.py` 2개 OK(스크립트 ASCII 계약), `test_v2_5_beginner_renderer.py` 43개 OK, `validate_schema_contracts.py` PASS.

`git diff --ignore-cr-at-eol --stat` (보고서는 새 파일이라 빠짐):

```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 190 ++++++--
 .../tests/test_gemini_worker.py                    | 493 +++++++++++++++++++--
 2 files changed, 622 insertions(+), 61 deletions(-)
```

(`--ignore-cr-at-eol` 없이도 같은 수 — 고친 두 파일의 CRLF 유지.)

## (d) 사장 손 순서 (이 작업 밖, 병합 뒤)

1. `-SetupLow`는 **다시 하지 않는다**(표시 5곳 그대로 — 이 작업은 그 5곳을 바꾸지 않음).
2. **보통** PowerShell(관리자 아님)에서 `-Probe` 1번. 관리자 창에서 돌리면 이번부터 모든 항목 `FOLD SELF_NOT_MEDIUM`, agy 0으로 닫힌다 → 보통 창에서 다시.
3. 판정은 FOLD가 정상(H3·L1H·L2 `NOT_BUILT`). 볼 것: I1 PASS(작업 폴더 갈래 낱말 없음), I2·L1이 Low로 agy가 모델에 닿는지, `low_labels` 5곳 OK(config 보통 그대로), H4(실행 뒤 작업 폴더 목록·링크 확인이 새로 들어감 — agy가 `.agents`에 무엇을 쓰면 여기서 FOLD).

## (e) 남는 한계

- 작업 폴더 훅 자리(`.agents`)는 상속 Low라 Low 자식이 바꿀 수 있다. 바꾸면 실행 뒤 바이트·목록·링크 대조(`check_hooks_after` → `HOOKS_CHANGED` → 걸쇠)로, 다음 실행 전에는 새 작업 폴더와 `check_rule_files`로 잡힌다. **실행 중 옮겼다가 끝나기 전에 되돌려 놓으면 못 잡는다** — 그 사이 거부는 전용 홈 config 훅(보통 표시, 매 실행 바이트 대조)이 같은 거부를 함께 한다(교차 검토 L7 원문으로 돌아감).
- Low 프로세스가 보통 프로세스(워커·훅)를 끝낼 수 있는지는 아직 실측 없음(hk2b·C9).
- 자기 토큰 확인은 워커 프로세스의 무결성만 본다. UAC를 끈 PC의 관리자 계정처럼 모든 창이 높음이면 워커는 늘 닫힌다(의도대로 닫힘 쪽, 그때는 사장실 판독으로 보임).
- 실행 뒤 목록 대조를 새로 넣었으므로(위 '더 한 것' 1) agy가 실행 중 `.agents`에 파일을 만든다면 매 실행이 걸쇠로 닫힌다. 첫 `-Probe`의 H4가 먼저 보여 준다.

## 연결표 (지시문 61~69행, 이 작업 결과로 다시 확인)

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 로그 `SELF_NOT_MEDIUM`·`PROBE_SELF_NOT_MEDIUM`·`LOGIN_SELF_NOT_MEDIUM`, 점검 항목 `FOLD SELF_NOT_MEDIUM` | 워커 `run_once`(gemini_worker.py 2862행)·`probe_self_not_medium`(3079행, `run_probe` 3129행)·`run_login`(3930행) | 점검 쪽: `docs/claude/gemini-sub-merge-review-2026-12-03.md:217`(사장실이 `workspace/outputs/gemini/probe/LATEST.json`을 4절 C1~C5로 읽음 — 모든 항목 `FOLD SELF_NOT_MEDIUM`이 여기 보임). 운영 로그 `SELF_NOT_MEDIUM`·로그인 화면 줄: **끊김(메울 변경)** — `docs/claude/gemini-job-rules.md:89`(낮은 무결성 표시 줄)의 낱말 목록에 `SELF_NOT_MEDIUM`이 없음 | 그 실행 0 쓰기(샌드박스·agy 기준)로 닫힘 → 사장에게 '보통 창에서 다시' | 점검: 사장실(:217 판독). 운영: `gemini-job-rules.md:89`에 낱말이 없어 지금은 아무도 모름 | **끊김** — 메울 변경: 병합 뒤 `gemini-job-rules.md:89` 옆에 `SELF_NOT_MEDIUM` → 사장실 🟠(할 일: 관리자 아닌 보통 PowerShell에서 다시) 한 줄을 더함(docs/claude 문서 변경, 이 작업 allowed_paths 밖, 사장실 몫) |
| meta·점검 `rule_detail` | 워커 `check_rule_files`(2224행) → meta(2776행)·I1(3210행)·I7(3321행) | 점검 쪽: `docs/claude/gemini-sub-merge-review-2026-12-03.md:217`(I1·I7이 든 `probe/LATEST.json` 판독). meta 쪽: **끊김(메울 변경)** — `docs/claude/gemini-job-rules.md:88`은 `rule_place` `CONFIG_AGENTS`만 읽고 `JOB_DIR`·`rule_detail`은 안 읽음 | 없음(진단 보조, 판정 불변) | 점검: 사장실(:217). meta: `FAIL_SANDBOX` 자체는 운영 로그에 남지만 `rule_detail`을 읽는 줄 없음 | 점검 연결 · meta 끊김 — 메울 변경: `gemini-job-rules.md:88` 옆에 `rule_place JOB_DIR`·`rule_detail`(`LINK`·`LIST`·`BYTES`) 한 줄(문서, 이 작업 범위 밖, 사장실 몫) |
| `HOOKS_CHANGED` `job_label` 갈래 삭제 / `job` 갈래에 목록·링크 추가 | — | `check_hooks_after`(1998~2032행) | 작업 폴더 훅은 바이트·목록·링크 대조만 | `docs/claude/gemini-job-rules.md:83`(`STOP_HOOK` 줄, `HOOKS_CHANGED` 포함) 그대로 · `:89` 끝 문장('표시가 실행 뒤 바뀐 것은 `HOOKS_CHANGED`')은 이제 config 자리 표시만 해당 | 연결 |
