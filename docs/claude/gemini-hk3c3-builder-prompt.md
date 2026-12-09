# gemini-hk3c3 — Gemini 작업은 Antigravity 앱이 꺼진 때만(F1) · L2P에 자격 증명 폴더 4곳(F2) · 관문에 워커 sha·점검 나이·비밀 목록 sha(F3)

부딪히는 결정: active-decisions.md `gemini-c9-appoff-1209`(사장 결정 카드 2026-12-09 06:46:01 KST '미뤄도 됨(앱 꺼진 때만 실행)') — 이 결정이 215행 `gemini-sub-1202-loosen`의 '앱 열어도 실행' 중 **작업 실행 부분**을 바꾼다(점검 `-Probe`는 그대로 앱 켠 채 돈다). `gemini-sub-1202-hookdeny`(226행)·`gemini-sub-1202-procrisk`(228행) 하지 않음 그대로 — **켜지 않는다**(스위치 파일·켜기 카드 없음). 키움 자격 증명·토큰·`.env`, agy 로그인 파일, 사장 프로필 안의 어떤 파일 내용도 읽지 않는다. 사장 프로필에는 아무것도 쓰지 않고 목록도 보지 않는다(폴더를 열고 곧바로 닫기만, 워커는 있는지·링크인지만 봄).

- 다시 올림 2(2026-12-09 10시대 KST): `gemini-hk3c2`가 BLOCKED — L2P 키 `open_vault`의 `vault` 글자가 `test_gemini_worker.py` 10281~10283행(점검 기록·로그 전체에 `vault` 글자 금지, Bench 비밀 폴더 이름)에 걸림. 그 단언은 그대로 두고 키 이름을 `open_locker`(Windows 자격 증명 보관함 `Local\Microsoft\Vault`)로 바꿨다. 새 키·기록·로그·보고서에 `vault`·`fake-` 글자를 쓰지 않는다(10097행도 로그에서 같은 낱말 금지). 경로 조각 `"Vault"`는 워커 소스 상수에만 둔다.
- 다시 올림(2026-12-09 09시대 KST): 첫 실행 `gemini-hk3c`가 07:45 KST 자동 코어 결정 기록 쓰기와 겹쳐 `STOP_MAIN_TOUCHED`(Builder 결과 없음, `docs/claude/dev-runs/gemini-hk3c.md`). 내용은 같다.
- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-09 07시대 KST. 근거 = 사전 등록 초안 `docs/claude/gemini-c9-prereg-2026-12-09.md` 4-1·4-2·9절, Opus · xhigh 교차 검토 `docs/claude/gemini-c9-prereg-xreview-2026-12-09.md` Q1(F1)·Q2(F2)·Q6(F3).
- 기준 커밋 = 큐에 올릴 때의 `codex/master-recovery-expansion` 머리(`466c042` 이후 문서 커밋만). 아래 행 번호는 `466c042` 기준. `gemini_worker.py`는 `e1b8112` 이후 바뀌지 않았다.
- 왜: 127.0.0.1에서 사장 Antigravity 앱(보통 무결성)이 Low·제한 토큰 요청을 받는지 재지 않았으므로 '받는다'고 가정한다(F1). 키움 앱 키의 디스크 사본 자리를 제한 토큰이 못 여는지는 프로필 뿌리 열기 5로 추론만 했다(F2). 관문은 점검 나이·워커 코드·비밀 목록 내용을 보지 않는다(F3).

## 확인된 사실 (`466c042`)

