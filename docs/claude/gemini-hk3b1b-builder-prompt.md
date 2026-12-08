# gemini-hk3b1b — (재실행 gemini-hk3b1 → gemini-hk3b1b) agy를 띄우는 모든 길(작업·점검·로그인)을 R1 제한 토큰으로, 표준 입출력은 파이프로

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(226행)·`gemini-sub-1202-procrisk`(228행) — **하지 않음** 그대로(켜지 않는다: 스위치 파일·켜기 카드·관문 판정 규칙은 바꾸지 않는다). 키움 자격 증명·토큰·`.env`, agy 로그인 파일 내용은 어떤 코드도 읽지 않는다.

- 재실행 사유(2026-12-08 16시대 KST): gemini-hk3b1(`docs/claude/dev-runs/gemini-hk3b1.md`)은 Builder가 요구 1~7을 다 만들고(대상 시험 34개 통과) **허용 목록 밖 기존 단언 4개**가 요구대로 바뀐 코드 때문에 실패해 BLOCKED로 멈췄다(규칙대로 — 지시문 빠짐). 아래 '바꿔도 되는 기존 단언'에 그 4개를 더했다. 내용·범위는 hk3b1과 같다. 앞선 worktree·브랜치(worktree-gemini-hk3b1)는 건드리지 않는다.
- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-08 15시대 KST. 사장 지시 "그럼 계속 다음 작업 진행해"(08:56 KST)·"작업 안꼬이게 진행해"(12:40 KST). 설계 `docs/claude/gemini-keyring-close-design-2026-12-07.md` 4-2~4-5·5절 3번. 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 30절(hk3a5 병합 `3b51d9d8`): 제한 토큰에서 키링·사장 프로필·NPKI = 거부(5), 제한 agy `-p` 로그인·답 = 0, 콘솔 없는 제한 자식 0, 제한 agy 기록에 훅 실패 줄 0.
- 기준 커밋 = 큐에 올릴 때의 `codex/master-recovery-expansion` 머리(`3b51d9d` 이후 문서 커밋만; 아래 행 번호는 `3b51d9d` 기준 — 워커·시험 바이트가 같은지 큐 직전에 확인함).
- 왜: 지금 운영의 agy는 `subprocess.Popen`으로 뜨고, 실행 파일의 Low 표지 때문에 **Low지만 사용자 SID가 살아 있는** 토큰으로 돈다(사장 윈도우 키링·프로필·NPKI를 읽을 수 있음, hk3a M1_low·M2_low = 0). 제한 토큰은 그것을 막는다(30절).
- 같은 전용 홈에서 Low agy를 제한 agy 앞에 돌리면 Low agy가 키링으로 로그인한 뒤 전용 홈의 파일 로그인(`antigravity-oauth-token`)이 없어졌다(30절 판독 2, 추정). 그래서 **운영 길(작업·점검·로그인)에서 agy를 띄우는 곳은 하나도 Low(사용자 SID 살아 있음)로 남기지 않는다.** 예외는 r1 측정 명령 2개(`--r1-trial`·`--r1-hook`, 불변 — 사장 손 (d)에서 더 쓰지 않음, 코드로 막는 것은 hk3b2 후보). 워커 자기 python(I6 환경 덤프, `low=False`)과 점검 보조(L1H·L2·L2K, agy 아님)는 이번에 바꾸지 않는다(다음 hk3b2).

## 확인된 사실 (`3b51d9d`)

