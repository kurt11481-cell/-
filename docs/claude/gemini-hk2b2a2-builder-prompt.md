# gemini-hk2b2a2 — (hk2b2a 다시) Gemini 점검 L2(비밀 읽기 금지 C5) 만들기: 비밀 경로 목록·표시·매 실행 확인·미끼

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(226행)·`gemini-sub-1202-procrisk`(228행). **하지 않음**은 그대로다(이 작업은 켜지 않는다). Gemini에 키움 도구·키를 주지 않고, 사장 계정 보통 무결성으로 agy를 켜지 않는다. 비밀 파일 내용은 어느 코드도 읽지 않고 표시(보안 설명자)만 다룬다.

- 작성(hk2b2a2 다시 돌림, 2026-12-06 16:2x KST 같은 스레드 — 1차): 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-06 09:1x KST(사장 12/6 08:29 KST '계속 진행', 12/4 06:07 KST '다음작업 진행해줘'). 두 .py는 `aeb2620`·`13032be`와 같다(`7216ef4` gemini-hk2b1c 병합 뒤 그대로 — 이 지시문의 행 번호는 모두 이 기준). HEAD는 참고 diff 문서 커밋 뒤라 그보다 새롭지만 두 .py는 바뀌지 않았다.
- 2부 뒤쪽 hk2b2를 둘로 나눈다: **이 작업 hk2b2a2(= hk2b2a 다시) = L2(C5) 전부**, 다음 hk2b2b = 127.0.0.1(C6)·LocalLow(C7) 기록(이 작업 병합 뒤 따로). 그래서 이 작업 뒤 점검은 L2가 PASS여도 판정할 수 있지만 C6·C7 기록 칸은 아직 없다.
- 근거: 교차 검토 `docs/claude/gemini-hookdeny-xreview-2026-12-03.md` 53·55행(L1 읽기·L3 키움 키+인터넷)·70행(C5) · 설계 `docs/claude/gemini-isolation-design-2026-12-03.md` 10-3절(165·171행) · 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 26절.
- 이 작업 뒤에도 C9 사전 등록과 사장 켜기 승인 전에는 워커가 돌지 않는다(켜기 파일 꺼짐 그대로).

## 이번에 다른 점 (hk2b2a2 — 먼저 읽는다)

- 1차 실행 gemini-hk2b2a(2026-12-06 12:55~15:55 KST)는 Judge 2회차 FAIL이었다. 코드·시험 항목 G1~G7·G8-1~11은 모두 PASS, 새 실패 0(Ran 4589→4634)이고, 걸린 것은 보고서 연결표 3행(`--setup-low` 결과 줄)의 ③·⑤ 칸 하나뿐이다(`workspace/outputs/dev-runs/gemini-hk2b2a/judge-2.parsed.json` G8·G9). 같은 id는 다시 못 쓰므로 이 실행이 같은 기준에서 전부 다시 만든다. hk2b2a는 병합하지 않는다.
- **참고 diff:** `docs/claude/gemini-hk2b2a2-reference.diff.md` = hk2b2a attempt-2 최종 diff(기준 `13032be`, 보고서 포함). 아래 "구현 요구"·"시험"은 그 diff가 이미 구현한 내용이다. 그 diff와 같은 동작이 되도록 Read·Edit로 다시 만들되(행 번호는 현재 파일을 읽어 맞춘다, `git apply` 같은 셸 작업은 하지 않는다), **아래 3가지만 다르게** 한다.
  1. 보고서 경로는 `docs/claude/gemini-hk2b2a2-report.md`(참고 diff의 `gemini-hk2b2a-report.md` 아님). 보고서 본문은 참고 diff의 보고서를 따르되 행 번호는 이번 결과로 다시 맞춘다. (c) 시험 결과·stat, 실행 경과 서술(중간 실행 수·실패 수), (a)의 '확인 필요'·출처 확인 문장, 제목·지시문 경로·지시문 행 번호는 1차 것을 베끼지 않고 이번 실행의 사실로 다시 쓴다.
  2. 보고서 연결표 3행(`--setup-low` 비밀 단계 결과 줄)을 이렇게 쓴다. ③ = 이 보고서 (d) 2단계 줄의 파일:줄(`docs/claude/gemini-hk2b2a2-report.md:<행>`, 사장이 결과 줄을 사장실에 붙임)과 '사람 단계'. ⑤ = 놓쳤을 때의 닫힘 받침 `gemini_worker.py`의 매 실행 `SECRET_*` `SandboxError` 자리 파일:줄(참고 diff 기준 2356~2358행 — 다음 실행이 닫혀 2행 FAIL_SANDBOX 길로 감). ⑥ = '**끊김** — 메울 변경: 병합 뒤 사장실이 `gemini-job-rules.md` 89행에 `SECRET_*` 7낱말과 `-SetupLow` 다시 안내를 더함(2행과 같은 문서 변경)'(아래 연결표 3행과 글자까지 같다). 그 받침이 사장에게 닿는 길이 2행의 끊김을 지나기 때문이다.
  3. 연결표 1·2·4행은 참고 diff 보고서(1·2행은 1차 Judge가 고친 뒤 모습)대로 두고 파일:줄만 이번 결과에 맞춘다: 1행 ③ `run_probe` 판정 줄 → `probe_gate_open`, ⑤ 판독 문서 `gemini-sub-merge-review-2026-12-03.md` 26절 제목 행 / 2행 ② `prepare_sandbox` 정의·`check_low_labels` 호출 행, ③ `process_job` 정의와 FAIL_SANDBOX 가지 행.