- `Config.__init__`(2301행~) 키워드 끝 줄 2307행 `low_launcher=None, monotonic=None, sleep=None, keyring_probe=None, agy_runner=None):`. 2305행(`parent_windir, real_profile, …`)은 `test_no_write_into_the_user_profile`(`test_gemini_worker.py` 5730행~)가 글자로 비교한다 — 건드리지 않는다. 운영 값은 `Config.production()`(2345행), `main`이 `Config.production()`(7700행).
- 시험의 `gw.Config(` 생성 3곳: `test_gemini_worker.py` 1035행(Bench), 1543행, 9486행.
- `run_once`(4818행~): 1 STOP 파일 → 1b 자기 Medium → 2 스위치 → **3 관문(4833~4836행)** → 4 리뷰·메타 → 5 걸쇠 → 6 거절률·유출 → 7 하루 한도 → 8 큐(`process_job`).
- `process_job`(4697행~): 4752행 `SENDING`·4754행 메타 쓰기(보내기 전) → 4755행 `outcome = run_child(…)` → 훅 확인 → `status, tool_denied = classify(…)` → 메타 칸 → 4796행 `if status == "SUCCESS":`에서 `result.md` 쓰기 → 4800~4808행 사본 갈래(`HOOK_STOP`·`LOW_STOP`·`INTEGRITY_UNKNOWN`·그 밖 `place_copies`) → 메타 쓰기·로그. 정확히: `classify` 4763~4764행, `meta["status"] = status` 4766행, 사본 갈래 4800~4808행. 메타가 있는 id는 큐에서 빠지고(4606~4607행), `sent` True는 하루 한도에 센다(4886~4887행). `review_stats`(2715행)가 메타 상태를 센다.
- `is_under(child, parent)`(2418~2424행, normcase·abspath·commonpath, 다른 드라이브 = False).
- `probe_gate_open`(2465~2507행): verdict·스키마·strict·agy sha·설정 sha·훅 바이트(`hooks_sha256` — 훅 프로그램 포함)·Low 표시·비밀 목록(`list` OK, `gone`·`children_unlabelled`·`too_broad` 0, 줄 수 같음, `check_low_labels`). 점검 나이·워커 파일·목록 내용은 보지 않는다. 시험의 관문 열림 고정 기록 = `test_gemini_worker.py` 1099~1103행(Bench 메서드)·1415~1419행.
- `run_probe`(5285행~) 기록 5555~5594행(끝 `"profile_dirs": profile_dirs,`), `probe_self_not_medium`(5233행~) 기록 5274행 `"profile_dirs": {},` — 두 기록의 키 집합이 같아야 한다(`test_gemini_worker.py` 6868행 `set(latest) == set(full_record)`). `kst_stamp`(2370행)·`parse_kst`(2374행)·`sha256_file`(2383행)·`secret_list_path`(3414행)·`_is_reparse`(3365행).
- `judge_profile_l2p(codes, npki_place)`(6447행)·`probe_profile_l2p(cfg, low_labels, locallow)`(6466행): 라벨·프로필·NPKI 링크 먼저(보조 0회) → `prepare_sandbox` → 보조 `opendir`를 `restricted=True`로 `open_control`(작업 폴더) → `open_profile`(프로필 뿌리) → `open_npki`(있을 때만). `profile = cfg.real_profile  # gemini-hk3b2: …` 줄은 이 함수에 한 번만(`test_gemini_hk3b2.py` 484~495행).
- `FakeLow.word`(`test_gemini_worker.py` 824행~) opendir 낱말: cwd → `open_control`, `NPKI_PARTS`로 끝남 → `open_npki`, 그 밖 → `open_profile`. `OPENDIR_DEFAULT`(808행).
- `test_gemini_hk3b2.py` 213·229·372·405행이 `profile_dirs`를 통째로 비교하고(3키) 348행이 `sorted(record)` 3키를 본다. 277·284·295·316행은 조기 반환(라벨·NPKI_LINK·NO_PROFILE·sandbox 실패) 때 `{}`를 단언한다. 188~190행은 `judge_profile_l2p` 소스(문서 포함)에 `cfg`·`launcher`·`os.`·`Path`·`write`·`log_line`·`print(`를, 503~506행은 `probe_profile_l2p` 소스에 `listdir`·`scandir`·`walk(`·`open(`·`mkdir`·`makedirs`·`remove`·`set_label`·`log_line`·`print(`·`write_json`·`glob`·`iterdir`·`LowLauncher(cfg.sec).run`을 금지하고, 464행은 `launcher.run(` 1번, 527~529·535~539행은 줄 120자·ASCII를 본다. 4키는 `gemini_worker.py` 6490행 `profile_dirs.update(…)` 자리에서만 더한다.
- `test_gemini_worker.py` 10059~10060행은 비밀 목록을 `[vault, secret_file]` 2줄로 다시 쓰고 관문 열림을 단언한다. Bench 처음 목록은 주석·빈 줄이 든 4줄(1002행, 쓰기 1082~1085행)이다.
- 작업 트리의 `test_gemini_worker.py`는 줄끝만 다르다(`git diff --ignore-cr-at-eol --stat` 0) — 이 파일은 LF 허용, 보고에는 `git diff --ignore-cr-at-eol --stat`.

