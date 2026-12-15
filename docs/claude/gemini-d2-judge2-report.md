---
id: gemini-d2-judge2-report
title: "gemini-d2 (Donghan2 일감 자동 실행 본 조각) 2차 독립 Judge 보고"
date: 2026-12-15
class: "수동 경로 Judge 2차, 읽기 전용(시험 실행만). Builder·1차 Judge와 다른 세션"
base: "e41f2587d4b1999312bc11f89cd7855415444b6b (worktree-gemini-d2, 작업 트리 변경, 커밋 전)"
source: "docs/claude/gemini-d2-judge-prompt.md, docs/claude/gemini-d2-builder-prompt.md('## 2판 고침' 우선, 'Judge 확인 항목' 1~10), docs/claude/gemini-d2main-proposal-2026-12-15.md, docs/claude/gemini-d2-prereg-2026-12-15.md 1·3·4절(본 저장소에서 읽기만) · 1차 Judge 보고 docs/claude/gemini-d2-judge-report.md · Builder 보고 docs/claude/gemini-d2-report.md '## 고침 차례 1'(worktree)"
---

# gemini-d2 2차 독립 Judge 보고

결론: **PASS.** 1차 FAIL(훅 기록 대조 실패와 strict가 아닌 권한 모드가 SUCCESS 쪽에서만 `TOOL_RAN` 걸쇠)은 실행 상태와 상관없이 걸쇠가 걸리도록 고쳐졌다. 이 경로는 시험 3개(실패 길 2개 + 대조군 1개)가 덮는다. 고침 차례 1에서 더한 고침 4개(RELOGON_NEEDED 줄, 엄격 UTF-8 명단 읽기와 MANIFEST_ROWS 멈춤, 걸쇠 한 줄 합치기, 예외 때 heartbeat ERROR)는 어느 걸쇠·멈춤·검사도 약하게 하지 않았다. 항목 1~16은 모두 PASS다. 다섯 시험 명령은 실패 0·skip 0이다. 새 위험 6건과 1차에서 남은 권고 6건은 4절에 권고로 적었다.

이 세션이 한 일: 아래 문서·코드를 처음부터 다시 읽고, 지정된 시험 다섯 명령을 worktree 루트에서 글자 그대로 실행하고, 이 파일 하나를 썼다. 다른 파일 수정, 커밋, ps1·스케줄러·icacls·LSA·agy 실행, `python -c`, 키움·주문 도구, 비밀·토큰 파일 읽기는 하지 않았다.

경로 줄임: `scripts/` = `manage-us-stock-strategy/scripts/`, `tests/` = `manage-us-stock-strategy/tests/`, `runner` = `scripts/gemini_d2_runner.py`, `feeder` = `scripts/gemini_d2_feeder.py`, `common` = `scripts/gemini_d2_common.py`, `register` = `scripts/register_gemini_d2_tasks.ps1`, `gw` = `scripts/gemini_worker.py`(바뀌지 않은 기준 파일), `t_d2` = `tests/test_gemini_d2.py`.

## 1. 항목별 판정

