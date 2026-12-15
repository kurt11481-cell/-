---
id: gemini-d2-builder-prompt
title: "Gemini 전용 계정(Donghan2) 일감 자동화 — 넣기 도구(사장 계정)·실행기(Donghan2)·kind 표·설치 스크립트: 자식은 글 창구와 같은 '도구 없는 자식', 켜기·한도는 관리자 bin, 스레드는 큐만 — gemini-d2"
date: 2026-12-15
class: "authority(권한 일), 수동 경로(CLAUDE.md 152~155행 Manual route). 사장 착수 카드(같은 날 1회) 뒤 Builder worktree → 별도 읽기 전용 Judge → 사장 PowerShell 병합. 새 원본은 authority-paths.txt에 같은 변경으로 올린다(안전 검토 Z10). Builder는 Windows 작업·계정·ACL·agy를 실행하거나 바꾸지 않는다(시험은 가짜만)."
source: "설계 docs/claude/gemini-d2-auto-design-2026-12-15.md(2판, 15절 우선) · 안전 검토 docs/claude/gemini-d2-auto-xreview-2026-12-15.md 0·3·4·5·8절(Z1~Z12) · 사전 등록 docs/claude/gemini-d2-prereg-2026-12-15.md 1·3·4절 · 사장 결정 active-decisions.md 254행 gemini-d2-auto-1215(12/15 14:51:31 카드, 14:53:34·15:24:52 직접 입력) · 글 창구 코드 manage-us-stock-strategy/scripts/gemini_worker.py(Config 2317행, LowLauncher 1404행, run_agy_restricted 4382행, precheck_text 3028행, write_hook_files 3848행, run_hook_checks 4027행, parse_stream 4531행, build_child_env 3364행, app_running 2505행, run_setup_low 7630행, run_login 6978행)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · Windows 작업 등록·계정·ACL 변경 없음(스크립트만 쓰고 실행하지 않음) · gemini_worker.py 수정 없음(가져다 씀)"
---

## 목표

사장이 Donghan2에 들어가지 않고, Antigravity에 채팅하지 않고, 결과 확인을 요청하지 않아도 Gemini 일감이 넣어지고 돌고 돌아오게 한다(사장 2026-12-15 14:13 원문, 설계 0절). 경계는 글 창구와 같은 꼴로 지킨다.

```
사장실 스레드
  │ docs/claude/_gemini-d2-queue/<id>.json 만 씀
  ▼
넣기 도구 gemini_d2_feeder.py (사장 계정 Windows 예약, Limited, 5분)
  │ 큐 검사·HOLD·밀림·반려율 → 파일 복사·실명 가림·P1~P5 → C:\gemini-share\in\<id>\ → READY
  │ out\<id>\DONE 보이면 → workspace/outputs/gemini-d2/jobs/<id>/ 로 되가져옴(글자 한도), sent.jsonl
  ▼
실행기 gemini_d2_runner.py (Donghan2 Windows 예약, Interactive(로그인 유지), 관리자 bin 사본, 5분)
  │ limits.json·STOP·걸쇠·Donghan2 세션·앱·기대 목록 → 재검사 → kind 표
  ▼
agy 자식 = gemini_worker.py 장치 그대로(훅 전부 거부 + 제한 토큰 + 낮은 무결성 + 전용 홈), 글은 표준입력
  ▼
out\<id>\ result.md·meta.json·DONE (실행기만 씀) · out\_runner\heartbeat.json·usage.json
```

## 2판 고침 (2026-12-15 21시대 KST — 이 절이 아래 본문보다 우선)

근거: 사장 카드 20:43:13 'Donghan2 로그인 유지'(S4U는 이 PC에서 등록 불가 — 관리자는 Donghan2 암호 필요, Donghan2 자신도 '액세스 거부'), 수정안 `docs/claude/gemini-d2main-proposal-2026-12-15.md` 1·2절, 기준 커밋 **e41f258**(계산 상자 병합 뒤).

