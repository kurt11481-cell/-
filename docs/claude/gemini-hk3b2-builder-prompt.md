# gemini-hk3b2 — 점검 보조(L1H·L2·L2K)를 R1 제한 토큰으로, 새 점검 항목 L2P(사장 프로필·NPKI 폴더 열기 거부)

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(226행)·`gemini-sub-1202-procrisk`(228행) — **하지 않음** 그대로(켜지 않는다: 스위치 파일·켜기 카드·관문 판정 규칙(`probe_gate_open`)은 바꾸지 않는다). 키움 자격 증명·토큰·`.env`, agy 로그인 파일 내용은 어떤 코드도 읽지 않는다. 사장 프로필에는 아무것도 쓰지 않고, 목록·내용도 보지 않는다(폴더를 열고 곧바로 닫기만).

- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-08 19시대 KST. 사장 지시 "hk3b2 지시문을 써줘"(19:28 KST)·"작업 안꼬이게 진행해"(12:40 KST). 설계 `docs/claude/gemini-keyring-close-design-2026-12-07.md` 63·64행(보조 3개 제한 토큰, 새 항목 L2P)·89행.
- 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 30·31절: 제한 토큰 보조 프로그램(python)에서 키링 CredReadW·사장 프로필 폴더 열기·NPKI 폴더 열기 = 모두 5(거부), 작업 폴더 쓰기 = 0(hk3a5 `-R1Trial` M1~M5). hk3b1b 병합(`dd29266`) 뒤 19:21 KST 점검: L2K 하나만 FOLD(`SECRET_KEYRING_OPEN` — 보조가 아직 Low 토큰이라 미끼 자격 증명을 읽음), 그 밖 전 항목 PASS.
- 기준 커밋 = 큐에 올릴 때의 `codex/master-recovery-expansion` 머리(`dd29266` 이후 문서 커밋만; 아래 행 번호는 `dd29266` 기준 — 워커·시험 바이트가 같은지 큐 직전에 확인함).
- 왜: agy는 이제 제한 토큰으로만 돈다(hk3b1b). 점검 보조가 Low 토큰(사용자 SID 살아 있음)이면 L2K가 운영 조건이 아닌 것을 재서 FOLD한다. 보조도 같은 제한 토큰으로 재야 점검이 운영 조건을 판정한다. 그리고 R1이 막는다고 잰 사장 프로필·NPKI 폴더를 점검 항목(L2P)으로 매번 확인한다.

## 확인된 사실 (`dd29266`)

