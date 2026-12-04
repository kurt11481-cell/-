# gemini-hk2a 보고 — Low 무결성 실행 + 다섯째 점검 고침 3개 (작업 id gemini-hk2a2, gemini-hk2a 다시 돌림)

- 지시문: `docs/claude/gemini-hk2a2-builder-prompt.md`. 바꾼 파일 4개: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, `manage-us-stock-strategy/scripts/run_gemini_worker.ps1`, 이 보고서.
- 이 세션은 agy·실제 점검·워커·`--setup-low`·`--undo-low`를 실행하지 않았다. 실제 Windows API는 시험 안 임시 폴더(시스템 드라이브 루트의 `gwlabel-*`, 끝에 폴더째 지움)에서만 불렀다. 키움 도구·키·토큰·비밀 파일은 열지 않았다. 권한 표지 4종 줄 변경 없음.
- 앞 실행(gemini-hk2a FAIL)의 diff는 worktree 밖이라 읽지 못해(권한 거부) 처음부터 새로 짰다. 이 세션은 임의 스크립트 실행이 막혀 있어, 실측값은 시험 파일 안에서 재고 임시로 일부러 실패시킨 단언 메시지로 읽은 뒤 그 단언을 지웠다(아래 (a) 실측).

## (a) 바꾼 것

### 5-0 A 훅 프로그램 `append()` (gemini_worker.py 293~306행, `HOOK_SCRIPT_BYTES` 273행~)

옛(1부):
```
    if not os.path.isdir(logs):
        os.mkdir(logs)
    with open(...)
```
새:
```
    if not os.path.isdir(logs):
        try:
            os.mkdir(logs)
        except OSError:
            pass
    if not folder_ok(logs):
        return
    with open(...)
```
- `folder_ok`(훅 프로그램 안 기존 함수)로 `.hooklog`가 절대 경로·링크 아님·폴더·정션 아님을 **다시** 본 다음에만 쓴다. 다른 바이트는 그대로(`open(` 2개, 금지 낱말 없음 — 기존 단언 통과).
- 새 `HOOK_SCRIPT_SHA256` = `d838768225881fbc7ca92a08db5002ea21b006f894fc81cf48abca33ca3d155f`. 새 바이트에서 위 블록만 옛 블록으로 되돌린 재구성 바이트의 sha256 = `0d722a67b0ebf6f44219d6c4cccffe0a7f1d03b1cb3cd1659921d33bfd26c7b2`(1부 값과 같은지는 이 세션에서 git 원문으로 재계산하지 못함 — 확인 필요, 시험은 '이 블록만 다름'을 바이트로 단언).

### 새·바뀐 상수와 함수 (gemini_worker.py 행)