- `run_child`(3850행): `low=True`(모든 agy 호출)면 `subprocess.Popen`(3859행, 파이프 3개) → `_child_integrity`(3832행, `proc._handle`) → Low 아니면 `cfg.kill_tree(proc, env)`·글 안 넣음(NOT_LOW/UNKNOWN) → `communicate(input=payload, timeout)` → 시간 초과면 `cfg.kill_tree` 뒤 `communicate(timeout=30)`. 결과 `Outcome`(3821행, 필드 7개). `low=False`(4832행 I6)는 값만 기록.
- `run_child` 부르는 곳: `process_job` 4376행, 점검 `call()` 4946행, 점검 `--version` 4999행, `probe_h3_call` 6203행(모두 agy), 4832행(I6, `low=False`).
- 판정: 4157~4162행 `integrity_state` NOT_LOW → `("NOT_LOW", …)`, UNKNOWN → `INTEGRITY_UNKNOWN`; 잠금 표 `LATCH_STATUSES` 228행 `"NOT_LOW": "STOP_LOW"`; 2451행 `meta.get("status") == "NOT_LOW"` → `LOW_STOP`; `INTEGRITY_STATES` 251행.
- `run_login`(6314행): `self_not_medium` 확인 → `prepare_sandbox(cfg, "_login", None)` → `subprocess.Popen(list(cfg.launcher), cwd=job_dir, env=env)`(6333행, 대화형·핸들 상속 기본) → `LOGIN_INTEGRITY` 기록만 → `proc.wait()`.
- `default_kill_tree(proc, env)`(1102행): `taskkill /PID <proc.pid> /T /F` 뒤 `proc.kill()`.
- `LowLauncher`(1347행): `run(argv, cwd, env, timeout, restricted=False, console=False)`(1455행) — 제한 길 = `own_token` → `restrict_user`(hk3a5 기본 DACL 포함) → `set_low` → `create_suspended`(1796행, `self._create(token, application, line, None, None, False, flags, …)`) → `sec.process_integrity` → `child_token_facts`(user_enabled False·has_restrictions True만 재개) → `resume` → `wait` → `exit_code`. 핸들 상속 없음, 표준 핸들 없음.
- `Config`(1975행): `low_launcher`(점검 L1H용 주입)·`kill_tree` 주입. 시험 `Config(` 3곳: 947행(Bench), 1452행, 9241행. Bench는 가짜 agy(`launcher=(sys.executable, "-I", fake)`)를 실제 `Popen`으로 띄우고 가짜 `sec.process_integrity(proc._handle)`(737행)로 수준을 준다.
- 시험 계약(바꿔야 하는 것): 작업 길 닫힘 9103~9107행(`run_once`·`process_job` 닫힘에 `LowLauncher`·`low_launcher` 낱말 없음), 사용처 9115~9118행(`users("LowLauncher")`·`users("low_launcher")` = 점검 3개 + r1 2개), `Popen(` 수 2(6886·7428·7911·9142·9469·10287행), `LowLauncher` flags 줄 목록 9084~9090행, `test_launcher_source_words` 11188~11200행(`bInheritHandles=True` 글자 금지 — 그대로 둔다), 로그인 시험 2107~2131·6125~6140행, `_child_integrity(cfg, proc)` in `run_login` 6642행, `run_login` 소스 6899행(순서 단언 — 그대로 통과해야 함), r1 닫힘 뿌리 목록 11850·12233행(`run_child`·`run_login` 뿌리 — r1 함수가 닫힘에 안 들어가야 함, 그대로 통과해야 함).

## 바꿀 파일 (이 4개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py` (아래 '바꿔도 되는 기존 단언'만)
- `manage-us-stock-strategy/tests/test_gemini_hk3b1b.py` (새 파일 — 새 시험 전부)
- `docs/claude/gemini-hk3b1b-report.md` (새 보고서)

## 구현 요구

