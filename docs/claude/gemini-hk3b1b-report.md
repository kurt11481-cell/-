# gemini-hk3b1b 보고 — agy를 띄우는 운영 길(작업·점검·로그인)을 모두 R1 제한 토큰으로, 표준 입출력은 파이프로

- 지시문: `docs/claude/gemini-hk3b1b-builder-prompt.md` (gemini-hk3b1 BLOCKED 재실행 — 허용 목록에 기존 단언 4개 추가, 내용·범위 같음)
- 바꾼 파일 4개: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`(허용 목록 단언·시험 전용 `PopenAgyRunner`·`Config` 주입만), `manage-us-stock-strategy/tests/test_gemini_hk3b1b.py`(새 파일), 이 보고.
- 결정 `gemini-sub-1202-hookdeny`·`gemini-sub-1202-procrisk`: **하지 않음** 그대로 — 스위치 파일·켜기 카드·관문 판정 규칙은 건드리지 않았다. 권한 표지 4종이 든 줄 변경 없음. 실제 agy·워커·점검·`--login`·r1 명령은 실행하지 않았다.
- 앞 run(gemini-hk3b1)의 worktree는 열지 않았다(이 세션에서 그 경로 읽기가 막혀 있었고, 지시문대로 건드리지 않음). 기준 바이트에서 처음부터 다시 만들었다.

## (a) 바뀐 함수·행 (최종 바이트 기준 `gemini_worker.py` 행 번호)

| 자리 | 행 | 내용 |
|---|---|---|
| `import threading` | 48 | 읽기·쓰기 스레드용 |
| `LATCH_STATUSES` | 229 | `"NOT_RESTRICTED": "STOP_LOW"` 한 항목 추가 |
| `INTEGRITY_STATES` | 252 | `NOT_RESTRICTED` 추가 |
| `PipedRun`(새 NamedTuple) | 1348 | `run_piped` 결과: started, timed_out, exit_code, out, err, level, facts |
| `LowLauncher` 문서 | 1360~ | 첫 문장을 새 사실로(run = 점검 보조·r1·로그인, run_piped = 작업·점검의 모든 agy 호출), 끝에 gemini-hk3b1b 단락(제한 토큰 파이프 길, 핸들 목록, 콘솔 공유, 재개 전 확인, 시간 초과는 바깥 나무 끝내기) |
| `LowLauncher` 상수 | `FACT_KEYS` 줄 바로 위 | `EXTENDED_STARTUPINFO_PRESENT = 0x80000`, `PROC_THREAD_ATTRIBUTE_HANDLE_LIST = 0x20002`, `STARTF_USESTDHANDLES = 0x100`, `HANDLE_FLAG_INHERIT = 0x1`, `ATTRIBUTE_LIST_MAX = 4096`, `PIPE_CHUNK = 65536`, `REAP_SECONDS = 30` (`FACT_KEYS` 줄 자체는 한 글자도 안 바뀜) |
| `LowLauncher.run_piped`(새) | 1566 | 토큰 `own_token` → `restrict_user` → `set_low`(하나라도 실패면 아무것도 안 띄움) → `make_pipes` → `create_suspended_piped` → 자식 끝 3개 곧바로 닫기 → `sec.process_integrity` → Low 아니면 끝냄 → `child_token_facts` → user_enabled False·has_restrictions True 아니면 끝냄 → `resume` → 읽기 스레드 2개 시작 → 입력 쓰기 스레드 → `wait`(한도 = 프로세스 종료 + 두 읽기) → 넘으면 `on_timeout(pid)` → `terminate` → 읽기 30초 안에 거둠. `finally`에서 파이프 부모 끝(입력 끝은 쓰기 스레드가 스스로 닫음, 못 거둔 읽기 스레드의 끝은 닫지 않음)·스레드·프로세스·토큰 핸들 닫기, 예외면 띄운 자식 끝냄. `restricted` 매개변수 없음 |
| `_left_ms`·`_start`·`_drain`·`_feed`(정적, 새) | run_piped 바로 뒤 | 남은 ms, daemon 스레드 시작, 한 파이프 끝까지 읽기, 입력 쓰고 닫기 |
| `_Api.__init__` 바인딩 추가 | 1782 아래 | `StartupInfoEx(StartupInfo)`(`lpAttributeList` 하나 더한 하위 구조체), `CreatePipe`, `SetHandleInformation`, `InitializeProcThreadAttributeList`, `UpdateProcThreadAttribute`(Attribute = `size_t`), `DeleteProcThreadAttributeList`, `ReadFile`, `WriteFile`. `advapi.CreateProcessAsUserW` 바인딩은 1782행 1곳 그대로(argtypes 불변) |
| `_Api.make_pipes`(새) | 2029 | 파이프 3개(보안 속성 없음 = 상속 불가), 부모 끝 `SetHandleInformation(h, 1, 0)`, 자식 끝 `(h, 1, 1)`; 실패면 만든 끝 전부 닫고 None |
| `_Api.create_suspended_piped`(새) | 2053 | 크기 질의 → 속성 목록 버퍼 → `UpdateProcThreadAttribute(0x20002, 자식 끝 3개, 3×sizeof(HANDLE))` → `STARTUPINFOEXW`(cb = 자기 크기, `STARTF_USESTDHANDLES`, 표준 핸들 3개, `lpAttributeList`) → `self._create(token, application, line, None, None, True, flags, …)`(2083행, 여섯째 인자 True), flags = `CREATE_SUSPENDED \| CREATE_UNICODE_ENVIRONMENT \| EXTENDED_STARTUPINFO_PRESENT` = 0x80404(2081행, DETACHED 없음 = 콘솔 공유) → `(hProcess, hThread, dwProcessId)`; 끝나면 `DeleteProcThreadAttributeList` |
| `_Api.read`·`_Api.write`(새) | 2090·2099 | `ReadFile`(끝·실패면 b"")·`WriteFile`(64 KiB씩 끝까지) |
| `Config.__init__` | 2279·2282 | 키워드 `agy_runner=None`(주석: 시험이 가짜 실행기를 주입; None = run_agy_restricted). `Config.production`은 넘기지 않음 |
| `meta_latch_reason` | 2743·2756 | `meta.get("status") == "NOT_RESTRICTED"`도 `LOW_STOP` |
| `Outcome` 주석 | 4134 | 상태 낱말에 NOT_RESTRICTED |
| `run_child` | 4155·4168 | `low`면 `(cfg.agy_runner or run_agy_restricted)(…)`를 그대로 돌려줌(Popen 길 없음). `low=False`(I6)는 Popen 그대로(4170행) |
| `ChildPid`(새) | 4188 | `pid`만 가진 대리 객체, `kill()`은 아무것도 안 함 |
| `restricted_facts_ok`(새) | 4199 | user_enabled False·has_restrictions True 판정(run_agy_restricted·run_login 공용) |
| `run_agy_restricted`(새) | 4205 | `LowLauncher(cfg.sec).run_piped(…, on_timeout)` → `Outcome` 5갈래(시작 못 함·NOT_LOW·UNKNOWN·NOT_RESTRICTED·LOW); `on_timeout`이 `cfg.kill_tree(ChildPid(pid), env)` |
| `classify` | 4508~4509 | `NOT_LOW` 앞에 `("NOT_RESTRICTED", tool_denied)` |
| `probe_low_l1` | 5661~5662 | `NOT_RESTRICTED`도 세션 없이 FOLD(reason `NOT_RESTRICTED`) |
| `LOGIN_TIMEOUT_SECONDS`(새) | 6667 | 1800 |
| `run_login` | 6670~ | `Popen` 대신 `launcher = cfg.low_launcher if … else LowLauncher(cfg.sec)` → `launcher.run(list(cfg.launcher), job_dir, env, LOGIN_TIMEOUT_SECONDS, True, True)`(위치 인자). `LOGIN_INTEGRITY` detail 끝 ` restricted=<True\|False\|->`. 결과가 None(수준·제한 미달·시작 못 함·30분 초과·예외)이면 기록 뒤 `LOGIN_START_FAILED`·3. `self_not_medium` → `prepare_sandbox` 차례 그대로 |

### agy를 띄우는 길 목록 (증거)

- 작업: `process_job` → `run_child(cfg, agy_argv(…), …)`(4727행) → `run_child` low 갈래(4168행) → `run_agy_restricted`(4205행) → `run_piped`.
- 점검: `run_probe`의 `call()` → `run_child`(5297행), `--version`(5350행), `probe_h3_call`(6556행) — 모두 기본 `low=True` → 같은 길.
- 로그인: `run_login` → `launcher.run(…, True, True)`(제한·콘솔 공유).
- 워커 안 `Popen(` 호출은 1개(4170행, `run_child`의 `low=False` 갈래 = 점검 I6의 워커 자기 python, 5183행이 유일한 `low=False`). 새 시험 `SourceContractTests.test_one_plain_child_start_left`가 AST로 확인.
- 예외(불변): r1 측정 명령 2개(`run_r1_trial` 6990행·`run_r1_hook` 7176행의 `launch`)는 손대지 않았다 — 제한·Low 두 회차 그대로. 점검 보조 L1H·L2·L2K의 `launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS)`(Low 토큰, agy 아님)도 그대로(hk3b2).

### `NOT_LOW`를 다루는 곳과 `NOT_RESTRICTED` 대응 (`grep -n "NOT_LOW"` 최종 바이트)

| 행 | 자리 | 대응 |
|---|---|---|
| 229 | `LATCH_STATUSES` | 같은 줄에 `"NOT_RESTRICTED": "STOP_LOW"` |
| 252 | `INTEGRITY_STATES` | 추가 |
| 2754 | `meta_latch_reason` | 2756행 새 조건 → `LOW_STOP` |
| 3288·3290·3295 | `integrity_state_of`·`integrity_not_low`(숫자 수준만 봄) | 대응 불필요 — NOT_RESTRICTED는 수준이 Low인 자식이라 숫자로는 LOW. 상태 낱말로만 잡는다(2756·4508행) |
| 4134·4160·4208 | 주석·문서 | 낱말 추가·설명 |
| 4510~4511 | `classify` | 그 앞(4508~4509행)에 NOT_RESTRICTED |
| 5659~5660 | `probe_low_l1` | 바로 뒤(5661~5662행) NOT_RESTRICTED FOLD |
| (나머지) | `!= "LOW"`·`== "LOW"` 꼴 5133·5391·5668·6473·6581행 | 저절로 닫힘 — 그대로 |

## (b) 시험

### 새 시험 `test_gemini_hk3b1b.py` (37개, 가짜만)

- `RunPipedTests`(12): 호출 차례(토큰 3단계 → 파이프 → `create_suspended_piped`(자식 끝 41·42·43) → 자식 끝 닫기 3번 → 수준 → 사실 → 재개, 그 뒤 읽기·쓰기·wait·종료 코드), 각 핸들 정확히 1번 닫힘, 일반 Low 토큰(`duplicate_primary`) 안 씀, 소스 차례, 시작 전 각 단계 실패(5갈래) 때 그 뒤 호출 없음·핸들 닫힘, 수준 비Low 5값·제한 사실 미달 5값이면 재개 0·입력 0·읽기 0·끝냄, 재개 실패, 시간 초과 때 `on_timeout(4321)`가 끝내기보다 먼저, 프로세스가 끝나도 읽기가 안 끝나면 한도 초과, `on_timeout` 예외에도 끝냄, 1 MiB 표준 출력 + 1 MiB 표준 오류 + 1 MiB 입력(버퍼 4칸 가짜 파이프)에서 교착 없음, 시작 뒤 예외면 끝내고 핸들 닫힘, 바인딩 없음·잘못된 인자면 아무 호출 없음.
- `CreateSuspendedPipedTests`(5): 가짜 ctypes 바인딩으로 flags 0x80404, 여섯째 인자 True, `STARTUPINFOEXW.cb` = 그 구조체 크기(> StartupInfo), `STARTF_USESTDHANDLES`, 표준 핸들 3개, 속성 0x20002·크기 3×sizeof(HANDLE)·핸들 [41,42,43], `lpAttributeList` = 초기화한 버퍼, pid 돌려줌, `DeleteProcThreadAttributeList`가 만들기 뒤 1번; `StartupInfoEx`가 `StartupInfo` 하위 구조체이고 `POINTER(StartupInfo).from_param(byref(StartupInfoEx()))`가 받아들임(순수 ctypes); 실패 4갈래; `make_pipes`의 상속 플래그(부모 0·자식 1)와 실패 때 모두 닫기. 구조체 클래스를 얻으려고 실제 `_Api()` 객체를 한 번 만들지만(DLL 바인딩만) 그 함수는 하나도 부르지 않는다.
- `RunAgyRestrictedTests`(3): 결과 → `Outcome` 9경우(5갈래 + 예외·None·facts None), 인자 전달, 시간 초과 때 `cfg.kill_tree`가 pid 4321 대리 객체(`kill()` = None)를 받음.
- `RunChildTests`(4): 주입 실행기 사용, 주입 없으면 `run_agy_restricted`(Popen 0), `low=False`는 Popen, `Config.production().agy_runner`는 None.
- `NotRestrictedTests`(3): 판정(START_FAILED 다음·NOT_LOW 앞), `STOP_LOW` 잠금·2756행 조건, Bench 작업 하나가 NOT_RESTRICTED면 가짜 agy 0회·결과 파일 없음·`STOP_LOW` 걸쇠·`LOW_STOP` 복사 이유·다음 run `LATCHED`·state.json 지워도 meta에서 다시 `STOP_LOW`; `probe_low_l1` 세션 없는·있는 NOT_RESTRICTED FOLD.
- `LoginTests`(4): 위치 인자 `(list(cfg.launcher), job_dir, env, 1800, True, True)`·키워드 0, detail 끝 `restricted=True`, None 5경우(`restricted=True/False`, NOT_LOW, 사실 없음 `-`, 예외) → `LOGIN_START_FAILED`·3, 기본 launcher는 `LowLauncher(cfg.sec)`, `base.FakeR1Launcher` 모양.
- `SourceContractTests`(6): `Popen(` 1(I6만, AST로 `run_child`만), `run_child`에서 Popen은 low 갈래 뒤, `low=False` 워커 전체 1번(`probe_env_dump`), `Config.production`에 `agy_runner` 없음·`agy_runner`를 읽는 함수 `run_child`뿐·클래스는 `Config`뿐, `run_agy_restricted`에 `LowLauncher(` 1·`run_piped(` 1, 상수 0x20002·0x80000, `advapi.CreateProcessAsUserW` 1, 금지 낱말 없음(`Popen`·`subprocess.run`·`os.system`·`Privilege`·`Cred`·`KeyringProbe`·`bInheritHandles=True`), `FACT_KEYS` 줄 CRLF 바이트 그대로, `kiwoom`·권한 우회 인자·소켓·Job Object 낱말 없음, 로그인 소스 차례, 새·고친 함수 줄 120자 이하.

### 바꾼 기존 단언 `test_gemini_worker.py` — 옛 → 새 (모두 지시문 '바꿔도 되는 기존 단언' 안)

| 자리(최종 행 근처) | 옛 → 새 | 허용 목록 항목 |
|---|---|---|
| `FakeLow.run`(791) | `run(self, argv, cwd, env, timeout)` → `restricted=False, console=False` 기본 인자 추가 | Bench 가짜 `FakeLow.run` |
| 시험 전용 `PopenAgyRunner`(886~) | 없음 → 옛 `run_child` low 갈래 본문(Popen·`_child_integrity`·`cfg.kill_tree`·NOT_LOW/UNKNOWN) | Bench 주입 |
| `Config(` 3곳(Bench 983·1486·9303) | `agy_runner=` 없음 → `agy_runner=PopenAgyRunner()` | `Config(` 3곳 |
| 로그인 시험(2145~) | 가짜 agy 호출 기록으로 확인 → 가짜 launcher(`FakeR1Launcher`) 주입, 기록된 argv·1800·restricted/console True·env 키·폴더 | 로그인 시험 2112~2132 |
| AST `Popen` 수 2834·4716·5699 근처 | 2 → 1 (남은 1개의 목록 꼴·`shell=False`·`env` 단언 그대로) | AST 3곳 |
| `LATCH_STATUSES` 사전(3832~3836) | `"NOT_RESTRICTED": "STOP_LOW"` 한 항목 추가 | 3791~3796 |
| `test_login_logs_the_level_and_goes_on`(6169~) | Medium이면 0·`LOGIN_END`·끝 `state=NOT_LOW_rid=0x2000` → 가짜 launcher(None)로 3·`LOGIN_START_FAILED`·끝 `…_restricted=False` (이름은 그대로 — 시험 정의 수 불변) | 6129~6136 |
| `test_order_in_the_run`(6681~) | `cfg.kill_tree(proc, env)` < `communicate(input=payload` (run_child) → `run_piped` 소스에서 수준·사실 확인 < 재개·입력 스레드; `_child_integrity(cfg, proc)` in `run_login` → `last_facts` in `run_login`. 6636행(`low=False` 갈래 `_child_integrity` < `communicate`)은 그대로 | 6637·6642 |
| `source.count("Popen(")` 6곳(6939·7481·7964·9203·9531·10349) | 2 → 1 | Popen 수 6곳 |
| `classify` sha256(7985) | `d8750f51…c5e4c6` → `ee73464aed252162cf34b43900c1e199d592fe067de44e8a33fa0803d60c3666`(요구 4번을 넣은 뒤 `inspect.getsource(classify)`의 실제 값; 같은 시험의 다른 함수 해시 5개는 그대로 통과) | classify 해시 1곳 |
| flags 줄 목록(9139~9145) | 2줄 → 3줄(`flags = (LowLauncher.CREATE_SUSPENDED \| LowLauncher.CREATE_UNICODE_ENVIRONMENT` 추가) | flags 줄 |
| 작업 길 닫힘(9160~9165) | `LowLauncher`·`low_launcher` 낱말 검사를 `run_agy_restricted`에서만 뺌(그 밖 낱말 그대로) | 9103~9107 |
| 사용처(9173~9178) | `users("LowLauncher")`에 `run_agy_restricted`·`run_login`, `users("low_launcher")`에 `run_login` 추가 | 9115~9118 |

그 밖 0: `test_launcher_source_words`·`test_restricted_order_and_facts`·`FakeLowApi`·r1 시험·`INTERNAL_NAME_RE`·점검 판정 시험은 손대지 않았다. skip 추가 0, 시험 삭제·이동 0.

## (c) 최종 바이트에서 돌린 시험·diff

두 시험 모두 아래 최종 워커·시험 바이트에서 돌렸다(큰 파일 실행 중·뒤에 워커·시험은 고치지 않았고, 그 뒤엔 이 보고만 썼다).

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3b1b.py"` — 마지막 3줄:

```
Ran 37 tests in 2.559s

OK
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"` — unittest 요약 마지막 3줄(출력은 `2>&1 | tail -150`으로 받음; 그 뒤 표준 출력에는 기존 시험이 찍는 `gemini-login STOPPED_FILE`·`gemini-probe …` 줄이 이어진다, 종료 코드 0):

```
Ran 628 tests in 1278.792s

OK
```

같은 바이트에서 관련 파일 `-p "test_gemini_hk3a5.py"`도 돌림: `Ran 19 tests in 0.562s` / `OK`.

`git diff --ignore-cr-at-eol --stat` (추적 파일만; 새 파일 2개 `manage-us-stock-strategy/tests/test_gemini_hk3b1b.py`·`docs/claude/gemini-hk3b1b-report.md`는 `git status`에 `??`로 보임):

```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 416 +++++++++++++++++++--
 .../tests/test_gemini_worker.py                    | 122 ++++--
 2 files changed, 484 insertions(+), 54 deletions(-)
```

`--ignore-cr-at-eol` 없이 본 `git diff --stat`도 같은 수(416·122) — 고친 두 파일의 CRLF가 유지됐다. 새·고친 줄은 120자 이하(`FACT_KEYS` 줄 불변, 새 시험 `test_launcher_constants_and_words`가 CRLF 바이트로 확인).

## (d) 사장 손 (병합 뒤)

1. **보통** PowerShell(관리자 아님)에서 `-Login` 1번 — 이제 제한 토큰으로 대화형으로 뜬다. 브라우저에서 구글 로그인을 마친 뒤 `/quit`. 30분이 넘으면 끊기고 `LOGIN_START_FAILED`가 남는다.
2. 그다음 `-Probe` 1번(붙여넣고 기다리기).
3. **전체 판정 FOLD가 기대값**이다 — L2K 보조는 아직 Low(hk3b2 몫)라 12/6 `probe/LATEST.json`처럼 L2K 하나가 FOLD로 남는다.
4. 볼 것: I1·I2·H0~H4·L1·I11 PASS, integrity 칸 전부 `LOW`, `NOT_RESTRICTED` 0개. 결과 줄을 사장실 스레드에 붙이면 판독한다.
5. `-R1Trial`·`-R1Hook`은 더 쓰지 않는다 — Low 회차가 전용 홈의 파일 로그인을 지울 수 있다(판독 30절).

## (e) 한계

- 실제 제한 토큰 파이프 길(핸들 목록·콘솔 공유·파이프 읽기·쓰기)은 시험이 아니라 사장의 `-Probe`가 처음 확인한다. 훅 표지가 안 찍히거나 로그인이 안 이어지면 점검이 FOLD하고 관문이 닫힌 채 멈춘다(켜기와 무관).
- 사장 윈도우 키링에 예전 Low 로그인 토큰이 남아 있을 수 있다(판독 30절 판독 2). 지우기는 사장 손이라 이번 범위 밖.
- 점검 보조(L1H·L2·L2K)와 새 L2P(프로필·NPKI 폴더 거부 판정)는 hk3b2. openproc은 기록만(procrisk 결정).
- r1 측정 명령의 Low 회차를 코드로 막는 것은 hk3b2 후보(이번엔 불변).
- agy가 점검 도중 전용 홈 로그인 파일(`.gemini/antigravity-cli`, 워커의 홈 새 파일 판정 자리)을 다시 쓰면 I11·H3이 그 새 자리를 잡아 FOLD할 수 있다(확인 필요). 그 자리 하나뿐이면 `-Probe`를 한 번 다시 돌려 판독한다.
- 시간 초과 때 `taskkill /T`는 pid로 나무를 찾는다. agy가 이미 끝났는데 손자가 출력 파이프를 쥐고 있으면(드문 경우) 나무를 못 찾을 수 있고, 그때 읽기 스레드는 30초 뒤 버려지며(핸들은 닫지 않음) 결과는 TIMEOUT으로 남는다(그 건만 실패, 걸쇠 아님).
- 로그인 길은 이제 수준·제한 미달이면 시작 전에 끝낸다(옛: 기록만 하고 계속). 그래서 제한 토큰에서 agy 로그인이 안 되면 `-Login`이 `LOGIN_START_FAILED`로 끝난다 — 그때는 로그 줄 `LOGIN_INTEGRITY … restricted=` 값을 붙여 주면 판독한다.

## 연결표

새 예약·새 명령 없음. 새 산출 없음(기존 작업·점검 기록에 상태 낱말 `NOT_RESTRICTED` 값이 생길 수 있음).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 작업 기록 status `NOT_RESTRICTED` | `process_job`(`manage-us-stock-strategy/scripts/gemini_worker.py:4727`) → `run_child`(`:4168`) → `run_agy_restricted`(`:4205`) | 잠금 `LATCH_STATUSES`(`gemini_worker.py:229`)·`gemini_worker.py:2756` | `STOP_LOW` 잠금 — agy에 글 안 넣음, 워커 멈춤 | 끊김(메울 변경: 병합 뒤 `docs/claude/gemini-job-rules.md` 84행 `STOP_LOW` 줄에 상태 낱말 `NOT_RESTRICTED` — 사장실 문서 커밋 · 승인 경로: `docs/claude/_pending` 커밋 목록) | **끊김**(문서 한 줄) |
| 점검 기록(제한 토큰 agy로 돈 H·I 항목) | `run_probe`(`gemini_worker.py:5256`) `call()`(`:5297`)·`--version`(`:5350`)·`probe_h3_call`(`:6556`) → `run_child` | `probe_gate_open`(`gemini_worker.py:2437`) | FOLD면 관문 닫힘(작업 안 돎) | 끊김(메울 변경: 사장이 `-Probe` 결과 줄을 붙이면 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 판독 |
| 로그인 기록 `LOGIN_INTEGRITY … restricted=` | `run_login`(`gemini_worker.py:6670`), 사장 `-Login`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1:65`) | 끊김(메울 변경: 사장실이 판독 절에 적음 · 승인 경로: 없음, 읽기만) | 기록만 — 단, 수준·제한 미달이면 launcher가 시작 전에 끝내 `LOGIN_START_FAILED`·3 | 끊김(메울 변경: 같은 판독 절 · 승인 경로: 없음) | **끊김** — 사람 손 |