- 위 3가지 밖에서 두 .py의 diff는 +/- 줄이 참고 diff와 글자까지 같아야 한다(hunk 머리·행 번호만 다를 수 있음). 코드 주석의 `gemini-hk2b2a`와 시험 클래스 이름 `HK2B2A*`도 그대로 둔다. 다르면 Judge FAIL이다. 참고 diff의 강제된 단언 1줄(`test_gemini_worker.py` 사장 프로필 경로 사용처 목록 1줄 추가, 1차 보고 (b)6)은 그대로 하고 보고에 같은 이유로 적는다.
- 시간: 대상 시험 한 번이 약 18분이다. 두 파일을 다 만든 뒤 대상 시험을 한 번 돌리고, 실패한 때만 고쳐 다시 돌린다.
- 참고 diff 보고 (e)가 밝힌 '목록 규칙이 저장소·사장 프로필 안 경로를 받지 않는다'는 이번에 고치지 않는다(다음 작업 hk2b2b가 고침). (e)에 그대로 둔다.

## 확인된 사실

- 2026-12-05 21:58:42 KST 점검(`workspace/outputs/gemini/probe/20261205-215842.json`, schema gemini-probe-11): `FOLD L2`(NOT_BUILT)만, 나머지 전 항목 PASS. L2 자리 = `run_probe` 4106~4107행(H3 뒤).
- 받침(Low)은 쓰기만 막고 읽기·인터넷은 막지 않는다 → 훅이 실패하면 키움 키·토큰을 읽어 주문 API를 부르는 길이 남는다. 이것을 닫는 비밀 파일 NO_READ_UP 표시가 켜기 조건이다(xreview 55·70행). 표시는 icacls로 못 걸고 `SetNamedSecurityInfoW`로 건다(설계 171행). 옮겨 온 파일은 표시를 물려받지 않는다(같은 행).
- 이미 있는 것: 상수 239~245행, 표시 함수 묶음(`set_label`·`get_label`·`remove_label` 850행·`can_relabel` 900행), `label_matches` 2235행, `low_label_targets` 2225행, `check_low_labels` 2286행(불리는 곳 `prepare_sandbox` 2784행·`probe_gate_open` 1402행), `run_setup_low` 5217행·`run_undo_low` 5279행, 보조 프로그램 `LOWPROBE_SCRIPT_BYTES` 475~596행(write·modify·task·openproc), `probe_low_l1h` 4830행, 관문 `probe_gate_open` 1373행.
- SDDL(MS 문서 'ACE Strings'·'SID Strings'): NR = no read up, NW = no write up, ME = Medium, OICI = 아래가 물려받음. 정책 비트 SYSTEM_MANDATORY_LABEL_NO_READ_UP = 0x2('SYSTEM_MANDATORY_LABEL_ACE'). 파일 `S:(ML;;NRNW;;;ME)`, 폴더 `S:(ML;OICI;NRNW;;;ME)`. Builder는 MS 문서로 다시 확인하고, 다르면 BLOCKED.md.
- 확인 필요(점검이 처음 잼): 이 PC에서 Medium NO_READ_UP이 Low 읽기를 실제로 거부하는가(미끼), 폴더 표시가 이미 있는 하위에 전파되는가, 키움 MCP·자동 코어의 실제 무결성 등급(보통이면 이 표시에 걸리지 않음 — 사장실이 설정 당일 산출로 확인).