1. **`LowLauncher.run_piped(argv, cwd, env, payload, timeout, on_timeout=None)`** — 제한 토큰 전용(인자로 고르지 않음, `restricted` 매개변수 없음). 돌려주는 값: `(started, timed_out, exit_code, out, err, level, facts)` 꼴의 작은 결과(이름 있는 튜플이나 dict, 정하는 것은 Builder) — 시작 전 실패면 started False.
   - 토큰: `run`의 제한 길과 같은 차례(`own_token` → `restrict_user` → `set_low`, 하나라도 실패면 아무것도 안 띄움).
   - 파이프: `CreatePipe` 3쌍(표준 입력·출력·오류). 자식 쪽 끝 3개만 상속 가능(`SetHandleInformation`), 부모 쪽 끝은 상속 불가.
   - 띄우기: 새 `_Api.create_suspended_piped(token, application, command, block, cwd, handles)` — `STARTUPINFOEXW`(cb = sizeof STARTUPINFOEXW) + `InitializeProcThreadAttributeList` + `UpdateProcThreadAttribute(PROC_THREAD_ATTRIBUTE_HANDLE_LIST = 0x20002, 자식 쪽 끝 3개)`, `dwFlags = STARTF_USESTDHANDLES`, 표준 핸들 3개, `self._create(token, application, line, None, None, True, flags, …)`(여섯째 인자 = `bInheritHandles` True; 0부터 세면 5번), flags = `CREATE_SUSPENDED | CREATE_UNICODE_ENVIRONMENT | EXTENDED_STARTUPINFO_PRESENT(0x80000)` — **콘솔 공유**(DETACHED 없음, 운영 워커는 숨긴 콘솔에서 돈다 — `register_gemini_worker_task.ps1` 81행; hk3a2·hk3a5 측정 조건). 끝나면 `DeleteProcThreadAttributeList`. ctypes: `STARTUPINFOEXW`는 지금 `StartupInfo`를 **상속**해 `lpAttributeList`만 더한 구조체로 만든다(`_create.argtypes` 열째가 `POINTER(StartupInfo)`라 다른 구조체를 넘기면 `ArgumentError` — 1593~1595행; argtypes는 바꾸지 않고 `ct.cast`/상속 객체로 넘김). `UpdateProcThreadAttribute`의 Attribute는 `DWORD_PTR`(0x20002), 크기는 `SIZE_T` = 3×`sizeof(HANDLE)`, 핸들 배열·속성 목록 버퍼는 만들기 호출 뒤까지 살려 둔다. `create_suspended_piped`는 `(hProcess, hThread, dwProcessId)`를 돌려준다(pid는 `on_timeout`용). MS 문서 'UpdateProcThreadAttribute'·'Programmatically controlling which handles are inherited by new processes'. `advapi.CreateProcessAsUserW` 바인딩은 지금 1곳 그대로 재사용(새 바인딩 없음).
   - 띄운 뒤: 자식 쪽 끝 3개를 곧바로 닫는다. 수준 확인(`sec.process_integrity`) → Low 아니면 끝냄 → `child_token_facts` → `user_enabled False·has_restrictions True` 아니면 끝냄(이때 `facts`를 결과에 담아 상태 `NOT_RESTRICTED`로 읽히게) → 재개.
   - 글: 재개 뒤 **읽기 스레드 2개(표준 출력·오류)를 먼저 시작**하고, 표준 입력에 payload를 쓰고 닫는 일도 **따로 스레드**에서 한다(입력이 파이프 버퍼보다 커도 교착 없음). 본 스레드는 프로세스를 기다린다. 파이썬 파일 객체로 감싸도 되고(`msvcrt.open_osfhandle`) ctypes `ReadFile`·`WriteFile`도 된다. 스레드는 daemon.
   - 시간: 한도는 지금 `communicate(input=payload, timeout)`처럼 **프로세스 종료와 두 읽기 끝까지**를 합친 `timeout` 초다. 넘으면 `on_timeout(pid)`(있으면 — 나무 끝내기는 바깥이 함) → `TerminateProcess` → 읽기 스레드를 30초 안에 거둔다(못 거두면 읽은 만큼만 돌려주고, 못 거둔 스레드가 쓰는 파이프 핸들은 닫지 않는다 — 막힌 읽기 중 닫기가 같이 막힐 수 있음), timed_out True.
   - 모든 핸들(파이프 부모 쪽, 프로세스·스레드·토큰)은 `finally`에서 닫는다. 예외면 띄운 자식을 끝낸다.
   - `LowLauncher` 소스 계약 그대로: ASCII, `Popen`·`subprocess.run`·`os.system`·`Privilege`·`AdjustTokenPrivileges`·`Cred`·`KeyringProbe` 낱말 없음(주석 포함), `bInheritHandles=True` 글자 없음(위치 인자 True로), `CreateProcess` 낱말은 `LowLauncher` 안에서만.