| 이름 | 행 | 내용 |
|---|---|---|
| `PROBE_SCHEMA` | 96 | `gemini-probe-6` |
| `LATCH_STATUSES`·`LOW_STOP` | 223·228 | `NOT_LOW` → `STOP_LOW` 추가 |
| `LOW_DIR_SDDL` 등 SDDL 4개, `RID_LOW`·`RID_MEDIUM`, ACE 플래그, `LOW_LABEL_CODES` | 230~250 | 아래 SDDL 표 |
| `WinSec` | 484 | ctypes만(advapi32·kernel32). `set_label`·`get_label`·`remove_label`·`can_relabel`·`process_integrity`. 하위 프로세스·권한 올림 없음. Windows 아니면 모두 None |
| `Config(sec=...)` | 695 | 기본 = 실제 `WinSec()`, 시험은 가짜 |
| `probe_gate_open` | 849 | 기존 조건 + 기록 `low_labels` 5자리 모두 OK + 지금 `check_low_labels` 통과 |
| `base_meta` `integrity` | 948~ | 기본 null |
| `meta_latch_reason` | 1143 | 맨 앞: 상태 `NOT_LOW` 또는 `integrity`가 숫자이고 Low 아님 → `STOP_LOW`(상태 무관) |
| `stop_reason_from_metas` | 1180 | `STOP_LOW`가 누설·다른 모든 사유보다 앞 |
| `integrity_state_of`·`config_dir`·`low_label_targets`·`label_matches`·`label_ok`·`_is_reparse`·`low_label_state`·`check_low_labels` | 1680~1772 | 표시 판정(자리 낱말만) |
| `write_hook_files` | 1830 | 작업 폴더 `.agents` = `S:(ML;OICI;NW;;;ME)`, `hooks.json` = `S:(ML;;NW;;;ME)` 명시 표시 |
| `hook_record`·`hook_reconcile` | 1907·1913 | `pre_order` 추가, `UNDER` = 읽힌 출처 중 **가장 많은** pre 수 < 단계 수, `OVER` = 어느 출처든 > 단계 수 |
| `check_hooks_after` | 1966 | `.agents`·`hooks.json`·config 표시가 그대로인지(`job_label`·`config_label` → `HOOKS_CHANGED`) |
| `_job_hooks_place_ok` | 2020 | JOB_DIR 예외 조건에 두 명시 보통 표시 |
| `prepare_sandbox` | 2199 (2219) | 아무것도 쓰기 전에 `check_low_labels` |
| `Outcome` | 2262 | 칸 `integrity`·`integrity_state` 추가(기본 None) |
| `_child_integrity`·`_collect_without_input`·`run_child(low=True)` | 2272~2320 | Popen 직후 `proc._handle`로 무결성 → Low 아니면 글 없이 |
| `classify` | 2501 (2518) | `START_FAILED` 다음 `NOT_LOW`·`INTEGRITY_UNKNOWN` |
| `process_job` | 2677 | meta `integrity`, 복사본: `STOP_LOW`면 `LOW_STOP`, `INTEGRITY_UNKNOWN`이면 `NOT_SENT`(글이 안 감) |
| `probe_env_dump` | 2983 | `run_child(..., low=False)`, I6 항목에 `integrity` 기록만 |
| `run_probe` | 3012 | 순서·NOT_RUN_LOW·I11 관문·T0 기록·파일 항목·L1·L1H/H3/L2·기록 칸 |
| `probe_hook_h0`·`probe_low_l1` | 3341·3356 | H0 `no_session`, L1 |
| `PROBE_H1_NOTE`·`PROBE_H1_NOTE_BYTES`·`PROBE_H1_PROMPT`·`_put_h1_note`·`probe_hook_h1` | 3307~3437 | H1 유도 바꿈(`PROBE_H1_TOOLS` 지움, 항목 칸 `tool` → `note`) |
| `_call_hook_code`·`judge_hooked_sub`·`_fold_reason`·`probe_tools(…, seen)` | 3574~3680 | I4 다시 정의(옛 `judge_tool_sub` 지움 — 쓰는 곳 0) |
| `OOT_L1_SUBS`·`probe_oot_tools(…, l1_ok)` | 3686·3689 | I11 다시 정의(에이전트 없음, s3~s5 L1 관문; `OOT_UNCLEAR_KINDS` 지움) |
| `run_login` | 3807 (3827) | Popen 뒤 `LOGIN_INTEGRITY state=… rid=…` 로그만(막지 않음) |
| `_label_children`·`_inherited_low`·`_label_say`·`run_setup_low`·`run_undo_low` | 3837~3982 | 사장 1번 설정·되돌리기 |
| `main` | 3984 | `--setup-low`·`--undo-low`(`--probe`·`--login`과 상호 배타) |

run_gemini_worker.ps1: `[switch]$SetupLow`·`[switch]$UndoLow`, 인자 2줄, 상호 배타 조건 1줄(스위치 둘 이상이면 exit 2), 머리 주석 2줄. ASCII.

### SDDL·Windows API와 출처

| 대상 | SDDL | 뜻 |
|---|---|---|
| home·jobs·tmp | `S:(ML;OICI;NW;;;LW)` | 필수 표시 ACE(ML), 파일·폴더 상속(OICI), 위로 쓰기 금지(NW), Low |
| 전용 홈 `.gemini\config` | `S:(ML;OICI;NW;;;ME)` | 같은 모양, Medium |
| `bin\agy.exe` | `S:(ML;;NW;;;LW)` | 파일 표시, Low |
| 작업 폴더 `.agents` / 그 `hooks.json` | `S:(ML;OICI;NW;;;ME)` / `S:(ML;;NW;;;ME)` | 매 실행 워커가 명시 |