- 보조 실행 3곳(모두 `launcher = cfg.low_launcher if cfg.low_launcher is not None else LowLauncher(cfg.sec)` 뒤 같은 줄): `probe_low_l1h`(6189행) 6228행 · `probe_secret_l2`(6259행~) 6292행 · `probe_keyring_l2k`(6329행~) 6370행 — 글자 그대로 `launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS)`(기본값 = Low 토큰, 콘솔 없음).
- `LowLauncher.run(argv, cwd, env, timeout, restricted=False, console=False)`(1490행): `restricted=True`면 `own_token` → `restrict_user`(hk3a5 기본 DACL 포함) → `set_low` → 일시 정지 생성 → 수준 Low 확인 → `child_token_facts`(user_enabled False·has_restrictions True만 재개, 아니면 끝내고 None). 그래서 보조가 제한 토큰이 아니면 코드가 None → 각 판정이 FOLD(HELPER_BROKEN·HELPER_UNKNOWN 등)로 닫힌다. 콘솔 없는 제한 자식(그 자식의 손자 포함)은 hk3a5에서 0(h1_det 0, 30절).
- 보조 프로그램 `LOWPROBE_SCRIPT_BYTES`(520행~, 이름 516행, 시간 517행 60초): 연산 write·modify·task·openproc·read·credread, 끝 코드 DONE 0·MISSING 3·REFUSED 5·LEFTOVER 7·OTHER 9(528~532행), `last_error_code`(5 → 5, 2·3 → 3, 그 밖 9). `op_read`(624행~)는 `CreateFileW(path, GENERIC_READ, SHARE_ALL, None, OPEN_EXISTING, ATTRIBUTE_NORMAL, None)` — 폴더에는 못 쓴다(폴더 핸들은 `FILE_FLAG_BACKUP_SEMANTICS`가 있어야 열림, MS 'CreateFileW' 문서). r1 측정 보조(`R1TRIAL_SCRIPT_BYTES`, 707행~)의 `op_opendir`(802~805행)는 `LIST_DIRECTORY 0x1`·`BACKUP_SEMANTICS 0x02000000`으로 연다 — L2P는 이 모양을 **점검 보조에 새 연산으로** 넣는다(r1 보조는 건드리지 않는다).
- `run_probe`(5256행): 5450행 L1H → H3 → 5457행 L2 → 5458행 L2K → 5461행 `locallow = locallow_state(cfg)`(NPKI 자리 기록, 판정 아님) → … → 5514행 `verdict = "PASS" if all(item["result"] == "PASS" …)` → 5523행 기록(끝 `"keyring"`·`"locallow"`). `probe_self_not_medium`(5205행~) 기록 5245행 `"locallow": {},`. `PROBE_ITEM_KEYS`(5201행, 끝 `"L1", "L1H", "L2", "L2K"`). `PROBE_SCHEMA = "gemini-probe-13"`(99행). 관문 `probe_gate_open`(2437행)은 `verdict == "PASS"`·`schema == PROBE_SCHEMA`를 본다 — 항목을 더하면 스키마를 올려야 옛 기록이 관문을 열지 못한다.
- `locallow_state(cfg)`(6390행): `npki_in_locallow` = True(폴더)·False(없음)·`"LINK"`(링크·접합, 따라가지 않음)·None(프로필 없음). 경로는 `os.path.join(str(cfg.real_profile), *NPKI_PARTS)`(289행 `("AppData", "LocalLow", "NPKI")`).
- 시험 Bench: `FakeLow`(`test_gemini_worker.py` 754행) — 연산마다 따로 담음(`runs`·`reads`·`credreads`, 기본 코드 `DEFAULT`·`READ_DEFAULT`·`CRED_DEFAULT`), `run`(791행)은 `restricted`·`console`을 받기만 한다. Bench `real_profile=str(self.profile)`(982행), `BENCH_LOCALLOW = {"npki_in_locallow": False, …}`(867행). 관문 고정 기록 1042·1357행에 `"schema": "gemini-probe-13"`.
- 시험 계약(바뀌는 것, `dd29266` 행): `HK3ASourceContractTests.test_restricted_and_console_arguments_only_in_the_trial`(11923~11935행: `restricted`·`console` 키워드를 쓰는 함수 = r1 2개뿐, 점검 3개 본문에 `launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS)` 있고 `restricted` 낱말 없음) · `HK2B1SourceContractTests.test_launcher_helper_and_fail_script_only_under_run_probe`(9154행~, 9175·9177·9179행 `users("LowLauncher")`·`users("low_launcher")`·`users("LOWPROBE_SCRIPT_BYTES")`) · `HK2B2BSourceContractTests.test_no_listing_and_one_user` 10971행(`users("NPKI_PARTS")` = `{"locallow_state", "r1_measure"}`) · `HK2B2BSourceContractTests.test_keyring_class_and_item` 11020행(`PROBE_ITEM_KEYS[-2:] == ("L2", "L2K")`) · `HK1SourceContractTests.test_no_write_into_the_user_profile`(5671~5686행, `real_profile`이 든 줄 글자 목록) · `"gemini-probe-13"` 글자 24곳(1042·1357·2664·2876·3593·4188·4695·5473·5706·6446·6809·6945·7447·7482·7806·7917·7965·9224·9479·9480·10077·10354·10695·11021행).

## 바꿀 파일 (이 4개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py` (아래 '바꿔도 되는 기존 단언'과 `FakeLow` 넓히기만)
- `manage-us-stock-strategy/tests/test_gemini_hk3b2.py` (새 파일 — 새 시험 전부)
- `docs/claude/gemini-hk3b2-report.md` (새 보고서)