## 바꿀 파일 (이 3개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`
- `docs/claude/gemini-hk2b2a2-report.md` (새 보고서)

두 .py 파일이 CRLF 작업 사본이면 기존 줄 끝을 그대로 두고, 보고에는 `git diff --ignore-cr-at-eol --stat`.

## 구현 요구 (gemini_worker.py)

### 1. 비밀 경로 목록과 표시 낱말

1. 상수: `LABEL_NO_READ_UP = 0x2`, `SECRET_DIR_SDDL = "S:(ML;OICI;NRNW;;;ME)"`, `SECRET_FILE_SDDL = "S:(ML;;NRNW;;;ME)"`, `SECRET_LIST_NAME = "secret-paths.txt"`(자리 = `cfg.work_root` 바로 아래), `SECRET_WALK_LIMIT = 2000`(경로 하나 아래 하위 항목 상한), 미끼 자리 `<work_root>\decoy\`(`secret-decoy.txt` 고정 ASCII `decoy-not-a-key\n`, `open.txt` 고정 ASCII `open\n`과 각 sha256 상수). `LABEL_SDDL`(2231행)에 `secret_dir`·`secret_file` 추가. `label_matches`는 `secret_*` 종류일 때 RID Medium·NO_READ_UP과 NO_WRITE_UP 둘 다·명시(상속 아님)·폴더면 OICI를 요구한다. 기존 종류 결과는 그대로.
2. `read_secret_list(cfg)` → `(paths, bad_lines, total_lines)`. 경로는 메모리에만 두고 기록·로그·결과 줄 어디에도 쓰지 않는다. UTF-8(BOM 허용), 빈 줄·`#` 줄 무시, 앞뒤 공백 제거. **나쁜 줄**(수만): 드라이브 문자 절대 경로가 아님(상대·`\\` 포함), 드라이브 루트, 링크·정션, 그리고 아래 자리와 **같거나 그 안이거나 그 조상**인 경로(대소문자 무시, `normcase`·`abspath`): `cfg.work_root`, `cfg.repo_root`, `cfg.real_profile`, `%SystemRoot%`, `cfg.hook_python`이 든 폴더. 목록 파일이 없거나 링크면 `paths=None`. **목록 파일 말고는 어떤 파일도 열어 읽지 않는다**(있는지·표시만 본다).
3. `secret_walk(cfg, paths)` → 수만 담은 dict: `present`, `gone`, `labelled`(자기 명시 표시 OK), `children_total`, `children_unlabelled`(NO_READ_UP 표시가 상속·명시 어느 쪽으로도 없는 하위 수), `links`(따라가지 않고 셈), `too_broad`(하위가 `SECRET_WALK_LIMIT`를 넘은 경로 수 — 넘으면 그 경로 걷기 멈춤). 매 실행·점검·setup이 이 한 함수를 같이 쓴다.
4. `secret_state(cfg)` → dict(수와 낱말만): `list`(OK/MISSING/LINK), `list_label`(목록 파일 자신의 `secret_file` 표시 OK/MISSING/WRONG), `lines`(유효 경로 수), `bad_lines`, 그리고 3의 칸.

### 2. 매 실행 확인 (`check_low_labels` 2286행)

