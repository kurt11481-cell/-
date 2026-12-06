# gemini-hk2b2b2 — (hk2b2b 다시) Gemini 점검: 키링 미끼 읽기(L2K, 판정) + 비밀 목록 나쁜 줄 규칙 고침 + NPKI 자리 기록(C7)

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(226행)·`gemini-sub-1202-procrisk`(228행) — **하지 않음** 그대로(이 작업은 켜지 않는다). 실제 키움 자격 증명·토큰·`.env`는 어떤 코드도 읽거나 이름을 적지 않는다. 미끼만 쓴다.

- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-06 15:5x KST 초안, 22:4x KST 행 번호 채움(사장 12/6 15:26 KST '계속 진행해줘', 22:39 KST hk2b2a2 '병합 완료'). 기준 커밋 = gemini-hk2b2a2 병합 `1fa3d9d`(행 번호는 모두 이 기준).
- 왜 ①: 키움 런타임은 앱 키를 키링(Windows 자격 증명 관리자)에서 읽고 토큰만 파일에 둔다(`docs/claude/kiwoom-token-reuse-builder-report-2026-10-06.md` 62·65행). hk2b2a의 파일 읽기 금지 표시(C5)는 키링을 덮지 못한다. agy가 Low에서도 키링의 자기 로그인을 읽어 왔으므로(점검 I2 PASS) Low가 키링을 읽을 가능성이 크다(확인 필요 — 이 작업이 잰다).
- 왜 ②: hk2b2a(병합된 판은 hk2b2a2) 지시문의 나쁜 줄 규칙은 `repo_root`·`real_profile`의 **안** 경로까지 나쁜 줄로 친다. 그러면 저장소 `.env`류나 사장 홈 안의 토큰 캐시를 목록에 넣을 수 없어 L2가 PASS될 수 없다. 이 작업에서 고친다.
- C6(127.0.0.1)은 코드 없이 C9 사전 등록에 '열림 가정'으로 적는다(받침은 127.0.0.1을 막지 않음 — xreview 53·56행). LocalLow 쓰기는 Low에 열린 것이 정상이라(xreview 57행) 재지 않고, NPKI 자리만 기록한다.

## 다시 돌리는 이유

gemini-hk2b2b(2026-12-06 22:45 KST 큐)는 Builder가 BLOCKED였다: 구현 요구 7(NPKI 경로)이 시험 10137행의 소스 전체 `LocalLow` 금지 낱말과 부딪히는데 허용 목록에 없다(`docs/claude/dev-runs/gemini-hk2b2b.md`). 원인은 회사PC에 올라간 지시문이 행 번호만 채운 앞 판(커밋 `2fe79e1`)이었기 때문이다 — 그 뒤 고친 판(10137행 허용, FakeLow `credread` 따로, `users` 세 집합, SELF_NOT_MEDIUM 칸, `kiwoom` 낱말 계약)이 이 지시문이다. 기준 두 .py는 `1fa3d9d`와 같아 행 번호는 그대로 맞다. id만 다르고 보고서 경로는 `docs/claude/gemini-hk2b2b2-report.md`.

## 확인된 사실 (`1fa3d9d`)

- 나쁜 줄 규칙: `_same_or_nested` 2376행(같음·안·조상 모두 참), `secret_wide_places` 2383~2389행(다섯 자리 — work_root·repo_root·real_profile·SystemRoot·훅 Python 폴더; 2387행 `cfg.real_profile,  # gemini-hk2b2a: …` 주석 줄), `secret_line_path` 2392행(2404행 `any(_same_or_nested(norm, place) for place in wide)`), 부르는 곳 `read_secret_list` 2411행(2427·2436행). 시험 `HK2B2AListTests.test_each_bad_line` 9412행이 다섯 자리 모두 'same·inside·above·same other case·inside by dots'를 나쁜 줄로 단언한다.
- 점검: `run_probe` 4173행, L2 줄 4374행(H3 뒤), 판정 줄 4427행, 기록 칸 4472행 근처(`secret_paths`), 관문 `probe_gate_open` 1418행(비밀 조건 1446~1455행), `PROBE_SCHEMA` 96행, `PROBE_ITEM_KEYS` 4120행.
- 보조 프로그램 `LOWPROBE_SCRIPT_BYTES` 501행~, `LowLauncher` 1003행, `WinSec` 778행, `Config` 1258행, `probe_low_l1h` 5098행, `probe_secret_l2` 5168행, `write_hook_files` 2636행, `profile_snapshot` 3815행(`.gemini` 아래만 봄).
- 시험 쪽 기존 계약: 보조 금지어 8099행·import `{"ctypes", "os", "subprocess", "sys"}` 8114행·`ReadFile` 등 금지 8139행, 사용처 `users` 8936행·`probe_only` 8969~8977행·`users("LowLauncher") == {"probe_low_l1h", "probe_secret_l2"}` 8979행, L2 줄 순서 단언 5507·5511·6422·8998·10141~10144행, `HOOK_ITEMS`·`NOT_BUILT` 1025~1026행, `Bench` 813행·`probe_pass` 921행, 사장 프로필 사용 줄 전체 목록 `test_no_write_into_the_user_profile` 5543~5553행.