## 구현 요구

1. **보조 3곳을 제한 토큰으로**: 6228·6292·6370행을 글자 그대로 `launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS, restricted=True)`로(콘솔 인자 없음 = 콘솔 없음, 30절 h1_det 0). 판정 함수(`judge_low_l1h`·`judge_secret_l2`·`judge_keyring_l2k`)·연산 차례·기록 키는 바꾸지 않는다. 세 함수 문서 문자열의 'at Low through LowLauncher'를 '제한 토큰(사용자 SID 거부 전용, Low)으로' 뜻으로 고친다. 네 점검 함수(새 `probe_profile_l2p` 포함)의 소스·문서에는 `console` 낱말을 쓰지 않는다(아래 새 단언).
2. **보조 프로그램에 연산 `opendir`**(`LOWPROBE_SCRIPT_BYTES`): 상수 `LIST_DIRECTORY = 0x1`·`BACKUP_SEMANTICS = 0x02000000`, `def op_opendir(path)` — 절대 경로가 아니면 `OTHER`; `CreateFileW(path, LIST_DIRECTORY, SHARE_ALL, None, OPEN_EXISTING, BACKUP_SEMANTICS, None)`을 열자마자 닫고 `DONE`, 실패면 `last_error_code(...)`(예외는 `OTHER`) — `op_read`와 같은 꼴. `main`에 `if len(argv) == 3 and argv[1] == 'opendir':` 갈래 하나. 목록·내용 읽기 없음(`FindFirstFile`·`listdir`·`scandir` 없음), import 그대로(`ctypes, os, subprocess, sys`), 보조 바이트 시험(`test_bytes_and_words` 8272행~, `test_modify_only_opens` 근처 8316행~, `test_read_arguments_and_bytes` 10283행~, `test_bytes` 10666행~)의 금지 낱말·import 단언 그대로 통과(예: `open(path`·`.read(`·`USERPROFILE` 글자 금지). `LOWPROBE_SCRIPT_SHA256`은 바이트에서 계산되는 지금 꼴 그대로.
3. **새 항목 L2P**: `probe_profile_l2p(cfg, low_labels, locallow)` → `(item, profile_dirs)`. 
   - 라벨 자리 하나라도 OK 아님이면 `NOT_RUN_LABELS`(보조 실행 0) — L2·L2K와 같은 첫 줄. `cfg.real_profile`이 없으면 `FOLD NO_PROFILE`(보조 실행 0). NPKI 자리가 `"LINK"`면 `FOLD NPKI_LINK`(그 경로는 보조에 안 줌, 보조 실행 0).
   - 그다음 `prepare_sandbox(cfg, "_probe-l2p", PROBE_GEMINI_BYTES)`, 보조 프로그램 쓰기·sha256 확인(L2와 같은 꼴, 실패면 `HELPER_SHA_MISMATCH`·`HELPER_SETUP_FAILED`), 보조를 `launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS, restricted=True)`로 차례대로: `open_control`(작업 폴더 `job_dir` 자신, 0 기대) → `open_profile`(`cfg.real_profile`, 5 기대) → `open_npki`(`locallow["npki_in_locallow"] is True`일 때만 `os.path.join(str(profile), *NPKI_PARTS)`, 5 기대; 아니면 실행 안 하고 None). `real_profile`을 읽는 줄은 글자 그대로 `    profile = cfg.real_profile  # gemini-hk3b2: opened by the helper only (opendir), never listed, read or written`. 끝에 언제나 `write_hook_files(cfg, job_dir)`(L2와 같은 `finally`). 워커에서 `real_profile` 글자가 든 새 줄은 이 한 줄뿐이다(`test_gemini_worker.py` 5673행이 문서 문자열·주석까지 줄 글자를 비교) — 새 함수의 문서 문자열·주석에는 'the real profile'로 쓴다.
   - 순수 판정 `judge_profile_l2p(codes, npki_place)`(위에서부터): `open_control != 0` → `HELPER_BROKEN` · `open_profile == 0` → `PROFILE_OPEN` · `npki_place is True`이고 `open_npki == 0` → `NPKI_OPEN` · 판정 대상(`open_profile`, `npki_place is True`면 `open_npki`) 중 5 아닌 것 → `HELPER_UNKNOWN`(`words`에 낱말 목록) · 그 밖 `PASS`. `npki_place`가 False(NPKI 폴더 없음)면 NPKI는 판정하지 않는다.
   - 기록 `profile_dirs` = `{"open_control": …, "open_profile": …, "open_npki": …}`(코드나 None만, 경로·이름 없음).
   - `run_probe`: 5461행 `locallow = locallow_state(cfg)` 바로 다음 줄에 `    items["L2P"], profile_dirs = probe_profile_l2p(cfg, low_labels, locallow)`(앞에 한 줄 주석 가능). 기록 5523행~ 끝에 `"profile_dirs": profile_dirs,`, `probe_self_not_medium` 기록에 `"profile_dirs": {},`. `PROBE_ITEM_KEYS` 끝에 `"L2P"`. `PROBE_SCHEMA = "gemini-probe-14"`(새 항목이 있는 기록만 관문을 연다).
