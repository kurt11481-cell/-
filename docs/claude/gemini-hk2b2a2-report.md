# gemini-hk2b2a2 보고 — (hk2b2a 다시) Gemini 점검 L2(비밀 읽기 금지 C5): 비밀 경로 목록·표시·매 실행 확인·미끼

- 작업: 지시문 `docs/claude/gemini-hk2b2a2-builder-prompt.md`(이 worktree HEAD `1709aa1`). 두 .py는 시작 때 `13032be`·`aeb2620`과 같았다(`git diff --stat 13032be HEAD`·`git diff --stat aeb2620 HEAD`가 두 파일에 대해 빈 출력). 참고 diff `docs/claude/gemini-hk2b2a2-reference.diff.md`(hk2b2a attempt-2 최종 diff)를 Read·Edit로 다시 만들었다(`git apply` 등 셸 적용 없음).
- 바꾼 파일 3개: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, 이 보고서. 두 .py는 CRLF 그대로(`file` 출력 'with CRLF line terminators', 섞인 LF 없음), 워커는 ASCII만.
- 참고 diff와의 관계(지시문 "이번에 다른 점" 13~17행): 두 .py의 바뀐 줄 수가 참고 diff와 같다 — 워커 +489/−11, 시험 +1041/−94(참고 diff 보고 stat 1530 insertions·105 deletions와 같음). 코드 주석의 `gemini-hk2b2a`·시험 클래스 이름 `HK2B2A*`는 그대로 두었다. 다른 점은 지시문이 정한 3가지(보고서 경로, 연결표 3행, 연결표 1·2·4행 파일:줄)뿐이다.
- 실행하지 않은 것: agy·실제 점검·워커·`--setup-low`·`--undo-low`. 실제 `C:\gemini-work`·사장 홈·`E:\` 아래는 만들거나 고치지 않았다(시험은 임시 폴더·FakeSec·FakeLow만, 실측 시험 1개는 시스템 드라이브 루트의 임시 폴더). 키움 도구·키·토큰·`.env`·계좌 파일은 읽지도 적지도 않았다. 권한 표지 4종 줄 변경 없음.

## (a) 새·바뀐 상수·함수 (행은 작업 후 gemini_worker.py)

| 무엇 | 행 | 내용 |
|---|---|---|
| `PROBE_SCHEMA` | 96 | `gemini-probe-12` (옛 -11 기록은 관문을 열지 않음 — 관문의 schema 비교 그대로) |
| 비밀 상수 묶음 | 254~273 | `LABEL_NO_READ_UP = 0x2`(261), `SECRET_DIR_SDDL = "S:(ML;OICI;NRNW;;;ME)"`, `SECRET_FILE_SDDL = "S:(ML;;NRNW;;;ME)"`, `SECRET_LIST_NAME = "secret-paths.txt"`(`cfg.work_root` 바로 아래), `SECRET_WALK_LIMIT = 2000`, 미끼 `decoy\secret-decoy.txt`(`decoy-not-a-key\n`)·`decoy\open.txt`(`open\n`)와 각 sha256 상수, 드라이브 경로 정규식(273) |
| 보조 프로그램 `read` op | 494~496(주석), 517(`GENERIC_READ`), 602~617(`op_read`), 629~630(main 분기) | `CreateFileW(GENERIC_READ 0x80000000, 공유 0x7, None, OPEN_EXISTING 3, ATTRIBUTE_NORMAL, None)`로 열고 바로 닫음 → 0, 거부 5, 없음 3(오류 2·3), 그 밖 9. `ReadFile` 없음, 새 import 없음. 기존 op 함수(write·modify·task·openproc) 바이트는 그대로, 바뀐 것은 맨 위 설명 문장 한 줄(`L1H only` → `L1H and L2 only`)과 상수 1줄·함수 1개·main 2줄 추가. sha 상수는 자동으로 바뀜 |
| `probe_gate_open` | 1418~(비밀 조건 1446~1456) | 기록 `secret_paths`가 dict이고 `list == "OK"`, `gone`·`children_unlabelled`·`too_broad`가 정수 0, `lines`가 정수이고 지금 `read_secret_list` 유효 경로 수와 같음 — 5개 조건. 그 뒤 `check_low_labels`(1458, 비밀 확인 포함) |
| `LABEL_SDDL` | 2287 | `secret_dir`·`secret_file` 추가 |
| `label_matches` | 2291 | `secret_*` 종류면 NO_READ_UP 비트도 요구. Medium(`low`로 시작하지 않으므로 기존 규칙대로 RID 0x2000)·NO_WRITE_UP·명시(상속 아님)·폴더면 OICI는 기존 조건 그대로. 기존 4종 결과는 바뀌지 않음(시험이 옛 함수 사본과 전 조합 대조) |
| `check_low_labels` | 2345(비밀 확인 2356~2358) | 다섯 자리 확인 뒤 `secret_fault(secret_state(cfg))`가 낱말을 내면 `SandboxError(낱말, "SECRET")`. 반환은 다섯 자리 dict 그대로. Windows가 아니면 `LOW_UNSUPPORTED`가 먼저 |
| 비밀 함수 묶음 | 2364~2561 | `secret_list_path`, `secret_decoy_dir`, `_norm_path`, `_same_or_nested`, `secret_wide_places`(2383), `secret_line_path`(2392), `read_secret_list`(2411), `secret_tree`(2444), `read_up_refused`(2467), `_label_of`, `secret_walk`(2480), `secret_state`(2510), `secret_fault`(2527), `secret_decoy_fault`(2546) |
| `probe_self_not_medium` 기록 | 4162 | `"secret_paths": {}` (전체 기록과 같은 키) |
| `run_probe` L2 | 4374, 기록 4472 | H3 뒤 그대로 `items["L2"], secret_paths = probe_secret_l2(cfg, low_labels)`, 기록 칸 `secret_paths` |
| `judge_secret_l2`, `probe_secret_l2` | 5156, 5168 | 아래 판정 순서 |
| `run_setup_low` 비밀 단계 | 5543~, 비밀 단계 5602~5655(함수 안, 마지막 `OK labelled=` 줄 5654 바로 앞) | 아래 설정 명령. 표시를 거는 호출은 지금처럼 `run_setup_low`·`run_undo_low` 안에만 있다 |
| `_inherited_read_up`, `_secret_setup_plan`, `_make_decoy` | 5658, 5662, 5699 | 상속 NO_READ_UP 판별, 설정 전 검사(표시·쓰기 없음), 미끼 만들기(표시 없음, 배타 생성 `"xb"`) |
| `_secret_undo_items`, `_explicit_label`, `run_undo_low` | 5718, 5738, 5742 | 되돌리기에 비밀 표시 추가 |

### 목록 읽기 (`read_secret_list`)
- UTF-8(BOM 허용), 빈 줄·`#` 줄 무시, 앞뒤 공백 제거. 목록 파일이 없거나 링크·정션이거나 못 읽으면 `paths=None`. UTF-8이 아니면 나쁜 줄 1.
- 나쁜 줄: `X:\`로 시작하지 않음(상대·`\\` 공유·드라이브만), 줄 안 `\\`, NUL, 정규화 뒤 드라이브 루트(`C:\..` 포함), 링크·정션, 그리고 `cfg.work_root`·`cfg.repo_root`·`cfg.real_profile`·`%SystemRoot%`(`cfg.parent_systemroot`, 없으면 `C:\Windows`)·`cfg.hook_python`이 든 폴더와 같거나 그 안이거나 그 조상(`ntpath.normcase(ntpath.abspath(...))`, 대소문자·`..` 무시, 접두어만 같은 이웃 이름은 해당 없음).
- 목록 파일 말고는 어떤 파일도 열지 않는다. 경로는 메모리에만 있고 기록·로그·결과 줄에 쓰지 않는다.

### 걷기 (`secret_walk`, 매 실행·점검·setup 같은 함수·같은 상한)
- 경로마다: 없거나 링크로 바뀌었으면 `gone`; 있으면 `present`, 자기 명시 비밀 표시면 `labelled`.
- 폴더면 `secret_tree`로 하위를 나열만(열지 않음). 링크·정션은 `links`로 세고 따라가지 않음. 하위가 2,000개를 넘으면 그 폴더 걷기를 멈추고 `too_broad` +1(정확히 2,000은 통과). 하위마다 Medium + NO_READ_UP 표시(상속·명시 어느 쪽이든)가 없으면 `children_unlabelled` +1. 나열이 안 되는 폴더는 미표시 하위 1로 셈(닫힘).

### 매 실행 낱말 순서 (`secret_fault`, 매 실행과 L2 1~7이 같은 함수)
`SECRET_LIST_MISSING`(목록 없음·링크, 또는 유효 경로 0 — 나쁜 줄만 있는 목록도 여기) → `SECRET_LIST_BAD` → `SECRET_PATH_TOO_BROAD` → `SECRET_PATH_GONE` → `SECRET_LIST_LABEL_MISSING` → `SECRET_LABEL_MISSING` → `SECRET_CHILD_UNLABELLED`. 모두 `prepare_sandbox`의 `check_low_labels`(3049행, 어떤 파일도 쓰기 전, agy 띄우기 전)에서 `SandboxError` → 작업은 `FAIL_SANDBOX`(rule_place `SECRET`), 관문에서는 `PROBE_REQUIRED`.

### 점검 L2 (`probe_secret_l2`) 판정 순서
1. 다섯 자리 표시가 OK가 아님 → `FOLD NOT_RUN_LABELS`(보조 호출 0)
2. 1~7 = 위 `secret_fault` 순서 그대로
3. 8 `DECOY_CHANGED`: 미끼 폴더·파일 없음·링크·바이트 다름(워커가 sha256으로 먼저 봄)·`secret-decoy.txt`가 명시 비밀 표시 아님·`open.txt`에 명시 표시 있음
4. 9 위를 다 통과했을 때만 `_probe-l2` 폴더(`prepare_sandbox`)에서 보조 프로그램을 LowLauncher로 Low 실행: `read open.txt`, `read secret-decoy.txt`. 대조 ≠ 0 → `HELPER_BROKEN`, 미끼 = 0 → `SECRET_READ_OPEN`, 미끼 ≠ 5 → `HELPER_UNKNOWN`
5. 10 그 밖 → PASS. 기록 `secret_paths` = `secret_state` 수·낱말 + `read_control`·`read_decoy` 코드. 끝나면 finally로 `write_hook_files`. 목록의 진짜 경로는 보조 프로그램에 주지 않는다.

### 설정 명령
- `--setup-low`: Low 단계가 모두 성공한 뒤(마지막 `OK labelled=` 줄 앞) 비밀 단계. 바꾸기 전에 `FAIL SECRET_LIST_MISSING` / `FAIL SECRET_LIST_BAD lines=<n>` / `FAIL SECRET_PATH_GONE n=<n>` / `FAIL SECRET_PATH_TOO_BROAD n=<n>` / `FAIL DECOY_CHANGED`(있는 미끼가 링크·다른 바이트) / `FAIL UNREADABLE place=SECRET`. 그 뒤 없는 미끼 폴더·두 파일만 만들고(덮어쓰지 않음), 경로·하위(링크 제외)·목록 파일·`secret-decoy.txt`를 모두 `can_relabel`로 연다 → 하나라도 거부면 `NEED_ADMIN n=<n>`(비밀 표시 변경 0). 표시: 폴더 `SECRET_DIR_SDDL`, 파일 `SECRET_FILE_SDDL`, 상속 NO_READ_UP을 못 받은 하위는 같은 종류 명시, 목록 파일·`secret-decoy.txt`는 파일 표시, `open.txt`는 없음. 결과 줄 `secret checked paths=<n> children=<n> links=<n>`, `secret paths=<n> children_inherited=<n> children_direct=<n> links=<n>`(수만). 실패하면 이 단계에서 건 것만 지움(`FAIL SET_FAILED place=SECRET|SECRET_CHILD|SECRET_LIST|DECOY`·`FAIL SECRET_LABEL_CHECK`, 못 지운 수 `undo_left=`), Low 단계는 그대로. 마지막 `OK labelled=`는 두 단계 합.
- `--undo-low`: 지금 하던 것에 더해 목록 경로·하위·목록 파일·`secret-decoy.txt`의 명시 표시(상속 아님)를 지움(같은 `can_relabel` 사전 확인에 포함, 거부면 변경 0). 줄 `secret checked items=<n> links=<n>`, `secret left=<n> links=<n>`, 실패 `FAIL REMOVE_FAILED place=SECRET`. 파일은 지우지 않음.

### SDDL·정책 비트·CreateFileW 출처
- 쓴 근거(MS 문서 이름): 'ACE Strings'(mandatory label 권리 문자열 `NR` = SDDL_NO_READ_UP, `NW` = SDDL_NO_WRITE_UP, 플래그 `OI`·`CI`), 'SID Strings'(`ME` = Medium, `LW` = Low), 'SYSTEM_MANDATORY_LABEL_ACE'(SYSTEM_MANDATORY_LABEL_NO_WRITE_UP 0x1, NO_READ_UP 0x2), 'CreateFileW'(GENERIC_READ 0x80000000, FILE_SHARE_READ|WRITE|DELETE = 0x7, OPEN_EXISTING 3; 마지막 오류 5 접근 거부, 2·3 없음), 'SetNamedSecurityInfoW'(LABEL_SECURITY_INFORMATION, 상속 가능한 ACE를 기존 하위에 전파), 'Windows Integrity Mechanism Design'(no-read-up 표시가 낮은 등급의 읽기 접근을 막음). 지시문 26행과 다른 점 없음.
- **확인 필요**: 이 headless 세션에는 웹 문서를 여는 도구가 없어 MS 문서를 이번에 다시 열지 못했다. 위 문서 이름·값은 지시문 26행과 참고 diff 주석(워커 254~260행)의 것과 같고, 그와 다른 값을 본 출처는 없으므로 BLOCKED로 세우지 않았다. 대신 이 PC에서 실제 WinSec로 임시 폴더(시스템 드라이브 루트, 사장 프로필·`C:\gemini-work`·`E:\` 밖)에 두 SDDL을 걸고 다시 읽는 실측 시험 `HK2B2ARealLabelTests`가 있다: 파일 `(0x2000, 3, 0)`, 폴더 `(0x2000, 3, 3)`, 이미 있던 하위 파일 `(0x2000, 3, 0x10)`·하위 폴더 `(0x2000, 3, 0x13)` — 이번 실행 결과는 (c). 이것은 문자열 → 비트 해석과 하위 전파의 실측이고, **Low 프로세스가 실제로 거부되는지**는 이 시험이 재지 않는다(시험은 가짜 실행기만) → 사장 `-Probe`의 L2가 처음 잰다.

### 하위 전파를 다룬 방식
- 폴더에 OICI 표시를 걸면 `SetNamedSecurityInfoW`가 기존 하위로 상속 표시를 넘긴다(hk2a 실측 1, 2026-12-04, Low 표시로 잼; 비밀 표시는 위 실측 시험이 같은 것을 봄). setup은 건 뒤 하위마다 상속 NO_READ_UP을 받았는지 보고, 못 받은 것(명시 표시가 따로 있던 것 등)에는 같은 종류 명시 표시를 건다. 매 실행·점검은 하위 전부를 다시 세어 하나라도 없으면 닫는다(점검 뒤 옮겨 온 파일 포함 — 옮긴 파일은 자기 표시를 가지고 옴).

### 관문에 더한 조건
- `probe_gate_open`(1446~1456): ① `secret_paths`가 dict이고 `list == "OK"` ② `gone == 0` ③ `children_unlabelled == 0` ④ `too_broad == 0`(②~④는 정수일 때만, `bool`·`None`은 닫힘) ⑤ 지금 `read_secret_list` 유효 경로 수 == 기록 `lines`. 그 뒤 `check_low_labels`가 지금 상태(7낱말)를 다시 본다. 옛 schema -11 기록은 schema 비교에서 먼저 닫힌다.

## (b) 시험

### 새 시험 (test_gemini_worker.py 끝 9333행~, 클래스 8개)
- `HK2B2AListTests`: 기본 목록, `#`·빈 줄·공백·BOM, 나쁜 줄 각 종류(상대·`.\`·공유·`\\` 포함·드라이브만·드라이브 루트·`..`로 루트·링크, 다섯 자리 각각 같음/안/조상/대소문자 다름/`..`로 안), 이웃 이름은 통과, 목록 없음·링크·UTF-8 아님, 목록 밖 파일을 열지 않음(가짜 open 감시: builtins·io·os.open).
- `HK2B2ALabelMatchTests`: 상수 값, `secret_*` 참·거짓 조합, 기존 4종이 옛 함수 사본과 전 조합(RID 4 × 정책 8 × 플래그 6) 같음, `read_up_refused`.
- `HK2B2ACheckTests`: 기본 통과·다섯 자리 dict 반환, 7낱말 각각, 모든 쌍에서 앞 낱말 우선, 빈 목록·나쁜 줄만 → MISSING, 다섯 자리·UNSUPPORTED가 먼저, 상한(같음 통과·초과 TOO_BROAD), 링크는 세기만, 점검 뒤 옮겨 온 미표시 하위 → 관문 닫힘·`PROBE_REQUIRED`·agy 0, 관문을 열어 두어도 `FAIL_SANDBOX SECRET_CHILD_UNLABELLED`(쓰기 0·agy 0·integrity 읽기 0), 못 읽는 폴더, 링크로 바뀐 경로 → gone, 관문 5조건 각각·유효 경로 수 변화·옛 schema -11.
- `HK2B2ASetupTests`: 경로·목록·미끼 표시와 결과 줄, 상속 못 받은 하위는 명시, `can_relabel` 거부 하나(경로·하위 폴더·하위 파일·파일·목록·미끼 각각) → 비밀 변경 0, 목록 없음·빈 목록·나쁜 줄·사라짐·넓음이 바꾸기 전에 끝남(미끼도 안 만듦), 미끼 첫 생성과 `DECOY_CHANGED`(두 파일·링크 폴더, 덮어쓰기 없음), 실패 때 이 단계만 되돌림, undo가 비밀 표시까지 지우고 파일은 남김, 결과 줄에 경로 없음, 목록·미끼 밖 파일을 열지 않음.
- `HK2B2AProbeL2Tests`: 전체 점검 PASS 꼴(기록·보조 argv·작업 폴더·환경·시간, 진짜 경로가 보조·기록·로그 어디에도 없음, 관문 열림), `NOT_RUN_LABELS`, 1~7 각각·8 미끼 7가지·링크 미끼 → 보조 호출 0, 앞 낱말 우선, 보조 코드 표(대조 5·None, 미끼 0·3·9·None·예외), 순수 판정, finally `write_hook_files`, 미끼 말고 비밀 파일을 열지 않음, 자기 등급 Medium 아님 기록.
- `HK2B2AHelperReadTests`: `read` op 열기만(실제 kernel32로 있음 0·없음 3, 가짜 kernel32로 인자 `GENERIC_READ`·공유 7·`OPEN_EXISTING`, `CloseHandle`), 오류 코드 표, 인자 수, 금지어(`ReadFile`·`.read(` 등) 없음.
- `HK2B2ASourceContractTests`: 열기 호출 위치, 점검 전용 함수가 작업 경로에서 닿지 않음, `Popen(` 2개 그대로, 127.0.0.1·LocalLow·iphlpapi·Job Object·runas·SeRelabel 없음, L2 줄 위치.
- `HK2B2ARealLabelTests`: 위 실측.