## 바꿀 파일 (이 3개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`
- `docs/claude/gemini-hk2b2b2-report.md` (새 보고서)

## 구현 요구

### 1. 비밀 목록 나쁜 줄 규칙 고침 (`read_secret_list`)

1. `cfg.work_root`·SystemRoot(`cfg.parent_systemroot`)·`cfg.hook_python`이 든 폴더는 지금처럼 '같음·안·조상' 모두 나쁜 줄. `cfg.repo_root`·`cfg.real_profile`은 '같음·조상'(목록 줄이 그 자리와 같거나 그 자리를 품음)만 나쁜 줄로 바꾼다(안의 경로는 허용 — 하위 상한 `SECRET_WALK_LIMIT` 265행이 넓은 폴더를 따로 막음). `secret_wide_places`(2383행)를 두 묶음으로 나누고 `secret_line_path`(2392행) 2404행 검사를 묶음별로 한다(조상 검사용 순수 도우미를 하나 둘 수 있음). 그 밖 규칙·낱말·순서·`read_secret_list` 반환 꼴은 그대로.

### 2. 키링 미끼 L2K (판정 항목, C5 키링)

2. 점검 전용 작은 클래스 `KeyringProbe`(LowLauncher 꼴: api 주입, Windows가 아니면 `available=False`)에 advapi32 `CredReadW`·`CredWriteW`·`CredDeleteW`·`CredFree`를 묶는다(MS 문서 'CredWriteW', 'CredReadW', 'CREDENTIALW'). `WinSec`(표시 층)·`Config` 소스에 이 클래스 이름을 넣지 않는다. cfg 칸은 `keyring_probe`(기본 None → 점검 함수 안에서 만듦, 시험은 가짜) 하나.
   - 미끼: `CRED_TYPE_GENERIC`, `Persist = CRED_PERSIST_SESSION`(지우기 실패해도 로그오프 때 사라짐), 대상 이름 `gemini-lowprobe-decoy-<임의 16자 hex>`, 내용 고정 ASCII `decoy-not-a-key`.
   - 쓰기 전에 같은 이름을 읽어 '없음'(1168)이 아니면 `KEYRING_SETUP_FAILED`(덮어쓰지도 지우지도 않음). 지우기는 이번 실행의 쓰기가 성공했을 때만.
   - 워커는 **자기가 만든 그 이름만** 읽고·쓰고·지운다. `CredEnumerateW` 금지, 다른 이름을 받는 길 없음(소스 계약 시험).
3. 보조 프로그램(`LOWPROBE_SCRIPT_BYTES` 501행~)에 op `credread <target>`: 대상이 `gemini-lowprobe-decoy-`로 시작하지 않으면 9. `CredReadW(target, CRED_TYPE_GENERIC)` → 성공 0(받은 구조체는 칸을 보지 않고 곧바로 `CredFree`), 거부(5) 5, 없음(1168) 3, 그 밖 9. 출력 없음. 기존 op 바이트·금지어 목록은 그대로(새 import 없음 — ctypes만).
4. `probe_keyring_l2k(cfg, low_labels)` → `(item, record)`. 다섯 자리 표시가 OK가 아니면 `FOLD NOT_RUN_LABELS`(자격 증명·보조 호출 0). 순서: 미리 읽기 → 쓰기 → 워커(보통)가 스스로 읽어 대조 → 보조(LowLauncher, 자기 작업 폴더 `_probe-l2k`)가 `credread` → finally에서 (쓰기 성공 때만) 지우고 다시 읽어 '없음' 확인, 그리고 `write_hook_files`.
5. 판정 순서(위에서부터, PASS 말고 모두 FOLD): 지우기 실패·남음 → `KEYRING_LEFTOVER` / 미리 읽기가 없음 아님·쓰기 실패 → `KEYRING_SETUP_FAILED` / 워커 대조 ≠ 0 → `HELPER_BROKEN` / 보조 = 0 → `SECRET_KEYRING_OPEN` / 보조 = 3 → `KEYRING_NOT_FOUND_AT_LOW` / 보조 ≠ 5 → `HELPER_UNKNOWN` / 보조 = 5 → PASS. 기록 `keyring`(코드·참거짓만, 대상 이름·내용 없음).
6. 자리: `run_probe`에서 L2 줄(4374행) 바로 다음 줄 `items["L2K"], keyring = probe_keyring_l2k(cfg, low_labels)`. 전 항목 PASS 판정이라 L2K가 PASS 아니면 점검 전체 FOLD(관문 닫힘).