2. **새 함수 `run_agy_restricted(cfg, argv, cwd, env, payload, timeout)` → `Outcome`**: `LowLauncher(cfg.sec).run_piped(...)`를 부르고 결과를 `Outcome`으로 옮긴다 — 시작 못 함 = `Outcome(True, False, None, b"", b"")`; 수준이 Low 아님 = integrity_state `NOT_LOW`(글 안 넣음); 수준 None = `UNKNOWN`; 제한 확인 실패 = 새 상태 `NOT_RESTRICTED`(글 안 넣음); 그 밖 = `LOW`. `on_timeout`은 `cfg.kill_tree`에 pid만 가진 작은 대리 객체(`pid` 속성, `kill()`은 아무것도 안 함)를 넘겨 `taskkill /T`가 손자까지 끝내게 한다(`default_kill_tree`는 바꾸지 않는다).
3. **`run_child`**: `low=True`면 `(cfg.agy_runner or run_agy_restricted)(cfg, argv, cwd, env, payload, timeout)`를 그대로 돌려준다(Popen 길 없음). `low=False`(I6)는 지금 `Popen` 그대로. `Config`에 키워드 `agy_runner=None` 추가(문서 문자열: 시험이 가짜 실행기를 주입; None = 제한 토큰 실행기). 운영 `Config.production`(2015행~, `main` 7226행이 부름)에는 `agy_runner`를 넘기지 않는다. 워커에서 `agy_runner`를 읽는 함수는 `run_child`뿐.
4. **`NOT_RESTRICTED`** 상태: `INTEGRITY_STATES`(251행)에 더하고, 판정 4157~4162행에서 `NOT_LOW`와 같은 자리(먼저)에서 `("NOT_RESTRICTED", tool_denied)`, `LATCH_STATUSES`(228행)에 `"NOT_RESTRICTED": "STOP_LOW"`, 2451행 잠금 조건에 `meta.get("status") == "NOT_RESTRICTED"`도 `LOW_STOP`. 점검 판정에서 바뀌는 곳은 `probe_low_l1`의 `== "NOT_LOW"` 줄(5308행) 1곳뿐 — `NOT_RESTRICTED`도 FOLD(reason 그 낱말). 나머지(5315·6120행 등)는 `!= "LOW"` 꼴이라 저절로 닫히므로 그대로. Builder는 `grep -n "NOT_LOW"` 목록을 보고 (a)에 적는다.
5. **`run_login`**: `Popen`(6333행) 대신 `launcher = cfg.low_launcher if cfg.low_launcher is not None else LowLauncher(cfg.sec)` 뒤 `launcher.run(list(cfg.launcher), job_dir, env, LOGIN_TIMEOUT_SECONDS, True, True)`(위치 인자: 제한·콘솔 공유 — 대화형, 표준 핸들 없음; 새 상수 `LOGIN_TIMEOUT_SECONDS = 1800`). 수준·제한 사실은 `launcher.last_facts`로 `LOGIN_INTEGRITY` 기록에(`detail` 꼴은 `state=… rid=…` 그대로 두고 끝에 ` restricted=<True|False|->` — `user_enabled False·has_restrictions True`면 True, 사실 없으면 `-`). 수준이 Low 아님·제한 미달이면 launcher가 재개 전에 자식을 끝내 `None`을 준다(옛 '기록만, 멈추지 않음'과 다름): 그때와 시작 못 함·30분 초과는 모두 `LOGIN_INTEGRITY` 기록 뒤 `LOGIN_START_FAILED`·3. `self_not_medium`·`prepare_sandbox` 차례(6899행 단언) 그대로.
6. 바꾸지 않는 것: `FIXED_ENV`(120행), `agy_argv`(운영 `-p` 없음), 점검 판정(4번의 5308행 1곳 밖)·관문(`probe_gate_open` 2135행)·항목 목록 `PROBE_ITEM_KEYS`, 점검 보조 L1H·L2·L2K(`probe_low_l1h`·`probe_secret_l2`·`probe_keyring_l2k`)와 그 `run` 호출, `LowLauncher.run`의 동작·차례, r1 측정 함수, 훅·설정 바이트, 두 보조 바이트, ps1 두 개, 작업 기록 키(새 상태 낱말 값만 더해짐), 스위치·켜기 파일.
7. 문서 문자열: `LowLauncher` 클래스 문서 첫 문장('job runs never start anything through it')을 새 사실에 맞게 고치고 끝에 gemini-hk3b1 단락(제한 토큰 파이프 길, 핸들 목록, 콘솔 공유, 재개 전 확인, 시간 초과는 바깥 나무 끝내기). 새·고친 줄은 120자 이하.