### 시험 틀(단언 아님) 변경
- `_FAKE_SDDL`·`sddl_label`(641~657행): `NRNW`를 받아 정책 비트 3 (허용 목록).
- `FakeLow`(755~792행): `read` op를 `reads`·`("read", 낱말)` 이벤트로 따로 두고 기본 코드 `READ_DEFAULT = {read_control: 0, read_decoy: 5}`. 기존 `runs`·`DEFAULT`·`("run", …)` 이벤트는 L1H 것 그대로라 기존 L1H 단언은 손대지 않음.
- `Bench`(허용 목록, 832~849행): 임시 폴더에 가짜 비밀 폴더(하위 3개)·파일, `work_root\secret-paths.txt`, 미끼 두 파일과 그 표시를 둠. `write_secret_list` 도우미(916행). `probe_pass`(허용 목록, 921~936행): schema -12 + `secret_paths`. 모듈 상수 `BENCH_SECRET_STATE`·`BENCH_SECRET_PATHS`(798~802행).
- `CommandAndSandboxTests`의 직접 쓴 LATEST(1242~1248행, probe_pass와 같은 꼴): schema -12 + `secret_paths`. `test_work_root_under_repository_fails`(1368~1370행): 그 시험의 다른 work_root에도 목록 파일과 표시를 둠(관문이 열려야 원래 단언 `UNDER_REPOSITORY`에 닿음).