| # | 확인 항목 | 판정 | 근거(파일:행) |
|---|---|---|---|
| 1 | 바뀐 파일 = 표 12개 + 2판 8번 4개, `gemini_worker.py` 0줄, 2판 고침 1~11 반영 | PASS | `git status --short -uall`: M 5(`gemini_d2_box.py`·`gemini_d2_boxtest_user.ps1`·`register_gemini_d2_boxtest.ps1`·`test_gemini_d2_box.py`·`authority-paths.txt`) + 새 11(보고서, kinds.json, limits.example.json, trials 3, common·feeder·runner·register·t_d2) = 16. 그 밖의 새 파일은 Judge 보고서(1차, 이 파일)뿐이다. `git diff --stat e41f258 -- gw llm_pilot_common.py run_gemini_worker.ps1` 출력 없음. `--ignore-cr-at-eol` 유무 stat 같음(5 files, +89 −248). 2판 고침별 위치: 1 = register 310~327 · 2 = runner 242~257·324, main 760~763 · 3 = runner 663·677, feeder 77~95·349 · 4 = register 329~338 · 5 = register 259~271 · 6 = boxtest_user 94·98·100·107, register_gemini_d2_boxtest.ps1 머리 6~8(6b·`$LsaSource`·`BATCH_DENIED` 없음) · 7 = box 12·34·845 · 8 = test_gemini_d2_box.py 같은 자리 반대 뜻 8개 + T47 · 9 = t_d2 F5 408·423, F9 793, F11 866~948 · 10 = 2절 · 11 = kinds.json 10종에 도구 kind 없음(t_d2 230~232), d2 .py에 box import 없음(t_d2 953~958) · 12 = register 253~465 순서 · 13 = register 427~438, runner 737 · 14 = register 315 |
| 2 | Z1: 자식은 `run_agy_restricted` 길만, 글은 표준입력만, 파일 읽기 도구 없음, 훅 대조·init tools 대조 있음, `--settings` 거부에만 기대지 않음 | **PASS(1차 FAIL 고침 확인)** | 자식 = `gw.run_child`(runner 559, 사용량 616) → production Config에 `agy_runner` 없음(runner 86~94) → gw 4345 `(cfg.agy_runner or run_agy_restricted)`. 표준입력 `gw.stdin_payload`(runner 553), `--agent gw.TEXT_AGENT`(runner 459, gw 144 = "text-only"), argv에 `--settings` 없음(455~459). 훅 대조 `gw.run_hook_checks`(563), init tools 대조(565~569). **고침**: runner 574~582에서 `gw.meta_hook_latch`(gw 2938~2950: hooks_after_ok False · HOOK_LATCH_CODES(gw 338) · HOOK_NOT_LOADED이면서 흔적 1 이상)와 strict가 아닌 권한 모드(gw 102, 2928~2930과 같은 뜻)를 상태 판정과 따로 보고 `TOOL_RAN` 걸쇠. 자세한 내용 2절 |
| 3 | Z2·Z3: out의 result·meta·DONE·heartbeat는 실행기만 씀. 켜기·한도·걸쇠 풀기는 bin limits.json만. STOP은 걸쇠. limits가 빈 값·만료면 0건 | PASS | out 쓰기는 runner `finish` 345~353(result→meta→DONE→RUNNING 지움), heartbeat 215~221, usage 624. feeder는 out을 읽고 가져오기만 함(116~143). out ACL은 그룹 M·사장 RX(register 420). limits 검사는 common 288~325(approved_ref 필수, 별표 kind 거부). 걸쇠 풀림은 runner 199~206(걸쇠 시각보다 늦은 approved). bin은 관리자만 씀(register_gemini_d2_boxtest.ps1 118 + register 356 더하기만). STOP은 gates 312~313. 빈 견본·만료·목록 밖 → 0건(t_d2 327·342·349) |
| 4 | Z4: 스레드 쪽 쓰기 자리는 큐뿐, in은 넣기 도구만 씀, 넣기 도구는 agy를 부르지 않음 | PASS | in 쓰기는 feeder `feed_one` 422~426(READY 마지막). feeder에 subprocess·run_child 없음(t_d2 960~967). in ACL은 사장 M·그룹 RX(register 418). 사장 계정의 다른 프로그램이 in에 직접 쓰는 우회는 사전 등록 6절 2가 남는 위험으로 이미 적었다(실행기 재검사만 남음) |
| 5 | Z5: 재검사 6가지가 실행기 안에서 다시 돎 | PASS | runner 529 `dc.recheck` → common 462~506(글 파일만·엄격 UTF-8·NUL 없음, `gw.precheck_text` 넓게/좁게, MANIFEST_SHA는 bin manifest-sha.json, P1 실명 낱말 넓게/좁게, 크기 5개·262,144·24,576, KIND_NOT_YET). 형식은 `check_packet` 338~418, 파일 sha는 runner 401~418 |
| 6 | Z8·Z9: 세션·앱 쉼, 기대 목록 걸쇠 | PASS | `check_account` 242~251(WRONG_ACCOUNT 쉼), `check_app` 254~257(`gw.check_app` → `app_running(work_root)`, False가 아니면 쉼), `compare_expect` 260~275, gates 327~330(EXPECT_CHANGED 걸쇠, transient_ok는 tasks에만) |
| 7 | Z10: `git show <병합>` 복사·해시, Interactive·Limited, 금지 글자 0, 권한 회수는 SID 하나, `-Remove`는 두 작업만, 암호 없음, STOP 먼저, limits 안 만듦, 다른 작업 안 건드림, authority-paths 8줄, 전용 그룹 ACL | PASS | `Copy-FromMerge` 204~215(git show 바이트 + rev-parse·hash-object 대조), 359~365. Principal은 320·449(Interactive·Limited 2번). `S4U`·`-Password`·`Get-Credential` grep 0(d2 스크립트·자가 시험 ps1 둘 전체). LSA는 332~338(Holders에 그 SID가 있을 때만 Remove 1번, 다시 읽어 확인), 클래스에 Grant 없음(68~179). `-Remove` 259~271. STOP 296~299(등록 310보다 앞). limits.json 쓰는 줄 없음(459). 작업 이름은 22~24와 transient 58뿐. authority-paths.txt 84(주석) + 85~92(8줄). 그룹 ACL은 404·418·420 |
| 8 | kinds.json = 사전 등록 1절 표(글자까지), meta가 J1~J6 칸을 모두 가짐 | PASS | 사전 등록 27~38행 10종과 kinds.json 6~15행의 등급·모델·분·출력 글자·자리·prev_id 일치(시험 t_d2 209~232가 같은 값을 단언). hard_timeout_s(한도 + 300초)는 사전 등록 표에 없는 칸(1차 해석 ② 받아들임 그대로). meta 칸은 runner base_meta 356~363 + 583~590(status·kind·model·packet_chars·input_file_chars·result_chars·ended_kst·tool_ran·hook_denied_count/names·worker_status·init_* 등). J3 사본은 feeder 422~425 `jobs/<id>/sent` |
| 9 | 시험 새 실패 0, 지운 시험·skip 0, 다시 쓴 시험 이름이 보고서에, 보고서 (a)~(g), 표지 문자열·이름·키 없음 | PASS | 2절. test_gemini_d2_box.py 기준 대비 지운 클래스·함수 0(이름 비교), 더함은 T47 2개. 다시 쓴 8개의 이름은 Builder 보고 47행. 조건부 skipTest(box 285)는 기준에도 있으며 이번 실행에서 skip 0. t_d2는 54 → 61개. Builder 보고 (a)~(g)와 '고침 차례 1' 절이 있고, 권한 표지 문자열·키·사장 이름 grep 0(권고 N6 참고) |
| 10 | 연결표 ②③⑤ = 파일:줄(내용 맞음) 또는 `끊김(…)`, `[새 줄]` 없음 | PASS | 고침 차례 1 판의 줄로 다시 열어 봄: feeder 77·116·146·189·223·247·318·363·393·411·426, runner 215·314·345·385·529·624·677, 사전 등록 70·85 — 모두 칸 내용과 맞음. `[새 줄` grep 0 |
| 11 | 2판 1: 금지 글자 0, 실행기 Interactive·Limited·트리거 2개, 등록 실패는 `REGISTER_FAILED step=` 한 줄로 멈추고 limits 안 만듦 | PASS | 트리거 316(5분 반복)·317(`-AtLogOn -User`), 318~319(IgnoreNew·40분·`-Disable`), 320 Principal, 323~326 `REGISTER_FAILED step=… hr=0x…` 뒤 `exit 1`(STOP 파일은 남음, 296~299) |
| 12 | 2판 2: `D2_SESSION_PRESENT` 없음, `WRONG_ACCOUNT`·`D2_APP_RUNNING`은 걸쇠가 아닌 쉼, `app_running(HOME_ROOT)` 재사용 | PASS | d2 .py·ps1에서 `D2_SESSION_PRESENT`·`WTS` grep 0. LATCH_REASONS(runner 41~42)에 두 값 없음. gates 324~326은 쉼 반환만. `gw.check_app`(gw 2548~2555)는 `app_running(cfg.work_root)`, work_root = HOME_ROOT(runner 87). 시험 t_d2 408(세션 있으면 보냄, 앱 True·None은 쉼·걸쇠 0)·423 |
| 13 | 2판 4·5·6: 회수는 SID 하나·다른 SID 쓰기 0, `-Remove`는 두 이름 + in\STOP, 자가 시험 ps1 S4U 블록 없음·출력 줄 그대로, 등록 ps1 6b 없음 | PASS | register 332~338, 259~271(269 in\STOP). boxtest_user 94·98·100·107(Interactive 1번, `$outDir` 그대로 97), 출력 `logon=` 111·`verdict=` 112·`ACCOUNT_BOUNDARY` 133~135는 기준 156·157·178~180과 같은 글자. register_gemini_d2_boxtest.ps1에서 `SeBatchLogonRight`·`$LsaSource`·`BATCH` grep 0 |
| 14 | 2판 7: `t1_target`의 변경은 `is_global` 거르기 하나 | PASS | `git diff e41f258 -- scripts/gemini_d2_box.py` = 머리 주석 12행, `import ipaddress` 34행, `t1_target` 문서 줄과 843~848(`is_global`이 아니거나 ValueError면 PUBLIC_IP). 판정 규칙·탐침 목록·상자 성질 줄 변경 0 |
| 15 | 다섯 명령 직접 실행, 각각 OK·건너뛰기 아님 | PASS | 2절 |
| 16 | 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀 경로를 여는 코드 0(미끼 설정만), agy는 `run_agy_restricted` 밖에서 부르지 않음 | PASS | runner·feeder·common·register에서 `kiwoom`·`portfolio_state`·`decision_journal`·`alert_policy`·`workspace/policies`·`.env`·`credential` grep 0. runner의 subprocess는 `_hidden_run` 102~109(whoami·작업 목록 조회)뿐. agy는 run_child 2곳(559·616)뿐이고, `--login`(gw.run_login)도 LowLauncher 제한 토큰을 쓴다. secret-paths.txt는 목록 쓰기만(register 407) |
| 17 | 새 위험은 권고로 | — | 4절 |

