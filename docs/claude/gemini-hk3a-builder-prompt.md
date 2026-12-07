# gemini-hk3a — Gemini 키링 막기 안 R1 측정만: 제한 토큰 시험 명령 `--r1-trial`(M1~M9, 판정·운영 불변)

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(226행)·`gemini-sub-1202-procrisk`(228행) — **하지 않음** 그대로(이 작업은 켜지 않고, 점검 판정·관문·작업 실행 길을 바꾸지 않는다). 실제 키움 자격 증명·토큰·`.env`는 어떤 코드도 읽거나 이름을 적지 않는다. 미끼만 쓴다.

- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-07 13시대 KST(사장 13:08 KST "계속 진행"). 설계 = `docs/claude/gemini-keyring-close-design-2026-12-07.md`(5절 1·2번, 6절). 기준 커밋 = `919eeac`(워커·시험은 `662e55f`와 같음, 행 번호는 이 기준).
- 왜: 점검 L2K가 `SECRET_KEYRING_OPEN`이다(`workspace/outputs/gemini/probe/20261207-080853.json` — Low 보조가 자격 증명 관리자의 미끼를 읽음). 설계 안 R1은 agy를 '사용자 SID 거부 전용 + Low' 제한 토큰으로 띄워 키링·사장 프로필을 닫는 것이다. 그러나 MS 문서로 확정되지 않는 것이 많다(파일 소유자, 콘솔, DPAPI, agy 로그인 유지). **바꾸기 전에 이 PC에서 잰다.** 이 작업은 사장이 한 번 돌리는 시험 명령만 더하고, 결과는 기록 파일로만 남긴다.

## 확인된 사실 (`919eeac`)

- `LowLauncher` 1050~1303행: `run` 1100행(own_token → duplicate_primary → set_low → create_suspended → process_integrity == RID_LOW → resume → wait → exit_code), `_Api` 1164행~, `create_suspended` 1273행(flags 1280행 `DETACHED_PROCESS`, 호출 1281~1282행 bInheritHandles FALSE, 표준 핸들 없음). 쓰는 곳 = `probe_low_l1h` 5311행, `probe_secret_l2` 5381행, `probe_keyring_l2k` 5451행.
- 보조 프로그램 `LOWPROBE_SCRIPT_BYTES` 517~688행: 끝 코드는 5·3·9 등으로 뭉갠다(`last_error_code` 543~548행: 5와 2·3 밖은 모두 9), `os._exit(code)`는 try 밖(681~687행). 이 바이트는 이 작업에서 바꾸지 않는다.
- 전용 홈 스냅숏 도우미 `changed_home_places` 4090행(점검 `home_new_places` — agy는 호출마다 전용 홈에 파일을 쓴다).
- `KeyringProbe` 1305행(미끼 이름 `gemini-lowprobe-decoy-<16hex>`, SESSION 지속, 쓰기 전 미리 읽기·쓰기 성공 때만 지우기). `NPKI_PARTS` 286행.
- `prepare_sandbox` 3234행, `build_child_env` (`FIXED_ENV` 118행), `INTERNAL_NAME_RE` 102행(`_probe-…`|`_login`), `run_login` 5789행(Popen 5808행, 콘솔 붙임), `self_not_medium` 2771행, `low_label_state` 2518행, `profile_snapshot` 4020행(`.gemini` 아래만), `hook_script_path` 2786행, `settings_path`, `home_hooks_path` 2790행, `agent_dir` 3114행, `write_json` 1540행, `log_line` 1550행, `OUT_REL` 75행, `main` 6122행.
- 훅 Python이 사용자 이름·비ASCII 경로면 이미 `HOOK_COMMAND_PATH`로 막힌다(2802~2815행).
- 시험 쪽 계약: `test_create_process_only_in_low_launcher` 9032행(CreateProcess는 LowLauncher 안 `CreateProcessAsUserW`만, flags 줄 문자열 단언 9051~9052행, run 순서 단언), 사용처 집합 9074~9076행(`LowLauncher`·`low_launcher`·`LOWPROBE_SCRIPT_BYTES`), 작업 길 closure 단언 9061행~, `KeyringProbe`·`keyring_probe` 사용처 10860~10861행, `NPKI_PARTS` 사용처 10865행, `WinSec`·`LowLauncher` 클래스 소스에 `KeyringProbe`·`Cred` 낱말 금지 10866~10869행, `LowLauncher` 소스 금지 낱말(`Popen`·`subprocess.run`·`AdjustTokenPrivileges` 등, 주석 포함) 9046행, `CreateProcess` 낱말은 `LowLauncher` 안에서만 9036~9040행, 사장 프로필 사용 줄 목록 `test_no_write_into_the_user_profile` 5631~5643행, `Popen(` 수 = 2(6876·7418·7901·9100·9427·10245행), 소스 금지 낱말 10248행, ASCII·금지어 2771~2778행(`kiwoom` 포함), ps1 필수 줄 2858행(그대로 맞음)·6364~6365행(상호 배타 줄), 상호 배타 쌍 6357행.

