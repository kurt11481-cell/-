# gemini-hk2a3 — Gemini 워커: 작업 폴더 훅 자리의 매 실행 '보통' 표시 빼기 + 보통 창 권한 시험 (hk2a2 첫 실측 고침)

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(223행, 사장 2026-12-03 안 F′)·`gemini-sub-1202-hk1q`. 223행 **하지 않음**은 그대로(이 작업은 켜지 않는다). 교차 검토 `docs/claude/gemini-hookdeny-xreview-2026-12-03.md` 59행 L7 원문 = '**config 폴더만** 보통 무결성 + 워커 매 실행 바이트 대조' — 이 작업은 hk2a가 L7 위에 더 얹었던 '작업 폴더 `.agents` 매 실행 보통 표시'를 빼서 L7 원문으로 돌아간다.

- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-04 14:2x KST(사장 12/4 06:07 KST '다음작업 진행해줘'). 기준 커밋 HEAD `dbb6c7e`(gemini-hk2a2 병합), 행 번호는 모두 이 기준.
- 이 작업 뒤에도 점검은 PASS될 수 없다(H3·`L1H`·L2 `NOT_BUILT` 그대로). 워커는 켜기 파일(꺼짐)·사장 켜기 승인 없이는 돌지 않는다.
- 근거: `docs/claude/gemini-sub-merge-review-2026-12-03.md` 19절(hk2a2 재검수)·20절(이 실측 판독, 사장실이 이 작업과 같은 때 씀), `docs/claude/gemini-hk2a-report.md`(실측 ①~④, 특히 84·168행 실측 ④).

## 확인된 사실 (2026-12-04 13:42~13:56 KST 회사 PC)

- 사장 **관리자** PowerShell `-SetupLow` 성공: 표시 5곳(HOME·JOBS·TMP Low 상속, CONFIG 보통, EXE Low) OK, 하위 1245개 상속, links=1.
- 이어 **보통** PowerShell `-Probe`(기록 `workspace/outputs/gemini/probe/20261204-135601.json`): I1 `FOLD RULE_FILE_FOUND`·I7 `rule_place JOB_DIR`, 나머지 `NOT_RUN_I1`, `low_labels` 5곳 OK. agy는 모델에 닿지 않았다.
- 사장실 읽기: `C:\gemini-work\jobs\_probe-i7\.agents`와 그 `hooks.json`에 **명시 보통 표시 없음**(상속 Low만). 소유자 = 사장 계정, DACL은 상속 Administrators F·SYSTEM F·Users RX·Authenticated Users M. `whoami /groups`: 보통(Medium) 토큰, Administrators = deny only.
- 원인: 표시 설정에는 WRITE_OWNER가 필요하다(MS 'SECURITY_INFORMATION' 표의 LABEL_SECURITY_INFORMATION 행, 'Windows Integrity Mechanism Design'). 보통 창 토큰에는 없다(M에는 WRITE_OWNER 없음, 관리자 F는 deny only) → `write_hook_files`(gemini_worker.py 1846~1850행)의 `cfg.sec.set_label` 두 줄이 거부되고 **반환값을 버림** → `_job_hooks_place_ok`(2031~2032행) `label_ok` 거짓 → I1 `RULE_FILE_FOUND`.
- 시험이 못 잡은 이유: `FakeSec.set_label`(test_gemini_worker.py 549~555행 근처)이 늘 True, 실측 시험 폴더는 `tempfile`(소유자 전용 권한일 수 있음 — 확인 필요)이고 운영 폴더는 `os.makedirs`(상속 M).
- 실측 ④(보고 84·168행): Low 자식은 보통 표시 폴더의 이름을 바꿀 수 있었다 → `.agents`를 옆으로 옮기고 같은 이름 Low 폴더를 새로 만들 수 있으므로, 작업 폴더 보통 표시는 바이트·목록 대조보다 더 막는 것이 사실상 없다(추론).

## 바꿀 파일 (이 3개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`
- `docs/claude/gemini-hk2a3-report.md` (새 보고서)

## 구현 요구 (gemini_worker.py)

1. **작업 폴더 `.agents` 매 실행 보통 표시를 뺀다.**
   - `write_hook_files`(1846~1850행): `set_label` 두 줄과 주석을 지운다.
   - `_job_hooks_place_ok`(2031~2032행): `label_ok` 조건을 지운다. 링크 거부·`os.listdir == ["hooks.json"]`·바이트 대조는 그대로.
   - `check_hooks_after`(1990~1993행): `job_label` 갈래를 지운다. **`config_label`(1994~1995행)과 `low_label_targets`·`check_low_labels`·`low_labels`·관문은 그대로.**