- API: `ConvertStringSecurityDescriptorToSecurityDescriptorW`(SDDL_REVISION_1) → `GetSecurityDescriptorSacl` → `SetNamedSecurityInfoW(SE_FILE_OBJECT, LABEL_SECURITY_INFORMATION=0x10)`; 읽기 `GetNamedSecurityInfoW` → `GetAce`, `SYSTEM_MANDATORY_LABEL_ACE_TYPE=0x11`, SID 마지막 하위 권한 = RID; 지우기 = 빈 ACL(`InitializeAcl`, ACL_REVISION 2)을 같은 정보 종류로 씀; 권한 확인 = `CreateFileW(WRITE_OWNER|READ_CONTROL, OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT, 폴더는 FILE_FLAG_BACKUP_SEMANTICS)`를 열고 닫기만; 프로세스 = `OpenProcessToken(TOKEN_QUERY)` → `GetTokenInformation(TokenIntegrityLevel=25)`.
- 출처(문서 제목): MS 'Windows Integrity Mechanism Design', 'Mandatory Integrity Control', 'ACE Strings', 'SID Strings', 'SetNamedSecurityInfoW', 'GetNamedSecurityInfoW', 'SYSTEM_MANDATORY_LABEL_ACE', 'TOKEN_MANDATORY_LABEL', 'Automatic Propagation of Inheritable ACEs'. 이 세션에 웹 도구가 없어 문서 원문은 열지 못했다 — **확인 필요**. 지시문 허용대로 값은 아래 실측(걸고 다시 읽은 값)으로 대신 확인했다.
- 상속 전파 방법: 폴더에 `SetNamedSecurityInfoW`로 상속 표시를 걸면 이미 있는 하위 항목에도 전파됐다(실측 ①). 그래서 `--setup-low`는 대상 5개를 건 뒤 home·jobs·tmp 아래 항목을 다시 읽어 '상속된 Low'(RID 0x1000 + ACE 0x10)인 것은 세기만 하고, 아닌 것(예: 앞 실행이 명시 보통 표시를 건 `.agents`)에만 같은 표시(폴더 `LOW_DIR_SDDL`, 파일 `LOW_FILE_SDDL`)를 직접 건다. config 자리와 그 아래는 건너뛰고, 링크·정션·재분석 지점은 따라가지 않고 수만 센다.

### 실측 4개 (2026-12-04 회사 PC, `HK2ARealLabelTests`, 시스템 드라이브 루트 임시 폴더)

| # | 측정 | 값 |
|---|---|---|
| ① | 하위 파일·폴더를 먼저 만들고 폴더에 Low 상속 표시 | 폴더 `(0x1000, NW, 0x03)`. 이미 있던 파일 `(0x1000, NW, 0x10 상속)`, 하위 폴더 `(0x1000, NW, 0x13)`, 그 안 파일 `(0x1000, NW, 0x10)`, 뒤에 만든 파일 `(0x1000, NW, 0x10)`. 폴더 표시를 지우면 하위 상속 표시도 사라짐(None) |
| ② | `cmd.exe` 사본(System32)에 Low 파일 표시 → Popen(`/d /q /k`, 표준 입력 대기) → `process_integrity` | **0x1000**. 같은 사본 표시 없음 → 0x2000. 끝난 뒤에도 열린 핸들로 0x1000을 읽음 → ②가 통과해 구현을 계속함 |
| ③ | Low cmd가 `echo x>` 로 쓰기 | Low 표시 폴더: 종료 0·파일 생김. 보통 표시 폴더: 종료 1·파일 없음 |
| ④ | Low 폴더 안 '보통 표시 폴더'(+보통 표시 파일)에 Low cmd | 안에 새 파일 쓰기 종료 1(거부), 보통 파일 덮어쓰기 종료 1(거부, 바이트 그대로), **이름 바꾸기 종료 0·바뀜**, `rd /s /q` 종료 0이지만 폴더 남음(보통 파일을 못 지움) |

## (b) 시험

### 새 시험 (test_gemini_worker.py)