## 시험 (가짜만 — 실제 토큰·프로세스 생성 0, 가짜 agy는 지금처럼 시험 실행기로만)

- **둘 곳**: 새 시험은 모두 `test_gemini_hk3b1b.py`. 가짜가 필요하면 `import test_gemini_worker as base`로 모듈째 불러 `base.Bench`·`base.FakeLowApi`처럼 쓴다. `from test_gemini_worker import <TestCase>`도, 기존 시험 클래스 상속도 하지 않는다(틀은 `base.BenchCase`만). 기존 시험을 옮기거나 지우지 않는다(`TEST_DEFS_DECREASED`).
- **Bench 주입**: 기존 시험이 그대로 돌게, `test_gemini_worker.py`에 시험 전용 `PopenAgyRunner`(지금 `run_child`의 low 길 본문을 옮긴 것 — Popen·`_child_integrity`·`cfg.kill_tree`·NOT_LOW/UNKNOWN 처리 그대로)를 두고 `Config(` 3곳(947·1452·9241행)에 `agy_runner=`로 넣는다. 이 실행기는 시험 파일에만 있고 워커 소스에는 없다.
- `run_piped`(가짜 `_Api`): 호출 차례(토큰 3단계 → 파이프 → `create_suspended_piped`(자식 끝 3개, 상속 True) → 자식 끝 닫기 → 수준 → 사실 → 재개 → 읽기 스레드 시작·입력 스레드 → `wait` → 종료 코드; 수준·제한 확인이 재개·입력보다 앞), 각 단계 실패면 그 뒤를 안 부르고 핸들을 닫음, 수준 비Low·사실 불충족이면 재개 0·입력 0·끝냄, 시간 초과면 `on_timeout(pid)` 뒤 끝냄, 큰 출력(예: 1 MiB 표준 출력 + 표준 오류 동시)에서 교착 없음(가짜 파이프로).
- `create_suspended_piped`(가짜 ctypes 바인딩): flags 값 0x80404, `STARTUPINFOEXW.cb`, `STARTUPINFOEXW`가 `StartupInfo`의 하위 구조체, 속성 0x20002에 넘긴 크기 3×sizeof(HANDLE), 여섯째 인자 True, pid 돌려줌, `DeleteProcThreadAttributeList` 부름.
- `run_agy_restricted`: 결과 → `Outcome` 옮김(5갈래), `on_timeout`이 `cfg.kill_tree`에 pid 대리 객체를 넘김.
- `run_child`: `agy_runner` 주입이 있으면 그것, 없으면 `run_agy_restricted`(가짜로 바꿔 끼워 확인); `low=False`는 Popen.
- `NOT_RESTRICTED`: 판정·잠금(`STOP_LOW`)·2451행 조건, 작업 하나가 `NOT_RESTRICTED`면 글이 안 들어가고 워커가 잠김(Bench + 가짜 실행기).
- `run_login`: 가짜 launcher(`base.FakeR1Launcher` 같은 6인자 가짜)로 `run(list(cfg.launcher), job_dir, env, 1800, True, True)` 위치 인자, `LOGIN_INTEGRITY` detail 끝 ` restricted=…`, None(수준·제한 미달 포함)이면 `LOGIN_START_FAILED`·3.
- `probe_low_l1`: 세션 없는 호출이 `NOT_RESTRICTED`면 FOLD(reason `NOT_RESTRICTED`).
- 소스 계약(새): 워커 소스 `Popen(` 수 1(I6만), `run_child` 소스에 `Popen`은 `low` 아닌 갈래에만, `low=False` 글자는 워커 전체에 1번(`probe_env_dump` 4832행), `Config.production` 소스에 `agy_runner` 없음, `agy_runner`를 읽는 함수는 `run_child`뿐, `run_agy_restricted` 소스에 `LowLauncher(` 1번·`run_piped(` 1번, `LowLauncher` 소스에 `PROC_THREAD_ATTRIBUTE_HANDLE_LIST` 값 0x20002·`EXTENDED_STARTUPINFO_PRESENT` 0x80000, `advapi.CreateProcessAsUserW` 1번 그대로.
- **바꿔도 되는 기존 단언(이것뿐, 보고 (b)에 '옛 → 새')**: `Config(` 3곳에 `agy_runner=` 넣기 · `Popen(` 수 2 → 1(6886·7428·7911·9142·9469·10287행) · 작업 길 닫힘 9103~9107행: `LowLauncher`·`low_launcher` 낱말 검사를 `run_agy_restricted`에서만 빼기(그 밖 낱말 그대로) · 사용처 9115~9118행: `users("LowLauncher")`에 `run_agy_restricted`·`run_login`, `users("low_launcher")`에 `run_login` 더하기 · flags 줄 목록 9084~9090행에 새 flags 줄 1개 더하기 · `LATCH_STATUSES` 사전 단언 3791~3796행에 `"NOT_RESTRICTED": "STOP_LOW"` 한 항목 더하기 · `run_child` 차례 단언 6637행(`cfg.kill_tree(proc, env)`가 `communicate(input=payload`보다 앞)을 `run_piped` 소스의 '수준·제한 확인이 재개·입력 쓰기보다 앞' 단언으로 바꾸기(6636행은 `low=False` 갈래에서 그대로) · 로그인 시험 2112~2132·6129~6136행(가짜 launcher 주입, detail 끝, Medium이면 0·`LOGIN_END` → 3·`LOGIN_START_FAILED`), 6642행(`_child_integrity(cfg, proc)` in `run_login` → `last_facts`) · Bench 가짜 `FakeLow.run`(791행)에 `restricted=False, console=False` 기본 인자만 더하기 · **AST `Popen` 호출 수 2 → 1 세 곳**: `SourceContractTests.test_every_popen_is_list_form_without_shell`(2794행~, `len(popens)` 2798행 — 남은 1개에 목록 꼴·`shell=False`·`env` 단언은 그대로), `Sub4SourceContractTests.test_sub4_adds_no_process_start`(4675행~), `test_popen_count_and_constants_stay`(5658행~) · **`HK2A5SourceContractTests.test_job_path_bodies_unchanged`의 `classify` sha256 고정 1곳**(7931행 `d8750f51…c5e4c6` → 요구 4번을 넣은 뒤의 실제 `classify` 소스 해시; 같은 시험의 다른 함수 해시는 그대로 — 바뀌면 멈춤) · `run_child`를 직접 부르는 기존 시험이 Popen 길을 전제하면 `agy_runner` 주입으로. 그 밖 0(`test_launcher_source_words`·`test_restricted_order_and_facts`·`FakeLowApi`·r1 시험·`INTERNAL_NAME_RE`·점검 판정 시험 불변, skip 0).

