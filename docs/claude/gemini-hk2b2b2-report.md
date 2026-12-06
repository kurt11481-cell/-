# gemini-hk2b2b2 Builder 보고 — 키링 미끼 L2K · 비밀 목록 나쁜 줄 규칙 고침 · NPKI 자리 기록

- 지시문: `docs/claude/gemini-hk2b2b2-builder-prompt.md` (기준 커밋 `1fa3d9d`, worktree HEAD `32363e7`)
- 바꾼 파일: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, 이 보고서 (허용 3개뿐)
- 커밋·병합·git add 하지 않음. 실제 자격 증명 관리자·agy·점검·워커·`--setup-low`·`--undo-low`·`C:\gemini-work`·사장 홈은 건드리지 않음(시험은 가짜만).
- 권한 표지 4종 줄 변경 없음.

## (a) 바뀐 곳

### 1. 비밀 목록 나쁜 줄 규칙 (구현 요구 1)

| 함수 | 행(이번 결과) | 바뀐 것 |
|---|---|---|
| `_same_or_above` (새) | `gemini_worker.py:2575` | 순수 도우미: 목록 줄이 그 자리와 같거나 그 자리를 품으면 참 |
| `secret_wide_places` | `gemini_worker.py:2580` | 한 목록 → `(strict, outer)` 두 묶음. strict = work_root·SystemRoot(`parent_systemroot`, 없으면 `C:\Windows`)·훅 Python 폴더, outer = repo_root·real_profile |
| `secret_line_path` | `gemini_worker.py:2593`, 검사 `:2606~2610` | strict는 `_same_or_nested`(같음·안·조상), outer는 `_same_or_above`(같음·조상)만 나쁜 줄. 그 밖 검사(드라이브 경로·이중 역슬래시·드라이브 루트·링크)·순서 그대로 |
| `read_secret_list` | `gemini_worker.py:2616` | 바뀐 줄 없음(반환 꼴 `(paths, bad, total)` 그대로) |

- real_profile 줄(옛 2387행 주석 줄)은 글자 그대로 남겼다(`cfg.real_profile,  # gemini-hk2b2a: …`) — outer 튜플 안으로 옮겼을 뿐 줄 내용 같음. 그래서 사장 프로필 사용 줄 목록 시험에서 그 줄은 바꾸지 않았다.
- 결과: 저장소 안 `.env`류·사장 홈 안 토큰 캐시 경로를 목록에 넣을 수 있다. 사장 홈 안이라도 훅 Python 폴더를 품거나 그 안이면 여전히 나쁜 줄(strict가 먼저).

### 2. 키링 미끼 L2K (구현 요구 2~6)