## 바꿀 파일 (이 5개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py` (아래 '바꿔도 되는 기존 단언'·Bench 주입·`FakeLow.word` 넓히기만)
- `manage-us-stock-strategy/tests/test_gemini_hk3b2.py` (213·229·348·372·405행 `profile_dirs` 비교에 새 4키만)
- `manage-us-stock-strategy/tests/test_gemini_hk3c.py` (새 파일 — 새 시험 전부)
- `docs/claude/gemini-hk3c3-report.md` (새 보고서)

## 구현 요구

### F1 앱이 켜져 있으면 작업 안 함

1. 상수 `APP_PROCESS_NAMES = ("antigravity.exe", "language_server.exe")`(소문자 비교) — 사장 Antigravity 앱 `Antigravity.exe`와 그 일꾼 `resources\bin\language_server.exe`(사장실 분석 `antigravity-app-rea-2026-12-07.md` 4·10·11행).
2. `def app_running(work_root, kernel=None)` → `True`(켜짐)·`False`(없음)·`None`(모름). kernel32(`ctypes.WinDLL("kernel32", use_last_error=True)`, 시험은 `kernel`로 가짜 주입)의 `CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS 0x2, 0)` → `Process32FirstW`/`Process32NextW`(`PROCESSENTRY32W`)로 실행 파일 이름만 훑는다. 이름이 목록에 있으면 `OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION 0x1000, False, pid)` + `QueryFullProcessImageNameW`로 전체 경로를 받아, **`is_under(경로, work_root)`가 참이면 건너뛴다**(워커 자신의 agy가 띄운 같은 이름 자식을 앱으로 세지 않음; 앞글자 비교 금지). 열기·경로 받기가 실패하거나 경로가 비었으면 **켜짐으로 센다**(닫힘 쪽). 스냅샷 실패·`WinDLL` 없음·예외는 `None`. 핸들은 모두 닫는다. 프로세스를 끄거나 고치거나 메모리를 읽는 호출, 하위 프로세스(`subprocess`·`tasklist`)는 쓰지 않는다 — `Popen` 수 그대로.
3. `Config.__init__` 키워드 끝에 `app_check=None`(2307행을 120자 이하로 나눠도 됨, 2305행은 그대로) → `self.app_check = app_check`(주석: 시험이 가짜를 넣음, None = `app_running(work_root)`). 작은 함수 `check_app(cfg)` → `cfg.app_check()` 또는 `app_running(cfg.work_root)`.
4. `run_once` 3번(관문) 바로 다음에 **3b**: `running = check_app(cfg)`; `running is not False`면 `log_line(cfg, now, None, "APP_RUNNING", detail=None if running else "unknown")` 후 `return 0`. 큐·메타·걸쇠·상태 파일을 건드리지 않는다(작업은 미뤄질 뿐, 다음 실행에서 다시 본다).
5. `process_job`: `classify`(4763~4764행) 바로 다음, `meta["status"] = status`(4766행) **앞**에서 `app_end = check_app(cfg)`; `status == "SUCCESS"`이고 `app_end is not False`면 `status = "APP_RUNNING_END"`(결과를 버림: `result.md` 안 씀, 사본 갈래에 `elif status == "APP_RUNNING_END":` → `copy_ok None, copy_reason "APP_RUNNING"`, `HOOK_STOP`·`LOW_STOP` 갈래보다 뒤). 다른 상태(걸쇠가 되는 것 포함)는 바꾸지 않는다. 메타에 `meta["app_running_end"] = app_end`. 로그는 기존 상태 줄이 `APP_RUNNING_END`를 적는다. 걸쇠·`LATCH_STATUSES`·`meta_latch_reason`은 바꾸지 않는다.
6. 점검(`run_probe`)·`-Login`·r1 측정은 앱 확인으로 판정·중단하지 않는다(결정 범위 = 작업 실행). 단 `run_probe` 기록에 **판정 없는 기록 전용 칸** `"app_seen"`(점검 시작 때 `check_app(cfg)` 값 True/False/None, 1번 부름)을 더한다 — 켜기 전에 이름 두 개·제외 규칙을 실측하려는 것. `probe_self_not_medium` 기록은 `"app_seen": None`(키 집합 같게). 관문·`verdict`는 이 칸을 보지 않는다.