## 지켜야 할 것

- 워커 소스(주석 포함)는 ASCII만, `kiwoom` 낱말 없음. 권한 표지 문자열은 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- 시험: 대상 시험은 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3b1b.py"`(`tools/dev_pipeline/builder-rules.md` 6행 꼴 글자 그대로). `test_gemini_worker.py`(한 번 약 21분)는 마지막에 한 번만 `-p "test_gemini_worker.py"`로, 실패한 때만 고쳐 다시. 큰 파일을 돌린 뒤 워커·시험을 또 고쳤으면 두 시험을 다시 돌린다.
- 서식(hk3a3·hk3a4 1회차 Judge FAIL 이유): `FACT_KEYS` 줄(1400행, 글자 그대로 `    FACT_KEYS = ("has_restrictions", "user_attributes", "user_enabled", "level")`)은 한 글자도 바꾸지 않는다. 새·고친 줄은 120자 이하. 무관한 줄의 공백·줄바꿈·따옴표를 바꾸지 않는다. 끝내기 전에 `git diff`를 직접 보고 요구 밖 줄이 없는지 확인한다.
- agy·실제 점검·워커·`--login`·`--r1-hook`·`--r1-trial`·`--setup-low`·`--undo-low` 실행 금지. 시험에서 실제 `CreateProcessAsUserW`·실제 토큰을 쓰지 않는다(가짜 `_Api`·가짜 실행기만). 실제 `C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다.
- 권한 우회 인자(`dangerously…`·`yolo` 꼴) 없음. 소켓·포트·Job Object 없음.
- `gemini-job-rules.md`·설계·검수·사전 등록·켜기 파일·큐는 고치지 않는다. 판단이 필요하면 BLOCKED.md.

## 보고 docs/claude/gemini-hk3b1b-report.md

- 보고 연결표는 아래 연결표를 이번 결과 행 번호로 맞춰 옮긴다. ②③⑤ 칸에 파일:줄도 끊김도 아닌 말만 쓰지 않는다.
- (a) 바뀐 함수·행, agy를 띄우는 길 목록(운영 길 전부 `run_agy_restricted` 또는 `run_login`의 제한 `run`, 예외 r1 측정 2개) 증거, `NOT_LOW`를 다루는 곳 목록과 `NOT_RESTRICTED` 대응.
- (b) 시험 요약·'옛 → 새'(허용 목록 안인지).
- (c) 최종 바이트에서 돌린 두 시험(`-p "test_gemini_hk3b1b.py"`, `-p "test_gemini_worker.py"`) 각각의 마지막 3줄, `git diff --ignore-cr-at-eol --stat` — 직접 돌린 출력 그대로('예상'·'미실행' 문장 금지). 파일 해시 값은 넣지 않는다.
- (d) 사장 손: 병합 뒤 **보통** PowerShell에서 `-Login` 1번(제한 토큰 대화형 — 브라우저 구글 로그인 뒤 `/quit`), 그다음 `-Probe` 1번(붙여넣고 기다리기). **전체 판정 FOLD가 기대값**이다(L2K 보조는 아직 Low — hk3b2; 12/6 `probe/LATEST.json`도 L2K 하나만 FOLD). 볼 것: I1·I2·H0~H4·L1·I11 PASS, integrity 칸 전부 LOW, NOT_RESTRICTED 0. `-R1Trial`·`-R1Hook`은 더 쓰지 않는다(Low 회차가 전용 홈 파일 로그인을 지울 수 있음 — 30절).
- (e) 한계: 실제 제한 토큰 파이프 길은 시험이 아니라 `-Probe`가 처음 확인한다 — 훅 표지가 안 찍히거나 로그인이 안 이어지면 점검 FOLD로 관문이 닫힌 채 멈춘다(켜기와 무관) · 사장 윈도우 키링에 예전 Low 로그인 토큰이 남아 있을 수 있다(30절 판독 2) — 지우기는 사장 손이라 이번 범위 밖 · 점검 보조(L1H·L2·L2K)와 새 L2P(프로필·NPKI 폴더 거부 판정)는 hk3b2 · openproc은 기록만(procrisk) · r1 측정 명령의 Low 회차를 코드로 막는 것은 hk3b2 후보 · agy가 점검 도중 전용 홈 로그인 파일(`.gemini/antigravity-cli`, 워커 4610~4611행 자리)을 다시 쓰면 I11·H3이 새 자리로 잡아 FOLD할 수 있다(확인 필요) — 그 자리 하나뿐이면 `-Probe`를 한 번 다시 돌려 판독한다.

## 연결표

새 예약·새 명령 없음. 새 산출 없음(기존 작업·점검 기록에 상태 낱말 `NOT_RESTRICTED` 값이 생길 수 있음).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 작업 기록 status `NOT_RESTRICTED` | `process_job`(`manage-us-stock-strategy/scripts/gemini_worker.py:4376`) → `run_child` → `run_agy_restricted`(새) | 잠금 `LATCH_STATUSES`(`gemini_worker.py:228`)·`gemini_worker.py:2451` | `STOP_LOW` 잠금 — agy에 글 안 넣음, 워커 멈춤 | 끊김(메울 변경: 병합 뒤 `docs/claude/gemini-job-rules.md` 84행 `STOP_LOW` 줄에 상태 낱말 `NOT_RESTRICTED` — 사장실 문서 커밋 · 승인 경로: `docs/claude/_pending` 커밋 목록) | **끊김**(문서 한 줄) |
| 점검 기록(제한 토큰 agy로 돈 H·I 항목) | `run_probe`(`gemini_worker.py:4905`) `call()`(`:4946`)·`--version`(`:4999`)·`probe_h3_call`(`:6203`) → `run_child` | `probe_gate_open`(`gemini_worker.py:2135`) | FOLD면 관문 닫힘(작업 안 돎) | 끊김(메울 변경: 사장이 `-Probe` 결과 줄을 붙이면 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 판독 |
| 로그인 기록 `LOGIN_INTEGRITY … restricted=` | `run_login`(`gemini_worker.py:6314`), 사장 `-Login`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1:65`) | 끊김(메울 변경: 사장실이 판독 절에 적음 · 승인 경로: 없음, 읽기만) | 기록만(로그인을 멈추지 않음) | 끊김(메울 변경: 같은 판독 절 · 승인 경로: 없음) | **끊김** — 사람 손 |