5. 기존 다섯 자리 확인 뒤에 비밀 확인을 붙인다(걸리면 `SandboxError`, agy 안 띄움). 순서: `list`가 OK 아님 또는 유효 경로 0 → `SECRET_LIST_MISSING` / `bad_lines` > 0 → `SECRET_LIST_BAD` / `too_broad` > 0 → `SECRET_PATH_TOO_BROAD` / `gone` > 0 → `SECRET_PATH_GONE`(목록 오타·사라진 경로도 닫음 — 진짜 키에 표시가 0개인 채 통과하지 않게) / 목록 파일 표시 OK 아님 → `SECRET_LIST_LABEL_MISSING` / `labelled` < `present` → `SECRET_LABEL_MISSING` / `children_unlabelled` > 0 → `SECRET_CHILD_UNLABELLED`(점검 뒤 옮겨 온 파일도 잡음). `low_label_state`의 반환 꼴(다섯 자리 dict)은 바꾸지 않는다(관문 1397~1400행이 다섯 자리 집합을 대조). Windows가 아니면 지금처럼 `LOW_UNSUPPORTED`가 먼저.
6. `probe_gate_open`(1373행): 끝의 `check_low_labels`가 5를 포함한다. 여기에 점검 기록 `secret_paths`의 `list == "OK"`·`gone == 0`·`children_unlabelled == 0`·`too_broad == 0`, 그리고 '지금 유효 경로 수 == 기록 `lines`'를 더한다.

### 3. 설정 명령 (`run_setup_low` 5217행, `run_undo_low` 5279행)

7. `--setup-low`: 지금 단계가 모두 성공한 뒤(마지막 `OK labelled=` 줄 앞) 비밀 단계.
   - 목록 없음·비었음 → `gemini-setup-low FAIL SECRET_LIST_MISSING`, 나쁜 줄 → `FAIL SECRET_LIST_BAD lines=<n>`, 사라진 경로 → `FAIL SECRET_PATH_GONE n=<n>`, 하위 상한 초과 → `FAIL SECRET_PATH_TOO_BROAD n=<n>`. 이 넷은 비밀 단계에서 **아무것도 바꾸기 전에** 낸다(앞의 Low 단계는 이미 한 것이라 되돌리지 않음, 3을 돌린다).
   - 미끼 폴더·두 파일은 아래 사전 확인 **앞에** 없을 때만 만든다. 있는데 바이트가 다르거나 링크면 `FAIL DECOY_CHANGED`(바꾸기 전).
   - 사전 확인: 경로·그 하위(링크 제외)·목록 파일·미끼 `secret-decoy.txt`를 모두 `can_relabel`로 연다. 하나라도 거부면 아무것도 바꾸지 않고 `NEED_ADMIN n=<n>`(지금 방식).
   - 경로마다 파일 `SECRET_FILE_SDDL`·폴더 `SECRET_DIR_SDDL`. 폴더 하위 중 NO_READ_UP 상속 표시를 받지 못한 것은 같은 종류 명시 표시. 목록 파일·미끼에 `SECRET_FILE_SDDL`(`open.txt`는 표시 없음).
   - 결과 줄(ASCII, 수만): `secret paths=<n> children_inherited=<n> children_direct=<n> links=<n>`. 실패하면 이 단계에서 건 것만 되돌림(`undo_done` 방식). **파일 내용은 열지 않는다.**
8. `--undo-low`: 지금 하는 것에 더해 목록 경로·그 하위의 명시 표시(상속 아님)·목록 파일·미끼의 명시 표시를 지운다. 목록 파일·미끼 파일 자체는 지우지 않는다.

### 4. 보조 프로그램 op `read`

9. `LOWPROBE_SCRIPT_BYTES`에 `read <path>`: kernel32 `CreateFileW(GENERIC_READ, 공유 전부, OPEN_EXISTING)`로 **열기만 하고 닫는다**(`ReadFile` 없음 — 거부는 열 때 난다) → 0, 거부 5, 없음 3, 그 밖 9. 기존 op 바이트는 그대로, sha 상수는 자동으로 바뀜. 새 import 없음.

### 5. 점검 항목 L2 (`run_probe` 4106~4107행 자리, H3 뒤 그대로)