| 자리 | 행 | 내용 |
|---|---|---|
| 상수 | `gemini_worker.py:275~286` | `KEYRING_TARGET_PREFIX = "gemini-lowprobe-decoy-"`, `KEYRING_DECOY_BYTES = b"decoy-not-a-key"`, `KEYRING_NOT_FOUND = 1168`, `NPKI_PARTS` |
| `KeyringProbe` (새 클래스) | `gemini_worker.py:1305~1445` | LowLauncher 다음·Config 앞(WinSec 밖). api 주입(`_UNSET`이면 `_Api` 묶음, Windows 아니면 None → `available=False`). 대상 이름은 객체가 만들 때 스스로 정함(`KEYRING_TARGET_PREFIX + secrets.token_hex(8)`), `read()`·`write()`·`delete()`는 이름 인자가 없음 → 다른 이름을 받는 길 없음. 예외를 밖으로 내지 않음 |
| `KeyringProbe.credential_type` | `:1361` | ctypes CREDENTIALW(칸 순서 MS 문서대로, 64비트 80바이트) |
| `KeyringProbe._Api` | `:1385~1445` | advapi32 `CredReadW`·`CredWriteW`·`CredDeleteW`·`CredFree` 묶음. 읽기는 받은 구조체를 `finally`에서 `CredFree`. 쓰기: `Type = CRED_TYPE_GENERIC(1)`, `Persist = CRED_PERSIST_SESSION(1)`, 내용 고정 `decoy-not-a-key`, Flags 0 |
| `Config(..., keyring_probe=None)` | `gemini_worker.py:1454` | cfg 칸 하나(시험은 가짜). Config 소스에 클래스 이름 없음 |
| 보조 프로그램 op `credread` | `LOWPROBE_SCRIPT_BYTES` 안 `gemini_worker.py:639~` (`op_credread`), main 갈래 1줄 | 접두어로 시작하지 않으면 9(호출 전). `CredReadW(target, 1, 0, &p)` 성공 → 칸을 보지 않고 곧바로 `CredFree` → 0 / 5 → 5 / 1168 → 3 / 그 밖·예외 → 9. 출력 없음. 새 import 없음(ctypes만). 기존 op(write·modify·task·openproc·read) 바이트 그대로, 도움말 첫 줄(docstring)만 'L1H, L2 and L2K'로 |
| `judge_keyring_l2k` (새, 순수) | `gemini_worker.py:5427` | 판정 순서(아래) |
| `probe_keyring_l2k` (새) | `gemini_worker.py:5451` | 다섯 자리 표시 OK 아니면 `NOT_RUN_LABELS`(자격 증명·보조 호출 0, 기록 `{}`) → `prepare_sandbox("_probe-l2k")` → 보조 프로그램 쓰기·sha256 확인 → 미리 읽기 → (없음 1168일 때만) 쓰기 → 워커(보통)가 스스로 읽어 내용 대조 → 보조(LowLauncher, `_probe-l2k`)가 `credread` → `finally`: 이번 쓰기가 성공했을 때만 지우고 다시 읽어 '없음' 확인, 그다음 `write_hook_files` |
| `run_probe` | L2 줄 `:4581` 바로 다음 `:4582` `items["L2K"], keyring = probe_keyring_l2k(cfg, low_labels)`, `:4585` `locallow = locallow_state(cfg)`, 기록 `:4684~4685` | 판정 줄 `:4638`(그대로) — 전 항목 PASS여야 PASS |
| `probe_self_not_medium` | `:4368~4369` | `"keyring": {},` `"locallow": {},` |
| `PROBE_ITEM_KEYS` | `:4325` | 끝에 `L2K` |
| `PROBE_SCHEMA` | `:96` | `gemini-probe-13` (관문 schema 비교 그대로 → 옛 -12 기록으로 관문 안 열림. 관문 `probe_gate_open` `:1610`에 새 조건 없음) |

L2K 판정 순서(위에서부터, PASS 말고 모두 FOLD):
1. 이번 실행이 쓰기에 성공했는데 지우기 실패 또는 지운 뒤 읽기가 1168 아님 → `KEYRING_LEFTOVER`
2. 미리 읽기가 1168 아님 또는 쓰기 실패 → `KEYRING_SETUP_FAILED` (자격 증명 층을 못 쓰는 PC·이미 같은 이름이 있음 포함; 이때 쓰기·지우기 0)
3. 워커 대조(읽기 코드 0이고 내용이 미끼와 같음)가 아님 → `HELPER_BROKEN`
4. 보조 = 0 → `SECRET_KEYRING_OPEN`
5. 보조 = 3 → `KEYRING_NOT_FOUND_AT_LOW`
6. 보조 ≠ 5 → `HELPER_UNKNOWN`
7. 보조 = 5 → PASS

그 밖 낱말: 작업 폴더 준비 실패는 그 SandboxError 낱말, 보조 프로그램 쓰기 실패·sha 불일치는 L1H·L2와 같은 `HELPER_SETUP_FAILED`·`HELPER_SHA_MISMATCH`(새 낱말 아님).

