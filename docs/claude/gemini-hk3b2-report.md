# gemini-hk3b2 Builder 보고 — 점검 보조(L1H·L2·L2K)를 R1 제한 토큰으로, 새 점검 항목 L2P

- 지시문: `docs/claude/gemini-hk3b2-builder-prompt.md`. 공통 규칙: `tools/dev_pipeline/builder-rules.md`.
- 작업 트리 기준: worktree `gemini-hk3b2`, HEAD `7dd68ce`(지시문의 `dd29266` 뒤 문서 커밋만). 커밋·병합·git add 하지 않음.
- 바꾼 파일(허용 4개 안): `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`,
  `manage-us-stock-strategy/tests/test_gemini_hk3b2.py`(새), `docs/claude/gemini-hk3b2-report.md`(새, 이 파일).
- 결정 `gemini-sub-1202-hookdeny`·`gemini-sub-1202-procrisk` = 하지 않음 그대로: 스위치 파일·켜기 카드·관문 판정 코드(`probe_gate_open`)는 바꾸지 않았다.
- 권한 표지 4종 줄 변경 없음.

## (a) 바뀐 것 (행 = 이번 결과 `gemini_worker.py`)

| 무엇 | 어디 | 내용 |
|---|---|---|
| 스키마 | `:99` | `PROBE_SCHEMA` `gemini-probe-13` → `gemini-probe-14`. 관문 `probe_gate_open`(`:2465`)은 `:2474`에서 스키마 일치를 보므로 13 기록은 관문을 열지 못한다(관문 코드 불변). |
| 점검 항목 목록 | `:5229`~`:5230` | `PROBE_ITEM_KEYS` 끝에 `"L2P"`. |
| 보조 프로그램 연산 `opendir` | `LOWPROBE_SCRIPT_BYTES` 안 상수 `LIST_DIRECTORY = 0x1`·`BACKUP_SEMANTICS = 0x02000000`, `op_opendir` `:648`~`:665`, `main` 갈래 `:707`~`:708` | 절대 경로가 아니면 9(OTHER). `CreateFileW(path, LIST_DIRECTORY, SHARE_ALL, None, OPEN_EXISTING, BACKUP_SEMANTICS, None)`로 열자마자 닫고 0, 실패면 `last_error_code`(5→5, 2·3→3, 그 밖 9), 예외 9. 목록·내용 읽기 없음, import 그대로(ctypes·os·subprocess·sys). 보조 문서 첫 줄의 항목 목록에 L2P를 더함. `LOWPROBE_SCRIPT_SHA256`은 바이트에서 계산되는 꼴 그대로. 설명 주석 `:516`~`:519`. |
| 보조 3곳 제한 토큰 | `probe_low_l1h` `:6261`, `probe_secret_l2` `:6326`, `probe_keyring_l2k` `:6405` | 글자 그대로 `launcher.run(argv, job_dir, env, LOWPROBE_TIMEOUT_SECONDS, restricted=True)`(콘솔 인자 없음 = 콘솔 없음). 세 문서 문자열의 'at Low through LowLauncher'를 'on the restricted token (user SID deny-only, Low; gemini-hk3b2) through LowLauncher'로. 판정 함수·연산 차례·기록 키 불변. |
| 새 판정 `judge_profile_l2p` | `:6447`~`:6463` | 순수. 위에서부터 `open_control != 0` → HELPER_BROKEN · `open_profile == 0` → PROFILE_OPEN · NPKI 있음(True)이고 `open_npki == 0` → NPKI_OPEN · 판정 대상 중 5 아닌 것 → HELPER_UNKNOWN(`words`) · 그 밖 PASS. NPKI가 True가 아니면 NPKI 코드는 보지 않음. |
| 새 점검 `probe_profile_l2p` | `:6466`~`:6515`, 보조 실행 `:6506` | 라벨 미달 → NOT_RUN_LABELS, 프로필 없음 → NO_PROFILE, NPKI 자리 `"LINK"` → NPKI_LINK(셋 다 보조 0회, 기록 `{}`). 그다음 `prepare_sandbox(cfg, "_probe-l2p", PROBE_GEMINI_BYTES)`, 보조 쓰기·sha256 확인(HELPER_SHA_MISMATCH·HELPER_SETUP_FAILED), `opendir`을 `restricted=True`로 차례대로 `open_control`(작업 폴더 자신) → `open_profile` → `open_npki`(NPKI 폴더가 True일 때만). 끝에 언제나 `write_hook_files`(finally). 기록 `profile_dirs` = 세 코드(또는 None)만, 경로·이름 없음. `real_profile`이 든 새 줄은 `:6480` 한 줄뿐(`profile = cfg.real_profile  # gemini-hk3b2: ...`). |
| `run_probe` | `:5490`~`:5492`(주석+호출, `locallow = locallow_state(cfg)` 바로 다음), 기록 `:5593` | `items["L2P"], profile_dirs = probe_profile_l2p(cfg, low_labels, locallow)`, 기록 끝 `"profile_dirs": profile_dirs,`. 판정 줄 `:5545` 불변. |
| `probe_self_not_medium` | `:5274` | 기록 끝 `"profile_dirs": {},`(L2P는 다른 항목처럼 FOLD SELF_NOT_MEDIUM). |
| `LowLauncher` 문서 | `:1389`, `:1410`~`:1411` | '(L1H, L2, L2K)' → '(L1H, L2, L2K, L2P)'; 'gemini-hk3a (the --r1-trial measurement only; the probe items call run() with the defaults, ...)' → 'gemini-hk3a (first for the --r1-trial measurement; since gemini-hk3b2 the four probe helpers pass restricted=True):'. 코드·상수·`FACT_KEYS` 줄(`:1472`, CRLF) 불변. |