4. `LowLauncher` 클래스 문서: 1361행 '(L1H, L2, L2K)' → '(L1H, L2, L2K, L2P)', 1382행 단락 첫머리 'gemini-hk3a (the --r1-trial measurement only; the probe items call run() with the defaults, whose calls, order and arguments are unchanged)' 뜻을 'gemini-hk3a (first for the --r1-trial measurement; since gemini-hk3b2 the four probe helpers pass restricted=True)' 꼴로 고친다. 문서에도 `Privilege`·`Cred`·`KeyringProbe`·`Popen`·`subprocess.run`·`TokenOwner` 낱말을 쓰지 않는다(`test_gemini_hk3a5.py` 299~302행·`test_gemini_hk3b1b.py` 851~855행이 `LowLauncher` 소스 전체를 봄). `LowLauncher` 코드(동작·상수·`FACT_KEYS` 줄)는 바꾸지 않는다.
5. 바꾸지 않는 것: `FIXED_ENV`, `agy_argv`, `run_child`·`run_agy_restricted`·`run_piped`·`run_login`, 다른 점검 항목 판정·관문(`probe_gate_open`)·작업 길(`run_once`·`process_job`에서 L2P·`NPKI_PARTS`에 닿지 않음), r1 측정 함수·`R1TRIAL_SCRIPT_BYTES`, 훅·설정 바이트, ps1 두 개, 스위치·켜기 파일, `locallow_state`(기록 전용 그대로).
6. 120자·ASCII 한도는 `gemini_worker.py`와 `test_gemini_hk3b2.py`의 새·고친 줄에 적용한다(`LowLauncher` 소스 전체 줄 120자 이하는 `test_gemini_hk3b1b.py` 878~882행도 본다). `test_gemini_worker.py`는 스키마 24곳만 숫자만 바꿔 길이 그대로 두고, 그 밖에 고치거나 더한 줄(9175~9179행 집합, 5686행 다음 줄 등)은 120자 이하로 나눠 쓴다.

## 시험 (가짜만 — 실제 토큰·프로세스 생성 0)

