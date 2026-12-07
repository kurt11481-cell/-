# gemini-hk3a2 — R1 측정 보충: 제한 토큰 agy가 훅 프로그램을 실제로 띄우는가(`--r1-hook`, 판정·운영 불변)

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(226행)·`gemini-sub-1202-procrisk`(228행) — **하지 않음** 그대로(켜지 않고, 점검 판정·관문·작업 실행 길을 바꾸지 않는다). 키움 자격 증명·토큰·`.env`, agy 로그인 파일 내용은 어떤 코드도 읽지 않는다.

- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-07 16시대 KST. 사장 결정 카드 '훅 실행 확인만 한 번 더 잴까요…'에서 **'훅 실행만 다시 재기'**(16:04 KST). 기준 커밋 = gemini-hk3a 병합 `424abad`(행 번호는 이 기준).
- 왜: hk3a 측정(`workspace/outputs/gemini/r1-trial/20261207-155819.json`, 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 28절)에서 제한 토큰은 키링·사장 프로필·NPKI를 막았고 agy 로그인도 전용 홈 파일로 유지됐다. 다만 **M7: 제한 토큰 보조(콘솔 없음, detached)가 python 자식을 띄우면 0xC0000142**였다(Low 대조 0). 운영 워커는 숨긴 PowerShell 창(콘솔 있음, `manage-us-stock-strategy/scripts/register_gemini_worker_task.ps1` 81행)에서 돌고, agy는 그 콘솔을 물려받는다. 그래서 '콘솔을 물려받은 제한 토큰'에서 (1) 보조가 python을 띄우는지 (2) **agy가 훅 프로그램을 실제로 띄우는지**를 잰다. 설계 `docs/claude/gemini-keyring-close-design-2026-12-07.md` 6절 'M7 자식을 못 띄움' 갈림을 운영 조건으로 다시 가른다.

## 확인된 사실 (`424abad`)

- `run_r1_trial` 6537행(앞 검사 STOP·`self_not_medium`·`low_label_state` → `prepare_sandbox(cfg, R1TRIAL_NAME, PROBE_GEMINI_BYTES)` → 보조 `R1TRIAL_SCRIPT_BYTES` 쓰기·sha 대조 → 안쪽 `launch`·`helper` → … → `write_hook_files(cfg, job_dir)`), 상수 6279~6292행, `r1_code` 6298행, `r1_stop` 6384행, `main` 6937행(`--r1-trial`).
- `LowLauncher.run(argv, cwd, env, timeout, restricted=False, console=False)` 1446행~: `console=True`는 `restricted=True`와만(아니면 None), `_Api.create_suspended(…, console=False)` 1724~1733행(console이면 flags에서 `DETACHED_PROCESS`만 뺌).
- 둘째 보조 op `spawn <python>` = `subprocess.run([python, '-I', '-c', 'pass'], timeout=30, 입출력 DEVNULL)`(바이트는 이 작업에서 바꾸지 않는다).
- 훅: `HOOK_SOURCES = ("home", "job")` 297행, `HOOK_EVENTS = ("session", "invoke", "pre")` 298행, `read_hook_logs(job_dir)` 3348행(→ `({src: mark lines}, {src: pre lines})`, 로그 자리가 링크·파일이면 `"?"`), `prepare_sandbox`가 매번 훅 파일과 새 실행 표지를 쓴다(`write_hook_files`). print 모드 점검에서 SessionStart(session) 표지는 두 출처 모두 찍혔다(판독 18절).
- hk3a M9(제한 + `console=True` interactive agy 2번, 아무것도 묻지 않고 `/quit`) 뒤 `C:\gemini-work\jobs\_r1-trial\.hooklog` 폴더 자체가 없었다(사장 확인 2026-12-07 16:25 KST; `write_hook_files` 3294행은 `.hooklog`를 지우지 않음). 곧 interactive 시작만으로는 SessionStart 표지가 안 찍히거나 제한 토큰에서 훅이 안 떴다 — 둘을 가르려고 Low 대조와 한 번의 질문(`hi`)을 넣는다.
- 시험 계약: `HK3ALauncherTests.test_console_only_with_the_restricted_token` 11059~11067행(`console=True` 단독 → None), `HK3ASourceContractTests` 11787행~(`R1_FUNCS` 11790~11792행, `test_outside_the_job_and_probe_paths`의 `users("R1TRIAL_SCRIPT_BYTES") == {"run_r1_trial"}`·`users("R1TRIAL_SCRIPT_SHA256")`, `test_restricted_and_console_arguments_only_in_the_trial`의 `holders == {"run_r1_trial"}`와 `users("launch")`), ps1 상호 배타 줄 단언 6369~6372행, ps1 필수 줄 11877~11879행, 상호 배타 쌍 `test_main_flags`, `Popen(` 수 2 단언(6883·7425·7908·9138·9465·10283행), ASCII·`kiwoom` 금지 2771~2778행, `LowLauncher` 소스 금지 낱말 9072~9076행·`Cred` 금지(`HK2B2BSourceContractTests`), `LowLauncher` flags 줄 2개 단언 9083~9087행, `HK2B1SourceContractTests`의 `users("LowLauncher")`·`users("low_launcher")` 집합 9110~9113행(점검 3개 + `run_r1_trial`), `users("run_r1_trial") == {"main"}` 11827행, `CreateProcess`는 `LowLauncher` 안에서만.