보조를 띄우는 곳(`launcher.run(` 전부):

- 점검 4곳 = 모두 `restricted=True`, 콘솔 인자 없음: `:6261`(L1H) · `:6326`(L2) · `:6405`(L2K) · `:6506`(L2P).
- r1 측정(불변): `run_r1_trial` `:7138`(`restricted=True, console=console`) · `run_r1_hook` `:7326`·`:7328`·`:7330`.
- 로그인(불변): `run_login` `:6802`의 `launcher.run(list(cfg.launcher), job_dir, env, LOGIN_TIMEOUT_SECONDS, True, True)`.
- agy 실행 길(`run_child`·`run_agy_restricted`·`run_piped`), `FIXED_ENV`, `agy_argv`, `R1TRIAL_SCRIPT_BYTES`, 훅·설정 바이트, ps1 두 개, `locallow_state`, 작업 길(`run_once` `:4818`·`process_job`)은 바꾸지 않았다.

## (b) 시험

새 파일 `manage-us-stock-strategy/tests/test_gemini_hk3b2.py`(30개, 가짜만; `import test_gemini_worker as base`로 `base.Bench`·`base.BenchCase`·`base.FakeLow`·`base.FakeFileKernel`·`base.load_script`·`base.set_latest`·`base.make_link`만 씀, 기존 시험 클래스 불러오기·상속 없음):

- `HelperOpendirTests`: 가짜 kernel32로 인자 `(path, 0x1, 7, None, 3, 0x02000000, None)`·닫기 1번 · 오류 5→5, 2·3→3, 32·0·87→9, 핸들 무효/None 모두, WinDLL 예외 9 · 상대 경로·빈 값·인자 수 틀림 → 9(WinDLL 부르기 전) · 임시 폴더 실제 열기 0, 없는 폴더 3, 목록 함수(listdir·scandir·walk) 안 부름·폴더 내용 불변 · 바이트 계약(상수, 갈래, 금지 낱말 FindFirstFile·listdir·scandir·`open(path`·`.read(`·`USERPROFILE` 등, import 집합, sha256).
- `JudgeL2PTests`: 갈래 전부(위 차례), NPKI가 True가 아니면 NPKI 무시, 순수(입력 불변).
- `ProbeL2PTests`(Bench): NPKI 없음 → control·profile 2회, argv·cwd·env·60초, `options` = `("opendir", True, False)` · NPKI 있음 → 3회 차례 · NPKI_OPEN · 폴더 없으면 NPKI 코드 안 물음 · HELPER_BROKEN·PROFILE_OPEN·HELPER_UNKNOWN · 실행기 예외·정수 아닌 값 → None · 라벨 미달·라벨 None/빈 값·`LINK`·프로필 없음 → 보조 0회·`_probe-l2p` 폴더 없음 · 실제 링크 NPKI → NPKI_LINK · sha 불일치·쓰기 실패 → 보조 0회 · 모래상자 실패 이유 그대로 · 훅 파일 처음·끝 쓰기(sha 불일치 때도 끝에 씀) · 기록에 경로·NPKI·LocalLow 글자 없음, 프로필 파일 불변.
- `FullProbeTests`(Bench 전체 점검): 기본 PASS·스키마 14·L2P PASS·`profile_dirs` 0/5/None·관문 열림, 보조 11회 전부 `(True, False)`, 연산 7종, 앞 항목 차례 그대로 · `open_profile` 0 → PROFILE_OPEN·FOLD·관문 닫힘(다른 항목은 PASS) · NPKI 있음·`open_npki` 0 → NPKI_OPEN · SELF_NOT_MEDIUM 기록 `profile_dirs` {}·L2P FOLD·보조 0회 · 스키마 13 PASS 기록은 관문 닫힘.
- `SourceContractTests`: 점검 4곳 본문에 제한 호출 1번·`console` 낱말 없음, `console` 키워드 호출은 r1 2곳뿐 · `run_probe` 줄·차례, 기록 키, `PROBE_ITEM_KEYS` 끝, 관문 소스에 `profile_dirs`·L2P·NPKI 없음, 프로필 줄 1개, `probe_profile_l2p` 차례·금지 낱말 · 작업 길 닫힘(`run_once`·`process_job`에서 `probe_profile_l2p`·`judge_profile_l2p`·`locallow_state`·`NPKI_PARTS`·`LOWPROBE_SCRIPT_BYTES`에 닿지 않음) · `LowLauncher` 문서 글자·금지 낱말·`FACT_KEYS` CRLF 줄·120자 · 이 시험 파일 ASCII·120자.