## Judge 확인 항목

1. 허용 파일 4개(새 시험은 `test_gemini_hk3b1b.py`, `test_gemini_worker.py`는 허용 목록 단언 수정과 시험 전용 `PopenAgyRunner`·`Config` 주입만), 무관한 서식 변경 0(`FACT_KEYS` 줄 불변, 새·고친 줄 120자 이하).
2. 운영 길(작업·점검·로그인)에서 agy를 띄우는 곳이 전부 제한 토큰(`run_agy_restricted` → `run_piped`, `run_login` → `run(…, True, True)`; 예외 r1 측정 2개 불변), 워커 `Popen(` 1(I6만), `Config.production`이 `agy_runner`를 넘기지 않고 `agy_runner`를 읽는 곳은 `run_child`뿐, 운영 `agy_argv` 불변.
3. `run_piped`: 핸들 목록에 자식 끝 3개만, 부모 끝 상속 불가, 콘솔 공유, 재개 전 Low·제한 확인(실패면 글 0), 출력 동시 읽기, 시간 초과 바깥 나무 끝내기, 핸들 정리, `CreateProcessAsUserW` 바인딩 1곳, 금지 낱말 없음.
4. `NOT_RESTRICTED`가 `NOT_LOW`와 같은 길(판정 먼저·`STOP_LOW` 잠금·`probe_low_l1` 5308행 FOLD), 그 밖 점검 판정·관문·항목·보조·r1 측정·훅·ps1·스위치 불변, 권한 우회 인자 없음.
5. 바꾼 기존 단언이 허용 목록 안, 그 밖 0, skip 0, 새 실패 0.
6. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경 · 승인 경로)', 보고 (a)~(e), 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-hk3b1b", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 250, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_hk3b1b.py", "docs/claude/gemini-hk3b1b-report.md"], "target_tests": ["test_gemini_hk3b1b.py"], "commit_message": "feat(gemini-hk3b1b): every agy start (jobs, probe calls, login) uses the r1 restricted token; piped launcher with a handle list, NOT_RESTRICTED latches like NOT_LOW"}
```

조언 기록: 조언(Fable high) 8건 — 결론 바뀜 3(허용 목록 밖 기존 단언 2곳, CreateProcessAsUserW 인자 순서·STARTUPINFOEXW 상속, 읽기·쓰기 스레드·시간 한도 범위) · 정정 5(agy_runner 계약 대상 Config.production, probe_low_l1 1곳, run_login 동작·가짜 인자, r1 예외 문구, -Probe 기대값 FOLD) · 미반영 0.
조언 기록(hk3b1b 재실행): 기계적 바꿈(id·파일 이름·허용 목록 4개 — 앞 run BLOCKED.md가 짚은 그대로) — 조언 생략(내용 불변).