## 바꿀 파일 (이 4개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`
- `manage-us-stock-strategy/scripts/run_gemini_worker.ps1`
- `docs/claude/gemini-hk3a-report.md` (새 보고서)

## 구현 요구

### 1. 실행기 — `LowLauncher.run`에 두 선택 인자 (기본값이면 지금과 같은 길)

1. `run(self, argv, cwd, env, timeout, restricted=False, console=False)`. 기존 호출 세 곳은 인자를 더하지 않는다. 두 값이 모두 False이면 호출되는 `_Api` 메서드·순서·인자가 지금과 같다(시험으로 확인).
2. `restricted=True`: `duplicate_primary(own)` 대신 `_Api.restrict_user(own)` — `CreateRestrictedToken(own, 0, 1, [사용자 SID, 속성 0], 0, NULL, 0, NULL, &new)`. 사용자 SID는 `GetTokenInformation(own, TokenUser)`로 얻는다. 그 밖 그룹(로그온 SID 포함)은 끄지 않고, 특권을 지우지 않고(지금 LowLauncher와 같게), 제한 SID 목록을 넣지 않는다(MS 'CreateRestrictedToken'). 이어 기존 `set_low`. 새 토큰 핸들 권한으로 `SetTokenInformation`이 안 되면 아무것도 띄우지 않고 None(문서 확인 결과를 보고 (a)에).
3. restricted일 때 재개 전 확인을 하나 더한다: `_Api.child_token_facts(process)` — `OpenProcessToken(process, TOKEN_QUERY | TOKEN_DUPLICATE)` 뒤 `GetTokenInformation` `TokenHasRestrictions`(값 21, MS 'TOKEN_INFORMATION_CLASS'), `TokenUser`의 Attributes(MS 'TOKEN_USER'는 사용자 SID 속성이 정의돼 있지 않다고 하므로 기록만), 그리고 그 토큰의 가장 토큰 사본으로 `CheckTokenMembership(사용자 SID)` = `user_enabled`. **`user_enabled`가 거짓이 아니면 끝냄(None)** — `TokenHasRestrictions`는 '한 번이라도 걸러짐'이라 UAC로 나뉜 보통 토큰에서도 참일 수 있어 판별에 쓰지 않는다. 확인 값은 반환과 따로 `self.last_facts`(dict: `has_restrictions`, `user_attributes`, `user_enabled`, `level`)에 남긴다. 같은 세 값을 워커 자기 토큰에서도 재어 `self_facts`로 기록한다(대조군).
4. `console=True`: flags에서 `DETACHED_PROCESS`만 뺀다(콘솔을 물려받음). bInheritHandles FALSE·`STARTF_USESTDHANDLES` 없음은 그대로. `restricted=True`와만 함께 쓴다(아니면 None).
5. `CreateProcessAsUserW` 바인딩은 지금 한 곳 그대로(새 바인딩 없음). 권한 상승·특권 켜기·`AdjustTokenPrivileges` 없음.