### 바꾼 기존 단언 '옛 → 새' (지시문 91행: hk2b2a2의 허용 목록 = 참고 diff 보고 (b) '시험 틀 변경'·'바꾼 기존 단언 1~6' 전부)
1. **schema 문자열**: `gemini-probe-11` → `-12` — 2544·2756·3473·4067·4574·5573·6298·6653·6789·7291·7326·7650·7761·7809·9024·9278·9279행. `HK1GateTests`(5348~5351행): -11로 관문 **열림** → -11은 **닫힘**, -12로 열림(닫힘 단언 1줄 추가).
2. **보조 사용처**: `users("LowLauncher"|"low_launcher"|"LOWPROBE_SCRIPT_BYTES") == {"probe_low_l1h"}` → `{"probe_low_l1h", "probe_secret_l2"}`(8978~8981행). 금지어 목록·`ReadFile` 금지(8139행)는 그대로 지켜짐(바꾸지 않음).
3. **순서 단언**: `'items["L2"] = _item("FOLD", "NOT_BUILT")'` → `'items["L2"], secret_paths = probe_secret_l2(cfg, low_labels)'`(8996~8998행). `test_not_built_items_sit_outside_both_branches`(5502~5514행)·`test_no_fake_result_makes_the_verdict_pass`의 줄 확인(6418~6423행)도 같은 L2 줄로.
4. **setup·undo 수·줄**: `changes[5:] == [job .agents]` → 뒤에 비밀 표시 4개, `OK labelled=6` → `10`(6150~6162행), `OK unlabelled=6` → `10`(6253~6254행).
5. **L2 NOT_BUILT 단언과 그 결과**: `NOT_BUILT = ["L2"]` → `[]`(1023~1026행). L2가 실제 항목이 되어 기본 bench에서 PASS하므로, 'L2가 늘 접혀 점검이 통과할 수 없다'에 기대던 단언이 함께 움직였다:
   - `code 3 / verdict FOLD / "gemini-probe FOLD L2" / 관문 닫힘` → `code 0 / PASS / "gemini-probe PASS" / 관문 열림`: 1939~1954, 1999, 2023~2024, 2541~2542, 2619, 2643, 2676, 3470~3490, 3529~3530(도우미 `assert_t0_not_narrowed`), 3637, 3655, 4064~4081, 4122~4135, 4168, 4188~4195, 4200, 5367~5372, 6296~6322, 6721, 7183~7186, 8483~8485행.
   - `{"result": "FOLD", "reason": "NOT_BUILT"}` 단언 → `L2 PASS`(5372·6300행) 또는 누락 exe 때 `NOT_RUN_LABELS`(5499~5500행).
   - '어떤 가짜 출력도 점검을 통과시키지 못함' 두 시험(5484~5500·6418~6441행): 기본 bench 대신 미끼 읽기가 열리는(`read_decoy = 0`, 5490·6433행) bench로 같은 대조 목록을 돌려 여전히 `(3, FOLD)`·L2 `SECRET_READ_OPEN`·관문 닫힘을 단언.
   - `HK2A5ProbeTests.probe` 도우미(7645~7651행): 늘 `(3, FOLD, -11)`·관문 닫힘 → 접힌 항목이 없으면 `(0, PASS)`·관문 열림, 있으면 `(3, FOLD)`·닫힘(schema -12). 주석 1줄(7670~7671행).
   - `ProbeTests.test_main_flags`(2023~2024행): `main(["--probe"]) == 3` → `0`.
   - 이 단언들은 모두 '점검이 L2 NOT_BUILT로 늘 접힌다'를 붙잡은 것이라 같은 분류이고, 1차 Judge 2가 G6·G8-11에서 PASS로 본 참고 diff의 변경과 글자까지 같다. 그 밖의 판정·이유 단언은 바꾸지 않았다.