### F2 L2P에 자격 증명 폴더 4곳

7. 상수 `CRED_PLACES = (("open_cred_roaming", ("AppData", "Roaming", "Microsoft", "Credentials")), ("open_protect", ("AppData", "Roaming", "Microsoft", "Protect")), ("open_cred_local", ("AppData", "Local", "Microsoft", "Credentials")), ("open_locker", ("AppData", "Local", "Microsoft", "Vault")))`(줄 120자 이하로 나눔).
8. `probe_profile_l2p`: 이미 있는 `profile` 변수로 각 경로를 만든다(**`real_profile` 글자가 든 새 줄 없음**). 워커(Medium)는 각 자리가 폴더인지·링크(`_is_reparse`)인지만 본다(목록·내용 없음). 하나라도 링크면 `FOLD CRED_LINK`(그 경로는 보조에 안 줌; NPKI_LINK와 같은 자리, 보조 0회). 4키 None은 6490행 `profile_dirs.update(…)` 자리에만 더한다(라벨·NO_PROFILE·NPKI_LINK·CRED_LINK·sandbox 실패의 조기 반환은 `{}` 그대로). 폴더가 있는 자리만 `open_npki` 다음 차례로 기존 `plan` 반복에 넣어 보조 `opendir`(`restricted=True`)를 부른다(`launcher.run(` 글자는 1번 그대로). 없는 자리는 None으로 두고 판정하지 않는다. 문서 문자열에 4곳과 '폴더 열기만'을 적되, 두 함수의 문서·주석·코드에 위 '확인된 사실'의 금지 낱말(`written`·`open(` 꼴 포함)을 쓰지 않는다.
9. `judge_profile_l2p(codes, npki_place, cred_present=())`: 기존 차례 뒤 `NPKI_OPEN` 다음에 `cred_present` 안의 낱말 중 코드 0이 있으면 `FOLD CRED_OPEN`(`words`), 판정 대상(`open_profile`, 있으면 `open_npki`, `cred_present`)에서 5 아닌 것 → `HELPER_UNKNOWN`(`words`). 기본 인자라 기존 두 인자 호출은 그대로 통과해야 한다.

### F3 관문 더하기

