# gemini-hk3a2 Builder 보고 — R1 측정 보충 `--r1-hook` / `-R1Hook` (판정·운영 불변)

- 지시문: `docs/claude/gemini-hk3a2-builder-prompt.md`, 기준 커밋 `1ac18ce`(코드 기준 = gemini-hk3a 병합 `424abad`, 그 뒤 문서 커밋만).
- 바꾼 파일 4개(허용 목록 그대로): `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, `manage-us-stock-strategy/scripts/run_gemini_worker.ps1`, 이 보고서.
- 실행하지 않은 것: agy·실제 점검·워커·`--r1-hook`·`--r1-trial`·`--login`·`--setup-low`·`--undo-low`. 실제 `C:\gemini-work`·사장 홈은 만들거나 고치지 않았다. 시험은 가짜 실행기만 쓴다(실제 토큰·프로세스·agy 호출 0).
- 권한 표지 4종 줄 변경 없음. 커밋·병합·git add 없음.

## (a) 바뀐 함수·행, 기본·제한 길 불변 증거

`manage-us-stock-strategy/scripts/gemini_worker.py` (행 번호 = 이번 결과)

| 자리 | 행 | 변경 |
|---|---|---|
| `LowLauncher` 문서 문자열 | 1378~1380 | console=True가 제한 토큰과 보통 Low 토큰 모두에 쓰인다고 고침(토큰 단계는 그대로, `DETACHED_PROCESS`만 빠짐) |
| `LowLauncher.run` | 1446~ | 옛 1450~1451행 두 줄(`if console and not restricted: return None`) 삭제. 그 밖 줄 불변 |
| R1 hook 상수 | 6633~6639 | `R1HOOK_SCHEMA = "gemini-r1-hook-1"`, `R1HOOK_TIMEOUT_SECONDS = 300`, `R1HOOK_ROUNDS = (("low", False), ("restricted", True))`, `R1HOOK_KEYS`, `R1HOOK_OTHER`, `R1HOOK_BAD` |
| `r1_hook_counts` (새, 순수) | 6642~ | `read_hook_logs` 결과를 출처·사건별 줄 수로만 셈(첫 낱말이 `HOOK_EVENTS` 밖이면 `other`), 로그 자리가 홀로 `"?"`면 그 출처 `"BAD"`. 줄 내용·nonce는 남기지 않음 |
| `r1_hook_session`, `r1_hook_done_line` (새, 순수) | 6661~, 6669~ | 결과 한 줄 `gemini-r1-hook DONE h1=<con>/<det>/<low>/<low_con> h2_low=<exit>,<home session>/<job session> h2_restricted=…`(None은 `-`, BAD는 `BAD`) |
| `r1_hook_blank_record`, `r1_hook_stop` (새) | 6679~, 6688~ | 기록 틀(schema, agy sha256, 보조 sha256, 시작·끝 KST, `low_labels`, `token`{first_restricted, h2_restricted, self}, 측정 값), 멈춤 기록·로그 `R1_HOOK_<status>`·끝 코드 3 |
| `r1_hook_round` (새) | 6700~ | H2 한 회차: `prepare_sandbox(cfg, R1TRIAL_NAME, PROBE_GEMINI_BYTES)` 다시 부름(`SandboxError`면 띄우지 않고 `h2_<회차>_reason`만, 값 None) → 안내 한 줄 → `launch(list(cfg.launcher), restricted, True, R1HOOK_TIMEOUT_SECONDS, job_dir, env)`(6713행) → `read_hook_logs(job_dir)` → `r1_hook_counts` |
| `run_r1_hook` (새) | 6719~6819 | 앞 검사(STOP 2, `self_not_medium` 3, `low_label_state` → `NOT_RUN_LABELS`) → `prepare_sandbox` → 보조 쓰기·sha 대조(`FAIL_HELPER HELPER_SHA_MISMATCH`) → `launch`(6759행)·`helper` → H1 4개(6784행~)·H0 2개 → 기록 `H2_PENDING`(6794행) → H2 `low`, `restricted` → `write_hook_files(cfg, job_dir)`(6811행) → 기록 덮어쓰기 `DONE` → 결과 한 줄 |
| `main` | 7133~7134, 7148~7149 | 상호 배타 묶음에 `--r1-hook`, `return run_r1_hook(cfg)` |

`manage-us-stock-strategy/scripts/run_gemini_worker.ps1`: `[switch]$R1Hook,`(8행), 상호 배타 줄에 `$R1Hook`(38행), `if ($R1Hook) { $arguments += "--r1-hook" }`(69행). 그 밖 줄 불변(ASCII·CRLF 유지).

기본·제한 길 불변 증거:
- `LowLauncher.run` 차이는 거절 두 줄 삭제뿐(`git diff --ignore-cr-at-eol -U0`: `@@ -1450,2 +1449,0 @@`). console이 False면 그 두 줄은 원래 지나가는 줄이었으므로 기본 길(`restricted=False, console=False`)의 호출은 바이트 그대로 같다 — 기존 시험 `test_default_arguments_keep_the_old_calls`가 호출 목록 전체를 대조해 그대로 통과.
- 제한 길(`restrict_user` → `set_low` → `create_suspended` → 수준 확인 → `child_token_facts` → 재개 전 확인)은 바뀐 줄이 없다 — `test_restricted_order_and_facts`, `test_restricted_child_not_shown_deny_only_is_ended`, 새 `HK3A2LauncherTests.test_restricted_console_unchanged`.
- Low + console은 Low 길(`own_token` → `duplicate_primary` → `set_low`)을 그대로 타고 `create_suspended`에 `True`만 더 넘긴다(기존 `if console:` 분기 1474~1477행, 바뀐 줄 없음). flags는 기존 두 줄 그대로(새 flags 줄 없음; `test_create_process_only_in_low_launcher`의 flags 줄 2개 단언 그대로 통과), ctypes 층에서 `DETACHED_PROCESS`만 빠진다(`test_console_flags_of_the_ctypes_layer` 그대로).
- 특권 조정·권한 상승 낱말 없음(`LowLauncher` 금지 낱말 단언 그대로), `CreateProcessAsUserW` 바인딩 1곳 그대로.
- `run_r1_trial`·`r1_measure`·`r1_login`·`r1_stop` 등 R1 trial 함수, 두 보조 바이트, 훅·설정 바이트, `run_once`·`process_job`·`run_child`·`call()`·`run_probe`·판정·관문, `Popen(` 수는 손대지 않았다.

## (b) 시험 요약·'옛 → 새'

새 시험(`manage-us-stock-strategy/tests/test_gemini_worker.py`):
- `HK3A2LauncherTests`(11904행~): Low + console이 Low 단계 그대로이고 `create_suspended`에 `True`만 더해짐(기본 길 호출 목록과 `create_suspended` 밖은 같음), 토큰·수준·대기 실패 때 아무것도 재개하지 않음, 제한 + console 불변.
- `HK3A2HookTests`(11966행~, 가짜 실행기·가짜 표지): 전체 측정 — 측정 차례·제한/콘솔 여부(`R1HOOK_ORDER`), 시간 60초(H1·H0)/300초(H2), 인자(`spawn <hook_python>`×4, `openread <hook_script_path>`, `mkfile <job_dir>`, agy=`list(cfg.launcher)`), 작업 폴더·env, H2 회차마다 샌드박스 다시 만듦(훅 로그 자리 없음·새 실행 표지·훅 프로그램 있음), 출처·사건별 수 집계와 `other`, 안내 두 줄과 DONE 줄 꼴, 기록·결과 줄·로그에 표지 값·도구 이름·사용자 이름·프로필·SID 없음, 기록은 자기 파일 하나뿐, 점검 `LATEST`·관문·상태·큐 불변, agy 호출 0, 끝에 훅 파일 다시 씀. 그 밖: H2 전 기록(`H2_PENDING`), 로그 자리가 파일일 때 `BAD`, 순수 집계, 한 회차 샌드박스 거절(그 회차만 None·이유 단어, 다음 회차 계속), 두 회차 모두 거절, STOP·창 수준(아무것도 안 씀), 표지 상태 불량(`NOT_RUN_LABELS`), 샌드박스·보조 실패 기록, 실행기가 아무것도 안 줄 때, `main --r1-hook`.
- `HK3A2SourceContractTests`(12209행~): 새 함수 7개가 `run_once`·`process_job`·`run_probe`·`run_child`·`run_login`·`run_r1_trial` closure 밖, `users("run_r1_hook") == {"main"}`, `users("r1_hook_round") == {"run_r1_hook"}`, `REGISTER_PS1`에 `R1Hook`·`r1-hook` 없음, `run_r1_hook`·`r1_hook_round` 순서 문자열, 상수, `main`·ps1 필수 줄. 금지 낱말은 새 함수를 `R1_FUNCS`에 넣어 `test_trial_order_and_words`의 같은 목록으로 본다.

바꾼 기존 단언(모두 지시문 허용 목록 안):

| 시험 | 옛 | 새 | 허용 목록 |
|---|---|---|---|
| `HK3ALauncherTests.test_console_only_with_the_restricted_token`(11063행, 이름 그대로) | `console=True` 단독 → None, `api.calls == []` | `console=True` 단독 → Low 길 전체 호출 목록(`duplicate_primary`·`set_low`, `create_suspended(…, True)`), `last_facts` None | 예 |
| `HK2B1SourceContractTests` `users("LowLauncher")`·`users("low_launcher")`(9113행~) | 점검 3개 + `run_r1_trial` | + `run_r1_hook` | 예 |
| `HK3ASourceContractTests.R1_FUNCS`(11802행~) | R1 trial 함수 14개 | + `run_r1_hook`, `r1_hook_counts`, `r1_hook_session`, `r1_hook_done_line`, `r1_hook_blank_record`, `r1_hook_stop`, `r1_hook_round` | 예 |
| `users("R1TRIAL_SCRIPT_BYTES")`(11842행~) | `{run_r1_trial}` | + `run_r1_hook` | 예 |
| `users("R1TRIAL_SCRIPT_SHA256")` | `{run_r1_trial, r1_blank_record}` | + `run_r1_hook`, `r1_hook_blank_record` | 예 |
| `holders`(11855행~) | `{run_r1_trial}` | + `run_r1_hook` | 예 |
| `users("launch")` 허용 집합(11861행~) | `r1_measure`, `r1_login`, `run_r1_trial` | + `run_r1_hook`, `r1_hook_round` | 예 |
| ps1 상호 배타 줄(6372행~) | `… $UndoLow, $R1Trial \| Where-Object …` | `… $UndoLow, $R1Trial, $R1Hook \| Where-Object …` | 예 |
| `test_main_flags` 상호 배타 쌍(6361행~) | 쌍 5개 | + `["--r1-hook", "--r1-trial"]`, `["--r1-hook", "--probe"]` | 예 |

`users("run_r1_trial") == {"main"}`, `test_trial_order_and_words`의 순서·문자열(공통 도우미로 빼지 않아 옮기지 않음), `Popen(` 수 2, `R1TRIAL_SCRIPT_BYTES`·`LOWPROBE_SCRIPT_BYTES`·훅·설정 바이트, `PROBE_SCHEMA`, 점검 항목·순서, `INTERNAL_NAME_RE` 단언은 바꾸지 않았다. 그 밖 0, skip 0.

## (c) 시험 결과

명령(builder-rules 6행 형식 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` — 한 번 돌렸고 첫 회에 통과(고쳐 다시 돌린 일 없음). 시험 요약 마지막 3줄(unittest 요약, 빈 줄 제외):

```
----------------------------------------------------------------------
Ran 628 tests in 1274.315s
OK
```

`git diff --ignore-cr-at-eol --stat` (이 보고서는 새 파일이라 추적 전이어서 목록에 없음, `git status --short`에서 `?? docs/claude/gemini-hk3a2-report.md`):

```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 208 ++++++++++-
 .../scripts/run_gemini_worker.ps1                  |   4 +-
 .../tests/test_gemini_worker.py                    | 414 ++++++++++++++++++++-
 3 files changed, 607 insertions(+), 19 deletions(-)
```

## (d) 사장 손

병합 뒤 **보통**(관리자 아님) PowerShell 창에서 한 번:

```powershell
.\manage-us-stock-strategy\scripts\run_gemini_worker.ps1 -R1Hook
```

- agy가 두 번 뜬다 — 먼저 보통 Low(`round=low`), 그다음 제한 토큰(`round=restricted`). 매번 입력 칸이 보이면 `hi`를 치고 Enter, 답을 기다린 뒤(약 10초) `/quit`. 폴더 신뢰를 물으면 Yes(첫 회차에만 물을 수 있다).
- 끝에 `gemini-r1-hook DONE …` 한 줄이 나온다. 그 줄을 사장실에 붙여 넣는다. 오류 창이 뜨면 그 글을 알려 준다.
- 기록: `workspace/outputs/gemini/r1-trial/<시각>-hook.json`.

## (e) 한계

- 판정 없는 기록이다. 점검 기록·관문·스위치·큐·상태는 바뀌지 않으며, 읽는 것은 사람(사장실 판독 절)이다.
- interactive 시작에서 SessionStart 표지가 찍히는지는 Low 대조(`h2_low`)로 본다. `h2_low`의 session·invoke가 모두 0이면 이 방법으로는 '훅이 안 뜸'과 '이 방식에선 표지가 안 찍힘'을 가를 수 없다.
- 훅 프로그램은 모든 실패를 삼킨다(`gemini_worker.py` 389~392행: `try: main(sys.argv) / except BaseException: pass`). 그래서 `h2_restricted` 0·`h2_low` ≥1은 '제한 토큰에서 표지가 안 찍힘'까지만 뜻한다 — `h0_script`(훅 프로그램 읽기)·`h0_file`(작업 폴더 쓰기)과 함께 읽는다.
- 판독은 session과 invoke(질문 `hi`로 생김) 표지를 함께 본다. `hi`에 모델이 도구를 부르면 pre 표지도 생길 수 있다(수만 기록).
- `h1_con` 0은 훅이 뜬다는 증거가 아니다(보조 `spawn`은 콘솔을 그대로 물려받는 자식만 잰다). 판단은 `h2_restricted`로 하고, `h1_con` ≠ 0이면 H2와 무관하게 설계 `docs/claude/gemini-keyring-close-design-2026-12-07.md` 6절 갈림이다.
- 보이는 PowerShell 창의 interactive 실행은 운영(숨긴 예약 작업 콘솔 `manage-us-stock-strategy/scripts/register_gemini_worker_task.ps1` 81행 + print 모드 파이프)의 근사다. 그 조건은 hk3b 점검 H0에서 보고, 운영에서 표지가 0이면 `HOOK_NOT_LOADED` → `STOP_HOOK`(`gemini_worker.py` 226행)으로 닫힌다.
- PreToolUse(pre) 거부 자체는 모델 호출이 필요해 이 측정에 없다(hk3b 뒤 점검 H0~H4).
- `token.h2_restricted`는 H2 제한 회차 자식의 토큰 사실(제한 표시·사용자 SID 속성·사용자 사용 여부·수준)만 담는다. 회차가 거절되면 None.

## 연결표

새 예약 없음. 새 산출 = 기록 `workspace/outputs/gemini/r1-trial/<시각>-hook.json`, 명령 `--r1-hook`/`-R1Hook`.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| r1-hook 기록(h0·h1·h2) | 워커 `run_r1_hook`(새, `manage-us-stock-strategy/scripts/gemini_worker.py:6719`, `main` `:7148~7149`에서 부름), 사장 `-R1Hook`(`manage-us-stock-strategy/scripts/run_gemini_worker.ps1:8`·`:38`·`:63~69`) | 끊김(메울 변경: 사장실이 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: `docs/claude/gemini-keyring-close-design-2026-12-07.md` 6절 갈림, 안 B면 사장 결정 카드) | hk3b 지시문으로 가거나 안 B 카드 | 끊김(메울 변경: 사장이 '완료'를 친 뒤 판독 절이 없으면 사장실 다음 답 첫 줄에 🟡 · 승인 경로: 같은 판독 절) | **끊김** — 판정 없는 기록이라 사람 판독 단계 |
| 명령 `-R1Hook` 실패 줄 | `manage-us-stock-strategy/scripts/run_gemini_worker.ps1:33~36`(래퍼 로그 함수)·`:38~41`(두 스위치 거절) + 워커 `log_line` `manage-us-stock-strategy/scripts/gemini_worker.py:2001`(`R1_HOOK_…` 줄, `r1_hook_stop` `:6688`) | 끊김(메울 변경: 사장이 화면의 `gemini-r1-hook …` 한 줄을 붙여넣고 사장실이 판독 절에 적음 · 승인 경로: 없음, 읽기만) | 실패 이유별로 사장실이 다음 손을 안내 | 끊김(메울 변경: 사장실이 붙여넣은 줄을 판독 절에 적음 · 승인 경로: 없음, 읽기만) | **끊김** — 사람 손 |