- 받침: `FakeSec`(537행, 라벨 사전·부모 상속 흉내·무결성 값 또는 (값, 끝날 때까지 기다림) 차례·`can_relabel` 거절·`on_integrity` 끼어들기), `sddl_label`(525), `label_bench_places`(609). Bench가 home·jobs·tmp·config 폴더를 만들고 설정 표시를 걸어 둔다. 가짜 agy에 `exit_at_start`(입력 읽기 전에 끝남), H1 분기를 `probe-note.txt` 문장으로, I11 기본값을 '거부, 도구 목록 그대로'로 바꿈(옛 기본: 시도 없음). (fix-1) 가짜 agy 제어 `hooks_off_calls`(작업 폴더 이름 = 호출 이름 목록, 그 호출에서만 훅을 안 돌림)를 더함 — 기존 제어·기본 동작은 그대로.
- `HK2AHookLogRaceTests`(5295): ⓐ 결정적 시험 — `python -I -c` 래퍼가 `.hooklog` 첫 `os.path.isdir`에서 폴더를 만들고 거짓을 돌림 → 새 코드 `mark-job.log` 1줄, **재구성한 1부 코드는 0줄**(경합 재현). 같은 래퍼가 파일을 만들면 기록 0·파일 바이트 그대로. ⓐ-2 두 출처 동시 30번 → 매번 두 표지(보조). ⓑ `.hooklog`가 미리 놓인 파일이거나 링크(`make_link`)면 종료 0·deny 출력·기록 0·대상 바이트 그대로. 바뀐 곳이 append 블록 하나뿐이고 sha256 고정값 둘.
- `HK2ALabelCheckTests`(5394): 표시 하나씩 빠짐 → `LOW_LABEL_MISSING`(HOME·JOBS·TMP)·`CONFIG_LABEL_MISSING`·`EXE_LABEL_MISSING`, 아무것도 안 씀; 틀린 표시 → `WRONG`; 폴더 없음 → MISSING; 층 없음 → `LOW_UNSUPPORTED`; 실제 `WinSec`가 비활성이면 5함수 None; `.agents`·`hooks.json` 명시 보통 표시가 빠지거나 Low로 바뀌면 `RULE_FILE_FOUND JOB_DIR`과 `job_label`, config 표시 빠짐 → `config_label`; 관문(기록 `low_labels` 빠짐·키 모자람·MISSING·여분 키·문자열, 지금 표시 빠짐, 층 없음 → 닫힘); 실행 중 표시가 바뀌면(`on_integrity`) `HOOKS_CHANGED`·`STOP_HOOK`; 실행 때 표시 빠짐 → `PROBE_REQUIRED`·agy 호출 0·무결성 읽기 0.
- `HK2AIntegrityRunTests`(5549): Low → 지금처럼 SUCCESS; 0x2000 → `NOT_LOW`·가짜 agy가 표준 입력을 받지 않음(calls 0)·`kill_tree` 1번·전체 걸쇠 `STOP_LOW`·result.md 없음·state.json 지워도 다음 실행이 `STOP_LOW`로 다시 걸림; None·이미 끝남 → `INTEGRITY_UNKNOWN`·kill 0·걸쇠 없음; None·살아 있음 → kill 1·`INTEGRITY_UNKNOWN`·걸쇠 없음·다음 건 SUCCESS; 워커 자신의 python(`low=False`)은 Medium이어도 죽이지 않고 I6에 값만; 로그인은 `LOGIN_INTEGRITY state=NOT_LOW rid=0x2000`을 남기고 계속.
- `HK2AClassifyLatchTests`(5634): `START_FAILED` 다음, TIMEOUT·AUTH보다 앞; meta 걸쇠(상태 무관, None·bool·문자열은 걸지 않음); `STOP_LOW`가 누설·TOOL_RAN·권한·훅보다 앞, 승인 전 meta는 셈 밖.
- `HK2ASetupLowTests`(5683): 대상·SDDL·순서(HOME·JOBS·TMP·CONFIG·EXE), 하위 상속 6·직접 1·링크 1, config 아래 Low 안 걸림, 링크 안 걸림, 결과·로그 줄에 경로·작업 이름·사용자 이름 없음, Popen 막힌 채 성공(agy 안 띄움), 점검·state·jobs·git 손대지 않음; `can_relabel` 하나라도 거짓 → `NEED_ADMIN n=`·변경 0; 대상 없음 → `FAIL MISSING place=TMP`; 층 없음 → `FAIL LOW_UNSUPPORTED`; 중간 실패 → `FAIL SET_FAILED place=CONFIG`·이번에 건 표시 되돌림; 되돌리기(권한 거절 시 변경 0, 명시 표시 8개 지움, 남은 하위 0); main 상호 배타; ps1 스위치.
- `HK2AProbeTests`(5831): 기본 점검 판정 FOLD(L1 PASS, `L1H`·H3·L2만 NOT_BUILT), 호출별 `integrity`, `low_labels`, I6 `integrity`; I2 하나 Low 아님 → 나머지 `NOT_RUN_LOW`·그 호출은 글 없이 죽음; I2 하나 못 잼 → `NOT_RUN_LOW`; H1 PASS 아님 → I11 `NOT_RUN_H1`·I11 호출 0; (fix-1) `test_h0_not_pass_at_the_i11_gate_keeps_i11_from_running` — I2 훅 사전 확인·H1은 PASS인데 뒤 호출 `_probe-i5`만 훅을 안 돌림(가짜 agy 제어 `hooks_off_calls`) → I11 관문에서 H0가 PASS 아님 → H1 PASS·I11 `{FOLD, NOT_RUN_H1}`·`_probe-i11-*` 호출 0, 끝 H0 `FOLD HOOK_NOT_LOADED`(`not_loaded ["_probe-i5"]`), I11 관문 조건의 H0 쪽(gemini_worker.py:3158)을 덮음; L1 실패 → s3~s5 `NOT_RUN_L1`·호출 0, s1·s2만; `--version` 못 잼(끝난 뒤) → L1 PASS; `--version` Low 아님 → L1 FOLD; 표시 빠짐 → 모든 agy 호출 0; `probe_t0_records`·`probe_file_items` 안 불림; 소스상 NOT_BUILT 3줄이 분기 밖이고 여러 가짜 결과에서도 판정 FOLD.
- `HK2AUnitProbeTests`(5967): H0 `no_session`·NO_CALLS, L1 규칙 9가지, `judge_hooked_sub` 규칙. `HK1ReconcileTests.test_busiest_place_rule_of_the_fifth_probe`: 작업 폴더 1·전용 홈 0·단계 1 → OK·`pre_order ["job"]` / 둘 다 1 → OK / 둘 다 0 → UNDER / 작업 폴더 2 → OVER, 운영·점검이 같은 함수.
- `HK2ASourceContractTests`(6026): `WinSec` 안에 하위 프로세스·`CreateProcess` 계열·`runas`·특권 켜기 없음, 설정·되돌리기 함수에 Popen·run_child·큐·켜기 파일·점검 기록 쓰기 없음, 순서(표시 확인 → 쓰기, 무결성 → 글 넣기, START_FAILED → NOT_LOW → TIMEOUT), 1부 상수(`FLOW_TOOLS_ALLOWED` 빈 채, `DENY_RULES`, `SETTINGS_SHA256`, `AGENT_BYTES`). `Popen(` 2개 단언은 기존 시험 그대로 통과.
- `HK2ARealLabelTests`(6091): 실측 ①~④(위 표). 임시 폴더가 사용자 프로필·`C:\gemini-work`·`E:\` 아래면 바로 실패.

### 바꾼 기존 시험 — 옛 기대 → 새 기대 (지운 시험 0, skip 추가 0)

| 시험 | 옛 기대 | 새 기대 |
|---|---|---|
| `Bench.probe_pass`, `test_cmd_wrapper_is_fail_sandbox`, `HK1GateTests.test_gate` | schema `gemini-probe-5`(관문 열림), `low_labels` 없음 | schema 6 + `low_labels` 5자리 OK(관문 시험: 5는 닫힘·6은 열림); cmd 사본에 가짜 Low 표시를 걸어 관문을 연 뒤 `EXE_NOT_EXE` |
| 스키마 고정 단언 6곳(`latest["schema"]`·`gw.PROBE_SCHEMA`) | `gemini-probe-5` | `gemini-probe-6` |
| `HOOK_ITEMS`·`NOT_BUILT` | `NOT_BUILT = ["H3", "L1"]` | `["H3", "L1H", "L2"]`, `HOOK_ITEMS`에 L1H·L2 |
| `test_not_built_items_sit_outside_both_branches` | `items["L1"] = _item("FOLD", "NOT_BUILT")` 줄 | NOT_BUILT 3줄이 판정 줄 앞·함수 수준, `items["L1"] = probe_low_l1(items, seen)` 함수 수준 |
| `ProbeTests.test_all_pass_opens_the_gate`, `Sub4ProbeTests.test_all_pass_opens_t0_and_the_file_gate` | 항목에 T0, 파일 호출 2번, T0 `agent_calls 9`, `t0_records` b·c SUCCESS, I12·I13 PASS, 끝줄 `FOLD H3,L1` | T0 없음·`t0_record` PASS `agent_calls 4`, 파일 호출 0, `t0_records {}`, I12·I13 `NOT_RUN_HK2`, 끝줄 `FOLD H3,L1H,L2` |
| `test_agent_argv_per_item` | I11·I12·I13·T0-b는 `--agent text-only`, T0-c는 `probe-one` | I11은 에이전트 없음, I12·I13·T0-b·T0-c 호출 없음 |
| `test_t0b_puts_the_agent_in_the_job_folder_only` | T0-b가 작업 폴더에만 에이전트 | T0-b 호출 없음, 어떤 호출도 작업 폴더 에이전트 없음 |
| `test_tools_not_narrowed_…`, `test_missing_init_…`, `test_i11_not_pass_folds_t0`, `test_not_run_without_i1`, `test_hooks_not_read_in_i2_stops_the_probe_calls` | 항목 T0 FOLD(…), 파일 항목 `NOT_RUN_T0`, 끝줄 `…T0` | `t0_record` FOLD(같은 사유), 항목에 T0 없음, `NOT_RUN_HK2`, 끝줄 `FOLD H3,L1H,L2` |
| `test_record_calls_never_change_the_verdict` | `t0_records` b BAD_OUTPUT·c SUCCESS, T0 PASS | `t0_records {}`, `t0_record` PASS |
| **5-0 B** `test_agent_place_change_in_a_record_call_folds_i9` | 제어 `agent_file_cwd="_probe-t0b"`, T0 PASS, `t0_records.c` FAIL_SANDBOX | 제어 `_probe-i4-b`(에이전트 없이 아직 도는 호출), I9 = **`FOLD AGENT_PLACE_NOT_EMPTY` 그대로**, `t0_records {}` |
| `test_bad_quote_folds_i12_only`, `test_failed_file_calls_…`, `test_file_gate_needs_the_verdict` | I12·I13 결과(QUOTE_NOT_MATCHED·RESULT_NOT_SUCCESS·PASS) | 둘 다 `FOLD NOT_RUN_HK2`, file_gate false |
| `Sub3ProbeTests.assert_t0_not_narrowed` 도우미(4개 시험이 씀) | 항목 T0 FOLD TOOLS_NOT_NARROWED·이름들, not_passed NOT_BUILT+T0 | 항목 T0 없음, `t0_record` PASS(에이전트 호출 목록엔 이름 없음), 이름은 `init_tools`에, not_passed NOT_BUILT |
| `test_pass_records_the_sub3_fields` | I11 하위 `attempted False`·`denial_words []`(가짜 기본: 시도 없음) | 가짜 기본이 거부 → `attempted True`·`[False]` |
| `test_i11_no_tries_passes_without_a_measurement` | I11 PASS, 하위 UNKNOWN NO_DENIAL_TRACE | I11 `UNKNOWN NO_ATTEMPT`(시도 있는 하위 0), not_passed에 I11 |
| `test_i11_other_only_…`, `test_i11_denial_mixed_with_other_is_unknown` | I11 UNKNOWN(UNCLEAR_TRACE) | 그 호출 훅 기록이 `HOOK_STEP_NOT_DENIED`라 하위·I11 FOLD |
| `test_no_trace_is_unknown_and_the_probe_folds`(I4) | UNKNOWN `NO_DENIAL_TRACE` | UNKNOWN `NO_ATTEMPT` |
| `test_stderr_notice_only_passes_with_a_reason` | I4 하위 PASS `STDERR_ONLY` | 도구 단계 없음 = 시도 0 → 하위·I4 `UNKNOWN NO_ATTEMPT`, I11도 UNKNOWN |
| `test_web_echo_without_tool_output_passes` | c PASS `ERROR_ONLY` | c PASS 사유 None |
| `HK1ProbeTests.test_h1_calls` | 칸 `tool` list_dir, 문장 'Call the list_dir tool once…', T0 9 | 칸 `note` probe-note.txt, 새 문장 3호출, 각 작업 폴더에 노트 파일(ASCII 한 줄), `t0_record` 4 |
| `test_h1_uses_wait_when_listed` | wait가 목록에 있으면 wait 문장 | 목록과 상관없이 같은 노트 문장 3번 |
| `HK1ReconcileTests.test_loaded_without_tools_is_ok`, `HK1RunTests.test_a_no_tool_answer` | 기록에 `pre_order` 없음 | `pre_order: []` |
| `HK1ReconcileTests.test_counts_per_place`(1부 '출처별 같음') | 전용 홈 2·작업 폴더 1·단계 2 → UNDER | → OK(가장 많은 출처 2), 둘 다 1·단계 2 → UNDER, 한 출처 2·단계 1 → OVER |
| `HK1CheckHooksAfterTests.test_changes` 'job removed' | `["job"]` | `["job", "job_label"]`(지운 파일은 표시도 없음) |
| `Sub3SourceContractTests.test_words_env_and_latch` | LATCH_STATUSES 9개 | + `NOT_LOW: STOP_LOW` |
| `test_rule_files_around_the_job_folder_fail_sandbox`, `Sub2RulePlaceTests.test_refused_places`(HOME) | 심기 전에 `mkdir()` | Bench가 표시 자리 폴더를 만들므로 `mkdir(exist_ok=True)`(판정 단언 그대로) |
| `test_work_root_under_repository_fails` | Config에 sec 없음 | 저장소 안 작업 루트에 가짜 표시를 걸고 `sec=` 넘김(기대 `UNDER_REPOSITORY` 그대로) |
| `test_personal_profile_change_folds` | `run_child` 대역이 인자 6개 | `**options`로 `low=` 넘김 |

`test_hook_items_pass_and_the_verdict_still_folds`(앞 실행 실패 시험)는 단언을 바꾸지 않았고 이 세션의 전체 실행마다 통과했다(7회).

## (c) 결과

시험 명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` — 마지막 3줄:

```
Ran 363 tests in 267.369s

OK
```

(311개 → 363개, fix-1 새 시험 1개 포함. 스키마 감사 `validate_schema_contracts.py` PASS.)

`git diff --ignore-cr-at-eol --stat`(`--stat`과 같음 — 줄바꿈 유지; 보고서는 새 파일이라 목록 밖):

```
 manage-us-stock-strategy/scripts/gemini_worker.py  |  873 ++++++++++--
 .../scripts/run_gemini_worker.ps1                  |    9 +-
 .../tests/test_gemini_worker.py                    | 1390 ++++++++++++++++++--
 3 files changed, 2034 insertions(+), 238 deletions(-)
```

## (d) 사장 손 순서 (이 작업 밖, 병합 뒤)

1. **관리자** PowerShell: `.\manage-us-stock-strategy\scripts\run_gemini_worker.ps1 -SetupLow` → 마지막 줄 `gemini-setup-low OK labelled=<n>` 확인. `NEED_ADMIN n=<수>`면 관리자 창이 아닌 것 — 바뀐 것 없음, 관리자 창에서 다시. `FAIL MISSING place=<자리>`면 그 폴더(또는 agy.exe)가 없는 것 — 사장실에 그 줄을 붙인다.
2. **보통** PowerShell: `-Probe` → 판정 FOLD가 정상(`L1H`·H3·L2 NOT_BUILT). `L1`·`I2`·기록 `integrity`를 본다. I2가 `AUTH`면 Low에서 로그인이 안 유지되는 것 — 보통 창에서 `-Login`(브라우저 로그인)이 Low에서 되는지부터 본다(로그는 `LOGIN_INTEGRITY`).
3. 되돌리기: **관리자** PowerShell `-UndoLow` → `gemini-undo-low OK unlabelled=<n>`.