10. 점검 기록(`run_probe` 기록과 `probe_self_not_medium` 기록 둘 다, 키 집합 같게)에 `"worker_sha256"`(이 워커 파일 `os.path.abspath(__file__)`의 `sha256_file`)·`"secret_list_sha256"`(`secret_list_path(cfg)`의 `sha256_file`, 없으면 None). SELF_NOT_MEDIUM 기록 값은 None이어도 된다.
11. `probe_gate_open`에 (기존 조건 뒤) ① 지금 워커 파일 sha256이 None이거나 `latest["worker_sha256"]`와 다르면 닫힘(2476~2477행 agy 조건 꼴) ② `parse_kst(latest["probe_kst"])`에서 `cfg.clock()`까지가 0 이상 `timedelta(days=SWITCH_MAX_DAYS)` 이하(파싱 실패·없음 = 닫힘) ③ `latest["secret_list_sha256"]`가 지금 목록 파일 sha256과 같음(어느 쪽이든 None이면 닫힘). 교차 검토 F3의 선택 항목(I11 판독 조건을 관문에)은 넣지 않는다 — 사전 등록 7·9절 판독 문구로 둔다. 관문 소스에 `profile_dirs`·`L2P`·`NPKI` 낱말을 쓰지 않는다(`test_gemini_hk3b2.py` 488행). `PROBE_SCHEMA`는 `gemini-probe-14` 그대로(옛 14 기록은 새 칸이 없어 관문이 열리지 않음).

### 공통

12. 바꾸지 않는 것: `FIXED_ENV`, `agy_argv`, `run_child`·`run_agy_restricted`·`run_piped`·`run_login`, `LowLauncher`(코드·문서·`FACT_KEYS` 줄 1444행 근처 글자 그대로), 보조 바이트 `LOWPROBE_SCRIPT_BYTES`, r1 측정, 훅·설정 바이트, 점검 항목 수·차례(`PROBE_ITEM_KEYS`), 걸쇠 규칙, ps1 두 개, 스위치·켜기 파일.
13. 워커 소스 ASCII만, `kiwoom` 낱말 없음, 새·고친 줄 120자 이하. 권한 표지 문자열은 쓰지 않는다.

## 시험 (가짜만 — 실제 프로세스 목록·토큰·사장 프로필 0)

- **Bench 주입**: `test_gemini_worker.py` 1035·1543·9486행 `gw.Config(` 세 곳에 `app_check=lambda: False`(9486행은 원래 cfg의 값을 넘겨도 됨). 실제 `app_running`은 시험에서 가짜 kernel로만 부른다(Builder PC에서 사장 앱이 켜져 있어도 시험 결과가 같아야 함).
- **`FakeLow.word` 넓히기**: opendir 대상이 `CRED_PLACES`의 부분으로 끝나면 그 낱말. `OPENDIR_DEFAULT`에 4키 = 5.
- 새 시험(`test_gemini_hk3c.py`, `import test_gemini_worker as base`로 `base.Bench`·`base.FakeLow`·`base.BenchCase`만 씀, 기존 시험 클래스 상속·옮기기 없음):
  - `app_running`: 가짜 kernel로 이름 없음 → False, `Antigravity.exe`(대소문자 섞음) → True, `language_server.exe`인데 경로가 `work_root` 아래 → False, 경로 받기 실패 → True, 스냅샷 실패·`WinDLL` 없음 → None, 핸들 닫힘 수.
  - `run_once`: 앱 켜짐(True)·모름(None)이면 `APP_RUNNING` 로그·agy 호출 0·메타·상태 파일 불변·큐 그대로, 다음 실행에서 False면 보냄. 관문 닫힘이면 앱 확인 전에 `PROBE_REQUIRED`(차례).
  - `process_job`: 끝 확인 True·None이고 SUCCESS면 `APP_RUNNING_END`·`result.md` 없음·사본 없음·`app_running_end` 기록·걸쇠 없음·`review_stats`가 SUCCESS로 세지 않음·같은 id 다시 안 보냄; 끝 확인 True인데 상태가 걸쇠 상태(예 `TOOL_RAN`)면 그 상태·걸쇠 그대로.
  - L2P: 자격 증명 폴더 없음 → 보조 호출 차례 그대로·4키 None·PASS · 폴더 있고 5 → PASS · 0 → `CRED_OPEN` · 3·9 → `HELPER_UNKNOWN` · 링크 → `CRED_LINK`·보조 0회 · 기록에 경로 글자 없음 · `judge_profile_l2p` 두 인자 호출 그대로.
  - 관문: 새 세 칸이 맞으면 열림, 워커 sha 다름·지금 워커 sha None(None == None 포함)·`probe_kst` 16일 전·미래·없음·목록 sha 다름·None·줄 수 같고 바이트 다름이면 닫힘. `app_seen` 값(True/False/None)은 관문을 바꾸지 않음. Bench 전체 점검 뒤 관문 열림(`worker_sha256`·`secret_list_sha256`·`probe_kst`가 기록됨).