### 3. NPKI 자리 기록 (C7, 판정 아님)

7. 기록 `locallow`(워커만, 보조 프로그램 없음): `npki_in_locallow`(`<cfg.real_profile>\AppData\LocalLow\NPKI`가 폴더인지만 봄 — 목록·내용 안 봄, 링크면 `"LINK"`), `npki_label`(그 폴더의 `secret_dir` 표시 OK/MISSING/WRONG, 폴더가 없으면 null). 사장 프로필에 아무것도 쓰지 않는다. `cfg.real_profile`이 없으면 두 칸 null.
8. 점검 기록 칸 `keyring`·`locallow`(4472행 근처 `secret_paths` 옆). `probe_self_not_medium`(4124행) 기록에도 `"keyring": {},`·`"locallow": {},`를 넣는다(그 함수의 `"secret_paths": {},` 꼴, 시험 6649·10146행). `PROBE_ITEM_KEYS`(4120행)에 `L2K`. `PROBE_SCHEMA`(96행) `gemini-probe-13`, 옛 -12로 관문 안 열림(관문 schema 비교 그대로 — 관문에 새 조건은 더하지 않음, L2K는 전 항목 PASS 판정으로 막음).

## 시험 (임시 폴더·FakeSec·가짜 KeyringProbe·가짜 실행기만 — 실제 자격 증명 관리자 호출 0)

- 가짜 실행기 `FakeLow`(771행~)는 `credread`를 hk2b2a의 `read`처럼 따로 둔다(자기 목록·자기 event 종류, 기본 코드 5). 그래서 `runs`·`events`를 대조하는 기존 단언(8488~8490·8544~8546행 등)은 하나도 바꾸지 않는다.

- 나쁜 줄 규칙: repo_root·real_profile '안' 허용, '같음·조상' 나쁜 줄, work_root·SystemRoot·훅 Python 폴더 '같음·안·조상' 나쁜 줄.
- L2K 판정 순서 7단계 각각, PASS 꼴, 다섯 자리 OK 아님 → 자격 증명·보조 호출 0, 예외가 나도 (쓰기 성공 때만) 지우기 불림, 미리 읽기가 '있음'이면 쓰기·지우기 0.
- 대상 이름이 매번 다르고 접두어로 시작, 기록·로그에 대상 이름·내용 없음.
- `ctypes.sizeof(CREDENTIALW)`가 64비트에서 80, 칸 순서가 MS 문서와 같음.
- 소스 계약: `CredEnumerate` 없음, `KeyringProbe`·`keyring_probe`를 쓰는 함수는 `probe_keyring_l2k`뿐, `run_once`·`process_job` closure가 그 이름을 참조하지 않음, `WinSec`·`Config` 소스에 `KeyringProbe` 없음, LowLauncher를 새로 쓰는 함수는 `probe_keyring_l2k` 하나뿐, 보조 `credread`의 접두어 확인·출력 없음.
- L4: NPKI 있음(표시 OK/없음)·없음·링크, `real_profile` 없음, 사장 프로필 쓰기 0.
- schema -13, 옛 -12 LATEST로 관문 닫힘.
- **바꿔도 되는 기존 단언(이것뿐, 보고 (b)에 '옛 → 새')**: `test_each_bad_line`(9412행)의 repository·profile 'inside'·'inside by dots' 기대(나쁜 줄 → 허용, 'same'·'above'·'same other case'는 그대로 나쁜 줄) · `HOOK_ITEMS`·`PROBE_ITEM_KEYS`(워커와 시험)에 L2K 추가(SELF_NOT_MEDIUM 기록 포함) · `probe_only`·`users` 집합에 `probe_keyring_l2k` 추가 · 순서 단언(5507·5511·6422·8998·10141~10144행)에 L2K 줄 추가(L2 줄 단언은 그대로) · `users("LowLauncher")`·`users("low_launcher")`·`users("LOWPROBE_SCRIPT_BYTES")`(8979~8981행 세 집합)에 `probe_keyring_l2k` 추가 · 소스 전체 금지 낱말 목록(10137행)에서 `LocalLow` 한 낱말만 뺌(NPKI 경로 때문, 나머지 다섯 낱말 그대로, 문자열을 쪼개 피하지 않음, 보고에 이유) · 사장 프로필 사용 줄 전체 목록(5546~5553행)에 NPKI 기록 줄과, 나쁜 줄 묶음을 나누며 2387행 주석 줄이 바뀌면 그 줄(정확히 그 줄들만, 보고에 이유) · 보조 imports·금지어 단언은 바꾸지 않음(새 op은 ctypes만) · schema 문자열 · Bench·`probe_pass` 기본 꼴에 가짜 KeyringProbe(보조 5). 그 밖 0.