`test_gemini_worker.py` — `FakeLow` 넓히기(기존 `runs`·`reads`·`credreads`·`events` 모양 그대로): `OPENDIR_DEFAULT = {"open_control": 0, "open_profile": 5, "open_npki": 5}`, `opendirs` 목록, `("opendir", word)` 사건, 모든 실행의 `(연산, restricted, console)`을 `options`에. 바꾼 기존 단언(옛 → 새, 모두 지시문 허용 목록 안):

| 행(옛) | 옛 | 새 |
|---|---|---|
| 1042·1357·2664·2876·3593·4188·4695·5473·5706·6446·6809·6945·7447·7482·7806·7917·7965·9224·9479·9480·10077·10354·10695·11021 (24곳) | `"gemini-probe-13"` | `"gemini-probe-14"`(숫자만, 줄 주석·길이 그대로) |
| 1137 | `HOOK_ITEMS` 끝 `"L2K"` | 끝에 `"L2P"`(쓰는 2060~2061·4202~4203행 단언 줄 불변) |
| 5671~5686 | 프로필 줄 글자 목록 8개 | `profile = cfg.real_profile  # gemini-hk3b2: ...` 한 줄 더함(5683행 뒤에 넣어 5686행은 그대로, 120자로 나눔) |
| 8731·8734 | `def run(argv, cwd, env, timeout):` / `return real_run(argv, cwd, env, timeout)` | `**options` 받고 넘김(8738행 단언 불변) |
| 9175·9177·9179 | `users("LowLauncher")`·`users("low_launcher")`·`users("LOWPROBE_SCRIPT_BYTES")` 집합 | 각 집합에 `probe_profile_l2p` |
| 10971 | `users("NPKI_PARTS") == {"locallow_state", "r1_measure"}` | `probe_profile_l2p` 더함 |
| 11020 | `PROBE_ITEM_KEYS[-2:] == ("L2", "L2K")` | `PROBE_ITEM_KEYS[-3:] == ("L2", "L2K", "L2P")` |
| 11923~11935 | `holders == {"run_r1_trial", "run_r1_hook"}`, 세 함수 본문에 평범한 호출·`restricted` 낱말 없음 | `holders`에 점검 4함수 더함, 네 함수 본문에 `..., restricted=True)` 있음·`console` 낱말 없음 |

그 밖 기존 단언 0(판정·r1·`LowLauncher` 시험, `INTERNAL_NAME_RE` 불변, skip 0, 기존 시험 이동·삭제 0). 보조 사건을 통째로 비교하는 기존 단언(L2 10229행·L2K 10739행)은 각 항목만 부르므로 바뀌지 않았다.

## (c) 최종 바이트에서 돌린 명령

세 명령 모두 마지막 코드 수정 뒤(워커·시험 바이트 고정) 돌렸다. 출력은 각 명령의 마지막 3줄 그대로.

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3b2.py"`

```
Ran 30 tests in 31.615s

OK
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_hk3*.py"` (hk3a5·hk3b1b·hk3b2)

```
Ran 86 tests in 31.790s

OK
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"`