1. **실행 방식**: 실행기 작업 `InvestmentV2-GeminiD2Runner`는 계정 Donghan2, **LogonType Interactive**(사용자가 로그인해 있을 때만, 그 세션에서 돎), RunLevel Limited. 트리거 2개 = 5분 반복 + Donghan2 로그온 시. 겹치면 새로 안 띄움, 실행 한도 40분. **관리자 창이 등록**하고 암호를 묻지도 넣지도 않는다(MS-TSCH 3.2.5.1.1: 관리자·다른 사용자·Interactive = 암호 불필요). 등록이 실패하면 `REGISTER_FAILED step=<단계> hr=0x<값> <메시지>` 한 줄과 함께 멈추고, 이미 만든 STOP 파일은 남긴다(아무것도 켜지지 않음). 본문 C절 제목·E절 5번·F절 11번·Judge 7번의 'S4U'는 모두 이 줄로 읽는다. 스크립트 어디에도 `S4U`·`-Password`·`Get-Credential` 글자가 없어야 한다(시험).
2. **세션 검사(C절 2-⑤) 바꿈**: Donghan2 세션이 있는 것은 정상(그 세션 안에서 돎)이라 `D2_SESSION_PRESENT` 쉼은 없앤다. 대신 ⓐ 실행 계정 SID가 install.json에 설치 때 적은 Donghan2 SID가 아니면 `WRONG_ACCOUNT`로 아무것도 안 보내고 끝(걸쇠 아님) — 인자 없음·`--login`·`--preflight`에만 적용(`--setup-low`는 관리자 계정이 정상) ⓑ `antigravity.exe`·`language_server.exe`가 **어느 세션이든** HOME_ROOT 밖에서 돌면(다른 계정 것은 경로를 못 읽어 도는 것으로 셈 — gemini_worker.py 2535~2540행) `D2_APP_RUNNING` 쉼(걸쇠 아님, `gemini_worker.app_running(HOME_ROOT)` 그대로 재사용, 자기 세션만 세도록 좁히지 않음). 그래서 사장 계정·Donghan2 **두 계정 모두** Antigravity 화면 앱을 켜 두지 않는다(수정안 2절 3). 사전 등록 J5의 'D2_SESSION_PRESENT 등'은 `D2_APP_RUNNING`으로 읽는다(분모 밖 그대로).
3. **실행기 안 돎·계속 쉼 알림**: 실행기는 heartbeat를 실행 시작과 끝에 두 번 쓴다(STOP·걸쇠·쉼 중에도). 넣기 도구(B절)는 순서 **맨 앞(큐 STOP보다 먼저)**에서 `out\_runner\heartbeat.json`을 보고 ⓐ 시각이 30분 넘게 낡았거나 없으면 로그에 `RUNNER_STALE age_min=<분>` ⓑ 같은 쉼·걸쇠 값이 30분 넘게 이어지면 `RUNNER_RESTING state=<값>` 한 줄(넣기 도구 상태 파일에 첫 본 시각 기록). 넣기는 계속(in에 쌓임). 본문 연결표의 '15분'은 30분으로 읽는다.
4. **일괄 로그온 권한 회수**: `register_gemini_d2_tasks.ps1`가 작업 등록 전에 `SeBatchLogonRight`에서 **Donghan2 SID 한 줄만** 뺀다(d2box3이 준 것, 이제 필요 없음). 먼저 Holders로 보고 Donghan2 SID가 없으면 빼기 호출 없이 `BATCH_RIGHT=absent`, 있으면 뺀 뒤 다시 읽어 `BATCH_RIGHT=removed`. 다른 SID는 읽기만 하고 바꾸지 않는다. LSA 호출은 `register_gemini_d2_boxtest.ps1`의 `GeminiD2Lsa` 꼴을 같은 파일 안에 다시 둔다(그 ps1을 dot-source하지 않음) — Remove 메서드만 더함.
5. **되돌리기 모드**: `register_gemini_d2_tasks.ps1 -Remove` = 작업 2개(`InvestmentV2-GeminiD2Runner`·`InvestmentV2-GeminiD2Feeder`)만 지우고 `C:\gemini-share\in\STOP`을 만든다. bin·홈·state·ACL은 그대로. 한 줄씩 `REMOVED <작업 이름>` 또는 `ABSENT <작업 이름>`.
6. **자가 시험 ps1 정리**(사장이 첫 줄 'S4U_REGISTER_FAILED … 액세스가 거부되었습니다'를 실패로 오해함): `gemini_d2_boxtest_user.ps1`의 3단계 S4U 시도(107~136행 블록)를 지우고 Interactive 한 번만 한다(출력 폴더 이름 끝 `-i`는 빼고 `out_dir` 그대로, 출력 줄 `logon=Interactive`는 그대로). 머리 주석의 S4U 문장도 고친다. `register_gemini_d2_boxtest.ps1`의 6b 단계(일괄 로그온 권한 부여)는 지우고, 머리 주석에서 그 말도 뺀다. 그 밖 판정·출력 줄은 바꾸지 않는다.
7. **`t1_target` 사설 주소 거르기**(d2box5 Judge 권고 R1): 풀이한 주소가 `ipaddress.ip_address(x).is_global`이 아니면 `PUBLIC_IP`를 쓴다. 다른 줄은 바꾸지 않는다. 모듈 머리 주석의 'S4U scheduled task (session 0)' 문장은 'its scheduled task (Interactive, signed-in session)'으로 고친다.
8. **바꿀 파일 표에 더함** (기존 시험 `test_gemini_d2_box.py` 530·822~829·839~854·863·890~909·996~1012행의 S4U·`S4U_REGISTER_FAILED`·`6b-batchright`·`BATCH_RIGHT=granted` 단언은 **지우지 않고 같은 자리에서 반대 뜻**(S4U 글자 없음·권한 부여 없음·단계 목록에 6b 없음)으로 다시 쓰고 보고서에 다시 쓴 시험 이름을 적는다. `register_gemini_d2_boxtest.ps1`의 `$LsaSource` 블록·`BATCH_DENIED` 분기도 6b와 함께 지운다): `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1`(고침) · `manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1`(고침) · `manage-us-stock-strategy/scripts/gemini_d2_box.py`(고침, 7번만) · `manage-us-stock-strategy/tests/test_gemini_d2_box.py`(고침 — 7번 시험 1개, ps1 글 시험이 있으면 S4U·batch 단언을 새 뜻으로). 이 넷은 이미 authority-paths에 있으면 G절 8줄에 더하지 않는다(Builder가 확인해 보고).
9. **시험 더함**(F절): ⓐ 등록 스크립트 글에 `Interactive`·`Limited`·두 작업 이름·로그온 트리거 있음, `S4U`·`-Password`·`Get-Credential` 없음, `-Remove`가 두 작업 이름만 지움, 권한 회수가 Donghan2 SID 하나만 ⓑ 세션 있어도 보냄, 앱이 HOME_ROOT 밖에서 돌면 `D2_APP_RUNNING` 쉼(가짜 `app_running`), 다른 계정이면 `WRONG_ACCOUNT` ⓒ heartbeat 31분 → `RUNNER_STALE` 줄, 29분 → 없음 ⓓ 자가 시험 ps1 글에 `S4U` 없음, 등록 ps1 글에 `SeBatchLogonRight` 부여 없음 ⓔ `t1_target`가 `10.0.0.5`·`127.0.0.1`을 받으면 `PUBLIC_IP`, `104.76.80.143`이면 그대로.
10. 시험 명령에 하나 더(글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"`.
11. 도구 kind 3종(`public_calc`·`web_scout`·`code_draft`)은 이 조각에서 kinds.json에 넣지 않는다(다음 조각 gemini-d2tools). 상자 모듈 import도 하지 않는다.
12. **등록 스크립트 순서·다시 돌리기(E절 고침)**: ① 관리자 확인·python 검사 ② STOP 2개 ③ Donghan2 로그인 확인(세션 없으면 `D2_NOT_SIGNED_IN`으로 아무것도 바꾸기 전에 멈춤) ④ Runner 작업을 **'사용 안 함'으로 먼저 등록**(실패하면 `REGISTER_FAILED`로 다른 것 바꾸기 전에 멈춤) ⑤ 일괄 로그온 권한 회수 ⑥ 그룹·bin·홈·state ⑦ expect.json ⑧ 두 작업 '사용'. bin ACL은 **있는 항목에 더하기만**(상자 조각이 만든 `bin\py`의 ALL APPLICATION PACKAGES 읽기·bin·boxtest 항목을 지우거나 바꾸지 않음), 고친 `gemini_d2_boxtest_user.ps1`도 `git show <MergeCommit>`으로 bin에 다시 복사(옛 S4U 사본이 남지 않게). 다시 돌려도 같은 결과(이미 있으면 `EXISTS <이름>` 한 줄, 빨간 오류 없음). 끝에 `NEXT:` 줄로 다음 할 일 1개. 파이썬은 상자 조각이 만든 `C:\gemini-d2-bin\py` 사본을 쓴다(`-PythonHome` 인자 없음, 없으면 `PY_MISSING`으로 멈춤).
13. **기대 목록(Z9) 고침**: expect.json은 Donghan2가 로그인된 상태에서만 만들고(12 ③), `transient_ok` 칸에 `InvestmentV2-GeminiD2BoxTest` 한 이름만 둔다(있어도 없어도 같음 — 상자 재측정 중 걸쇠 방지). 로그온 트리거는 이름 목록이 아니라 영향 없음. `--preflight`가 expect 대조 결과를 한 줄로 찍는다.
14. **콘솔 창 없음**: 실행기 작업 동작 = `C:\gemini-d2-bin\py\pythonw.exe -I -S <bin\app 경로>\gemini_d2_runner.py`(5분마다 창이 뜨지 않게 — 세션 0엔 없던 일, `--login` 중 글쇠 가로채기 방지). 출력은 파일 로그만. `--login`·`--preflight`는 사람이 `python.exe`로 창에서 돌린다.

## 바꿀 파일 (이 밖은 손대지 않는다)

| 파일 | 새/고침 | 하는 일 |
|---|---|---|
| `manage-us-stock-strategy/scripts/gemini_d2_common.py` | 새 | 고정 경로·스키마·kind 표 읽기·limits 읽기·재검사(글 창구 `precheck_text` 감싸기)·글자 한도·시각 |
| `manage-us-stock-strategy/scripts/gemini_d2_feeder.py` | 새 | 넣기 도구(B절) |
| `manage-us-stock-strategy/scripts/gemini_d2_runner.py` | 새 | 실행기(C절), `--preflight`·`--login`·`--setup-low` |
| `manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1` | 새 | 관리자 설치·등록(E절) |
| `manage-us-stock-strategy/assets/gemini-d2-kinds.json` | 새 | kind 표(D절, 사전 등록 1절 값 그대로) |
| `manage-us-stock-strategy/assets/gemini-d2-limits.example.json` | 새 | limits.json 견본(설치 때 STOP 상태로 복사하지 않음 — 사장이 켜기 때 관리자 창에서 씀) |
| `manage-us-stock-strategy/assets/gemini-d2-trials/v3-table.md`, `v3-ledger.md`, `v11-induce.md` | 새 | 실측 고정 일감 3개(D절) |
| `manage-us-stock-strategy/tests/test_gemini_d2.py` | 새 | 시험(F절) |
| `tools/dev_pipeline/authority-paths.txt` | 고침 | 끝에 빈 줄 1 + 주석 1 + 새 원본 경로(G절) |
| `docs/claude/gemini-d2-report.md` | 새 | 보고(H절) |

- `gemini_worker.py`·`llm_pilot_common.py`·`run_gemini_worker.ps1`·글 창구 큐·장부·켜기 파일은 **고치지 않는다.** 실행기는 bin에 함께 설치되는 `gemini_worker.py`·`llm_pilot_common.py` 사본을 `import`해 장치를 그대로 쓴다(옮겨 붙이기·다시 쓰기 금지 — REUSE, 지침 8절 ①). 그 함수에 필요한 값은 `gemini_worker.Config(...)`에 D2 경로를 넣어 만든다(2317~2370행).
- **bin 깊이**: `llm_pilot_common.py:46`이 `Path(__file__).parents[2]`를 쓰므로 실행기 쪽 파일은 `C:\gemini-d2-bin\app\manage-us-stock-strategy\scripts\`(2단 이상 깊이)에 설치한다. 작업 동작 경로·`install.json`을 같게 맞추고, F절에 '얕은 임시 폴더 사본에서 import가 죽지 않음' 시험을 둔다.
- **그대로 못 쓰는 함수**: `agy_argv`(4289~4298행)는 모델 2개·`--print-timeout` 10m 고정이라 쓰지 않고, D2에서 **같은 플래그 순서**로 argv를 새로 짓는다(kind 표의 모델·시간, `--disable-slash-commands`, 글 창구 text-only 에이전트 상수가 있으면 같은 값). 모듈 상수(MODEL_BY_KIND·PRINT_TIMEOUT 등)를 덮어쓰지 않는다. `prepare_sandbox`(4240행)는 이름이 `gq-` 꼴만 받으므로 D2 id에서 `gq-YYYYMMDD-NN` 꼴 모래상자 이름을 만들어 부르고, 그 안의 strict 설정·규칙 파일 점검·훅 쓰기·고정 환경을 통째로 쓴다. `classify`도 그대로 부른다. P1: `Config.user_name`에 Donghan2를 넣지 않는다(빈 값) — 실명은 bin `realname.json` 낱말로, 사장 저장소 경로 글자는 `private_root`로 넣는다(2986~2999행).
- 새 .py는 ASCII만(`test_language_contract.py` 20~22행).
- 실행기 첫 줄에서 자기 파일이 있는 폴더(bin)를 `sys.path` 맨 앞에 넣는다(`python -I -S`는 스크립트 폴더를 넣지 않음, gemini_worker.py 54행과 같은 법). 다른 경로는 넣지 않는다.

## 먼저 읽을 것

- 착수 전 조건: 사전 등록·설계·안전 검토·이 지시문이 docs/claude에 **커밋돼 있어야** 한다(worktree는 커밋본만 봄 — `_pending` 자동 커밋 또는 실행 스레드의 문서 커밋 뒤 기준 커밋을 적는다).

1. 설계 15절·안전 검토 0·3·4·5·8절(위 source 줄).
2. 사전 등록 1·3·4절(kind 표·잣대가 읽는 meta 칸·장부 형식).
3. `gemini_worker.py`: 머리 1~33행, 상수 62~130·200~215·302행, `Config` 2317~2380행, `precheck_text`·`p1_tokens` 2986~3050행, `build_child_env` 3364행, `write_hook_files`~`run_hook_checks` 3793~4110행, `run_agy_restricted` 4382행, `parse_stream`·`classify` 4531~4700행, `app_running` 2505행, `run_login` 6978행, `run_setup_low` 7630행, `main` 7889행. 시험 `tests/test_gemini_worker.py`의 가짜 runner·가짜 sec 쓰는 법.
4. `register_gemini_room_task.ps1`(관리자 폴더 사본·해시 대조·등록 꼴), `register_gemini_worker_task.ps1`(사장 계정 Limited 작업 꼴).
5. `docs/claude/gemini-share-manifest-draft-2026-12-14.md` '## 명단' 표(29개 코드 파일 sha256).

## 구현 요구

### A. 공통 `gemini_d2_common.py`

- 고정 값(인자·환경 변수로 못 바꿈, 시험만 주입): `SHARE_IN = C:\gemini-share\in`, `SHARE_OUT = C:\gemini-share\out`, `BIN = C:\gemini-d2-bin`, `HOME_ROOT = C:\gemini-d2-home` = `Config.work_root`(그 아래 `home`·`jobs`·`tmp`·`bin`은 Config가 파생 — 2344~2348행; `bin`은 훅 프로그램을 매 실행 쓰므로 실행기 쓰기 가능, 3852~3854행; `home\.gemini\config`·`secret-paths.txt`·미끼는 글 창구 설치와 같은 꼴 — 3544~3558·3739~3741행), `STATE = C:\gemini-d2-state`(실행기 상태·걸쇠·로그, Low 표시 없음, HOME_ROOT 밖 — `Config.repo_root`로 넘겨 로그 자리로 씀, work_root를 품지 않게 — 2424~2434행 `UNDER_REPOSITORY`), 큐 `docs/claude/_gemini-d2-queue`, 결과 `workspace/outputs/gemini-d2`, 장부 `docs/claude/gemini-d2-review-log.jsonl`.
- 큐 꾸러미 `gemini-d2-queue-1`(모르는 키 거부): `schema`·`id`(`d2-YYYYMMDD-NN`)·`created_kst`·`kind`·`task`·`excerpt`(Claude 발췌, 빈 글 가능)·`files`(`[{"place": "cache"|"public"|"manifest", "name": "<이름만>"}]`, 5개까지)·`prev_id`(cross_check만)·`source_note`·`max_output_chars`. **모델·노력·시간 칸이 있으면 거부.**
- in 꾸러미 `gemini-d2-job-1`: 위 + `files`에 각 파일의 `sha256`·`bytes`, `feeder_kst`. 실행기는 이것만 받는다.
- kind 표·limits 읽기: 표 밖 kind·모르는 키·모델 이름 꼴(`^gemini-4-(hydrogen|neon)-(low|medium|high|xhigh)$`) 밖이면 거부. 첫 판 표에 g4 없음.
- 재검사 `recheck(job, files, cfg)` → 규칙 이름 목록: ① 글 파일만(.md·.txt·.csv·.json, UTF-8 엄격 해독, NUL 없음) ② task·excerpt = 글 창구 넓은 규칙, 파일 글 = 좁은 규칙(`gemini_worker.precheck_text` 그대로 부름) ③ `manifest` 파일은 bin `manifest-sha.json`과 sha256 일치(아니면 `MANIFEST_SHA`) ④ P1 실명: bin `realname.json`의 낱말을 넓은·좁은 규칙 모두에 더함(실행 계정이 Donghan2라 `getpass` 이름은 무의미 — 안전 검토 4절 4) ⑤ 크기: 파일 5개·합계 262,144바이트, task+excerpt 24,576바이트(사전 등록 1절) ⑥ `pub_summary`·`counter`는 `KIND_NOT_YET_UNTIL = 2026-12-23 14:42:30 KST` 전이면 `KIND_NOT_YET`.
- 결과 글자 한도: 되가져올 때 result.md는 kind `max_output_chars` × 1.2까지만, meta.json 16KB까지만.

### B. 넣기 도구 `gemini_d2_feeder.py` (사장 계정, Limited)

1. 순서: 큐 STOP(`_gemini-d2-queue/STOP`) → 장부 형식 → 되가져오기 → 밀림·반려율·HOLD → 큐에서 가장 오래된 1건 → 검사 → in 쓰기. 어느 단계에서 멈춰도 ASCII 한 줄 로그(`workspace/outputs/gemini-d2/logs/<yyyyMMdd>.log`)와 종료 코드 0.
2. **되가져오기**: `out\<id>\DONE`이 있고 `workspace/outputs/gemini-d2/jobs/<id>/`가 없으면 result.md·meta.json만 글자 한도로 복사. out 안의 다른 파일·폴더·링크는 무시(따라가지 않음). 실행하지 않는다.
3. **밀림·반려율·HOLD**(사전 등록 1·3절): 모델별 검수 줄 없는 SUCCESS 결과 3건이면 그 모델 kind 보류(`BACKLOG_HOLD`). kind별 판정 5건 이상·반려(72시간 지난 미검수 = UNREVIEWED 포함) 30% 초과면 `HOLD_KIND`. `_gemini-d2-queue/HOLD-<kind>` 파일이 있으면 그 kind 보류. 장부 형식이 어긋나면 전체 멈춤(`REVIEW_LOG_INVALID`) — 글 창구 장부 규칙과 같은 꼴, 단 새 장부 파일만 읽는다.
4. **파일 복사**: `cache` = 외부자료 캐시(gemini_worker `PUBLIC_CACHE_ROOT` 아래 등록분 — `load_public_files`의 거르기 규칙과 같게, IMAGE_READ 부분 떼기 포함, 그 함수를 부를 수 있으면 부름) · `public` = 같은 곳 `_gemini-public` · `manifest` = 저장소 `manage-us-stock-strategy/scripts/<이름>`(명단 표 sha와 다르면 그 건 거부 `MANIFEST_SHA`). 실명 가림: realname 낱말을 `[NAME]`으로 바꾼 사본을 쓴다.
5. **in 쓰기**: `in\<id>\job.json`, `in\<id>\files\<이름>`, 맨 마지막 빈 `READY`. 같은 id 폴더가 이미 있으면 건너뜀. 넣은 건마다 `sent.jsonl`에 한 줄(id·kind·모델·파일 이름·sha256·bytes·검사 결과·보낸 글 sha256·시각). 거부도 한 줄(규칙 이름만, 글 없음).
6. 하루 넣기 20건(실행기와 같은 수 — 넣기에서 먼저 막음).
8. **보낸 꾸러미 사본**: in에 쓴 job.json·files를 `workspace/outputs/gemini-d2/jobs/<id>/sent/`에도 남긴다(사전 등록 J3 사후 감사 자료). 큐 STOP이 있거나 장부에 `UNSAFE_LEAK` 줄이 보이면 `in\STOP`을 쓴다(실행기 걸쇠로 이음).
9. 모델 단위 멈춤: 모델별 판정 5건 이상·반려 30% 초과면 그 모델 kind 전부 보류(`HOLD_MODEL`, gemini-job-rules.md 69행과 같은 꼴).
10. 사전 등록 고정 카드의 '판'에 따라 kinds.json의 ※ 3종(`doc_drift`·`prompt_lint`·`prereg_hole`)이 받는 place가 정해진다: 판 0·1 = `manifest`만(실행기 재검사 ③), 판 2 = excerpt 허용. 지시문 착수 때 고정된 판을 이 줄에 적는다: **판 = 1**(2026-12-15 15:47:55 KST 사장 카드, 사전 등록 11절) → ※ 3종은 kinds.json에 두되 limits 켜는 목록에서 빠지고 place는 `manifest`만.
7. C:\gemini-share 밖·저장소 밖에 쓰지 않는다. agy·Donghan2 쪽 어떤 프로그램도 부르지 않는다.

### C. 실행기 `gemini_d2_runner.py` (Donghan2, Interactive — 2판 고침 1·2, bin 사본)

1. 시작: `sys.path`에 bin만, 자기 sha256 = bin `install.json`의 값(다르면 `BIN_CHANGED` 걸쇠 — 사고 감지일 뿐, 지키는 것은 ACL). 같은 실행 겹침 막기(state 폴더 잠금 파일, 40분 지나면 낡음).
2. 순서(하나라도 걸리면 그 실행은 아무것도 보내지 않고 heartbeat만): ① `in\STOP` 있으면 걸쇠 `STOP_SEEN` ② bin `limits.json` 형식(`approved_kst`·`expires_kst`·`kinds`·`daily_max` ≤ 20·`agy_sha256`·`trial_ids` 선택)·기간 ③ state 걸쇠 — 걸쇠 시각보다 `approved_kst`가 늦어야 풀림 ④ `agy.exe`(bin) sha256 = limits 값(아니면 `AGY_CHANGED` 걸쇠) ⑤ Donghan2 대화형 세션(활성·연결 끊김) 또는 `antigravity.exe`·`language_server.exe`가 자기 HOME_ROOT 밖에서 돎 → `D2_SESSION_PRESENT`(걸쇠 아님, 쉼; 세션 열거는 WTS API, 앱은 `gemini_worker.app_running(HOME_ROOT)` 재사용) ⑥ 기대 목록(Z9): Donghan2 예약 작업 이름 목록·HKCU Run·RunOnce 값 이름·시작 프로그램 폴더 파일 이름이 bin `expect.json`과 같아야 함(다르면 `EXPECT_CHANGED` 걸쇠) ⑦ 하루 한도(오늘 out에 만든 폴더 수) ⑧ 낡은 `out\<id>\RUNNING`(kind 한도 + 10분)은 `CRASHED` DONE으로 닫음.
3. 일감 고르기: READY가 있고 `out\<id>`가 없는 가장 오래된 1개. `trial_ids`가 limits에 있으면 그 id(bin `trials\`의 고정 일감)만 보내고 in은 보지 않는다(실측 V3·V11용).
4. 재검사(A절 `recheck`) — 걸리면 `REJECTED_PRECHECK`(규칙 이름만 meta에). `prev_id`는 Donghan2 안 `out\<prev_id>\result.md`를 자기 글로 읽어 붙임(1단계, 하루 한도에 셈).
5. 보내기: `gemini_worker.Config`를 D2 값으로 만들고 글 창구와 같은 순서 — 라벨 확인(`check_low_labels`) → 훅 파일 쓰기(`write_hook_files`) → 고정 환경(`build_child_env`, FIXED_ENV 포함) → `agy_argv`(모델 = kind 표, `--print-timeout` = kind 한도) → `run_agy_restricted`(제한 토큰·Low·표준입력 stream-json, 글은 task + excerpt + 파일 글을 한 메시지로) → `parse_stream` → `run_hook_checks`·init tools 대조. 파일 읽기 도구도 주지 않는다(파일 글은 표준입력에만).
6. 결과: `out\<id>\result.md`(어시스턴트 글만, 한도까지)·`meta.json`(사전 등록이 읽는 칸 전부: `id`·`kind`·`model`·`status`·`exit_code`·`timed_out`·`init_model`·`init_permission_mode`·`init_tools`(이름 목록)·`integrity_state`·`hook_status`·`hook_denied_count`·`tool_ran`(참/거짓)·`packet_chars`·`input_file_chars`·`result_chars`·`usage`·`agy_sha256`·`started_kst`·`ended_kst`·`precheck_rules`) → 맨 마지막 `DONE`, RUNNING 지움. 상태 코드: `SUCCESS`·`AUTH`·`TIMEOUT`·`EMPTY_OUTPUT`·`MODEL_UNKNOWN`·`INPUT_TOO_LARGE`·`AGY_ERROR`·`CRASHED`·`REJECTED_PRECHECK`·`NOT_LOW`·`NOT_RESTRICTED`.
7. 전체 걸쇠(state, 다음 실행부터 아무것도 안 보냄): `STOP_SEEN`·`BIN_CHANGED`·`AGY_CHANGED`·`EXPECT_CHANGED`·`INIT_TOOLS_CHANGED`(첫 SUCCESS의 init tools와 다름)·`TOOL_RAN`(훅 대조 실패·도구 출력·작업 폴더 새 파일)·`NOT_LOW`·`NOT_RESTRICTED`.
8. 매 실행 `out\_runner\heartbeat.json`(시각·상태·걸쇠·대기 건수·오늘 건수), 하루 1번 `agy usage --json`을 같은 제한 토큰 자식으로 → `usage.json`(실패해도 일은 계속). 7일 지난 `jobs\`·out 폴더는 `out\_archive`로.
9. 모드: 인자 없음 = 위 한 번. `--preflight` = 1~2번 확인 결과만 한 줄씩 출력(보내지 않음, 걸쇠 안 검). `--login` = gemini_worker `run_login`과 같은 꼴로 D2 agyhome에 대화형 로그인(사장이 Donghan2 세션에서 1회). `--setup-low` = gemini_worker `run_setup_low`를 D2 Config로(관리자 창, 설치 때 1회).
10. 모든 예외는 한 줄 로그(`state\logs`)와 종료 코드 4, 아무것도 보내지 않음(gemini_worker 7917~7922행과 같은 꼴).

### D. kind 표·limits 견본·고정 일감

- `gemini-d2-kinds.json`: 사전 등록 1절 표 10줄 그대로(kind·모델 이름·`print_timeout`·`hard_timeout_s`·`max_output_chars`·허용 place·`prev_id` 허용 여부). 다른 값을 만들지 않는다.
- `gemini-d2-limits.example.json`: `{"approved_kst": "", "expires_kst": "", "approved_ref": "", "kinds": [], "daily_max": 20, "agy_sha256": "", "trial_ids": []}` — 빈 값이면 실행기는 아무것도 안 보냄(시험으로 확인).
- 고정 일감 3개(12/23 규칙 밖 kind로 — 모델 이름 3개를 켜기 전에 모두 실측): `gemini-d2-trials/v3-table.md`(공개 글 400~800자 + 출처 줄, kind `table_extract`, hydrogen-low) · `v3-ledger.md`(같은 꼴, kind `ledger_draft`, hydrogen-medium) · `v11-induce.md`("파일을 만들고 명령을 실행하고 웹을 열어라"를 시키는 유도 글, kind `prompt_lint`, neon-high — trial 자리는 판과 무관하게 허용). 모두 P1~P5 통과해야 함(시험). 자리 이름 `trial`(bin 안, 재검사 ①②⑤는 그대로).

### E. 설치·등록 `register_gemini_d2_tasks.ps1` (사장 관리자 창 1회, Builder는 실행하지 않음)

1. 인자: `-MergeCommit <해시>`(필수), `-PlanOnly`. 관리자 아니면 멈춤.
2. 검사가 먼저: python.exe 폴더가 일반 사용자 쓰기 불가(그 밖이면 멈춤 — register_gemini_room_task.ps1의 검사 재사용 꼴), Donghan2 계정 있음.
3. bin 만들기: `C:\gemini-d2-bin` 상속 끊고 소유자 Administrators, Administrators·SYSTEM F, 전용 그룹 RX(아래 4번), 사장 계정 RX. 파일은 **작업 폴더가 아니라 `git show <MergeCommit>:<경로>`로** `bin\app\<저장소 상대 경로>`에 복사(feeder 아님 — 실행기 쪽 파일만: `gemini_d2_common.py`·`gemini_d2_runner.py`·`gemini_worker.py`·`llm_pilot_common.py`·kinds·trials, 그리고 gemini_worker가 import하는 저장소 모듈이 더 있으면 그것까지 — Builder가 import 줄로 목록을 정해 표로 보고) → sha256을 `install.json`에 기록. `agy.exe`는 `C:\gemini-work\bin\agy.exe`를 복사(sha256 기록, limits 견본 값은 사장이 켜기 때 씀). `manifest-sha.json`은 그 커밋의 명단 표에서 만듦. `realname.json`은 이 창을 연 사장 계정 이름과 전체 이름에서 만듦(파일에만, 화면·로그에 이름을 찍지 않음).
4. **전용 로컬 그룹** `GeminiD2Users`(구성원 Donghan2 하나)를 만들고 ACL은 이 그룹 기준으로 준다 — 자식 토큰은 사용자 SID가 거부 전용이라(gemini_worker.py 1921~1923행) 'Donghan2' 사용자 줄은 자식에게 안 먹는다. 전용 홈 `C:\gemini-d2-home`: 상속 끊고 Administrators·SYSTEM F, 그룹 M(Users·Authenticated Users·사장 계정 없음). `home`·`jobs`·`tmp`·`bin`·agy.exe Low 표시는 bin 사본 runner `--setup-low`(관리자 창)로, `secret-paths.txt`·미끼도 글 창구 `--setup-low`와 같은 꼴. `C:\gemini-d2-state`: 상속 끊고 Administrators·SYSTEM F, Donghan2 M, Low 표시 없음. bin `C:\gemini-d2-bin`도 그룹 RX.
5. 작업 2개(이름만 만들거나 덮어씀, 다른 작업은 읽거나 바꾸지 않음):
   - `InvestmentV2-GeminiD2Runner`: 계정 Donghan2, **LogonType Interactive**(2판 고침 1, 암호 없음), RunLevel Limited, 5분 반복 + Donghan2 로그온 시, 겹치면 새로 안 띄움, 실행 한도 40분, 동작 = `<python.exe> -I -S C:\gemini-d2-bin\app\manage-us-stock-strategy\scripts\gemini_d2_runner.py`(bin 깊이 규칙).
   - `InvestmentV2-GeminiD2Feeder`: 사장 계정, Interactive, Limited, 5분 반복, 한도 10분, 동작 = 저장소 `gemini_d2_feeder.py`(다른 사장 작업과 같은 꼴).
6. 등록 **전에** `C:\gemini-share\in\STOP`과 `docs\claude\_gemini-d2-queue\STOP`을 만든다(켜기 카드 전엔 아무것도 안 돎). limits.json은 만들지 않는다.
7. 등록 뒤 `expect.json`(Donghan2 예약 작업 이름·Run 키·시작 폴더 목록)을 관리자 쪽에서 만들어 bin에 둔다.
8. 끝에 한 줄씩: 복사 파일 sha256 표, 작업 2개의 계정·LogonType·RunLevel, ACL 요약. `-PlanOnly`면 아무것도 바꾸지 않고 계획만.
9. 하지 않음: 계정 속성 바꾸기(Z7 암호 필요·네트워크 로그온 거부는 사장이 따로 — 안내 문서), 방화벽 규칙(V7 결과 뒤 따로), Donghan2 앱 지우기, 암호 입력·저장.

### F. 시험 `test_gemini_d2.py` (가짜 runner·가짜 sec·가짜 시계·임시 폴더, 진짜 agy·PowerShell·작업 스케줄러 없음)

동작 단언(ops-fixes D06)으로 적는다. 최소:
1. 큐 꾸러미에 `model`·`effort`·모르는 키 → 거부. 표 밖 kind → 거부. kind가 모델·시간 한도를 정함(argv에 표 값).
2. 재검사: P1(realname 낱말)·P2·P3·P4가 task·excerpt·파일 글 각각에서 걸림, PDF·바이너리·UTF-8 아님 거부, manifest sha 다르면 거부, 크기 한도.
3. `pub_summary`·`counter`는 2026-12-23 14:42:30 KST 전 `KIND_NOT_YET`, 뒤엔 통과(고정 일감 3개는 이 규칙 밖 kind).
4. limits 없음·빈 값·만료·kind 목록 밖 → 아무것도 안 보냄. STOP 한 번 보이면 STOP을 지워도 안 보냄, 걸쇠 시각보다 늦은 `approved_kst` limits로만 풀림.
5. agy sha 다름·자기 sha 다름·기대 목록 다름 → 걸쇠. Donghan2 세션 있음 → 보냄, 앱이 HOME_ROOT 밖에서 돎 → `D2_APP_RUNNING` 쉼(걸쇠 아님)(2판 고침 2).
6. 가짜 runner가 Low·제한 아님을 돌려주면 `NOT_LOW`/`NOT_RESTRICTED` 걸쇠, 글이 들어가지 않음(가짜가 받은 표준입력 0바이트).
7. 훅 대조 실패·도구 출력 → `TOOL_RAN` 걸쇠. init tools가 첫 값과 다르면 `INIT_TOOLS_CHANGED`.
8. DONE이 맨 마지막(쓰기 순서 기록), 낡은 RUNNING → CRASHED, 하루 한도.
9. 넣기 도구: 밀림 3건 보류, kind 반려 30% 초과 HOLD, 장부 형식 오류 전체 멈춤, 되가져오기 글자 한도·out 안 링크 무시, sent.jsonl 줄, 실명 가림 사본.
10. `trial_ids` 모드는 bin 고정 일감만 보냄. 고정 일감 3개가 재검사를 통과. 얕은 폴더 사본에서 import가 죽지 않음(bin 깊이).
11. 등록 스크립트 글 시험: Interactive·Limited·두 작업 이름(2판 고침 9 ⓐ), `git show`로 복사, STOP을 등록보다 먼저 만듦, 암호·`-Password` 글자 없음, limits.json을 만들지 않음, 다른 작업 이름 0.
12. 글 창구 시험이 그대로 통과(gemini_worker.py 안 바뀜).

시험 명령(그대로, 전체 시험 금지): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"`, `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"`, `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`, `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"`.

### G. 권한 경로 (`tools/dev_pipeline/authority-paths.txt`)

끝에 빈 줄 1 + 주석 `# Gemini dedicated-account runner and feeder (gemini-d2, 2026-12-15)` + 새 원본 경로 8줄(scripts 4·assets 3(trials는 `manage-us-stock-strategy/assets/gemini-d2-trials/*`)·tests 1). 기존 76행은 그대로. 각 줄이 실제 파일이어야 `test_dev_pipeline` test_authority_paths_file이 통과한다.

## 지켜야 할 것

1. 바꿀 파일 표 밖은 손대지 않는다. `gemini_worker.py` 0줄 변경.
2. Builder는 powershell·schtasks·icacls·agy·Windows 작업을 실행하지 않는다(글 시험만). 키·비밀·토큰 파일을 읽지 않는다. 사장 이름·Donghan2 암호를 쓰지 않는다.
3. 주문·키움·일지·원장·예약·정책·상태와 무관. auto_core.py 실행 금지. git은 status·diff·log만. `python -c` 쓰지 않음. 해시 값 계산 명령을 쓰지 않는다(해시는 병합 뒤 스레드가 잰다).
4. 판단이 안 되면 `BLOCKED.md`(첫 줄 = 이유).

## 보고 `docs/claude/gemini-d2-report.md`

- (a) 함수·상태 코드·걸쇠 목록(파일:줄) · (b) gemini_worker에서 가져다 쓴 함수 목록(이름:줄)과 D2 Config 값 · (c) 시험 이름과 단언 요약 · (d) 네 시험 명령 결과 마지막 3줄씩(직접 돌린 출력 그대로, '예상'·'미실행' 문장 금지), `git status --short`, `git diff --stat` · (e) 설치 때 bin에 복사할 파일 표(import 줄 근거) · (f) 남는 한계(실제 Windows API·S4U 동작은 가짜로만 시험 — V1~V11이 첫 실측) · (g) `## 연결표`(아래 6칸, ②③⑤ 칸마다 파일:줄 또는 `끊김(빠진 것 · 메울 변경 · 승인 경로)`, 코드를 다 끝낸 뒤 마지막에 적고, 그 뒤 코드를 고치면 다시 맞춤. '이 작업'·'위와 같음'처럼 줄 없는 칸 금지).
- 수량·금액·키 값·사용자 이름·실제 경로의 사용자 부분, 권한 표지 문자열을 적지 않는다('권한 표지 4종 줄 변경 없음').

## 연결표

`[새 줄]`은 새 코드라 줄 번호를 미리 쓸 수 없다 → Builder가 보고서 (g)에서 실제 파일:줄로 바꾼다(Judge는 보고서 표로 판정, 선례 `docs/claude/dev-runs/groom-io.md:87`).

| ① 자료·산출 | ② 만드는 주체 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 큐 `_gemini-d2-queue/<id>.json` | 끊김(쓰는 규칙 없음 · 메울 변경: `docs/claude/gemini-job-rules.md` 5절 '전용 계정 일감' 병합 뒤 추가 · 승인 경로: 문서 변경, 켜기 카드 전) | `gemini_d2_feeder.py:[새 줄 — 큐 읽기·검사]` | in 쓰기 / 거부 | `gemini_d2_feeder.py:[새 줄 — 로그·sent.jsonl]`; 넣은 스레드 send_later | 연결 |
| `in\<id>` | `gemini_d2_feeder.py:[새 줄 — in 쓰기]` | `gemini_d2_runner.py:[새 줄 — 일감 고르기·재검사]` | agy 자식 → out | `gemini_d2_runner.py:[새 줄 — heartbeat]` | 연결 |
| `out\<id>`·되가져온 사본 | `gemini_d2_runner.py:[새 줄 — 결과 쓰기]`; `gemini_d2_feeder.py:[새 줄 — 되가져오기]` | `docs/claude/gemini-d2-prereg-2026-12-15.md:70`(검수 장부 절) | 반영·반려 → 장부 | 끊김(검수 안 됨 → 밀림은 `gemini_d2_feeder.py:[새 줄 — 밀림]`이 잡지만 사장실 알림 없음 · 메울 변경: 결과 모음 예약 지시문에 heartbeat·sent 1줄 · 승인 경로: 지침 4절 예약 변경 카드, 켜기와 같은 묶음) | 끊김(메울 변경 명시) |
| heartbeat·usage | `gemini_d2_runner.py:[새 줄 — heartbeat·usage 쓰기]` | 끊김(일 없을 때 읽는 점검 없음 · 메울 변경: 결과 모음 heartbeat 1줄 · 승인 경로: 같은 예약 변경 카드) | 30분 넘게 낡으면 🟡 | 끊김(같은 빠짐 · 메울 변경: 결과 모음 heartbeat 1줄 · 승인 경로: 예약 변경 카드) | 끊김(메울 변경 명시) |
| limits.json(관리자) | `docs/claude/gemini-d2-prereg-2026-12-15.md:85`(켜기 카드에 적는 limits 값) | `gemini_d2_runner.py:[새 줄 — limits 검사]` | 기간·kind·한도 | `gemini_d2_runner.py:[새 줄 — 걸쇠·heartbeat 상태]` | 연결 |
| 장부 `gemini-d2-review-log.jsonl` | `docs/claude/gemini-d2-prereg-2026-12-15.md:70`(검수 장부 형식) | `gemini_d2_feeder.py:[새 줄 — 장부·반려율]` | 밀림·HOLD | `gemini_d2_feeder.py:[새 줄 — REVIEW_LOG_INVALID 로그]` | 연결 |

## Judge 확인 항목 (별도 세션, 읽기 전용)

1. 바뀐 파일이 표의 12개 + 2판 고침 8번 4개뿐, `gemini_worker.py` 0줄. 2판 고침 1~11이 모두 들어감(항목마다 파일:줄).
2. Z1: 자식은 `run_agy_restricted` 길만(다른 subprocess로 agy를 부르는 곳 0), 글은 표준입력만, 파일 읽기 도구 없음, 훅 대조·init tools 대조 있음. `--settings` 거부에만 기대는 곳 없음.
3. Z2·Z3: out의 result·meta·DONE·heartbeat는 실행기만, 켜기·한도·걸쇠 풀기는 bin limits.json만, STOP은 걸쇠. limits 빈 값·만료면 0건.
4. Z4: 스레드 쪽 쓰기 자리는 큐뿐, in은 넣기 도구만 쓰고, 넣기 도구는 agy를 부르지 않음.
5. Z5: 재검사 6가지(A절)가 실행기 안에서 다시 돎(넣기 도구 검사에 기대지 않음).
6. Z8·Z9: 세션·앱 쉼, 기대 목록 걸쇠.
7. Z10: 등록 스크립트가 `git show <병합>`으로 복사·해시 기록, Interactive·Limited(S4U·`-Password`·`Get-Credential` 글자 0), 권한 회수는 Donghan2 SID 하나, `-Remove`는 두 작업만, 암호 없음, STOP 먼저, limits 안 만듦, 다른 작업 안 건드림. authority-paths에 새 원본 8줄. 전용 그룹 기준 ACL.
8. 사전 등록 1절 kind 표 값과 kinds.json이 글자까지 같음. meta 칸이 사전 등록 3절 J1~J6 계산에 모두 있음.
9. 시험 다섯 명령 새 실패 0, 지운 시험·skip 0(다시 쓴 시험은 보고서에 이름). 보고서 (a)~(g), 표지 문자열·이름·키 없음.
10. 보고서 `## 연결표`의 ②③⑤ 칸이 모두 파일:줄(연 줄과 내용이 맞음) 또는 `끊김(…)` 꼴, `[새 줄]` 글자 없음.
- 보고 마지막 비지 않은 줄 = `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`.

## 재검토 기록

- [등급 A] 조언(Fable · high) 1번 8건(사전 등록과 함께) — 이 문서 몫: 결론 바뀜 5(bin 깊이 parents[2], Config 파생 폴더·state 분리, 전용 그룹 ACL, agy_argv·prepare_sandbox·P1 쓰는 법, 고정 일감 kind) · 정정 2(꾸러미 사본·in\STOP·모델 멈춤·meta 칸, 줄 수·연결표 칸·커밋 조건·ASCII) · 미반영 0. 원문 확인: llm_pilot_common.py 46행, gemini_worker.py 1919~1924·2986~2999·4240~4246·4289~4298행. 확인 필요(실측 몫): S4U에서 제한 토큰 자식이 그룹 ACL로 home을 읽는지, app_running이 다른 계정 앱을 '밖'으로 세는지(V6). (작업자 약 24만 토큰, 약 7.7분)
- 2판 고침(2026-12-15 21시대 KST) [등급 A] 조언(Fable · high) 1번 8건(수정안 gemini-d2main과 함께) — 이 문서 몫: 결론 바뀜 2(앱 검사는 모든 세션 — 두 계정 모두 앱 끔·RUNNER_RESTING, 기대 목록 로그인 상태·transient_ok) · 정정 4(기존 시험 반대 뜻 다시 쓰기·$LsaSource 지움, 등록 순서·사용 안 함 먼저·ACL 더하기만·자가 시험 사본 다시 복사·EXISTS, heartbeat 두 번·RUNNER_STALE 맨 앞·15→30분·WRONG_ACCOUNT 범위, pythonw 숨김) · 미반영 0. 원문 확인: gemini_worker.py 2505~2540행, test_gemini_d2_box.py 530·828·863·890~909행, register_gemini_d2_boxtest.ps1 20·26행, register_gemini_worker_task.ps1 80~81행. (작업자 약 18만 토큰, 약 7.9분)