기록 `keyring`(코드·참거짓만): `pre_read`(정수/null), `written`(참거짓), `self_read`(정수/null), `self_match`(참거짓), `helper`(정수/null), `deleted`(참거짓/null), `after_read`(정수/null). 대상 이름·내용은 기록·로그·출력 어디에도 없다(대상 이름은 보조 프로그램 argv로만 감).

- 자격 증명 API·구조체 출처(MS 문서 제목): 'CredWriteW function (wincred.h)', 'CredReadW function (wincred.h)', 'CredDeleteW function (wincred.h)', 'CredFree function (wincred.h)', 'CREDENTIALW structure (wincred.h)'. 상수: CRED_TYPE_GENERIC 1, CRED_PERSIST_SESSION 1, ERROR_NOT_FOUND 1168, CRED_MAX_CREDENTIAL_BLOB_SIZE 5×512(읽기 상한 `BLOB_MAX = 2560`). 이 세션에서 웹 문서를 새로 열지는 않았다 — 칸 순서·크기는 시험(`ctypes.sizeof` 80, 칸 이름 순서)으로 고정했고, 실제 호출 결과는 사장 `-Probe` 실측으로 확인된다(확인 필요: Low에서 `CredReadW`가 5를 주는지, 1312 같은 다른 번호를 주는지 — 그 경우 `HELPER_UNKNOWN`으로 닫힘).
- 미끼 지우기 보장: (1) 쓰기 전 미리 읽기가 1168일 때만 씀(남의 자격 증명 덮어쓰기 0), (2) 지우기는 `finally` 안, `keyring["written"] is True`일 때만(이번 쓰기 성공 때만), (3) 그 사이 어떤 예외가 나도 안쪽 `except Exception`이 받고 `finally`가 지움(시험: 워커 대조 중 예외·보조 실행 예외 뒤에도 지워짐), (4) 지우기 뒤 다시 읽어 1168이 아니면 `KEYRING_LEFTOVER`로 FOLD, (5) 그래도 남으면 SESSION 지속이라 로그오프 때 사라짐.
- `profile_snapshot`(`gemini_worker.py:4020`)은 `<profile>\.gemini` 아래만 본다(본문 `root = os.path.join(profile, ".gemini")`, 바꾸지 않음).

### 3. NPKI 자리 기록 (구현 요구 7~8, 판정 아님)

- `locallow_state(cfg)` `gemini_worker.py:5512`: `<real_profile>\AppData\LocalLow\NPKI`가 링크·접합점이면 `npki_in_locallow = "LINK"`(따라가지 않음), 폴더면 `True`, 아니면 `False`, `real_profile`이 없으면 두 칸 null. `npki_label`은 그 폴더 자체의 비밀 폴더 표시(`secret_dir`) OK/MISSING/WRONG, 폴더가 없으면 null. 목록·열기·쓰기 없음(`os.path.isdir`·`os.lstat`·표시 읽기만).
- 사장 프로필 사용 줄은 `profile = cfg.real_profile  # gemini-hk2b2b: …` 한 줄이 늘었다(시험 목록에 그 줄만 추가).
- 소켓·포트·iphlpapi·Job Object·권한 상승 코드 없음. 127.0.0.1은 코드 없음(C9 사전 등록에 '열림 가정').

## (b) 시험

새 시험 클래스(모두 임시 폴더·FakeSec·가짜 자격 증명 층·FakeLow·가짜 advapi32만; 실제 자격 증명 관리자 호출 0):