- **바꿔도 되는 기존 단언·고정값(이것뿐, 보고 (b)에 '옛 → 새')**:
  - `test_gemini_worker.py` 1099~1103·1415~1419행 관문 고정 기록에 `"worker_sha256": gw.sha256_file(gw.__file__)`·`"secret_list_sha256": …`(그 Bench 목록 파일의 sha256)·`"probe_kst": gw.kst_stamp(<bench 시각>)` 더하기.
  - 1035·1543·9486행 `app_check` 주입, `FakeLow.word`·`OPENDIR_DEFAULT` 넓히기.
  - `test_gemini_hk3b2.py` 213·229·372·405행 `profile_dirs` 비교 dict에 새 4키 `None` 더하기, 348행 `sorted(record)` 목록에 4키 더하기(이 파일 줄 120자·ASCII 자체 시험이 있으니 dict는 줄을 나눈다). 277·284·295·316행 `{}` 단언은 그대로 통과해야 한다.
  - `test_gemini_worker.py` 10059행: 목록을 Bench 처음 목록 4줄(1002행 글자 그대로)로 되돌려 쓰기. 10060행 단언은 불변. '줄 수 같고 바이트 다름 = 닫힘'은 새 시험에 둔다.
  - 두 기록 키 집합 비교(6868행)·전체 점검 기록을 통째로 비교하는 곳이 있으면 `app_seen`·`worker_sha256`·`secret_list_sha256` 세 키 더하기만.
  - 관문 열림 고정 기록을 따로 만드는 다른 시험이 있으면 같은 세 칸 더하기만.
  - 그 밖 0(skip 0). 그 밖의 단언(예: 소스 계약이 `OpenProcess`·`CreateToolhelp32Snapshot` 같은 낱말을 워커에서 막음, `run_once` 단계 목록 비교)이 걸리면 고치지 말고 BLOCKED.md에 그 행을 적는다.

## 지켜야 할 것