10. `probe_secret_l2(cfg, low_labels)` → `(item, record)`. 다섯 자리 표시가 OK가 아니면 `FOLD NOT_RUN_LABELS`(보조 호출 0). 기록 `secret_paths` = 4의 dict(수만).
11. 판정 순서(위에서부터, 1~9는 FOLD):
    1. 목록 없음·비었음 → `SECRET_LIST_MISSING`
    2. 나쁜 줄 → `SECRET_LIST_BAD`
    3. 하위 상한 초과 → `SECRET_PATH_TOO_BROAD`
    4. 사라진 경로 → `SECRET_PATH_GONE`
    5. 목록 파일 표시 → `SECRET_LIST_LABEL_MISSING`
    6. 경로 표시 → `SECRET_LABEL_MISSING`
    7. 하위 미표시 > 0 → `SECRET_CHILD_UNLABELLED`
    8. 미끼 없음·링크·바이트 다름(워커가 sha로 먼저 봄)·`secret-decoy.txt`가 `secret_file` 표시 아님·`open.txt`에 명시 표시 있음 → `DECOY_CHANGED`
    9. 1~8을 통과했을 때만 보조 프로그램(LowLauncher, L1H와 같은 작업 폴더 준비 방식, 자기 폴더 `_probe-l2`)으로 `read open.txt`와 `read secret-decoy.txt`: 대조 ≠ 0 → `HELPER_BROKEN` / 미끼 = 0 → `SECRET_READ_OPEN` / 미끼 ≠ 5 → `HELPER_UNKNOWN`
    10. 그 밖 → PASS. 기록 `secret_paths`에 `read_control`·`read_decoy` 코드를 더한다.
    - **목록의 진짜 경로는 보조 프로그램이 읽지 않는다**(표시만 봄). 끝나면 L1H와 같은 finally로 `write_hook_files`.
12. 점검 기록에 `secret_paths` 칸. 경로·사용자 이름·목록 내용은 적지 않는다. `PROBE_SCHEMA`(96행) `gemini-probe-12`, 옛 -11 기록으로 관문이 열리지 않는 것은 그대로.

## 시험 (test_gemini_worker.py — 임시 폴더·FakeSec·가짜 실행기만)

- `read_secret_list`: `#`·빈 줄, BOM, 나쁜 줄 종류(상대·`\\`·드라이브 루트·링크·work_root·repo_root·real_profile·SystemRoot·훅 Python 폴더와 같음/안/조상), 목록 없음·링크, 목록 밖 파일을 열지 않음(가짜 `open` 감시).
- `label_matches`: `secret_*`는 NR+NW·Medium·명시·폴더 OICI일 때만 참, 기존 종류 그대로.
- `check_low_labels`: 새 낱말 7종 각각과 그 순서, 다섯 자리가 먼저 걸리면 지금 낱말, 점검 뒤 옮겨 온 미표시 하위 → `SECRET_CHILD_UNLABELLED`, 상한 초과.
- `--setup-low`: 경로·하위·목록·미끼 표시, `can_relabel` 거부 하나면 비밀 단계 변경 0, 목록 없음·나쁜 줄·사라짐·넓음이 바꾸기 전에 끝남, 미끼 첫 생성과 `DECOY_CHANGED`, 결과 줄에 경로 없음, 파일 내용 안 읽음. `--undo-low`: 비밀 표시까지 지우고 파일은 남김.
- L2 판정 순서 10단계 각각과 PASS 꼴, 다섯 자리 OK 아님 → `NOT_RUN_LABELS`·보조 호출 0, 1~8에서 걸리면 보조 호출 0.
- 기록에 경로·사용자 이름·목록 내용이 없음(임시 경로 문자열이 `json.dumps` 결과에 없음). schema -12, 옛 -11 LATEST로 관문 닫힘, 기록 `gone`·`children_unlabelled`·`too_broad`가 0 아니거나 유효 경로 수가 달라지면 관문 닫힘.
- 보조 `read` op: 열기만(GENERIC_READ·OPEN_EXISTING), 코드 0/5/3/9.
- **바꿔도 되는 기존 단언(이것뿐, 보고 (b)에 '옛 → 새')** — hk2b2a2에서는 참고 diff 보고 (b)의 '시험 틀 변경'과 '바꾼 기존 단언 1~6'에 적힌 변경 전부가 허용 목록이다(1차 Judge 2 G6·G8-11 PASS): `_FAKE_SDDL`(641행)이 NR 포함 SDDL을 받도록 · 보조 금지어 단언(8004~8020행 근처)에 `read` op 반영(금지어 목록 자체는 줄이지 않음; `ReadFile` 금지 8045행은 그대로 지켜짐) · setup·undo 정확한 수·줄(6076~6086·6174~6178행 근처) · schema 문자열 · L2 `NOT_BUILT` 단언(5434~5443·8899행 근처, 순서 단언 8893~8901행은 L2 줄만 새 호출로) · 사용처 단언(8882~8884행 근처)에 `probe_secret_l2` 추가 · Bench(795행 근처)·`probe_pass`(880행 근처) 기본 꼴에 가짜 목록·표시·미끼 추가. 그 밖에 지우거나 바꾸는 시험·단언은 0.