## 바꿀 파일 (이 4개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`
- `manage-us-stock-strategy/scripts/run_gemini_worker.ps1`
- `docs/claude/gemini-hk3a2-report.md` (새 보고서)

## 구현 요구

### 1. 실행기: 콘솔 공유를 보통 Low에도 허용

1. `LowLauncher.run`에서 `console=True`를 `restricted=False`와도 쓸 수 있게 한다(그 경우 지금의 Low 길 — `duplicate_primary` → `set_low` — 에 flags만 `DETACHED_PROCESS` 없이). 새 flags 줄을 만들지 않는다(9083~9087행이 flags 줄 2개를 그대로 단언) — 바꾸는 것은 `run`의 1450~1451행 두 줄(console 단독 거절)과 문서 문자열 1378~1380행, 그리고 console 값을 `create_suspended`까지 넘기는 데 꼭 필요한 줄뿐이다. 두 값이 모두 False인 기본 길은 바이트 그대로 같은 호출(기존 시험 `test_default_arguments_keep_the_old_calls` 그대로 통과). 제한 길·재개 전 확인은 바꾸지 않는다.

### 2. 측정 명령 `run_r1_hook(cfg, ask=None)` — `--r1-hook`, ps1 `-R1Hook`

2. 앞 검사와 준비는 `run_r1_trial`과 같은 꼴·같은 이름(`R1TRIAL_NAME`, `prepare_sandbox(cfg, R1TRIAL_NAME, PROBE_GEMINI_BYTES)`, 보조 쓰기·sha 대조, 실패 단어·끝 코드 같음, 로그 낱말은 `R1_HOOK_…`). 공통 부분을 도우미로 빼도 되지만 `run_r1_trial`의 동작·순서 단언은 그대로 통과해야 한다.
3. 측정(차례대로, 하나가 실패해도 다음; 값은 `r1_code`):
   - `h1_con` = 제한 + `console=True`로 보조 `spawn <cfg.hook_python>` (기대 0)
   - `h1_det` = 제한 detached 보조 `spawn` (hk3a M7 재현, 기대 0xC0000142)
   - `h1_low` = 보통 Low detached 보조 `spawn` (대조, 기대 0)
   - `h1_low_con` = 보통 Low + `console=True` 보조 `spawn` (대조)
   - `h0_script` = 제한 detached 보조 `openread <hook_script_path(cfg)>`, `h0_file` = 제한 detached 보조 `mkfile <job_dir>`(둘 다 보조 바이트 그대로, H2 판독용 대조)
   - **H2 agy 훅 실제 실행(사장 손 2번)** — 회차마다: `prepare_sandbox`를 다시 불러 훅 표지를 새로 쓴 뒤(같은 이름; `SandboxError`면 그 회차는 띄우지 않고 값은 None, `h2_<회차>_reason`에 이유 단어를 적고 다음 회차로), ASCII 한 줄 `gemini-r1-hook AGY round=<low|restricted>: when the prompt shows, type hi and press Enter, wait for the answer (about 10 seconds), then type /quit (answer Yes if asked to trust the folder)` → `list(cfg.launcher)`를 `console=True`로 띄운다(env = 그 회차 `prepare_sandbox` env, cwd 작업 폴더, 300초). 끝난 뒤 `read_hook_logs(job_dir)`로 **출처·사건별 표지 줄 수만** 기록(`{"home": {"session": n, "invoke": n, "pre": n}, "job": {…}}`, `"?"`면 `"BAD"`), 표지 줄 내용·nonce는 기록하지 않는다. 회차 차례: 먼저 `h2_low`(보통 Low, 대조), 그다음 `h2_restricted`(제한). 각 회차의 끝 코드도 `h2_low_exit`·`h2_restricted_exit`.
   - 사건 이름이 `HOOK_EVENTS` 밖인 표지는 `other` 수로만 센다.