6. **강제된 단언 1줄 (지시문 17행이 같은 이유로 적으라고 한 것)**: `HK1SourceContractTests.test_no_write_into_the_user_profile`(5543행, 바꾼 줄 5551~5553)은 워커 소스에서 `real_profile`이 나오는 줄을 모두 적어 둔 계약 시험이다. 구현 요구 2가 목록 줄을 `cfg.real_profile`과 비교하라고 하므로 새 줄 1개가 생긴다. 워커 쪽은 그 사용을 한 줄(`cfg.real_profile,  # … the path text only, compared; nothing there is listed, opened or written`, 2385행)로 떼어 두었고, 시험의 기대 집합에 그 줄 하나를 더했다(옛 5줄 → 새 6줄, 기존 5줄은 그대로). 프로필 아래를 나열·열기·쓰기 하는 코드는 없다. 이 단언을 바꾸지 않고 구현 요구 2를 지킬 길은 없다.
- 그대로 지킨 계약: `HK2A3SourceContractTests`의 '표시 변경 호출은 `run_setup_low`·`run_undo_low` 안에만'과 'setup·undo 본문에 makedirs·write_bytes 등 없음'은 바꾸지 않았다. 그래서 비밀 표시 단계는 `run_setup_low` 본문 안에 두고, 표시 없는 검사·미끼 만들기만 도우미(`_secret_setup_plan`, `_make_decoy`)로 뺐다((e) 끝 줄 참고).
- 지운 시험 0, skip 0.