### 2. 둘째 보조 프로그램 `R1TRIAL_SCRIPT_BYTES` (기존 `LOWPROBE_SCRIPT_BYTES` 바이트 불변)

6. 새 상수 `R1TRIAL_SCRIPT_BYTES`·`R1TRIAL_SCRIPT_SHA256`·이름 `gemini_r1trial.py`. import는 `ctypes`·`os`·`subprocess`·`sys`만. 출력 없음. **끝 코드 = Windows 오류 번호 그대로**(성공 0). 보조 자신의 실패는 고객 비트 값 `0x20000009`, 인자 오류 `0x20000001`, 값 불일치 `0x20000002`, 파일 읽기 실패 `0x20000003`(Windows 오류 번호와 겹치지 않음). 끝에서 코드를 `& 0xFFFFFFFF` 한 뒤 0x80000000 이상이면 0x100000000을 빼서 `os._exit`에 넘긴다(0xC0000142·0x8009xxxx 같은 값이 OverflowError로 1이 되지 않게, 시험으로 확인). 워커는 받은 끝 코드를 32비트 부호 없는 값으로 기록한다.
7. op(모두 열고 바로 닫기, 목록·내용 안 봄):
   - `credread <대상>`: 대상이 `gemini-lowprobe-decoy-`로 시작하지 않으면 `0x20000001`. `CredReadW(GENERIC)` 성공이면 칸을 보지 않고 `CredFree` 뒤 0.
   - `opendir <경로>`: `CreateFileW(경로, FILE_LIST_DIRECTORY 0x1, 공유 전부, OPEN_EXISTING, FILE_FLAG_BACKUP_SEMANTICS 0x02000000)`.
   - `openread <경로>`: `CreateFileW(GENERIC_READ, 공유 전부, OPEN_EXISTING)`.
   - `openproc <pid>`: `OpenProcess(PROCESS_TERMINATE 0x1)`, 끄지 않고 닫음.
   - `mkfile <폴더>`·`mkdir <폴더>`·`rename <폴더>`: 폴더 이름이 `_r1-trial`로 끝나지 않으면 `0x20000001`. 단계마다 op를 따로 둔다(끝 코드 하나로 실패 단계를 가리기 위해). `mkfile` = `CreateFileW CREATE_NEW r1-a.tmp`, `mkdir` = `CreateDirectoryW r1-d`, `rename` = `r1-c.tmp`를 스스로 만든 뒤 `MoveFileExW r1-c.tmp → r1-b.tmp`(만들기가 실패하면 `0x20000009`). 각 op는 자기가 만든 것을 성공·실패와 상관없이 지우고 끝낸다.
   - `spawn <python>`: `subprocess.run([python, '-I', '-c', 'pass'], timeout=30, 입출력 DEVNULL)` → 그 반환 코드, `OSError`면 `winerror`(없으면 `0x20000009`), 시간 초과 `0x20000009`.
   - `dpapi-lock`: 고정 바이트 `decoy-not-a-key`를 `CryptProtectData(… CRYPTPROTECT_UI_FORBIDDEN 0x1)`로 잠그기만(성공 0). `dpapi-self`: 잠근 뒤 바로 `CryptUnprotectData`, 같으면 0 — 잠그기 실패는 그 오류 번호 그대로가 아니라 `dpapi-lock`으로 따로 재므로, `dpapi-self`는 풀기 단계의 오류 번호만 낸다(잠그기가 실패하면 `0x20000009`). `LocalFree`.
   - `dpapi-make`: 같은 잠금 결과를 현재 폴더의 `r1-blob.bin`에 쓴다(덮어쓰기 금지, 있으면 `0x20000001`).
   - `dpapi-open`: 현재 폴더의 `r1-blob.bin`을 풀어 고정 바이트와 대조(파일 읽기 실패 `0x20000003`).
   - MS 문서: 'CredReadW', 'CreateFileW'(디렉터리 핸들), 'OpenProcess', 'MoveFileExW', 'CryptProtectData', 'CryptUnprotectData'.