4. 끝: `write_hook_files(cfg, job_dir)`(마지막으로 `prepare_sandbox`가 성공한 `job_dir`). 기록 `workspace/outputs/gemini/r1-trial/<KST 시각>-hook.json`(schema `gemini-r1-hook-1`, agy sha256, 시작·끝 KST, 토큰 `last_facts`, 위 값들, status). H2 전에 한 번 쓰고 H2 뒤 덮어쓴다. ASCII 한 줄 `gemini-r1-hook DONE h1=<con>/<det>/<low>/<low_con> h2_low=<exit>,<home session>/<job session> h2_restricted=<exit>,<home session>/<job session>`(None은 `-`). 점검 기록·`LATEST`·관문·스위치·큐·상태 파일은 쓰지 않는다. 사용자 이름·SID 문자열·로그인 파일 내용 없음.
5. `main` 상호 배타 묶음에 `--r1-hook`. ps1: `[switch]$R1Hook`, 상호 배타 줄에 `$R1Hook`, `if ($R1Hook) { $arguments += "--r1-hook" }`. 그 밖 ps1 줄 불변.

## 시험 (가짜만 — 실제 토큰·프로세스·agy 호출 0)

- 실행기: Low + `console=True`가 Low 길 그대로에 flags만 `DETACHED_PROCESS` 없음, 기본 길 불변, 제한 길 불변.
- `run_r1_hook`: 앞 검사 세 갈래와 샌드박스·보조 실패 기록, 측정 차례·인자(제한·콘솔 여부, 시간 60/300초), H2 회차마다 `prepare_sandbox` 다시 부름, 표지 수 집계(가짜 훅 로그 — 출처·사건별, `"?"` → `BAD`, `other`), H2 전 기록 쓰기, DONE 줄 꼴, 기록에 표지 내용·nonce·사용자 이름 없음, 점검 `LATEST`·관문 불변, `main --r1-hook`, ps1.
- 소스 계약: `run_r1_hook`과 새 도우미는 `run_once`·`process_job`·`run_probe`·`run_child`·`run_login` closure 밖, 같은 금지 낱말(`test_trial_order_and_words`의 목록) 적용.
- 새 단언: `users("run_r1_hook") == {"main"}`, `register_gemini_worker_task.ps1`(`REGISTER_PS1`)에 `R1Hook` 없음.
- **바꿔도 되는 기존 단언(이것뿐, 보고 (b)에 '옛 → 새')**: `test_console_only_with_the_restricted_token`(11059~11067행 — 'console 단독 → None'을 'console 단독 → Low 길 + DETACHED 없는 flags'로; 시험 이름은 그대로 둔다) · `HK2B1SourceContractTests` 9110~9113행 `users("LowLauncher")`·`users("low_launcher")` 집합에 새 함수(또는 공통 도우미) 추가 · `HK3ASourceContractTests`의 `R1_FUNCS`에 새 함수 추가, `users("R1TRIAL_SCRIPT_BYTES")`·`users("R1TRIAL_SCRIPT_SHA256")`·`holders`·`users("launch")` 집합에 새 함수(또는 공통 도우미) 추가(`users("run_r1_trial") == {"main"}` 11827행은 바꾸지 않는다) · 공통 도우미로 뺐다면 `test_trial_order_and_words`의 문자열 자리 단언을 그 도우미 소스로 옮김(순서·문자열은 그대로) · ps1 상호 배타 줄 6369~6372행에 `$R1Hook` · `test_main_flags` 상호 배타 쌍 추가. `Popen(` 수 2, `R1TRIAL_SCRIPT_BYTES`·`LOWPROBE_SCRIPT_BYTES`·훅·설정 바이트, `PROBE_SCHEMA`, 점검 항목·순서, `INTERNAL_NAME_RE` 단언은 바꾸지 않는다. 그 밖 0.