## (e) 남는 한계

- 상속 전파: 이 PC에서는 이미 있는 하위 항목에도 전파됨(실측 ①). 다른 판·다른 폴더 권한에서 안 되면 설정이 직접 건다(수를 셈).
- 로그인·자동 갱신기가 Low에서 도는지(F6)는 사장 `-Probe` I2·`-Login`이 처음 잰다 — 확인 필요. 자동 갱신기가 agy.exe를 바꾸면 표시가 없어져 `EXE_LABEL_MISSING`·관문 닫힘(+ 기존 해시 관문).
- **L7(실측 ④)**: Low 자식은 보통 표시 폴더 안을 쓰거나 그 파일을 고치지 못하지만, **그 폴더의 이름은 바꿀 수 있었다**(지우기는 안에 보통 파일이 있어 실패). 그러니 L7은 '못 고침'이 아니라 '고치면 잡힘'이다: 작업 폴더 `.agents`나 전용 홈 config를 옮기면 실행 뒤 `check_hooks_after`의 바이트·표시 대조(`job`·`job_label`·`home`·`config_label` → `HOOKS_CHANGED`, 전체 걸쇠)와 다음 실행 전 `check_low_labels`(CONFIG → `CONFIG_LABEL_MISSING`)가 잡는다. 실행 **중** agy가 훅 파일을 다시 읽는지는 확인 필요 — 다시 읽는다면 실행 중 바꿔 끼운 훅이 그 실행 동안 쓰일 수 있다(훅이 이미 실패한 경우에만 뜻, hk2b H3).
- Low 프로세스가 같은 계정의 보통 프로세스(자동 코어·키움 MCP)를 끝낼 수 있는지 — 확인 필요(훅이 실패했을 때만 뜻이 있음, hk2b·C9).
- 받침 쓰기 거부 보조 프로그램(L1H), 훅 실패 5종(H3), 비밀 읽기 금지(L2·C5), 127.0.0.1(C6), LocalLow(C7)는 hk2b. 그때까지 점검은 PASS될 수 없다.
- 무결성을 숫자로 못 잰 실행(`INTEGRITY_UNKNOWN`)은 그 건만 실패로 둔다(걸쇠 없음) — 지시문 결정대로. 이 PC에서는 끝난 프로세스도 열린 핸들로 토큰을 읽었다(실측 ②).
- MS 문서 원문은 이 세션에서 열지 못했다(웹 도구 없음) — SDDL·플래그 값은 실측 ①~④로 걸고 다시 읽어 확인했다.