## 2. 1차 FAIL 고침 확인과 시험 다섯 명령

### 2-1. 고친 자리와 모든 길

runner 573~582: `map_status`(482~503)로 상태를 정한 뒤, 상태와 상관없이 ⓐ `gw.meta_hook_latch({"hooks", "hooks_after_ok"})` ⓑ `parsed["permission_mode"]`가 문자열이고 `"strict"`가 아님 ⓒ 작업 폴더 새 파일 ⓓ `TOOL_OUTPUT` 중 하나면 `status, latch = "TOOL_RAN", "TOOL_RAN"`이 된다. 걸쇠는 600~601에서 `add_latch`로 쓰이고, 다음 실행은 gates 318~320에서 `LATCHED`로 멈춘다.

| 실행 끝 상태(gw.classify) | 고침 전 | 고침 뒤 | 글 창구(gw 2913~2950)와 견줌 |
|---|---|---|---|
| START_FAILED | 걸쇠 없음 | 걸쇠 없음. 훅 기록이 NOT_STARTED, hooks_after_ok None, 권한 모드 None이라 셋 다 거짓 | 같음(자식이 안 떴음) |
| NOT_LOW·NOT_RESTRICTED | 자기 걸쇠 | 자기 걸쇠 그대로(580에서 덮지 않음) | 같음(LOW_STOP) |
| TIMEOUT·AUTH·BAD_OUTPUT·NO_RESULT·EXIT_NONZERO·INTEGRITY_UNKNOWN·RESULT_NOT_SUCCESS·MULTI_TURN | 걸쇠 없음(1차 FAIL) | ⓐ·ⓑ·ⓒ·ⓓ 중 하나면 `TOOL_RAN` | 같음(상태 무관) |
| SUCCESS 길의 훅·권한 코드 | TOOL_RAN_CODES(46~48) → TOOL_RAN | 그대로 | 같거나 더 엄격(SETTINGS_CHANGED도 걸쇠) |