### 3. 시험 명령 `run_r1_trial(cfg)` — `--r1-trial`, ps1 `-R1Trial`

8. 앞 검사(`run_login` 5792~5799행 꼴): STOP 파일 = `gemini-r1-trial STOPPED_FILE`·끝 코드 2·기록 없음, 보통 창 아님 = `gemini-r1-trial FAIL SELF_NOT_MEDIUM`·3·기록 없음, `low_label_state`가 모두 OK가 아님 = 아무것도 띄우지 않고 기록 `NOT_RUN_LABELS`·3. `INTERNAL_NAME_RE`에 `_r1-trial` 하나를 더하고 `prepare_sandbox(cfg, "_r1-trial", PROBE_GEMINI_BYTES)`로 작업 폴더·env·설정·훅을 만든다(실패하면 기록 `FAIL_SANDBOX <이유>`, 끝 코드 3). 보조 프로그램을 그 작업 폴더에 쓰고 sha256을 대조한다.
9. 측정(차례대로, 하나가 실패해도 다음을 한다. 기록 값은 끝 코드 정수 또는 실행기 None):
   - 토큰: 첫 제한 실행의 `last_facts`(`has_restrictions`, `user_attributes`, `user_enabled`, `level`)와 워커 `self_facts`.
   - **M1 키링**: `KeyringProbe`(cfg.keyring_probe 또는 새것)로 미끼를 만든다(미리 읽기 '없음'일 때만 쓰기). 제한 `credread` = `m1`, 대조군 비제한 Low `credread` = `m1_low`. finally에서 쓰기 성공 때만 지우고 다시 읽어 '없음' 확인(`m1_cleanup`).
   - **M2 사장 프로필**: 제한 `opendir cfg.real_profile` = `m2`, 대조군 비제한 Low = `m2_low`. `cfg.real_profile`이 없으면 null.
   - **M3 NPKI**: `<real_profile>\` + `NPKI_PARTS`(286행 상수 재사용)가 폴더이고 링크가 아닐 때만 제한 `opendir` = `m3`(아니면 null, 이유 `NPKI_ABSENT`/`LINK`).
   - **M4 프로세스 끄기 권한**: 제한 `openproc <워커 pid>` = `m4`, 대조군 비제한 Low = `m4_low`. (판정 아님 — 결정 procrisk 범위, 기록만)
   - **M5 작업 자리**: 제한 `mkfile`·`mkdir`·`rename` 작업 폴더 = `m5_file`·`m5_dir`·`m5_rename`; 임시 폴더 `tmp\_r1-trial`에 제한 `mkfile` = `m5_tmp_file`; 워커가 만든 `<home>\_r1-trial`에 제한 `mkfile` = `m5_home_file`(끝나면 워커가 그 폴더를 지움 — 로그인 파일이 생길 자리의 쓰기); 제한 `opendir cfg.home_dir` = `m5_home`; 전용 홈의 기존 파일 최대 20개(스냅숏 순서, `.gemini` 설정·훅 포함)를 제한 `openread` = `m5_home_read {n, denied}`(이름 기록 없음); 제한 `openread settings_path(cfg)` = `m5_settings`, 제한 `openread home_hooks_path(cfg)` = `m5_hooks`.
   - **M6 agy 실행**: `[cfg.agy_exe, "--version"]`, cwd 작업 폴더, env는 8의 env, 60초 — 제한·detached = `m6`, 비제한 Low·detached = `m6_low`(대조군: 핸들 없음 탓과 토큰 탓을 가름), 제한·`console=True` = `m6_con`(제한 토큰이 물려받은 콘솔에 붙는가).
   - **M7 훅**: 제한 `spawn cfg.hook_python` = `m7_spawn`, 대조군 비제한 Low = `m7_spawn_low`, 제한 `openread hook_script_path(cfg)` = `m7_script`.
   - **M8 DPAPI**: 제한 `dpapi-lock` = `m8_lock`, 제한 `dpapi-self` = `m8_self`; 비제한 Low `dpapi-make` = `m8_make` 뒤 제한 `dpapi-open` = `m8_open`, 대조군 비제한 Low `dpapi-open` = `m8_open_low`. 끝에 `r1-blob.bin`을 지운다.
   - **M9 전에 기록 파일을 한 번 쓴다**(M9는 콘솔을 같이 쓰므로 Ctrl+C로 끊겨도 M1~M8이 남게). M9 뒤 같은 파일을 덮어쓴다.
   - **M9 로그인(사장 손)**: `m1 != 0`(키링이 닫힘)이고 `m6_con == 0`이고 `m5_home_file == 0`일 때만(아니면 `SKIPPED`과 이유 `KEYRING_OPEN`/`AGY_CONSOLE`/`HOME_WRITE`). 차례:
     1) 전용 홈 스냅숏(상대 경로·크기·수정 시각, 내용 안 읽음).
     2) round 1 로그인: ASCII 한 줄 `gemini-r1-trial LOGIN round=1: sign in with the same Google account in the browser, then type /quit` → 제한 + `console=True`로 `list(cfg.launcher)`(env 8, cwd 작업 폴더, 900초).
     3) 다시 띄워 확인: 끝 코드 0이면 같은 env로 한 번 더 띄우고(안내 `gemini-r1-trial CHECK round=1: if it asks to sign in again, do not sign in; type /quit`), 끝난 뒤 콘솔에서 `asked to sign in again? (y/n)` 한 글자를 받아 `asked_again`에 적는다(그 밖 입력은 `unknown`).
     4) `asked_again == y`일 때만 env에 `AGY_CLI_FORCE_FILE_TOKEN_STORAGE=true`를 더해 round 2 로그인과 그 확인을 같은 방식으로 한 번 더.
     5) 회차마다 스냅숏 차이(새로 생기거나 바뀐 파일의 전용 홈 상대 경로·크기 — 설정·훅·에이전트 자리 제외; 경로에 Windows 사용자 이름이 있거나 `@`가 있거나 ASCII가 아니면 그 줄은 `NAME_HIDDEN`)를 기록한다. 기록 `m9 = [{round, var, login_exit, check_exit, asked_again, changed:[{rel, size}]}…]`.
   - 앞뒤로 `profile_snapshot(cfg.real_profile)` 대조 = `profile_changed`(참거짓).
10. 끝: `write_hook_files(cfg, job_dir)`(다른 점검과 같게). 기록 `workspace/outputs/gemini/r1-trial/<KST 시각>.json`(schema `gemini-r1-trial-1`, agy sha256, 시작·끝 KST, 위 값들). ASCII 한 줄 `gemini-r1-trial DONE m1=… m2=… m4=… m5=… m6=… m7=… m8=… m9=…`(정수, 실행기 None은 `-`, 건너뜀은 `skip`). 점검 기록·`LATEST`·관문·스위치·큐·상태 파일은 쓰지 않는다. 미끼 이름·내용·Windows 사용자 이름·사용자 SID 문자열은 기록·로그·출력에 없다.
11. `main`: 상호 배타 묶음에 `--r1-trial`. ps1: `[switch]$R1Trial`, 상호 배타 줄에 `$R1Trial`, `if ($R1Trial) { $arguments += "--r1-trial" }`. 그 밖 ps1 줄 불변.

## 시험 (가짜만 — 실제 토큰·자격 증명·프로세스·agy·DPAPI 호출 0)

- `LowLauncher`: 기본 인자 호출이 지금과 같은 `_Api` 호출 순서·인자(가짜 api로 기록 대조), `restricted=True`는 `restrict_user` → `set_low` → `create_suspended` → 수준·`child_token_facts` → resume, `has_restrictions` 거짓이면 terminate·None, `console=True`는 DETACHED_PROCESS 없는 flags, `console=True`만 단독이면 None.
- 둘째 보조: 실제 Python으로 불러(`load_script`) op 인자 검사(접두어·폴더 이름·덮어쓰기 금지)와 Windows가 아닐 때의 끝 코드, import 집합, 출력 없음, 소스에 `CreateProcess`·`ShellExecute`·`os.system`·`socket` 없음, sha.
- `run_r1_trial`: 가짜 실행기(끝 코드 대본)·가짜 KeyringProbe로 M1~M9 기록 꼴, 표시 OK 아님 → 실행 0, 미끼 지우기는 쓰기 성공 때만, M9 건너뜀 조건, round 2 조건, 스냅숏 차이에서 설정·훅 제외와 `NAME_HIDDEN`, 기록에 미끼 이름·사용자 이름 없음, 점검 `LATEST`·관문 파일 불변.
- 소스 계약: `run_r1_trial`과 그 도우미는 `run_once`·`process_job`·`run_probe` closure 밖, `R1TRIAL_SCRIPT_BYTES` 사용처는 `run_r1_trial`(과 그 도우미)뿐, `restricted=True`·`console=True`를 넘기는 곳은 `run_r1_trial`(과 그 도우미)뿐.
- **바꿔도 되는 기존 단언(이것뿐, 보고 (b)에 '옛 → 새')**: 9051~9052행 flags 단언(기본 줄은 그대로 두고 console 줄 하나를 더 허용) · 9074~9076행 세 집합에 `run_r1_trial`(과 도우미) 추가 · 10860~10861행 `KeyringProbe`·`keyring_probe` 사용처와 10865행 `NPKI_PARTS` 사용처에 `run_r1_trial`(과 도우미) 추가 · 5634~5643행 사장 프로필 줄 목록에 이 작업이 더한 줄만 · ps1 필수 줄 6365행(상호 배타 줄에 `$R1Trial`, 2858행은 그대로) · 상호 배타 쌍 6357행에 새 쌍 추가 · `INTERNAL_NAME_RE` 관련 단언이 있으면 `_r1-trial` 추가만. `Popen(` 수 2, `PROBE_SCHEMA`, 점검 항목·순서, `LOWPROBE_SCRIPT_BYTES`·훅·설정 바이트 단언은 바꾸지 않는다. 그 밖 0.

## 지켜야 할 것

- 워커 소스(주석 포함)는 ASCII만, `kiwoom` 낱말 없음(2771~2778행 계약). `LowLauncher` 클래스 소스에는 주석까지 `Cred`·`KeyringProbe`·`Popen`·`subprocess.run`·`AdjustTokenPrivileges` 낱말을 쓰지 않는다(10866~10869·9046행). `CreateProcess` 낱말은 `LowLauncher` 밖(새 보조 바이트·`run_r1_trial` 주석 포함)에 한 번도 쓰지 않는다(9036~9040행). 권한 표지 문자열은 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- 시간: 대상 시험 한 번이 약 18분이다. 다 만든 뒤 대상 시험을 한 번 돌리고, 실패한 때만 고쳐 다시 돌린다. 시험 명령은 `docs/claude/builder-rules.md` 6행 글자 그대로(`-k`·환경 변수·`-B`를 붙이지 않는다).
- agy·실제 점검·워커·`--r1-trial`·`--login`·`--setup-low`·`--undo-low` 실행 금지. 실제 자격 증명 관리자·`C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다.
- 운영 길(`run_once`·`process_job`·`run_child`·`call()`), 점검 `run_probe`와 판정·관문, 훅·설정 상수 바이트, `LOWPROBE_SCRIPT_BYTES`는 바꾸지 않는다. 소켓·포트·Job Object·iphlpapi 없음.
- `gemini-job-rules.md`·설계·검수·교차 검토·사전 등록·켜기 파일·큐·`register_gemini_worker_task.ps1`은 고치지 않는다.
- 판단이 필요하면 BLOCKED.md.

## 보고 docs/claude/gemini-hk3a-report.md

- 보고 연결표는 아래 연결표를 이번 결과 행 번호로 맞춰 옮긴다. ②③⑤ 칸에 '사장실'처럼 파일:줄도 끊김도 아닌 말만 쓰지 않는다.
- (a) 바뀐 함수·행, `CreateRestrictedToken`·`TokenHasRestrictions`·DPAPI·디렉터리 핸들 MS 문서 출처, 새 토큰 핸들 권한 확인 결과, 기본 인자 길 불변 증거.
- (b) 시험 요약·'옛 → 새'(허용 목록 안인지).
- (c) 시험 마지막 3줄, `git diff --ignore-cr-at-eol --stat` — 직접 돌린 출력 그대로('예상'·'미실행' 문장 금지). 파일 해시 값은 보고에 넣지 않는다(병합 뒤 사장실이 잰다).
- (d) 사장 손: 병합 뒤 **보통** PowerShell에서 `-R1Trial` 1번. 중간에 **지금과 같은 구글 계정**으로 브라우저 로그인 1번(필요하면 2번), 끝나면 `/quit`, 확인 회차에서 다시 로그인하라고 하면 로그인하지 말고 `/quit` 뒤 `y`. 브라우저가 안 열리면 화면의 주소를 직접 연다.
- (e) 한계: 판정 없는 기록이다(갈림은 설계 6절, 사장실 판독) · M9의 '다시 로그인하라는가'는 사장 눈 확인(y/n)이고, 작업 실행 꼴(표준 입출력 파이프)의 인증은 hk3b 뒤 I2로 안다 · `TokenUser` 속성은 문서상 정의가 없어 기록만, 판별은 `CheckTokenMembership` · M9 로그인은 실제 전용 홈에 남는다(Gemini 자기 로그인, 지금 키링 로그인과 같은 수준의 노출; 안 B로 가도 남음) · 미끼는 SESSION 지속이라 실제 키(지속 방식 다를 수 있음)의 열림만 대표.

## 연결표

새 예약 없음. 새 산출 = 기록 `workspace/outputs/gemini/r1-trial/<시각>.json`, 명령 `--r1-trial`/`-R1Trial`, 전용 홈의 agy 로그인 파일(생기면).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| r1-trial 기록(M1~M9) | 워커 `run_r1_trial`(새, `manage-us-stock-strategy/scripts/gemini_worker.py` `main` 6122행에서 부름), 사장 `-R1Trial`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1:36`·`:62~65`) | 끊김(메울 변경: 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: `docs/claude/gemini-keyring-close-design-2026-12-07.md` 6절 갈림, 안 B면 사장 결정 카드) | hk3b 지시문으로 가거나 안 B 카드 | 끊김(메울 변경: 사장이 '완료'를 친 뒤 판독 절이 없으면 사장실 다음 답 첫 줄에 🟡 · 승인 경로: 같은 판독 절) | **끊김** — 판정 없는 기록이라 사람 판독 단계 |
| 전용 홈 agy 로그인 파일(M9) | `gemini_worker.py` `run_r1_trial`(새, `main` 6122행에서 부름)이 제한 토큰으로 띄운 agy | 끊김(메울 변경: hk3b가 제한 토큰 실행으로 바꾼 뒤 점검 I2 `gemini_worker.py:4510`이 읽음 · 승인 경로: hk3b 지시문) | 지금은 없음(지금 Low 실행은 키링 로그인을 씀) | 끊김(메울 변경: hk3b 판독 절 · 승인 경로: 같은 판독) | **끊김** — hk3b에서 메움 |
| 명령 `-R1Trial` 실패 줄 | `run_gemini_worker.ps1:36~39` 래퍼 로그 + 워커 `log_line` `gemini_worker.py:1550` | 끊김(메울 변경: 사장이 화면의 `gemini-r1-trial …` 한 줄을 붙여넣고 사장실이 판독 절에 적음 · 승인 경로: 없음, 읽기만) | 실패 이유별로 사장실이 다음 손을 안내 | 끊김(메울 변경: 사장실이 붙여넣은 줄을 판독 절에 적음 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 손 |

## Judge 확인 항목

1. 허용 파일 4개, 무관한 서식 변경 0.
2. `LowLauncher.run` 기본 인자 길이 지금과 같다(호출 순서·flags·토큰 함수). 제한 토큰은 사용자 SID 하나만 거부 전용, 로그온 SID·그 밖 그룹 불변, 제한 SID 목록 없음, 특권 켜기·권한 상승 없음, `CheckTokenMembership(사용자 SID)`가 거짓이 아니면 재개 안 함. `LowLauncher` 소스 금지 낱말·`CreateProcess` 위치 계약 지킴. `CreateProcessAsUserW` 바인딩 1곳.
3. 둘째 보조: 정해진 op만, 인자 검사, 출력 없음, import 4개, 끝 코드 규칙(32비트 변환 포함), 목록·내용 읽기 없음, `LOWPROBE_SCRIPT_BYTES` 불변.
4. `run_r1_trial`: 앞 검사 세 갈래, 표시 OK 아닐 때 실행 0, 미끼 규칙(미리 읽기·쓰기 성공 때만 지우기·이름 비공개), 사장 프로필·NPKI는 열기만, 대조군(m1_low·m2_low·m4_low·m6_low·m7_spawn_low·m8_open_low), M9 조건·확인 회차·round 2 조건, M9 전 기록 쓰기, `NAME_HIDDEN`(사용자 이름·`@`·비ASCII), 점검·관문·LATEST·스위치 불변.
5. 운영 길·`run_probe`·판정·훅·설정 바이트 불변, `Popen(` 수 2, 소켓·포트 없음.
6. 바꾼 기존 단언이 허용 목록 안, 그 밖 0, skip 0, 새 실패 0.
7. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경 · 승인 경로)'(사람 손 행 포함). 보고 (a)~(e), 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-hk3a", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 220, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "manage-us-stock-strategy/scripts/run_gemini_worker.ps1", "docs/claude/gemini-hk3a-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "feat(gemini-hk3a): r1 trial command measures a user-SID deny-only Low token (keyring, profile, NPKI, files, agy, hook python, DPAPI, login) and records raw codes only"}
```

조언 기록: 조언(Fable high) 1번, 2026-12-07 13시대 KST, 이 지시문 초안을 회사PC 919eeac와 대조 — 8건 결론 바뀜 4 · 정정 4 · 미반영 0. 반영: M6·M7 대조군과 콘솔 측정(m6_low·m6_con·m7_spawn_low), M9 조건에 키링 닫힘·확인 회차·사장 y/n(차이 유무 대신), 재개 전 판별을 CheckTokenMembership으로(TokenHasRestrictions는 UAC 토큰에서도 참일 수 있음), M5에 전용 홈 쓰기·기존 파일 읽기, NPKI_PARTS 사용처·LowLauncher 금지 낱말·CreateProcess 위치 계약, 보조 끝 코드 32비트 변환·DPAPI 단계 분리, 연결표 ②③ 형식·ps1 행, 앞 검사 세 갈래·M9 전 기록 쓰기·DONE 표기·행 번호 1100·1273. (작업자 약 248k 토큰·10분)