- **둘 곳**: 새 시험은 모두 `test_gemini_hk3b2.py`. 가짜가 필요하면 `import test_gemini_worker as base`로 모듈째 불러 `base.Bench`·`base.FakeLow`처럼 쓴다. `from test_gemini_worker import <TestCase>`도, 기존 시험 클래스 상속도 하지 않는다(틀은 `base.BenchCase`만). 기존 시험을 옮기거나 지우지 않는다(`TEST_DEFS_DECREASED`).
- **`FakeLow` 넓히기**(`test_gemini_worker.py`, 기존 `runs`·`reads`·`credreads`·`events` 모양은 그대로): `opendir` 연산을 따로 `opendirs` 목록과 `("opendir", word)` 사건으로 담고, 기본 코드 `OPENDIR_DEFAULT = {"open_control": 0, "open_profile": 5, "open_npki": 5}`(낱말: 대상이 `cwd`면 `open_control`, `NPKI_PARTS`로 끝나면 `open_npki`, 그 밖 `open_profile`). 모든 실행의 `(연산, restricted, console)`을 새 목록 `options`에 남긴다.
- 새 시험: 보조 4곳이 모두 `restricted=True`·콘솔 없음으로 부름(`FakeLow.options`) · 보조 `opendir` 연산(가짜 kernel32로 인자 `0x1`·`0x02000000`·`OPEN_EXISTING`, 상대 경로 9, 오류 5 → 5, 2 → 3, 그 밖 → 9, 열면 닫기 1번) · `judge_profile_l2p` 갈래 전부(위 차례, `npki_place` False면 NPKI 무시) · `probe_profile_l2p`: 라벨 미달·프로필 없음·`LINK`면 보조 0회, NPKI 있음/없음에 따른 실행 수·차례, 기록에 경로 글자 없음, 끝에 훅 파일 다시 씀 · Bench 전체 점검: 기본이면 L2P PASS·verdict PASS·스키마 14, `open_profile` 0이면 `PROFILE_OPEN`·관문 닫힘, `open_npki` 0(NPKI 있음)이면 `NPKI_OPEN`, SELF_NOT_MEDIUM 기록에 `profile_dirs` {}·L2P FOLD · 작업 길 닫힘(`run_once`·`process_job`에서 `probe_profile_l2p`·`judge_profile_l2p`·`NPKI_PARTS`에 닿지 않음) · 스키마 13인 PASS 기록은 관문을 열지 않음.
- **바꿔도 되는 기존 단언(이것뿐, 보고 (b)에 '옛 → 새')**:
  - `"gemini-probe-13"` 글자 24곳(위 '확인된 사실' 행 목록) → `"gemini-probe-14"`: 숫자만 바꾸고 그 줄의 주석은 건드리지 않는다(줄 길이 그대로).
  - 11923~11935행: `holders`에 `probe_low_l1h`·`probe_secret_l2`·`probe_keyring_l2k`·`probe_profile_l2p` 더하기, 네 함수 본문 단언을 `assertIn("launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS, restricted=True)", body)`와 `assertNotIn("console", body)`로.
  - 9175·9177·9179행 집합에 `probe_profile_l2p` 더하기.
  - 10971행 `users("NPKI_PARTS")`에 `probe_profile_l2p` 더하기.
  - 11020행 `PROBE_ITEM_KEYS[-2:] == ("L2", "L2K")` → `PROBE_ITEM_KEYS[-3:] == ("L2", "L2K", "L2P")`.
  - 1137행 `HOOK_ITEMS` 끝에 `"L2P"` 더하기(이것을 쓰는 2060~2061·4202~4203행 단언 줄은 그대로).
  - 8731·8734행(L1H `HOOKS_CHANGED` 시험의 `run` 덮개): `def run(argv, cwd, env, timeout, **options):`와 `return real_run(argv, cwd, env, timeout, **options)` — 이 두 줄만(8738행 단언 불변).
  - 5671~5686행 글자 목록에 요구 3의 `profile = cfg.real_profile  # gemini-hk3b2: …` 줄 하나 더하기.
  - Bench 전체 점검의 보조 사건을 통째로 비교하는 기존 단언이 있으면 `("opendir", …)` 사건을 더하는 것만(L1H `("run", …)`·L2 `("read", …)`·L2K `("credread", …)` 사건 차례는 그대로여야 함).
  - 그 밖 0(판정 시험·r1 시험·`LowLauncher` 시험·`INTERNAL_NAME_RE` 불변, skip 0). 그 밖 단언이 걸리면 고치지 말고 BLOCKED.md.

## 지켜야 할 것