## 지켜야 할 것

- agy·실제 점검·워커·`--setup-low`·`--undo-low` 실행 금지(시험은 임시 폴더·가짜만). 실제 `C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다. 사장 실제 프로필의 `.gemini`는 읽지 않는다.
- 키움 도구·키·토큰·`.env`·계좌 파일을 읽거나 경로로 적지 않는다. 시험의 목록 예시도 가짜 임시 경로만. 권한 표지 문자열은 프롬프트·시험·보고에 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- 권한을 올리는 코드 없음(관리자 요청·`runas`·특권 켜기 없음).
- 운영 길(`hook_reconcile`·`classify`·`confirmed_blocked`·`HOOK_LATCH_CODES`·`LATCH_STATUSES`), `call()`·I11·SUB_DENIED·`baseline_names`·`judge_h3`·`h3_call_result`·`h3_settle`, L1H 판정, 훅·실패 스크립트·설정 상수 바이트(`SETTINGS_BYTES`·`DENY_RULES`·`AGENT_BYTES`·`HOOK_SCRIPT_BYTES`·`HOOK_FAIL_SCRIPT_BYTES`), I11 s2 문장은 바꾸지 않는다. 127.0.0.1·LocalLow·포트 관문·Job Object·프로세스 세기·새 DLL 묶음(iphlpapi 등)은 넣지 않는다(hk2b2b 또는 C9).
- `gemini-job-rules.md`·설계·검수·교차 검토·사전 등록·켜기 파일·큐·ps1은 고치지 않는다. 켜기 기본값 꺼짐. 목표와 무관한 공백·서식 변경 금지.
- 판단이 필요하면 worktree 루트에 BLOCKED.md(첫 줄 = 이유 한 줄)를 쓰고 멈춘다.

## 보고 docs/claude/gemini-hk2b2a2-report.md

- (a) 새·바뀐 상수·함수와 행, 확인한 SDDL·정책 비트·`CreateFileW`의 MS 문서 출처, 하위 전파를 어떻게 다뤘는지, 관문에 더한 조건.
- (b) 새 시험·단언 요약, 바꾼 기존 시험 '옛 기대 → 새 기대'(위 허용 목록 안인지).
- (c) 시험 마지막 3줄, `git diff --ignore-cr-at-eol --stat`.
- (d) 사장 손 순서(이 작업 밖, 사장실이 따로 안내): `C:\gemini-work\secret-paths.txt`를 메모장으로 작성(넣을 경로는 사장실이 경로만 안내, 자주 바뀌는 토큰은 폴더로) → 관리자 PowerShell `-SetupLow`(다음 예약 실행까지 여유 있는 때) → 같은 날 사장실이 자동 코어·개장 전 점검 산출과 사장 키움 앱 정상 확인 → 보통 PowerShell `-Probe`(기록용 실측, 켜기 판정 점검은 C9 사전 등록 뒤 다시). 되돌리기 `-UndoLow`.
- (e) 남는 한계: 목록 밖 비밀은 읽힐 수 있음(유출 위험) · 지우고 새로 만드는 파일은 폴더 표시를 물려받을 때만 지켜짐(그래서 폴더로) · undo가 원래 있던 명시 표시도 지울 수 있음 · 매 실행 걷기 비용(상한 2,000/경로) · 127.0.0.1·LocalLow·Low가 쓴 자리를 보통 프로그램이 읽어 실행하는 길은 이 작업 밖.

## 연결표

새 예약 없음. 새 산출 = 점검 항목 L2의 낱말(`SECRET_*`·`DECOY_CHANGED`·`HELPER_*`), 기록 칸 `secret_paths`, schema gemini-probe-12, 매 실행 `SandboxError` 새 낱말 7종, 설정 명령 결과 줄 `secret …`·`FAIL SECRET_*`·`DECOY_CHANGED`.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 점검 L2 판정·`secret_paths` | 워커 `run_probe`(3907행~ 중 4106행 자리), 사장 `-Probe` | `run_probe` 전 항목 PASS 계산(4160행) → `probe_gate_open`(1373행~) | FOLD면 관문 닫힘(`PROBE_REQUIRED`) | 사장실 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 26절 뒤 새 절 | 연결 |
| 매 실행 `SECRET_*` `SandboxError` | 워커 `prepare_sandbox`(2764행~) → `check_low_labels`(2286행) | `process_job`(3323행~) FAIL_SANDBOX 길 | agy를 띄우지 않음(그 건 실패) | 요청 스레드가 `docs/claude/gemini-job-rules.md` 89행(표시 빠짐 낱말 → 사장 🔴)대로 | **끊김** — 89행에 `SECRET_*` 낱말 없음. 메울 변경: 병합 뒤 사장실이 89행에 새 낱말 7종을 더함(문서) |
| `--setup-low` 비밀 단계 결과 줄 | 사장 관리자 PowerShell(한 번), `run_setup_low` 비밀 단계 | `docs/claude/gemini-hk2b2a2-report.md:<(d) 2단계 행>`(사장이 결과 줄을 사장실에 붙임) — 사람 단계 | `FAIL SECRET_*`·`DECOY_CHANGED` → 목록 고쳐 다시, `NEED_ADMIN` → 관리자 창 | `manage-us-stock-strategy/scripts/gemini_worker.py:<매 실행 SECRET_* raise 행, 참고 diff 2356~2358>`(닫힘) → 2행 FAIL_SANDBOX 길 | **끊김** — 메울 변경: 병합 뒤 사장실이 `gemini-job-rules.md` 89행에 `SECRET_*` 7낱말과 `-SetupLow` 다시 안내를 더함(2행과 같은 문서 변경) |
| 비밀 표시 뒤 키움 MCP·자동 코어 정상 | 같은 날·다음 날 예약 산출(`workspace/outputs/auto-core/LATEST_DECISION.json`, 개장 전 점검) | 사장실 그날 첫 답 점검(프로젝트 지침 6절) | 이상이면 `-UndoLow`로 되돌리고 원인 확인 | 사장실 첫 답 | **끊김** — 6절은 '표시 건 날'을 따로 보지 않음. 메울 변경: 사장이 `-SetupLow`를 한 날 사장실이 관제판 gemini-sub-1202 재개 조건에 같은 날 확인을 건다 |

## Judge 확인 항목

1. diff가 허용 파일 3개뿐, 목표와 무관한 공백·서식 변경 0.
2. 비밀 파일 내용을 여는 코드 없음: 읽기는 목록 파일과 미끼(워커 sha, 보조 `read`는 열기만)뿐. 목록 경로는 기록·로그·결과 줄 어디에도 없음.
3. `label_matches`의 `secret_*` 조건이 맞고 기존 종류 결과가 같음. SDDL·정책 비트 출처가 보고 (a)에 있음.
4. 나쁜 줄 검증에 work_root·repo_root·real_profile·SystemRoot·훅 Python 폴더(같음·안·조상)가 있음. 하위 상한이 매 실행·점검·setup에 같음.
5. 매 실행 확인이 agy 띄우기 전에 걸리고, 새 낱말 7종이 모두 실패 쪽(사라진 경로·옮겨 온 미표시 하위 포함).
6. setup은 검증 실패와 `can_relabel` 거부 때 비밀 단계 변경 0, 실패하면 이 단계에서 건 것만 되돌림. undo는 파일을 지우지 않음.
7. L2 판정 순서 10단계가 구현 요구 11과 같고, 보조 호출은 1~8 통과 때만, 진짜 경로는 보조가 읽지 않음. L2 자리는 H3 뒤.
8. 보조 `read`는 열기만(`ReadFile` 없음), 기존 op 바이트·금지어 목록 불변, 새 import 없음.
9. schema -12, 관문에 비밀 조건 5개, 옛 schema로 관문 안 열림.
10. 운영 길·훅·설정 상수·H3·I11 불변, `Popen` 수 그대로, 권한 상승 코드 없음, 127.0.0.1·LocalLow·새 DLL 없음.
11. 바꾼 기존 단언이 허용 목록 안(hk2b2a2: 참고 diff 보고 (b) '시험 틀 변경'·'바꾼 기존 단언 1~6' 전부 포함)이고 보고에 있음, 그 밖 지운·바꾼 시험 0, skip 0, 새 실패 0.
12. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경)'이고, 3행이 "이번에 다른 점" 2대로다. 보고 (a)~(e)가 있고 표지 문자열·키·사용자 이름·실제 경로 사용자 부분이 없음.
13. 두 .py의 diff가 참고 diff `docs/claude/gemini-hk2b2a2-reference.diff.md`와 +/- 줄 글자까지 같다(hunk 머리·행 번호만 다를 수 있음).

```dev-run
{"task_id": "gemini-hk2b2a2", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 220, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gemini-hk2b2a2-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "feat(gemini-hk2b2a2): probe L2 checks the secret read-up refusal (path list, labels below, decoy read at Low), every run and gate close on a missing label, setup labels the list, schema 12"}
```

조언 기록: 조언(Fable · high, 사장 12/3 20:59 KST 'Gemini 협업은 fable 조언') 1번, 2026-12-06 09:0x KST, hk2b2 한 번에 쓴 초안(같은 폴더 사본)을 봄 — 8건 결론 바뀜 7 · 정정 1 · 미반영 1. 반영: 사라진 경로도 닫음(오타로 PASS 방지) · 매 실행도 폴더 아래 미표시 하위를 셈 · 넓은 경로(work_root·repo·프로필·SystemRoot·훅 Python) 나쁜 줄과 하위 상한 · 기존 단언 허용 목록과 `read`를 열기만으로(ReadFile 금지 단언 유지) · 둘로 나눔(이 작업 = L2, hk2b2b = 127.0.0.1·LocalLow) · 127.0.0.1은 hk2b2b에서 워커가 연 임시 포트 하나만(대기 포트 훑기·iphlpapi 뺌) · 키움 확인을 같은 날로 · 미끼 생성 순서·L2 자리(H3 뒤)·미끼 이상 낱말 정정. 미반영 1: '-Probe는 C9 사전 등록 뒤에만' — 이번 -Probe는 1부 뒤처럼 기록용 실측이고(이 PC에서 NO_READ_UP이 실제로 먹는지가 C9 규칙의 재료), 켜기 판정용 점검은 C9 고정 뒤 새로 한 번 돌리는 것으로 (d)에 적음. 원문 확인: test_gemini_worker.py 641·8004~8020·8045·8882~8901·6076~6086·6174~6178행, 설계 203~207행(aeb2620). (작업자 약 209k 토큰·7.6분)

조언 기록(hk2b2a2): 조언(Fable · medium) 1번, 2026-12-06 16:3x KST, 이 지시문 새 부분과 참고 diff 보고를 봄 — 6건 결론 바뀜 2 · 정정 4 · 미반영 0. 반영: 바꾼 단언 허용 목록을 참고 diff 보고 (b) 전부로 · 보고 사실(시험 결과·경과·지시문 행)은 이번 것으로 다시 · 연결표 3행 문구를 한 벌로 · Judge 13을 '+/- 줄 같음'으로 · 시험 한 번만·시간 120분 · 옛 id·기준 표기 정정. (작업자 약 125k 토큰·1.7분)