2. **표시를 바꾸는 호출은 사장 관리자 명령 안에만.** `cfg.sec.set_label(`·`cfg.sec.remove_label(`는 `run_setup_low`·`run_undo_low`(3877행~)와 그 둘만 부르는 도움 함수 안에만 남는다. 그 밖에서 `cfg.sec.*` 반환값을 버리는 줄은 0.
3. **I1·I7 실패 갈래 낱말.** `_job_hooks_place_ok`가 거짓일 때 어느 갈래인지(`LINK`·`LIST`·`BYTES`)를 `SandboxError`의 새 칸(예: `detail`)으로 넘겨, 점검 I1·I7 기록과 워커 meta `rule_detail`(기본 null)에 남긴다. 경로·파일 이름은 넣지 않는다. 판정·걸쇠는 바뀌지 않는다.
4. **자기 토큰 확인(관리자 창 실수 막기).** 운영 실행(인자 없음)·`--probe`·`--login`은 시작할 때 자기 프로세스 무결성(`process_integrity(GetCurrentProcess 의사 핸들)` 또는 같은 뜻의 winsec 함수)을 읽어 **보통(0x2000)이 아니면** 아무것도 쓰지 않고 닫는다: 운영 = 로그 낱말 `SELF_NOT_MEDIUM`(그 실행만 실패, 걸쇠 없음), 점검 = 모든 항목 `FOLD SELF_NOT_MEDIUM`·agy 호출 0. 못 재면(None) 같은 길(fail-closed). `--setup-low`·`--undo-low`는 이 확인을 하지 않는다(관리자여야 하므로). Windows가 아니면 기존 `LOW_UNSUPPORTED` 길이 먼저다.

## 시험 (test_gemini_worker.py)

1. **`FakeSec` 기본을 '보통 창'으로 바꾼다:** `set_label`·`remove_label`은 거부(False)하고 호출을 기록, `can_relabel`은 False. 설정·되돌리기 시험만 '관리자' 모드(지금처럼 성공)로 돌린다. **매 실행·점검 길 시험 전체가 기본(보통 창) 모드에서 통과해야 한다** — 이번 실측 실패를 시험이 재현하는지 먼저 확인하고(고치기 전 코드면 실패) 보고 (b)에 적는다.
2. 상속 Low뿐인(명시 보통 표시 없는) `.agents`·`hooks.json`에서 I1 통과·`check_hooks_after` OK. 바이트 1개 다름·파일 추가·`.agents` 링크는 여전히 `RULE_FILE_FOUND`(갈래 낱말 `BYTES`·`LIST`·`LINK`)·`HOOKS_CHANGED`.
3. config 표시가 실행 뒤 바뀌면 여전히 `HOOKS_CHANGED`(`config_label`).
4. 자기 토큰: 가짜 무결성 0x3000(높음)·None → 운영 `SELF_NOT_MEDIUM`·쓰기 0·agy 안 띄움 / 점검 모든 항목 `FOLD SELF_NOT_MEDIUM` / 0x2000 → 지금처럼 / 설정·되돌리기는 0x3000에서도 돈다.
5. 소스 계약: `cfg.sec.set_label(`·`cfg.sec.remove_label(`가 위 2의 함수 밖에 0개. `Popen(` 2개 그대로. `HOOK_SCRIPT_BYTES`·`SETTINGS_BYTES`·`DENY_RULES`·`AGENT_BYTES` 그대로.
6. 실측 ⑤(판정 없이 기록, 임시 폴더만, 끝에 지움): `os.mkdir` 기본으로 만든 폴더와 `tempfile.mkdtemp` 폴더 각각의 실제 `can_relabel` 값, 시험을 돈 창의 자기 무결성. 보고 (a)에 값.
7. 바꿔야 하는 기존 시험: `["job","job_label"]`·`["job_label"]` 기대(4742·5495·5530행 근처), `.agents` 보통 표시를 단언하는 시험. 보고 (b)에 '옛 기대 → 새 기대' 모두. 지운 시험 0, skip 추가 0.

시험 명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"`

## 지켜야 할 것