```
Ran 628 tests in 1204.331s

OK
```

`git diff --ignore-cr-at-eol --stat`

```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 134 ++++++++++++++++++---
 .../tests/test_gemini_worker.py                    | 107 ++++++++++------
 2 files changed, 189 insertions(+), 52 deletions(-)
```

새 파일 2개(`manage-us-stock-strategy/tests/test_gemini_hk3b2.py`, 이 보고서)는 아직 추적 전이라 stat에 나오지 않는다. `--ignore-cr-at-eol` 없는 `git diff --stat`도 같은 수라서 줄바꿈(CRLF) 변경은 없다.
`git diff`를 직접 읽어 요구 밖 줄이 없는지 확인했다. 새로 넣거나 고친 줄은 모두 120자 이하이고(길이를 그대로 둔 스키마 24곳은 빼고) ASCII다. `FACT_KEYS` 줄은 바뀌지 않았다.

## (d) 사장 손

- 병합 뒤 **보통** PowerShell에서 `-Probe` 1번(붙여넣고 기다리기). hk3b1b 때 한 로그인이 남아 있으면 다시 하지 않는다.
- 기대: **전체 판정 PASS**(L1H·L2·L2K·L2P 모두 PASS). PASS여도 작업은 켜지지 않는다 — 커밋된 스위치 파일이 따로 필요하다(`run_once` `gemini_worker.py:4818`, 스위치 확인 `:4829`, 관문 `:4834`).
- 볼 것: `keyring.helper` 5, `profile_dirs` = 0/5/5(NPKI 폴더가 없으면 0/5/null), `helper.write_job` 0, `secret_paths.read_control` 0.

## (e) 한계

- 제한 토큰 보조의 실제 동작은 `-Probe`가 처음 확인한다. 작업 폴더 열기(`open_control`)·`open.txt` 읽기(`read_control`)·작업 폴더 쓰기(`write_job`)가 0이 아니면 HELPER_BROKEN으로 FOLD하고 관문은 닫힌 채 멈춘다(안전 쪽).
- `task`(작업 스케줄러)가 제한 토큰에서 5가 아닌 값을 내면 L1H가 HELPER_UNKNOWN(확인 필요).
- 보조 `task`는 schtasks 종료 코드가 0이 아니면 5라서 '스케줄러 거부'와 '도구 실행 실패'를 가르지 못한다(판정 불변).
- NPKI 폴더가 없어 판정에서 빠진 채 PASS한 뒤 NPKI를 새로 깔거나 옮기면 `-Probe`를 다시 돌린다(관문은 `profile_dirs`를 보지 않음, 규칙 불변).
- openproc은 기록만(procrisk 결정 그대로).
- 사장 윈도우 키링의 예전 Low 로그인 토큰 지우기는 사장 손(범위 밖).
- r1 측정 명령(`-R1Trial`·`-R1Hook`)의 Low 회차는 코드로 막지 않았다 — 사장 손에서 더 쓰지 않는다(전용 홈 파일 로그인을 지울 수 있음, 판독 30절).

## 연결표

새 예약·새 명령 없음. 새 산출 없음(기존 점검 기록에 항목 L2P·기록 `profile_dirs`·스키마 14가 생김).

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 점검 항목 L2P·L1H·L2·L2K(제한 토큰 보조) | `run_probe`(`manage-us-stock-strategy/scripts/gemini_worker.py:5285`) → `probe_low_l1h`(`:6221`)·`probe_secret_l2`(`:6292`)·`probe_keyring_l2k`(`:6363`)·`probe_profile_l2p`(`:6466`, 호출 `:5492`), 사장 `-Probe`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1:64`) | `verdict`(`gemini_worker.py:5545`) → `probe_gate_open`(`gemini_worker.py:2465`, 스키마 `:99`·비교 `:2474`) | FOLD면 관문 닫힘(작업 안 돎) | 끊김(메울 변경: 사장이 `-Probe` 결과 줄을 붙이면 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 판독 |
| 스키마 `gemini-probe-14` | `PROBE_SCHEMA`(`gemini_worker.py:99`) | `probe_gate_open`(`gemini_worker.py:2474`) | 13 기록은 관문을 못 엶 | 끊김(메울 변경: 병합 뒤 `docs/claude/gemini-job-rules.md`의 점검 스키마·항목 줄을 사장실이 문서 커밋으로 맞춤 · 승인 경로: `docs/claude/_pending` 커밋 목록) | **끊김**(문서 한 줄) |