시험: t_d2 532(훅 줄 모자람 `tool_blocked2`+`pre_skip=1`, 종료 코드 1과 시간 초과 두 갈래), 540(권한 모드 `default`, 같은 두 갈래), 548(strict·훅 깨끗한 종료 코드 1 = 걸쇠 없음, 대조군). 공통 단언 520~530: `worker_status`가 EXIT_NONZERO/TIMEOUT으로 실패 길을 지났음, status·걸쇠 `TOOL_RAN`, 다음 일감에 가짜 agy 호출 0(표준입력 0바이트), out 폴더 없음. 고침 조건이 없으면 `map_status`가 (AGY_ERROR 또는 TIMEOUT, None)을 돌려 걸쇠가 없으므로 523·529 단언이 깨진다(코드를 읽어 확인. 이 세션은 코드를 바꿔 돌려 보지 않았다 — Builder 보고 171행의 '되돌림 시험'과 같은 결론).

### 2-2. 시험 다섯 명령 (worktree 루트에서 글자 그대로 직접 실행, 2026-12-15 KST 22:30~22:46, 모두 종료 코드 0)

| 명령 `python -m unittest discover -s manage-us-stock-strategy/tests -p …` | 마지막 줄 |
|---|---|
| `"test_gemini_d2.py"` | `Ran 61 tests in 25.446s` · `OK` |
| `"test_gemini_d2_box*"` | `Ran 71 tests in 4.729s` · `OK` |
| `"test_gemini_worker.py"` | `Ran 631 tests in 727.799s` · `OK`(중간의 argparse 오류 줄 2개와 끝의 `gemini-probe …` 줄은 시험이 일부러 내는 출력) |
| `"test_dev_pipeline.py"` | `Ran 174 tests in 212.205s` · `OK`(중간의 `FileNotFoundError … checks-1.json` traceback은 없는 파일 길을 시험하는 출력이며 실패 아님) |
| `"test_language_contract.py"` | `Ran 2 tests in 0.076s` · `OK` |