- agy·실제 점검·워커·`--setup-low`·`--undo-low` 실행 금지(시험은 임시 폴더·가짜·실측 ⑤만). 실제 `C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다.
- 키움 도구·키·토큰·`.env`·계좌 파일을 읽거나 경로로 적지 않는다. 권한 표지 문자열은 프롬프트·시험·보고에 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- `gemini-job-rules.md`·설계·검수·교차 검토·사전 등록·켜기 파일·큐·ps1은 고치지 않는다. 켜기 기본값 꺼짐. `PROBE_SCHEMA`는 그대로(`gemini-probe-6`)여도 되고, 바꾸면 이유를 보고.
- 판단이 필요하면 worktree 루트에 BLOCKED.md(첫 줄 = 이유 한 줄)를 쓰고 멈춘다.

## 보고 docs/claude/gemini-hk2a3-report.md

- (a) 바뀐 함수·행, 실측 ⑤ 값.
- (b) 새 시험·단언 요약, '보통 창' 기본 가짜가 고치기 전 코드에서 실패함을 확인했는지, 바꾼 기존 시험 '옛 기대 → 새 기대'.
- (c) 시험 마지막 3줄, `git diff --ignore-cr-at-eol --stat`.
- (d) 사장 손 순서(이 작업 밖): `-SetupLow`는 **다시 하지 않는다**(표시 5곳 그대로). 보통 PowerShell에서 `-Probe` 1번(판정 FOLD 정상 — H3·L1H·L2 NOT_BUILT). 볼 것 L1·I2·config 보통으로 agy가 도는지.
- (e) 남는 한계: 작업 폴더 훅 자리는 Low 자식이 바꿀 수 있고 바꾸면 실행 전·후 바이트·목록 대조로 잡힘(옮겼다 되돌려 놓으면 못 잡음 — 전용 홈 config 훅이 같은 거부를 함께 함), Low 프로세스가 보통 프로세스를 끝낼 수 있는지(hk2b·C9).

## 연결표

새 예약 없음. 새 산출 = meta·점검 기록 `rule_detail`, 로그·점검 낱말 `SELF_NOT_MEDIUM`. 없어지는 산출 = `HOOKS_CHANGED`의 `job_label` 갈래.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 로그·점검 `SELF_NOT_MEDIUM` | 워커 시작(main 3988행~)·`run_probe`(사장 `-Probe`) | 사장실이 사장이 붙인 줄·`probe/LATEST.json` 읽음 | 그 실행 0 쓰기로 닫힘 → 사장에게 '보통 창에서 다시' | 사장실(판독) · 운영 실행은 워커 로그 → 요청 스레드가 `docs/claude/gemini-job-rules.md` `FAIL_SANDBOX`·라벨 줄(87행 근처) | **끊김** — job-rules에 `SELF_NOT_MEDIUM` 없음. 메울 변경: 병합 뒤 사장실이 한 줄 더함(문서) |
| meta·점검 `rule_detail` | 워커 `check_rule_files`(2155행~) | 사장실 판독(검수 문서) | 없음(진단 보조, 판정 불변) | 사장실 | 의도적 없음 아님 — 판정에 안 듦, 기록만(연결: 판독) |
| `HOOKS_CHANGED` `job_label` 갈래 삭제 | — | `check_hooks_after`(1990~1993행) | 작업 폴더 훅은 바이트·목록 대조만 | job-rules `STOP_HOOK` 줄(83행 근처) 그대로 | 연결 |

## Judge 확인 항목

1. diff가 허용 파일 3개뿐.
2. 작업 폴더 `.agents` 표시 걸기·확인이 모두 빠졌고, config 표시 확인·`check_low_labels`·관문 `low_labels`는 그대로.
3. `cfg.sec.set_label(`·`remove_label(`이 설정·되돌리기 길 밖에 0개, `cfg.sec.*` 반환을 버리는 줄 0.
4. `FakeSec` 기본이 보통 창(거부)이고 매 실행·점검 시험이 그 모드에서 통과. 고치기 전 코드에서 그 모드가 실패함을 보고가 적음.
5. 상속 Low `.agents`에서 I1 통과, 바이트·목록·링크는 여전히 막힘(갈래 낱말).
6. 자기 토큰 확인: 보통 아님·못 잼 → 0 쓰기로 닫힘(운영 걸쇠 없음, 점검 전부 FOLD), 설정·되돌리기는 예외.
7. `Popen` 2개, 상수 바이트 그대로, 지운 시험 0, skip 0, 새 실패 0. 점검 판정 PASS 불가 그대로.
8. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경)'. 보고 (a)~(e), 표지 문자열·키·사용자 이름·실제 경로 사용자 부분 없음.

```dev-run
{"task_id": "gemini-hk2a3", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 160, "builder_timeout_min": 80, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gemini-hk2a3-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "fix(gemini-hk2a3): drop per-run medium label on the job hooks place (needs write-owner), label calls only in admin setup, medium-window fake by default, self token check"}
```

조언 기록: 조언(Fable · high, 사장 12/3 20:59 KST 'Gemini 협업은 fable 조언') 1번, 2026-12-04 14:1x KST, 실측 실패 원인·고칠 길(A 관리자 설정이 WRITE_OWNER ACE 주기 / B 작업 폴더 보통 표시 빼기 / C 만들 때 표시)을 봄 — 8건 결론 바뀜 1 · 정정 1 · 미반영 1. 결론 바뀜: B 권고(사장 손 0, L7 원문으로 돌아감, 실측 ④로 작업 폴더 표시의 이득이 거의 없음). 정정: 시험이 못 잡은 이유(가짜 늘 성공·tempfile 권한). 반영: 진단 확인(PROTECTED_SACL 넣지 않음), 보통 창 기본 가짜·소스 계약·실측 ⑤, 실패 갈래 낱말·자기 토큰 확인. 미반영: C 변형(만들 때 표시) — B로 충분하고 실측이 없어 뺌. 원문 확인: 교차 검토 59행, 워커 1846~1850·1990~1995·2031~2032행. (작업자 약 155k 토큰·5분)