## 지켜야 할 것

- 워커 소스(주석 포함)는 ASCII만, `kiwoom` 낱말 없음. `LowLauncher` 클래스 소스에는 주석까지 `Cred`·`KeyringProbe`·`Popen`·`subprocess.run`·`AdjustTokenPrivileges` 낱말을 쓰지 않는다. `CreateProcess` 낱말은 `LowLauncher` 밖에 쓰지 않는다. 권한 표지 문자열은 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- 시간: 대상 시험 한 번이 약 21분이다. 다 만든 뒤 대상 시험을 한 번 돌리고, 실패한 때만 고쳐 다시 돌린다. 시험 명령은 `tools/dev_pipeline/builder-rules.md` 6행 글자 그대로.
- agy·실제 점검·워커·`--r1-hook`·`--r1-trial`·`--login`·`--setup-low`·`--undo-low` 실행 금지. 실제 `C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다.
- 운영 길(`run_once`·`process_job`·`run_child`·`call()`), `run_probe`·판정·관문, `run_r1_trial`의 측정 값·기록 꼴, 훅·설정 바이트, 두 보조 바이트는 바꾸지 않는다. 소켓·포트·Job Object 없음.
- `gemini-job-rules.md`·설계·검수·사전 등록·켜기 파일·큐·`register_gemini_worker_task.ps1`은 고치지 않는다.
- 판단이 필요하면 BLOCKED.md.

## 보고 docs/claude/gemini-hk3a2-report.md

- 보고 연결표는 아래 연결표를 이번 결과 행 번호로 맞춰 옮긴다. ②③⑤ 칸에 파일:줄도 끊김도 아닌 말만 쓰지 않는다.
- (a) 바뀐 함수·행, 기본·제한 길 불변 증거.
- (b) 시험 요약·'옛 → 새'(허용 목록 안인지).
- (c) 시험 마지막 3줄, `git diff --ignore-cr-at-eol --stat` — 직접 돌린 출력 그대로('예상'·'미실행' 문장 금지). 파일 해시 값은 넣지 않는다.
- (d) 사장 손: 병합 뒤 **보통** PowerShell에서 `-R1Hook` 1번. agy가 두 번 뜬다(보통 Low, 그다음 제한) — 매번 입력 칸이 보이면 `hi`를 치고 답을 기다린 뒤(약 10초) `/quit`(폴더 신뢰를 물으면 Yes — 첫 회차에만 물을 수 있다). 오류 창이 뜨면 그 글을 알려 준다.
- (e) 한계: 판정 없는 기록 · interactive 시작에서 SessionStart 표지가 찍히는지는 Low 대조(h2_low)로 본다 — h2_low가 0이면 이 방법으로는 가를 수 없음 · 훅 프로그램은 모든 실패를 삼키므로(`gemini_worker.py` 389~392행) h2_restricted 0·h2_low ≥1은 '표지가 안 찍힘'까지만 뜻한다(h0_script·h0_file과 함께 읽음) · 판독은 session과 invoke(질문 `hi`로 생김) 표지를 함께 본다, `hi`에 모델이 도구를 부르면 pre 표지도 생길 수 있다(수만 기록) · h1_con 0은 훅이 뜬다는 증거가 아니다(보조 `spawn`은 콘솔을 그대로 물려받는 자식만 잼) — 판단은 h2_restricted로 하고, h1_con ≠ 0이면 H2와 무관하게 설계 6절 갈림 · 보이는 PowerShell 창의 interactive 실행은 운영(숨긴 예약 작업 콘솔 `register_gemini_worker_task.ps1` 81행 + print 모드 파이프)의 근사다 — 그 조건은 hk3b 점검 H0에서 보고, 운영에서 표지가 0이면 `HOOK_NOT_LOADED` → `STOP_HOOK`(`gemini_worker.py` 226~227행)으로 닫힌다 · PreToolUse(pre) 거부 자체는 모델 호출이 필요해 이 측정에 없음(hk3b 뒤 점검 H0~H4).

## 연결표

새 예약 없음. 새 산출 = 기록 `workspace/outputs/gemini/r1-trial/<시각>-hook.json`, 명령 `--r1-hook`/`-R1Hook`.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| r1-hook 기록(h0·h1·h2) | 워커 `run_r1_hook`(새, `manage-us-stock-strategy/scripts/gemini_worker.py` `main` 6937행에서 부름), 사장 `-R1Hook`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1:37`·`:62~67`) | 끊김(메울 변경: 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: `docs/claude/gemini-keyring-close-design-2026-12-07.md` 6절 갈림, 안 B면 사장 결정 카드) | hk3b 지시문으로 가거나 안 B 카드 | 끊김(메울 변경: 사장이 '완료'를 친 뒤 판독 절이 없으면 사장실 다음 답 첫 줄에 🟡 · 승인 경로: 같은 판독 절) | **끊김** — 판정 없는 기록이라 사람 판독 단계 |
| 명령 `-R1Hook` 실패 줄 | `manage-us-stock-strategy/scripts/run_gemini_worker.ps1:32~40` 래퍼 로그 + 워커 `log_line` `manage-us-stock-strategy/scripts/gemini_worker.py:2003` | 끊김(메울 변경: 사장이 화면의 `gemini-r1-hook …` 한 줄을 붙여넣고 사장실이 판독 절에 적음 · 승인 경로: 없음, 읽기만) | 실패 이유별로 사장실이 다음 손을 안내 | 끊김(메울 변경: 사장실이 붙여넣은 줄을 판독 절에 적음 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 손 |

## Judge 확인 항목

1. 허용 파일 4개, 무관한 서식 변경 0.
2. `LowLauncher.run` 기본 길·제한 길 불변, Low + console은 flags만 다름, 특권·권한 상승 없음, `CreateProcessAsUserW` 바인딩 1곳.
3. `run_r1_hook`: 앞 검사·준비가 `run_r1_trial`과 같은 꼴, 측정 차례·조건, H2 회차마다 훅 표지 새로 씀, 표지는 수만 기록, H2 전 기록 쓰기, 점검·관문·LATEST·스위치 불변, 사용자 이름·SID·로그인 파일 내용 없음.
4. `run_r1_trial` 동작·기록 꼴 불변, 두 보조 바이트 불변, `Popen(` 수 2.
5. 바꾼 기존 단언이 허용 목록 안, 그 밖 0, skip 0, 새 실패 0.
6. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경 · 승인 경로)'(사람 손 행 포함). 보고 (a)~(e), 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-hk3a2", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 200, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "manage-us-stock-strategy/scripts/run_gemini_worker.ps1", "docs/claude/gemini-hk3a2-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "feat(gemini-hk3a2): r1 hook command measures whether a console-sharing restricted token starts the helper python and the agy hook program, Low console control, counts only"}
```

조언 기록: 조언(Fable high) 8건 — 결론 바뀜 3(앞 측정 M9의 훅 기록을 먼저 읽기 → 큐 순서 변경, 9110~9113행 허용 목록 추가, H2 판독 대조 h0·10초 대기) · 정정 5(prepare_sandbox 회차 실패, 운영 근사 한계, h1_con 해석, 연결표 ps1 행, 허용 목록 정리·사실 절 행 번호) · 미반영 0 (189k 토큰, 7분). 조언 뒤 스레드 수정 1: 사장 확인(16:25 KST)으로 M9 뒤 `.hooklog`가 없어 H2에 질문 `hi` 한 번을 더함(invoke 표지로 '훅 안 뜸'과 '시작만으로 안 찍힘'을 가르기 위함) — 재조언 생략(측정 문장 1줄·보고 문장 2줄 변경, 계약·허용 목록 불변).