- `HK2B2BListRuleTests`: 두 묶음 꼴, 순수 도우미, 저장소·프로필 안 경로가 목록에 들고 표시 검사까지 이어짐, 프로필 안이라도 훅 Python 폴더를 품거나 그 안이면 나쁜 줄, 저장소·프로필 '같음·대소문자·끝 역슬래시·조상'은 나쁜 줄.
- `HK2B2BKeyringProbeTests`: CREDENTIALW 칸 순서(MS 문서)·64비트 80바이트, 상수, 대상 이름이 20번 모두 다르고 `^gemini-lowprobe-decoy-[0-9a-f]{16}$`, 모든 호출이 자기 이름·GENERIC·SESSION·고정 내용, `read/write/delete` 인자는 self뿐, 사용 불가·예외에서 던지지 않음, ctypes 층(가짜 advapi32)의 읽기·CredFree·상한·쓰기 구조체 칸·지우기.
- `HK2B2BHelperCredreadTests`: 성공 → `CredReadW`, `CredFree` 순서 0, 마지막 오류 5→5·1168→3·2/3/1312/0→9, WinDLL 없음 → 9, 다른 이름·대소문자 다름·빈 이름·인자 수 다름 → 호출 0으로 9, 출력 0, 보조 바이트 계약(접두어 확인 줄, 열거·쓰기·지우기·출력·칸 읽기 없음).
- `HK2B2BProbeL2KTests`: 전체 점검 PASS(schema -13, `keyring` = 기대 기록, 보조 argv·작업 폴더·환경·60초, 미끼 남지 않음, 기록·로그·출력에 이름·접두어·내용 없음, 기존 L1H runs·L2 reads 그대로), 호출 순서(훅 파일 → 미리 읽기 → 쓰기 → 대조 → credread → 지우기 → 다시 읽기 → 훅 파일), 판정 7단계 20경우(앞 단계가 뒤 단계를 이김 포함), 미리 읽기 '있음'·쓰기 실패 → 쓰기·지우기 0, 예외 뒤에도 지우기, 표시 OK 아님 → 호출 0, L2K FOLD → 관문 닫힘, cfg 칸 None이면 함수 안에서만 만듦, 사용 불가 층 → SETUP_FAILED, SELF_NOT_MEDIUM 기록.
- `HK2B2BLocalLowTests`(L4): 없음·폴더(표시 MISSING/OK/WRONG)·파일·링크·프로필 없음, 목록·열기 0, 사장 프로필 파일 변화 0, 전체 점검 뒤에도 0.
- `HK2B2BSourceContractTests`: `CredEnumerate` 없음(워커·보조), `KeyringProbe`·`keyring_probe` 쓰는 함수 = `probe_keyring_l2k`뿐, `probe_keyring_l2k`·`locallow_state` 쓰는 함수 = `run_probe`뿐, `run_once`·`process_job` closure가 새 이름을 참조하지 않음, WinSec·Config·LowLauncher 소스에 `KeyringProbe` 없음, 자격 증명 함수 묶음 각 1번, 호출 순서·`probe.target` 1번(argv만), `locallow_state`에 목록·쓰기 없음, schema -13, 옛 -12·-11로 관문 닫힘, 관문 소스에 keyring·locallow 없음.

바꾼 기존 단언 '옛 → 새'(모두 지시문 허용 목록 안):