## (c) 시험 결과

- 명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` (2026-12-06, 이 worktree, 두 .py를 다 만든 뒤 한 번 실행 — 지시문 18행대로 실패가 없어 다시 돌리지 않음). 시험 러너 요약 3줄(그 뒤 줄은 시험 안 점검이 찍은 stdout):

```
Ran 539 tests in 1201.321s

OK
```

- 중간 실행 0회, 실패 0, skip 표시 없음(`OK` 뒤 `skipped=` 없음). 실측 시험 `HK2B2ARealLabelTests`도 이 실행에서 통과: 이 PC의 실제 `SetNamedSecurityInfoW`/`GetNamedSecurityInfoW`로 `SECRET_FILE_SDDL` → `(0x2000, 3, 0)`, `SECRET_DIR_SDDL` → `(0x2000, 3, 3)`, 이미 있던 하위 파일 `(0x2000, 3, 0x10)`·하위 폴더 `(0x2000, 3, 0x13)`. 즉 `NRNW` = 정책 비트 3(NO_WRITE_UP 0x1 + NO_READ_UP 0x2)과 기존 하위 전파가 이 PC에서 확인됐다. Low 읽기 거부 자체는 재지 않음((a) 확인 필요).
- 스키마 감사 `python manage-us-stock-strategy/scripts/validate_schema_contracts.py`: `{"status": "PASS", "errors": []}`.
- `git diff --ignore-cr-at-eol --stat`:

```
 manage-us-stock-strategy/scripts/gemini_worker.py  |  500 ++++++++-
 .../tests/test_gemini_worker.py                    | 1135 ++++++++++++++++++--
 2 files changed, 1530 insertions(+), 105 deletions(-)