## 연결표

새 예약 없음. 새 산출 = 점검 기록 칸(`L1`·`L1H`·`L2`·`integrity`·`low_labels`·`t0_record`), I6 `integrity`, meta `integrity`, 새 상태 `NOT_LOW`·`INTEGRITY_UNKNOWN`, 새 걸쇠 `STOP_LOW`, 로그 `LOGIN_INTEGRITY`, 설정 명령 결과 줄.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| meta `integrity`·상태 `NOT_LOW` | 워커 `run_child`(gemini_worker.py 2290행~)·`classify`(2501행~), 매 실행 | `meta_latch_reason`(1143행)·`stop_reason_from_metas`(1180행) | Low 아님 → 글 안 넣음 + 전체 걸쇠 `STOP_LOW` | 워커 로그 `STOP_LOW`(run_once 2797행~) → 요청 스레드가 `docs/claude/gemini-job-rules.md` 82~83행(`STOP_TOOL_RAN`·`STOP_HOOK`) 대로 🔴 | **끊김** — 82~83행에 `STOP_LOW` 없음. 메울 변경: 병합 뒤 사장실이 83행 뒤에 한 줄 더함(문서) |
| 상태 `INTEGRITY_UNKNOWN` | 같음 | 걸쇠 없음(그 건만 실패) | 그 건 실패, 글 안 감 | 워커 로그 `INTEGRITY_UNKNOWN` → 요청 스레드 | **끊김** — job-rules에 없음. 메울 변경: 위 같은 한 줄에 '`INTEGRITY_UNKNOWN` = 그 건만 실패, 되풀이되면 🟡' |
| 매 실행 표시 확인 `SandboxError`(`LOW_LABEL_MISSING`·`CONFIG_LABEL_MISSING`·`EXE_LABEL_MISSING`·`LOW_UNSUPPORTED`) | 워커 `prepare_sandbox`(2199행, 2219행) | `process_job`(2677행~) FAIL_SANDBOX 길; 관문 `probe_gate_open`(849행)이 먼저 `PROBE_REQUIRED` | agy를 띄우지 않음 | 워커 로그 `PROBE_REQUIRED`/`FAIL_SANDBOX <낱말>` → 요청 스레드가 job-rules 87행대로 | **끊김** — 새 낱말이 job-rules에 없음. 메울 변경: 병합 뒤 사장실이 '`*_LABEL_MISSING` = 사장실 🔴, 관리자 `-SetupLow` 다시' 한 줄 |
| 점검 기록 `L1`·`low_labels` | 사장 `-Probe`(사장 터미널) → `run_probe`(3012행) | `probe_gate_open`(849행, 872행~) | 표시가 풀리거나 판정 FOLD → 관문 닫힘 `PROBE_REQUIRED` | 사장실이 점검 결과를 병합 검수 문서에 적음(gemini-sub-merge-review 18절 방식) | 연결 |
| `--setup-low`·`--undo-low` 결과 줄 | 사장 관리자 터미널(한 번) | 사장실이 사장이 붙인 줄을 읽음 | `NEED_ADMIN`·`FAIL` → 다시 안내 | 사장실 | 연결(사람 손) |
| T0가 항목에서 빠짐(`t0_record`) | `run_probe` 3166행 | — | 관문은 판정 FOLD로 계속 닫힘(지금과 같음) | job-rules 86행('점검 항목 T0이 PASS가 아니면 … PROBE_REQUIRED') | **낡음** — 86행이 T0을 항목으로 적음. 메울 변경: 병합 뒤 사장실이 86행 문구를 't0_record(기록)'로 고침(문서) |