다섯 모두 실패 0, `skipped` 0.

## 3. 고침 차례 1에서 더한 고침 — 약해짐 점검

| 고침 | 자리 | 약해졌나 | 이유 |
|---|---|---|---|
| R4 걸쇠를 reason마다 한 줄로 합침 | runner 176~196 | 아니오 | 풀림 규칙(199~206)은 `latched_kst` = 마지막 발생 시각을 읽는다. 예전에 줄을 덧붙이던 방식에서도 마지막 줄이 같은 조건을 만들었으므로 풀림 조건이 같다. 줄 수는 reason 수(8 + LATCH_FILE_BAD) 이하라 64KB 읽기 한도에 닿지 않아, 앞선 TOOL_RAN이 사라지던 길이 닫혔다. 못 읽던 파일은 이제 LATCH_FILE_BAD 줄을 지금 시각으로 남긴다. 고침 전에는 다음 쓰기 때 그 줄이 빠졌으므로 더 엄격해졌다. 시험 t_d2 375(TOOL_RAN 1 + STOP_SEEN 1000번 → 2줄·2KB 미만, 첫 시각과 마지막 시각 사이의 승인으로는 안 풀림) |
| R5 예외 때 heartbeat ERROR | runner 668~677 | 아니오 | 상태 초깃값만 ERROR이고, 정상 끝은 본문 값을 쓴다. 잠금 해제(673)와 종료 코드 4(main 766~771)는 그대로다. ERROR는 feeder REST_OK(32) 밖이라 30분 뒤 `RUNNER_RESTING state=ERROR`가 된다. 시험 t_d2 608 |
| R1 RELOGON_NEEDED·NEXT | register 12~13, 345~351, 460~465 | 아니오 | 출력 줄만 바꿨다. 단계 순서·ACL·작업 설정은 그대로다. 시험 t_d2 917 |
| R3 엄격 UTF-8·MANIFEST_ROWS | register 44, 368~387 | 아니오(더 엄격) | 잘못된 바이트는 예외, 29행이 아니면 manifest-sha.json을 쓰기 전에 멈춘다. 그때 실행기 작업은 4단계의 '사용 안 함' 그대로다(319, 사용은 452). Python 쪽 명단 읽기(feeder 296·437, `read_text(encoding="utf-8")` = 엄격)와 일감 파일 읽기(common 434, `errors="strict"`)는 이미 엄격해 두 쪽이 같은 뜻이 됐다. 시험 t_d2 931(실제 명단 문서가 29행으로 파싱됨) |

## 4. 권고 (위반 아님)

### 4-1. 새 위험 (2차)