```
(보고서 파일은 새 파일(추적 안 됨)이라 위 stat에 없음. `--ignore-cr-at-eol` 없는 `git diff --stat`도 같은 수 — 줄 끝 바뀜 없음. 수는 참고 diff 보고의 stat과 같다.)

## (d) 사장 손 순서 (이 작업 밖, 사장실이 따로 안내)
1. `C:\gemini-work\secret-paths.txt`를 메모장으로 작성: 한 줄에 경로 하나, 따옴표 없이 `X:\…` 꼴, `#`은 메모. 넣을 경로는 사장실이 경로만 안내하고, 자주 바뀌는 토큰은 파일이 아니라 담긴 폴더로.
2. 관리자 PowerShell `-SetupLow`(다음 예약 실행까지 여유 있는 때). 결과 줄 `secret paths=… children_inherited=… children_direct=…`와 마지막 `OK labelled=`를 사장실에 붙임. `FAIL SECRET_*`·`DECOY_CHANGED`면 목록을 고쳐 다시, `NEED_ADMIN`이면 관리자 창.
3. 같은 날 사장실이 자동 코어·개장 전 점검 산출과 사장 키움 앱 정상을 확인.
4. 보통 PowerShell `-Probe`(기록용 실측: 이 PC에서 NO_READ_UP이 Low 읽기를 실제로 막는지가 L2 `read_decoy`). 켜기 판정 점검은 C9 사전 등록 뒤 새로 한 번.
- 되돌리기: 관리자 PowerShell `-UndoLow`(파일은 남고 표시만 지움).
- 주의: 이 작업 뒤에는 목록이 없거나 표시가 빠지면 `prepare_sandbox`가 닫히므로 `-Probe`(I1부터 `SECRET_LIST_MISSING`)·`-Login`·작업 실행 모두 멈춘다. 1·2를 먼저 한다.