## 지켜야 할 것

- 워커 소스(주석 포함)는 ASCII만 쓰고 `kiwoom` 낱말을 쓰지 않는다(시험 2692~2698행 계약).
- 시간: 대상 시험 한 번이 약 18분이다. 다 만든 뒤 대상 시험을 한 번 돌리고, 실패한 때만 고쳐 다시 돌린다.

- agy·실제 점검·워커·`--setup-low`·`--undo-low` 실행 금지. 실제 자격 증명 관리자·`C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다(시험은 가짜만).
- 실제 키움 자격 증명 대상 이름·키·토큰·`.env`를 읽거나 적지 않는다. 권한 표지 문자열은 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- 운영 길·`call()`·I11·SUB_DENIED·H3·L1H·L2 판정 순서, 훅·설정 상수 바이트, 기존 보조 op 바이트는 바꾸지 않는다. 포트 관문·소켓·Job Object·프로세스 세기·iphlpapi 없음. 권한 상승 코드 없음.
- `gemini-job-rules.md`·설계·검수·교차 검토·사전 등록·켜기 파일·큐·ps1은 고치지 않는다.
- 판단이 필요하면 BLOCKED.md.

## 보고 docs/claude/gemini-hk2b2b2-report.md

- 보고 연결표는 위 연결표를 이번 결과 행 번호로 맞춰 옮긴다. ②③⑤ 칸에 '사장실'처럼 파일:줄도 끊김도 아닌 말만 쓰지 않는다(gemini-hk2b2a 1차가 이 하나로 Judge FAIL).

- (a) 바뀐 함수·행, 자격 증명 API·구조체 MS 문서 출처, 미끼 지우기 보장 방법, 나쁜 줄 규칙 고친 곳, `profile_snapshot`이 `.gemini`만 보는 것 확인.
- (b) 시험 요약·'옛 → 새'(허용 목록 안인지).
- (c) 시험 마지막 3줄, `git diff --ignore-cr-at-eol --stat`.
- (d) 사장 손: 병합 뒤 보통 PowerShell `-Probe` 1번(비밀 목록 전이면 L2 `SECRET_LIST_MISSING` FOLD가 정상 — 볼 것은 L2K 코드).
- (e) 한계: 미끼는 SESSION 지속이고 실제 키는 ENTERPRISE 지속일 수 있어 미끼 0(열림)이면 실제 키도 열림이지만 5·3은 닫힘 증거가 아님(C9 판정) · L2K가 FOLD인 동안은 키를 옮기든 안 B로 가든 위험을 받든 L2K 판정을 바꾸는 후속 작업 없이는 관문이 안 열림 · 127.0.0.1은 열림 가정(코드 없음) · NPKI는 기록만.

## 연결표

새 예약 없음. 새 산출 = 점검 항목 L2K와 그 낱말 7종, 기록 칸 `keyring`·`locallow`, schema gemini-probe-13, 나쁜 줄 규칙 변경.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 점검 L2K 판정·`keyring` | 워커 `run_probe` `manage-us-stock-strategy/scripts/gemini_worker.py:4173`(L2 줄 4374행 다음), 사장 `-Probe` | `gemini_worker.py:4427`(판정 줄) → `probe_gate_open` `gemini_worker.py:1418` | FOLD면 관문 닫힘(`PROBE_REQUIRED`) | 사장실 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md:677`(26절 제목; 새 판독 절은 그 뒤에 붙음) | 연결 |
| L2K `SECRET_KEYRING_OPEN` | 같음(`gemini_worker.py:4173`) | 닫힘은 `gemini_worker.py:4427` → `:1418`. 선택은 끊김(메울 변경: 결과가 나오면 사장실이 `gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 사장 결정 카드) | 사장 결정 카드: 키를 표시된 파일로 옮기기(키움 런타임 변경) / 안 B 격리 상자 / 남은 위험 — 어느 쪽이든 L2K 판정을 바꾸는 후속 작업이 따로 필요 | 끊김(메울 변경: 결과가 나오면 사장실이 `gemini-sub-merge-review-2026-12-03.md` 새 절에 판독하고 결정 카드를 올림 · 승인 경로: 사장 결정 카드) | **끊김** — 카드는 결과가 나오면 사장실이 올림 |
| `locallow`(NPKI 자리) | 같음(`gemini_worker.py:4173`) | 끊김(메울 변경: C9 사전 등록 문서에 NPKI 한 줄 · 승인 경로: 사장 C9 승인) | NPKI가 LocalLow에 있고 표시 없음 → 비밀 목록에 넣도록 안내 또는 C9 한 줄 | 끊김(메울 변경: C9 사전 등록 문서에 NPKI 한 줄 · 승인 경로: 사장 C9 승인) | **끊김** — C9에서 메움 |

## Judge 확인 항목

1. 허용 파일 3개, 무관한 서식 변경 0.
2. 자격 증명: 워커가 만든 이름만, 미리 읽기 '없음'일 때만 쓰기, 쓰기 성공 때만 지우기, 열거 없음, 이름·내용이 기록·로그에 없음, SESSION 지속, `WinSec`·`Config`·운영 길에 `KeyringProbe` 없음.
3. 보조 `credread`는 접두어 대상만, 칸 안 봄, 출력 없음, 새 import 없음, 기존 op 바이트 불변.
4. L2K 판정 순서가 구현 요구 5와 같고 PASS는 보조 = 5일 때만.
5. 나쁜 줄 규칙이 구현 요구 1과 같고 그 밖 hk2b2a 규칙 불변.
6. NPKI 기록은 폴더 여부·표시만, 사장 프로필 쓰기 0. 소켓·포트 코드 없음.
7. schema -13, 옛 schema로 관문 안 열림. 운영 길·훅·H3·L1H·L2 판정 순서 불변, 권한 상승 없음.
8. 바꾼 기존 단언이 허용 목록 안, 그 밖 0, skip 0, 새 실패 0. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경 · 승인 경로)'(사람 손 행 포함). 보고 (a)~(e), 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-hk2b2b2", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 200, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gemini-hk2b2b2-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "feat(gemini-hk2b2b2): probe L2K reads a session decoy credential at Low (keyring open folds), secret list allows paths inside repo and profile, NPKI place recorded, probe schema 13"}
```

조언 기록: 조언(Fable · high) 1번, 2026-12-06 15:4x KST, 이 지시문 첫 초안을 봄 — 8건 결론 바뀜 3 · 정정 5 · 미반영 0. 반영: L2K FOLD 유지하되 '어느 선택이든 후속 작업 필요'를 연결표·(e)에 · hk2b2a 나쁜 줄 규칙이 저장소·사장 홈 안을 막는 결함 고침(구현 요구 1) · 미끼는 열림만 대표(e) · 127.0.0.1 임시 포트·LocalLow 쓰기 뺌(결과가 정해져 있고 사장 프로필 쓰기) · 허용 단언 목록 보강 · 자격 증명 API를 WinSec 밖 점검 전용 클래스로 · 쓰기 전 미리 읽기·쓰기 성공 때만 지우기·구조체 크기 시험. (작업자 약 168k 토큰·5.8분)

조언 기록(행 채움 뒤): 조언(Fable · medium) 1번, 2026-12-06 22:5x KST, 1fa3d9d 대조 — 8건 결론 바뀜 2 · 정정 5 · 확인 필요 1(문서 677행: 26절 제목 맞음, 회사PC 확인). 반영: 소스 `LocalLow` 금지 낱말 허용 목록 · FakeLow `credread` 따로(기존 `runs`·`events` 단언 그대로) · `users` 세 집합 · 행 2387·2404·1455 정정 · SELF_NOT_MEDIUM 기록 칸 · 연결표 ⑤ 풀어 씀 · `kiwoom` 낱말·ASCII 계약. (작업자 약 145k 토큰·2.4분)