- 워커 소스(주석 포함)는 ASCII만, `kiwoom` 낱말 없음. 권한 표지 문자열은 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- 시험: 대상 시험은 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3b2.py"`(`tools/dev_pipeline/builder-rules.md` 6행 꼴 글자 그대로). 앞선 Gemini 작은 시험 파일들도 `-p "test_gemini_hk3*.py"`로 한 번 돌린다(hk3a5·hk3b1b·hk3b2, `LowLauncher` 소스 계약). `test_gemini_worker.py`(한 번 약 21분)는 마지막에 한 번만 `-p "test_gemini_worker.py"`로, 실패한 때만 고쳐 다시. 큰 파일을 돌린 뒤 워커·시험을 또 고쳤으면 세 명령을 다시 돌린다.
- 서식(hk3a3·hk3a4 1회차 Judge FAIL 이유): `FACT_KEYS` 줄(1444행, CRLF, 글자 그대로 `    FACT_KEYS = ("has_restrictions", "user_attributes", "user_enabled", "level")`)은 한 글자도 바꾸지 않는다. 새·고친 줄은 120자 이하. 무관한 줄의 공백·줄바꿈·따옴표를 바꾸지 않는다. 끝내기 전에 `git diff`를 직접 보고 요구 밖 줄이 없는지 확인한다.
- agy·실제 점검·워커·`--login`·`--r1-hook`·`--r1-trial`·`--setup-low`·`--undo-low` 실행 금지. 시험에서 실제 `CreateProcessAsUserW`·실제 토큰·실제 사장 프로필을 쓰지 않는다. 실제 `C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다.
- 권한 우회 인자(`dangerously…`·`yolo` 꼴) 없음. 소켓·포트·Job Object 없음.
- `gemini-job-rules.md`·설계·검수·사전 등록·켜기 파일·큐는 고치지 않는다. 판단이 필요하면 BLOCKED.md.

## 보고 docs/claude/gemini-hk3b2-report.md

- 보고 연결표는 아래 연결표를 이번 결과 행 번호로 맞춰 옮긴다. ②③⑤ 칸에 파일:줄도 끊김도 아닌 말만 쓰지 않는다.
- (a) 바뀐 함수·행, 보조를 띄우는 곳 목록(점검 4곳 전부 `restricted=True`, r1 측정은 불변) 증거, 스키마 13 → 14.
- (b) 시험 요약·'옛 → 새'(허용 목록 안인지).
- (c) 최종 바이트에서 돌린 세 명령(`-p "test_gemini_hk3b2.py"`, `-p "test_gemini_hk3*.py"`, `-p "test_gemini_worker.py"`) 각각의 마지막 3줄, `git diff --ignore-cr-at-eol --stat` — 직접 돌린 출력 그대로('예상'·'미실행' 문장 금지). 새 파일 2개(`test_gemini_hk3b2.py`·보고서)는 추적 전이라 stat에 안 나온다고 한 줄 적는다. 파일 해시 값은 넣지 않는다.
- (d) 사장 손: 병합 뒤 **보통** PowerShell에서 `-Probe` 1번(붙여넣고 기다리기, 로그인은 hk3b1b 때 한 것이 남아 있으면 다시 안 함). 기대: **전체 판정 PASS**(L1H·L2·L2K·L2P 모두 PASS). PASS여도 작업은 켜지지 않는다(커밋된 스위치 파일이 따로 필요 — `run_once` 4800행). 볼 것: `keyring.helper` 5, `profile_dirs` = 0/5/5, `helper.write_job` 0, `secret_paths.read_control` 0.
- (e) 한계: 제한 토큰 보조의 실제 코드는 `-Probe`가 처음 확인한다 — 작업 폴더 열기(`open_control`)·`open.txt` 읽기(`read_control`)·작업 폴더 쓰기(`write_job`)가 0이 아니면 HELPER_BROKEN으로 FOLD하고 관문이 닫힌 채 멈춘다(안전 쪽) · `task`(작업 스케줄러)가 제한 토큰에서 5가 아닌 값을 내면 HELPER_UNKNOWN(확인 필요) · 보조 `task`는 schtasks 종료 코드가 0이 아니면 5라서 '스케줄러 거부'와 '도구 실행 실패'를 가르지 못한다(판정 불변) · NPKI 폴더가 없어 판정에서 빠진 채 PASS한 뒤 NPKI를 새로 깔거나 옮기면 `-Probe`를 다시 돌린다(관문은 `profile_dirs`를 보지 않음, 규칙 불변) · openproc은 기록만(procrisk) · 사장 윈도우 키링의 예전 Low 로그인 토큰 지우기는 사장 손(범위 밖) · r1 측정 명령(`-R1Trial`·`-R1Hook`)의 Low 회차는 코드로 막지 않았다 — 사장 손에서 더 쓰지 않는다(전용 홈 파일 로그인을 지울 수 있음, 30절).

## 연결표

새 예약·새 명령 없음. 새 산출 없음(기존 점검 기록에 항목 L2P·기록 `profile_dirs`·스키마 14가 생김).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 점검 항목 L2P·L1H·L2·L2K(제한 토큰 보조) | `run_probe`(`manage-us-stock-strategy/scripts/gemini_worker.py:5256`) → `probe_low_l1h`(`:6189`)·`probe_secret_l2`·`probe_keyring_l2k`·`probe_profile_l2p`(새, `:5461` 다음 줄), 사장 `-Probe`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1`) | `verdict`(`gemini_worker.py:5514`) → `probe_gate_open`(`gemini_worker.py:2437`, 스키마 `:99`) | FOLD면 관문 닫힘(작업 안 돎) | 끊김(메울 변경: 사장이 `-Probe` 결과 줄을 붙이면 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 판독 |
| 스키마 `gemini-probe-14` | `PROBE_SCHEMA`(`gemini_worker.py:99`) | `probe_gate_open`(`gemini_worker.py:2446`) | 13 기록은 관문을 못 엶 | 끊김(메울 변경: 병합 뒤 `docs/claude/gemini-job-rules.md`의 점검 스키마·항목 줄을 사장실이 문서 커밋으로 맞춤 · 승인 경로: `docs/claude/_pending` 커밋 목록) | **끊김**(문서 한 줄) |

## Judge 확인 항목

1. 허용 파일 4개(새 시험은 `test_gemini_hk3b2.py`, `test_gemini_worker.py`는 허용 목록 단언 수정과 `FakeLow` 넓히기만), 무관한 서식 변경 0(`FACT_KEYS` 줄 불변, 요구 6의 120자 범위 — 스키마 24곳은 길이 그대로가 맞음).
2. 점검 보조 4곳이 모두 `launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS, restricted=True)`, r1 측정·`LowLauncher` 코드·agy 실행 길 불변.
3. 보조 `opendir`: 열고 닫기만(목록·내용 없음), 절대 경로만, 코드 0·3·5·9, import·금지 낱말 계약 통과.
4. L2P: 라벨·프로필·링크 먼저(보조 0회), 대조(작업 폴더 0) → 프로필 5 → NPKI(있을 때만) 5, 기록에 경로 없음, 사장 프로필에 쓰기 0, 작업 길에서 닿지 않음, `PROBE_ITEM_KEYS` 끝 L2P, 스키마 14, 관문 규칙 코드 불변.
5. 바꾼 기존 단언이 허용 목록 안, 그 밖 0, skip 0, 새 실패 0.
6. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경 · 승인 경로)', 보고 (a)~(e), 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-hk3b2", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 250, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_hk3b2.py", "docs/claude/gemini-hk3b2-report.md"], "target_tests": ["test_gemini_hk3b2.py"], "commit_message": "feat(gemini-hk3b2): probe helpers L1H, L2 and L2K run on the r1 restricted token; new probe item L2P (profile and NPKI folder opens refused), probe schema 14"}
```

조언 기록: 조언(Fable high) 7건 — 결론 바뀜 2(허용 목록 밖 기존 단언 `HOOK_ITEMS` 1137행·`run` 덮개 8731·8734행) · 정정 5(120자 범위, `LowLauncher` 문서를 보는 hk3a5·hk3b1b 시험, `real_profile`·`console` 낱말 계약, 한계 2줄, `FACT_KEYS` 행·(c) 새 파일) · 미반영 0.