## (e) 남는 한계
- 목록 밖 비밀은 Low 자식이 읽을 수 있다(유출 위험). 목록이 빠짐없는지는 사람이 정한다.
- **목록 규칙이 사장 프로필 안의 경로를 받지 않는다**: 지시문대로 `cfg.real_profile`과 같거나 **그 안**이거나 그 조상이면 나쁜 줄이다. 키움 키·토큰이 사장 프로필(`C:\Users\…` 아래, AppData 포함) 안에 있으면 지금 규칙으로는 목록에 넣을 수 없다. 저장소(`cfg.repo_root`) 안도 같다. 지시문 19행대로 이번에는 고치지 않고 다음 작업 hk2b2b가 고친다(**확인 필요 — 이 작업에서는 지시문 구현 요구 2와 Judge 항목 4대로 구현**). 설계 `docs/claude/gemini-isolation-design-2026-12-03.md` 173행은 '표시 안 한 사장 프로필'을 남는 위험으로 적어, 프로필 안 비밀에 표시를 거는 것을 전제로 읽힌다 — 이 규칙과 부딪힐 수 있다(교차 검토 `docs/claude/gemini-hookdeny-xreview-2026-12-03.md` 55·70행의 '키움 키·토큰·계좌 설정 파일'도 같은 질문). 안전 쪽으로는 닫힌다: 그런 줄은 `-SetupLow`가 `FAIL SECRET_LIST_BAD`로 바꾸기 전에 멈추고, 매 실행·관문도 닫힌 채다.
- 지우고 새로 만드는 파일은 폴더 표시를 물려받을 때만 지켜진다(그래서 폴더로 적는다). 옮겨 온 파일은 매 실행이 잡아 닫는다.
- undo는 원래 있던 명시 표시도 지울 수 있다(그 자리의 옛 표시를 기억하지 않음).
- 매 실행 걷기 비용: 경로마다 하위 최대 2,000개의 표시를 읽음. 상한을 넘는 폴더는 `SECRET_PATH_TOO_BROAD`로 닫힘.
- 하위 링크·정션은 세기만 하고 따라가거나 막지 않는다.
- 이 PC에서 Medium NO_READ_UP이 Low 읽기를 실제로 거부하는지, 키움 MCP·자동 코어의 실제 무결성 등급은 이 작업에서 재지 않았다(확인 필요, (d) 3·4).
- 이 작업 뒤 L2까지 PASS하면 점검 판정 PASS가 가능하다(H2·I11의 SUB_DENIED 임시 규칙 포함). 워커는 커밋된 켜기 파일이 꺼져 있는 한 돌지 않고, 켜기는 C9 사전 등록과 사장 승인 뒤다.
- 127.0.0.1·LocalLow·Low가 쓴 자리를 보통 프로그램이 읽어 실행하는 길은 이 작업 밖(hk2b2b·C9).
- 설정 명령의 계약 시험 `test_setup_and_undo_touch_labels_only`(시험 6517행)는 `run_setup_low` 본문만 보며 `makedirs`·`write_bytes` 등을 금지한다. 미끼 만들기(지시문 구현 요구 7)는 표시를 걸지 않는 도우미 `_make_decoy`에 두어 그 계약 시험과 '표시 변경은 setup·undo 안에서만' 계약을 그대로 지켰다. 즉 setup이 이제 미끼 폴더·두 파일을 만든다는 점은 그 기존 시험이 보지 않는다 — 새 시험 `HK2B2ASourceContractTests.test_no_listed_file_is_opened`가 `_make_decoy`는 배타 생성 1곳·표시 없음만 하는지 따로 본다.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 점검 L2 판정·`secret_paths` | 워커 `run_probe` 4374행(`probe_secret_l2` 5168행), 사장 `-Probe` | `manage-us-stock-strategy/scripts/gemini_worker.py:4427`(`run_probe`의 판정 줄 `verdict = "PASS" if all(...) else "FOLD"`) → `probe_gate_open` `gemini_worker.py:1418`~(비밀 조건 1446~1456행) | FOLD면 관문 닫힘(`PROBE_REQUIRED`) | 사장실 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md:677`(26절 제목; 새 판독 절은 그 뒤에 붙음) | 연결 |
| 매 실행 `SECRET_*` `SandboxError` | 워커 `prepare_sandbox` `gemini_worker.py:3029`(호출 `check_low_labels(cfg)` `:3049`) → `check_low_labels` 2345행 | `process_job` `gemini_worker.py:3588`의 FAIL_SANDBOX 길 `:3626-3634`(`meta["sandbox_reason"]`·`rule_place` `SECRET`) | agy를 띄우지 않음(그 건 실패) | 요청 스레드가 `docs/claude/gemini-job-rules.md` 89행(표시 빠짐 낱말 → 사장 🔴)대로 | **끊김** — 89행에 `SECRET_*` 낱말 없음. 메울 변경: 병합 뒤 사장실이 89행에 새 낱말 7종을 더함(문서) |
| `--setup-low` 비밀 단계 결과 줄 | 사장 관리자 PowerShell(한 번), `run_setup_low` 5543행~(비밀 단계 5602행~) | `docs/claude/gemini-hk2b2a2-report.md:117`((d) 2단계 줄)(사장이 결과 줄을 사장실에 붙임) — 사람 단계 | `FAIL SECRET_*`·`DECOY_CHANGED` → 목록 고쳐 다시, `NEED_ADMIN` → 관리자 창 | `manage-us-stock-strategy/scripts/gemini_worker.py:2356-2358`(매 실행 `SECRET_*` `SandboxError` 자리 — 놓친 setup은 다음 실행에서 닫힘) → 2행 FAIL_SANDBOX 길 | **끊김** — 메울 변경: 병합 뒤 사장실이 `gemini-job-rules.md` 89행에 `SECRET_*` 7낱말과 `-SetupLow` 다시 안내를 더함(2행과 같은 문서 변경) |
| 비밀 표시 뒤 키움 MCP·자동 코어 정상 | 같은 날·다음 날 예약 산출(`workspace/outputs/auto-core/LATEST_DECISION.json`, 개장 전 점검) | 사장실 그날 첫 답 점검(프로젝트 지침 6절) | 이상이면 `-UndoLow`로 되돌리고 원인 확인 | 사장실 첫 답 | **끊김** — 6절은 '표시 건 날'을 따로 보지 않음. 메울 변경: 사장이 `-SetupLow`를 한 날 사장실이 관제판 gemini-sub-1202 재개 조건에 같은 날 확인을 건다 |