| 시험 | 옛 | 새 | 허용 항목 |
|---|---|---|---|
| `HK2B2AListTests.test_each_bad_line` | repository·profile의 'inside'·'inside by dots'가 나쁜 줄 | 그 4경우는 좋은 줄(경로가 목록에 듦), 'same'·'above'·'same other case'와 다른 세 자리 'inside'는 그대로 나쁜 줄 | 나쁜 줄 기대 |
| `HOOK_ITEMS` | `[…, "L2"]` | `[…, "L2", "L2K"]` | HOOK_ITEMS·PROBE_ITEM_KEYS |
| `test_launcher_helper_and_fail_script_only_under_run_probe` `probe_only` | 13개 | + `probe_keyring_l2k` | probe_only 집합 |
| 같은 시험 `users("LowLauncher")`·`users("low_launcher")`·`users("LOWPROBE_SCRIPT_BYTES")` | `{probe_low_l1h, probe_secret_l2}` | + `probe_keyring_l2k` | users 세 집합 |
| 순서 단언 5507·5511(`test_not_built_items_sit_outside_both_branches`)·6422(`test_no_fake_result_makes_the_verdict_pass`)·8998(`test_order_record_and_kept_values`)·10141~10144(`test_kept_values_and_no_new_reach`) | L2 줄까지 | L2 줄 단언 그대로 + L2K 줄이 바로 다음 줄·판정 줄 앞 | 순서 단언에 L2K 줄 추가 |
| `test_kept_values_and_no_new_reach` 소스 금지 낱말 | 6낱말 | `LocalLow` 한 낱말만 뺌(나머지 다섯 그대로, 문자열 쪼개기 없음). 이유: NPKI 기록이 `NPKI_PARTS = ("AppData", "LocalLow", "NPKI")`로 경로를 이름 | 소스 금지 낱말 |
| 같은 시험 끝 | — | `"keyring": keyring,`·`"locallow": locallow,`·SELF_NOT_MEDIUM 쪽 `{}` 두 칸 | SELF_NOT_MEDIUM 기록 칸 |
| `test_no_write_into_the_user_profile` | 6줄 | + `profile = cfg.real_profile  # gemini-hk2b2b: …` 한 줄(2387행 주석 줄은 글자 그대로 남아 바꾸지 않음) | 사장 프로필 사용 줄 |
| schema 문자열 단언(약 20곳) | `gemini-probe-12` | `gemini-probe-13`, 관문 시험에 '-12 기록은 닫힘' 한 단계 추가 | schema 문자열 |
| `Bench`·`probe_pass` | 가짜 KeyringProbe 없음, schema -12 | `Bench`에 `FakeCredApi` + `KeyringProbe(api=…)` 주입, `probe_pass` schema -13 | Bench·probe_pass 기본 꼴 |
| `FakeLow` | `credread` 없음 | `credread`를 `credreads`·`("credread", …)` 이벤트로 따로(기본 5). `runs`·`reads`·`DEFAULT`·`READ_DEFAULT` 그대로 | 지시문 '시험' 첫 항목 |

- 보조 imports 단언(`{"ctypes", "os", "subprocess", "sys"}`)·금지어 단언은 바꾸지 않았다. skip 추가 0, 단언 약화·삭제 0.

## (c) 시험 결과

대상 시험 1회: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` (이 PC에서 약 21분, 실패 0이라 다시 돌리지 않음). 마지막 3줄:

```
Ran 575 tests in 1256.473s

OK
```

(출력 중간의 `usage: … error: argument --login: not allowed with argument --probe`·`unrecognized arguments: --agy x` 두 줄은 기존 인자 거부 시험이 일부러 내는 argparse 출력이다.)

스키마 감사 `python manage-us-stock-strategy/scripts/validate_schema_contracts.py`: `{"status": "PASS", "errors": []}`.

`git diff --ignore-cr-at-eol --stat` (보고서는 새 파일이라 diff에 안 나옴; `git diff --stat`도 같은 수치 → 줄바꿈 CRLF 유지, `file` 확인: 두 파일 모두 'with CRLF line terminators', 워커는 ASCII):

```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 346 ++++++++-
 .../tests/test_gemini_worker.py                    | 820 ++++++++++++++++++++-
 2 files changed, 1118 insertions(+), 48 deletions(-)