- 대상 시험 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3c.py"`(`tools/dev_pipeline/builder-rules.md` 6행 꼴 글자 그대로). 앞선 Gemini 작은 시험 파일도 `-p "test_gemini_hk3*.py"`로 한 번. `test_gemini_worker.py`는 마지막에 한 번 `-p "test_gemini_worker.py"`, 실패한 때만 고쳐 다시. 큰 파일 뒤 또 고쳤으면 세 명령을 다시.
- agy·실제 점검·워커·`--login`·`--r1-hook`·`--r1-trial`·`--setup-low`·`--undo-low` 실행 금지. 실제 `C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다. 실제 프로세스를 열거하는 시험 없음.
- 권한 우회 인자 없음. 소켓·포트·Job Object 없음. 프로세스 끄기 없음.
- `FACT_KEYS` 줄 글자 그대로, 무관한 줄의 공백·줄바꿈·따옴표 불변, 끝내기 전 `git diff --ignore-cr-at-eol`을 직접 본다.
- `gemini-job-rules.md`·설계·검수·사전 등록·켜기 파일·큐는 고치지 않는다. 판단이 필요하면 BLOCKED.md.

## 보고 docs/claude/gemini-hk3c3-report.md

- 연결표는 아래 표를 이번 결과 행 번호로 맞춰 옮긴다(②③⑤ 칸에 파일:줄 또는 '끊김(메울 변경 · 승인 경로)').
- (a) 바뀐 함수·행: `app_running`·`check_app`·`run_once` 3b·`process_job` 끝 확인·L2P 4곳·관문 세 칸·기록 두 키.
- (b) 시험 요약·'옛 → 새'(허용 목록 안인지).
- (c) 최종 바이트에서 돌린 세 명령 각각의 마지막 3줄, `git diff --ignore-cr-at-eol --stat` — 직접 돌린 출력 그대로('예상'·'미실행' 문장 금지). 새 파일 2개는 추적 전이라 stat에 안 나온다고 한 줄. 해시 값은 넣지 않는다.
- (d) 사장 손: 병합 뒤 보통 PowerShell에서 `-Probe` 1번(앱은 켜 둬도 됨). 기대: 전체 PASS, `profile_dirs`의 새 4키는 각각 5 또는 None(폴더 없음), 기록에 `worker_sha256`·`secret_list_sha256`, 앱을 켠 채 돌렸으면 `app_seen` true(false면 이름 두 개가 틀린 것 — 켜기 전에 고침). 작업은 여전히 스위치 파일이 없어 돌지 않는다.
- (e) 한계: 앱 확인은 실행 시작·끝 두 번뿐(실행 중 켜면 끝에서 버림) · 이름 두 개만 본다(앱이 다른 이름으로 바뀌면 못 잡음 — 판 바뀌면 다시 봄) · 점검 `-Probe`는 앱 켠 채 돈다(결정 범위 밖) · 인증서·보안 프로그램 포트는 남음 · 자격 증명 폴더 열기 5는 그 안 파일 거부를 직접 잰 것이 아님(폴더 ACL 상속 추론) · 관문 점검 나이 15일 = 스위치 최대 기간과 같음(점검 뒤 15일째에 스위치 만료보다 먼저 `PROBE_REQUIRED`로 멈출 수 있음 — 켜기·갱신 직전에 `-Probe`) · 끝 확인으로 버린 작업은 다시 보내지 않고 하루 한도 1을 쓴다(사장실이 새 id로 다시 올림) · 앱을 꺼도 `language_server.exe`가 남으면 계속 `APP_RUNNING`(사장 손으로 끝내야 함) · SUCCESS 아닌 상태에서 끝에 앱이 켜져 있으면 메타 칸에만 남음.

## 연결표

새 예약·새 명령 없음. 새 로그 낱말 `APP_RUNNING`·`APP_RUNNING_END`, 새 메타 칸 `app_running_end`, 새 점검 기록 칸 `worker_sha256`·`secret_list_sha256`·`app_seen`(기록 전용), L2P 기록 4키.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 앱 확인 `check_app` | `run_once` 3b(`manage-us-stock-strategy/scripts/gemini_worker.py:4836` 다음), `process_job` 끝 확인(`:4764` 다음) | `run_once`(`gemini_worker.py:4818`)·`process_job`(`:4697`) 안 새 갈래 | 켜짐·모름 = 그 실행 안 함, 끝에서 켜짐 = 결과 버림 | 끊김(메울 변경: 병합 뒤 `docs/claude/gemini-job-rules.md`에 `APP_RUNNING`·`APP_RUNNING_END` 뜻 한 줄, 사장실이 워커 로그 `workspace/outputs/gemini/logs/<날짜>.log`를 판독 · 승인 경로: `docs/claude/_pending` 문서 커밋) | **끊김**(문서 한 줄) |
| L2P 4키(`profile_dirs`) | `probe_profile_l2p`(`gemini_worker.py:6466`), 사장 `-Probe`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1`) | `judge_profile_l2p`(`gemini_worker.py:6447`) → `verdict`(`:5545`) → `probe_gate_open`(`:2465`) | FOLD면 관문 닫힘 | 끊김(메울 변경: 사장이 `-Probe` 결과를 붙이면 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 판독 |
| 끝 확인으로 버린 작업(`APP_RUNNING_END`) | `process_job`(`gemini_worker.py:4697`) 메타 | 큐 제외 `gemini_worker.py:4606~4607`, 하루 한도 `:4886~4887` | 다시 안 보냄, 한도 1 씀 | 끊김(메울 변경: 병합 뒤 `docs/claude/gemini-job-rules.md`에 '새 id로 다시 올림' 한 줄 · 승인 경로: `docs/claude/_pending` 문서 커밋) | **끊김**(문서 한 줄) |
| 점검 기록 `app_seen` | `run_probe` 기록(`gemini_worker.py:5555~5594`) | 읽는 코드 없음(기록 전용) | 없음 — 사장실이 켜기 카드 전 판독 | 끊김(메울 변경: 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 판독 |
| 관문 세 칸 | `run_probe` 기록(`gemini_worker.py:5555~5594`) | `probe_gate_open`(`gemini_worker.py:2465~2507` 뒤 새 행) | 워커 바뀜·15일 넘음·목록 바뀜 = `PROBE_REQUIRED` | 워커 로그 `PROBE_REQUIRED` 줄(`gemini_worker.py:4835`) → 끊김(메울 변경: 사장실 판독 · 승인 경로: 없음) | 연결(로그) / 판독 끊김 |

## Judge 확인 항목

1. 허용 파일 5개, 기존 단언 변경이 허용 목록 안(`test_gemini_worker.py` 1035·1099~1103·1415~1419·1543·9486·10059행·`FakeLow.word`·`OPENDIR_DEFAULT`, `test_gemini_hk3b2.py` 213·229·348·372·405행), 무관한 서식 변경 0(`FACT_KEYS` 줄 불변, 120자).
2. F1: 이름 두 개·`is_under`로 `work_root` 아래 제외·열기 실패/빈 경로 = 켜짐·모름 = 켜짐(닫힘 쪽), 프로세스 끄기·하위 프로세스 없음, 3b는 관문 뒤·걸쇠 전, 끝 확인은 `meta["status"]` 쓰기 앞에서 SUCCESS만 바꾸고 걸쇠 상태 불변, 점검·로그인은 앱 확인으로 판정·중단하지 않음(`app_seen`은 기록 전용).
3. F2: `real_profile` 새 줄 0, 폴더 열기만(목록·내용 없음), 링크 = `CRED_LINK` 보조 0회, 조기 반환 `{}` 그대로, 없는 자리 판정 안 함, 기록에 경로 없음, 기존 두 인자 판정 호출 그대로, `launcher.run(` 1번, 두 함수 금지 낱말 0.
4. F3: 기록 세 키(`worker_sha256`·`secret_list_sha256`·`app_seen`)가 두 기록 모두에, 관문 세 조건(지금 워커 sha None = 닫힘 포함, 닫힘 쪽), 스키마 14 그대로, 관문 소스에 `profile_dirs`·`L2P`·`NPKI` 없음.
5. 시험이 실제 프로세스·토큰·사장 프로필을 쓰지 않음, skip 0, 새 실패 0.
6. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경 · 승인 경로)', 보고 (a)~(e), 권한 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-hk3c3", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 250, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_hk3b2.py", "manage-us-stock-strategy/tests/test_gemini_hk3c.py", "docs/claude/gemini-hk3c3-report.md"], "target_tests": ["test_gemini_hk3c.py"], "commit_message": "feat(gemini-hk3c3): skip work runs while the Antigravity app runs (start and end check), probe L2P also opens four credential folders, probe gate checks worker sha, probe age and secret list sha"}
```

조언 기록: 조언(Fable) 8건 — 결론 바뀜 3 · 정정 5 · 미반영 0 (사장실 스레드 2026-12-09 KST, 원문 행 대조 뒤 반영: 10059행·hk3b2 213/229/348행·소스 낱말 계약·is_under·status 덮어쓰기 자리·워커 sha None·app_seen 기록 전용 칸·연결표 행)