| # | 무게 | 위험 | 권하는 손질 |
|---|---|---|---|
| N1 | 중간 | `process()`가 out 쓰기(`finish` 598)와 로그(599)를 **먼저** 하고 걸쇠(`add_latch` 600~601)를 나중에 쓴다. out 쓰기가 OSError로 실패하면(예: 디스크 가득 — 도구가 실제로 돌았다면 Low 쓰기 가능 폴더를 채운 결과일 수도 있음) 예외로 끝나 TOOL_RAN·NOT_LOW 걸쇠가 남지 않는다. 다음 실행은 그 폴더를 `close_stale`로 CRASHED 처리하고 다음 일감을 보낼 수 있다. 상태 판정의 구멍(1차 FAIL)이 아니라 쓰기 순서 문제다 | `if latch: add_latch(...)`를 `finish` 앞(583 바로 뒤)으로 옮기고, 시험 1개(가짜 finish가 OSError → 걸쇠 남음) |
| N2 | 낮음 | 이미 그룹 구성원일 때(다시 돌림·중간 실패 뒤) NEXT 줄은 괄호 안 조건 '그룹에 든 뒤 한 번 다시 로그인'에만 기대고, 열린 로그온 토큰에 그룹이 있는지는 확인하지 않는다(그룹 없으면 닫힌 쪽 실패, 보냄 0) | `--preflight`에 자기 토큰의 그룹 SID 유무 한 줄(`group=OK/MISSING`, `whoami /groups`)을 넣어 V0에서 판정 |
| N3 | 낮음 | 하루 1번 `agy usage` 자식의 `integrity_state`(NOT_LOW·NOT_RESTRICTED)는 usage.json에 적기만 하고 걸쇠에 잇지 않는다(runner 622~623). 일감 자식은 매번 따로 검사하므로 글이 새지는 않는다 | 같은 값이면 NOT_LOW/NOT_RESTRICTED 걸쇠 |
| N4 | 낮음 | 설정·에이전트 파일이 바뀐 것(`check_settings_after`·`check_agent_after`)은 SUCCESS 길에서만 걸쇠가 된다(SETTINGS_CHANGED → TOOL_RAN_CODES). 시간 초과 등 실패 길에서는 meta에도 따로 남지 않는다. 글 창구도 이 값을 걸쇠로 쓰지 않아(gw 230~233) 같은 꼴이고, prepare_sandbox가 매 실행 다시 쓴다 | 574~582의 상태 무관 조건에 `not (after["ok"] and agent_ok)`를 더하거나 meta에 적기 |
| N5 | 낮음 | 고침 시험은 EXIT_NONZERO·TIMEOUT 두 상태만 돌린다. AUTH·NO_RESULT와 `hooks_after_ok` False(훅 파일 바뀜)의 실패 길은 시험이 없다(코드 길은 상태와 무관해 같은 줄을 지남) | 532의 갈래에 AUTH(가짜 stderr) 1개와 훅 파일 바뀜 1개 더하기 |
| N6 | 낮음 | Builder 보고 (a)~(e)의 실행기 줄 번호는 1차 판 기준이다(145행에 밝힘). '고침 차례 1' 절은 앞 절의 '전용 계정' 대신 계정 이름을 그대로 쓴다(사장 실명은 아님 — 위반 아님) | 병합 전 보고서 정리 때 (a)의 실행기 줄을 현재 판으로, 표기를 한쪽으로 |

### 4-2. 1차 권고 중 남은 것 (Builder가 고치지 않음, 내용 다시 확인 — 그대로 유효)

- R2(중간) expect.json은 관리자 창의 작업 목록으로 만든다(register 437). Limited 전용 계정이 같은 목록을 보는지는 실측이 필요하다 → V0의 `--preflight` expect 줄(runner 737)로 확인.
- R6(낮음) feeder가 in 쓰기 뒤 `append_sent`(430) 전에 멈추면 그 id는 `IN_EXISTS`(413~415)로 계속 막힌다.
- R7(낮음) bin 루트 ACL은 상자 조각(register_gemini_d2_boxtest.ps1 118)에 기대고, d2 스크립트는 더하기만 하며(356) 다시 확인하지 않는다.
- R8(낮음) Feeder 등록 실패는 `FAILED step=8-enable`(469)로 나와 `REGISTER_FAILED`와 이름이 다르다(그때 Runner는 '사용 안 함' 그대로라 안전).
- R9(낮음) 켜기 전 heartbeat state는 `STOP_SEEN`이 아니라 `LATCHED`/`LIMITS_*`일 수 있다(gates 312~320 순서) → V0 문구를 둘 다 정상으로.
- R10(낮음) t_d2 227행 한글(언어 계약은 scripts만), feeder 빈 공개 파일 거부 없음, `archive_old`가 안 가져간 out도 옮김(runner 629~646), prev가 5개 파일 한도에 듦(529), 고정 일감 샌드박스 번호 91~93이 같은 날 d2 번호와 겹칠 수 있음(common 133·246~247).

VERDICT: PASS