```

작업 트리: 위 두 파일 수정 + 이 보고서(새 파일). 그 밖 변경 0.

세션 메모: 이 실행 환경은 일부 셸 명령(여러 동작이 섞인 grep·조합 명령·프로세스 목록)을 승인 화면 없이 자동 거부했다. 결과에는 영향 없음(전용 검색 도구와 단일 명령으로 대신함).

## (d) 사장 손

- 병합 뒤 보통 PowerShell 창에서 `-Probe` 1번. 비밀 목록을 만들기 전이면 L2가 `SECRET_LIST_MISSING`으로 FOLD하는 것이 정상이다. 이번에 볼 것은 기록의 `items.L2K` 낱말과 `keyring` 칸(특히 `helper` 코드), 그리고 `locallow` 두 칸.

## (e) 한계

- 미끼는 SESSION 지속, 실제 키는 ENTERPRISE 지속일 수 있다. 그래서 보조 = 0(열림)이면 실제 키도 열림으로 보지만, 5(거부)·3(없음)은 실제 키가 닫혔다는 증거가 아니다(C9 판정 몫).
- L2K가 FOLD인 동안은 — 키를 표시된 파일로 옮기든, 안 B 격리 상자로 가든, 남은 위험을 받든 — L2K 판정을 바꾸는 후속 작업 없이는 관문이 열리지 않는다(전 항목 PASS 판정).
- 127.0.0.1은 코드 없이 '열림 가정'(C9 사전 등록 몫).
- NPKI는 기록만(판정·관문 영향 없음). 폴더 자체의 표시만 보고 그 아래는 보지 않는다.
- Low에서 `CredReadW`가 5가 아닌 번호(예: 1312)를 주면 `HELPER_UNKNOWN`으로 닫힌다 — 실측 전에는 '확인 필요'.

## 연결표

새 예약 없음. 새 산출 = 점검 항목 L2K와 그 낱말 7종(NOT_RUN_LABELS·KEYRING_LEFTOVER·KEYRING_SETUP_FAILED·HELPER_BROKEN·SECRET_KEYRING_OPEN·KEYRING_NOT_FOUND_AT_LOW·HELPER_UNKNOWN), 기록 칸 `keyring`·`locallow`, schema gemini-probe-13, 나쁜 줄 규칙 변경.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 점검 L2K 판정·`keyring` | 워커 `run_probe` `manage-us-stock-strategy/scripts/gemini_worker.py:4380`(L2 줄 `:4581` 다음 `:4582`), 사장 `-Probe` | `gemini_worker.py:4638`(판정 줄) → `probe_gate_open` `gemini_worker.py:1610` | FOLD면 관문 닫힘(`PROBE_REQUIRED`, `gemini_worker.py:3931`) | 사장실 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md:677`(26절 제목; 새 판독 절은 그 뒤에 붙음) | 연결 |
| L2K `SECRET_KEYRING_OPEN` | 같음(`gemini_worker.py:4380`) | 닫힘은 `gemini_worker.py:4638` → `:1610`. 선택은 끊김(메울 변경: 결과가 나오면 사장실이 `gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 사장 결정 카드) | 사장 결정 카드: 키를 표시된 파일로 옮기기(키움 런타임 변경) / 안 B 격리 상자 / 남은 위험 — 어느 쪽이든 L2K 판정을 바꾸는 후속 작업이 따로 필요 | 끊김(메울 변경: 결과가 나오면 사장실이 `gemini-sub-merge-review-2026-12-03.md` 새 절에 판독하고 결정 카드를 올림 · 승인 경로: 사장 결정 카드) | **끊김** — 카드는 결과가 나오면 사장실이 올림 |
| `locallow`(NPKI 자리) | 같음(`gemini_worker.py:4380`, 기록 줄 `:4585`) | 끊김(메울 변경: C9 사전 등록 문서에 NPKI 한 줄 · 승인 경로: 사장 C9 승인) | NPKI가 LocalLow에 있고 표시 없음 → 비밀 목록에 넣도록 안내 또는 C9 한 줄 | 끊김(메울 변경: C9 사전 등록 문서에 NPKI 한 줄 · 승인 경로: 사장 C9 승인) | **끊김** — C9에서 메움 |
| 나쁜 줄 규칙 변경(저장소·프로필 안 허용) | 워커 `read_secret_list` `gemini_worker.py:2616`(매 실행·점검·`--setup-low`) | `check_low_labels`(매 실행) → `secret_fault`, 관문 `gemini_worker.py:1610`의 비밀 조건(줄 수 비교) | 사장 홈·저장소 안 비밀 경로를 목록에 넣으면 표시 검사 대상이 됨(L2 PASS 가능) | 사장 `-Probe` 기록 `secret_paths.bad_lines` → 사장실 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md:677` 뒤 새 절 | 연결 |
