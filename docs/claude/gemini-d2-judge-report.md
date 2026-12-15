---
id: gemini-d2-judge-report
title: "gemini-d2 (Donghan2 일감 자동 실행 본 조각) 독립 Judge 보고"
date: 2026-12-15
class: "수동 경로 Judge, 읽기 전용(시험 실행만). Builder와 다른 세션"
base: "e41f2587d4b1999312bc11f89cd7855415444b6b (worktree-gemini-d2, 작업 트리 변경, 커밋 전)"
source: "docs/claude/gemini-d2-judge-prompt.md, docs/claude/gemini-d2-builder-prompt.md('## 2판 고침' 우선, 'Judge 확인 항목' 1~10), docs/claude/gemini-d2main-proposal-2026-12-15.md, docs/claude/gemini-d2-prereg-2026-12-15.md 1·3·4절 — 모두 본 저장소에서 읽기만"
---

# gemini-d2 독립 Judge 보고

결론: **FAIL 1건** — 실행기가 '훅 기록 대조 실패'를 실행 상태가 SUCCESS 쪽으로 갈 때만 `TOOL_RAN` 걸쇠로 잇는다. 시간 초과·종료 코드 0 아님·인증·출력 불량으로 끝난 실행에서 나온 훅 대조 실패는 meta에만 적히고 걸쇠가 걸리지 않는다(지시문 C절 7·F절 7, 사전 등록 J4ⓐ와 다름). 나머지 항목은 PASS, 새 위험 10건은 권고.

이 세션이 한 일: 아래 문서·코드 읽기, 지정된 시험 다섯 명령 실행, 이 파일 하나 쓰기. 코드·설정 수정, 커밋, ps1·스케줄러·icacls·LSA·agy 실행, `python -c`는 하지 않았다.

## 1. 항목별 판정

경로 줄임: `scripts/` = `manage-us-stock-strategy/scripts/`, `tests/` = `manage-us-stock-strategy/tests/`, `gw` = `scripts/gemini_worker.py`(바뀌지 않은 기준 파일).

| # | 확인 항목 | 판정 | 근거(파일:행) |
|---|---|---|---|
| 1 | 바뀐 파일 = 표 12개 + 2판 8번 4개, `gemini_worker.py` 0줄, 2판 고침 반영 | PASS | `git status --short`: M 5개(`gemini_d2_box.py`·`gemini_d2_boxtest_user.ps1`·`register_gemini_d2_boxtest.ps1`·`test_gemini_d2_box.py`·`tools/dev_pipeline/authority-paths.txt`) + 새 파일 11개(`gemini-d2-report.md`, kinds.json, limits.example.json, trials 3개, common·feeder·runner·register ps1·test_gemini_d2.py) = 16. `git diff --stat e41f258 -- scripts/gemini_worker.py scripts/llm_pilot_common.py` 출력 없음. 줄 끝 변환 없음(`--ignore-cr-at-eol` 유무 같은 stat). 2판 1 = register 308~324, 2 = runner 226~241, 3 = runner 640·654 + feeder 77~95·349, 4 = register 326~335, 5 = register 256~268, 6 = boxtest_user 94·98·107, 7 = box 12·34·845, 8 = box 시험 T12·T27~T29·T31·T32·T40·T41(같은 자리 반대 뜻), 9 = test_gemini_d2.py F11 783~842·391~416, 10 = 시험 명령(아래 2절), 11 = kinds.json에 도구 kind 3종 없음·d2 모듈의 box import 없음(grep 0), 12 = register 294~434 순서, 13 = register 409~420, 14 = register 312(pythonw `-I -S`) |
| 2 | Z1: 자식은 `run_agy_restricted` 길만, 글은 표준입력만, 파일 읽기 도구 없음, 훅 대조·init tools 대조 있음 | **FAIL** | 자식 길·표준입력·도구 없음·init tools 대조는 맞음: runner 528~543(`gw.prepare_sandbox(..., agent=gw.TEXT_AGENT)` → `gw.run_child`, gw 4332→4382), 551~553(INIT_TOOLS_CHANGED), 558~559(새 파일·TOOL_OUTPUT은 상태와 무관하게 TOOL_RAN). **어긋남**: 훅 대조 결과 `hook_code`(runner 547~548)는 `gw.classify`의 순서상 TIMEOUT·AUTH·BAD_OUTPUT·NO_RESULT·EXIT_NONZERO 판정 뒤에만 쓰인다(gw 4691~4709). 그래서 그런 실행의 `HOOK_COUNT_UNDER/OVER`·`HOOK_STEP_NOT_DENIED`·`HOOK_LOG_BAD`·hooks_after 실패·`HOOK_NOT_LOADED`(흔적 ≥1)는 `map_status`(runner 466~487)에서 걸쇠 없음으로 끝나고 meta `hook_status`(runner 568)에만 남는다. 지시문 C절 7 "`TOOL_RAN`(훅 대조 실패·도구 출력·작업 폴더 새 파일)"(builder-prompt 112), F절 7(146), 사전 등록 J4ⓐ "도구가 돈 건(훅 기록 대조 실패…) … 1건이면 실행기 전체 걸쇠"(prereg 59)에는 상태 조건이 없다. 글 창구는 같은 경우를 "whatever the status" 걸쇠로 막는다(gw 2913~2950, 337~338, 4955). 같은 구멍: 권한 모드가 strict가 아닌 실행도 종료 코드 0이 아니면 걸쇠 없음(gw 4700~4703 순서; 글 창구는 gw 2928~2930에서 상태 무관 걸쇠). 이를 덮는 시험 없음(test_gemini_d2.py 469~482는 SUCCESS 경로만) |
| 3 | Z2·Z3: out의 result·meta·DONE·heartbeat는 실행기만, 켜기·한도·걸쇠 풀기는 bin limits.json만, STOP은 걸쇠, limits 빈 값·만료면 0건 | PASS | out 쓰기 = runner `finish` 329~337(result→meta→DONE), heartbeat 199~205, usage 601; feeder는 out에 쓰지 않고 가져오기만(feeder 116~143). limits = common `check_limits` 288~325(approved_ref 필수·별표 kind 거부), 걸쇠 풀림 = runner `active_latches` 183~190(approved_kst가 걸쇠 시각보다 늦어야). STOP → 걸쇠 `STOP_SEEN`(runner gates 294~319 첫 단계). 빈 limits.example.json(assets, `approved_kst: ""`)이면 gates에서 멈춤. 시험 F4 통과 |
| 4 | Z4: 스레드 쪽 쓰기 자리는 큐뿐, in은 넣기 도구만, 넣기 도구는 agy를 부르지 않음 | PASS | feeder `feed_one` 393~432(in 쓰기 = READY 426, 사본·sent 431·247), feeder에 subprocess·agy 호출 없음(grep: 2행 주석과 63행 Config 값뿐). share in ACL: 사장 M + 그룹 RX(register 400) |
| 5 | Z5: 재검사 6가지가 실행기 안에서 다시 돎 | PASS | runner 513(`dc.recheck`) → common `recheck` 462~506(precheck_text·MANIFEST_SHA·P1 넓게/좁게·REALNAME_MISSING·크기·KIND_NOT_YET), 형식은 `check_packet` 338~418 |
| 6 | Z8·Z9: 세션·앱 쉼, 기대 목록 걸쇠 | PASS | `check_account` 226~235(WRONG_ACCOUNT 쉼), `check_app` 238~241(`gw.check_app` 재사용 → D2_APP_RUNNING 쉼), `compare_expect` 244~259(EXPECT_CHANGED 걸쇠), gates 294~319 |
| 7 | Z10: `git show <병합>` 복사·해시, Interactive·Limited, S4U·`-Password`·`Get-Credential` 0, 권한 회수 Donghan2 SID 하나, `-Remove` 두 작업만, 암호 없음, STOP 먼저, limits 안 만듦, 다른 작업 안 건드림, authority-paths 8줄, 전용 그룹 ACL | PASS | Copy-FromMerge 201~212(`git show` 바이트 복사 + `hash-object` 대조), 350~356; Interactive·Limited 317·431; 금지 글자 grep 0; LSA 326~335(Holders에 그 SID 있을 때만 Remove, 다시 읽어 `BATCH_RIGHT_STILL_PRESENT`); -Remove 256~268; STOP 294~296(4단계 앞); limits 안 씀(11·441행 `LIMITS not written`); 이름은 Runner·Feeder 둘만(20~22); authority-paths.txt 새 주석 1줄 + 경로 8줄; 그룹 ACL 338~347·386·400·402 |
| 8 | 사전 등록 1절 kind 표 = kinds.json 글자까지, meta가 J1~J6 계산 칸을 모두 가짐 | PASS | prereg 27~38행 10종과 `assets/gemini-d2-kinds.json`의 등급·모델·시간·출력·자리·prev_id 일치. hard_timeout_s는 사전 등록에 없는 값(한도 + 300초, 해석 ② 참고). meta 칸 runner 560~567(status·worker_status·exit_code·timed_out·init_model·permission_mode·init_tools·integrity·hook_status·hook_denied_count/names·tool_ran·job_new_files·usage) + base_meta 340~346(kind·model·prev_id·packet_chars·input_file_chars·agy_sha256 등) + process 538~541(sent_sha256) |
| 9 | 시험 새 실패 0, 지운 시험·skip 0, 다시 쓴 시험 이름이 보고서에, 보고서 (a)~(g), 표지 문자열·이름·키 없음 | PASS | 2절 출력. test_gemini_d2_box.py 69 → 71개(T47 2개 더함), 지운 이름 0, 다시 쓴 시험 8개는 Builder 보고 (c)에 이름. 조건부 skipTest(box 285행)는 기준에도 있고 이번 실행에서 건너뛰지 않음. Builder 보고서에 (a)~(g) 있음, 실명·표지·키 없음 |
| 10 | 연결표 ②③⑤ 칸 = 파일:줄(내용 맞음) 또는 `끊김(…)`, `[새 줄]` 없음 | PASS | 열어 본 줄: feeder 318·393·411·247·426·116·223·77·146·189·363, runner 369·513·199·329·601·298·654, prereg 70·85 — 모두 칸 내용과 맞음. `[새 줄]` grep 0 |
| 11 | 2판 1: 금지 글자 0, Interactive·Limited·트리거 2개, 실패는 `REGISTER_FAILED step=` 한 줄로 멈추고 limits 안 만듦 | PASS | 트리거 313(5분 반복)·314(Donghan2 로그온), 원칙 317, 겹침 IgnoreNew·40분·Disable 315~316, 322 `REGISTER_FAILED step=` 후 exit 1. limits 쓰는 줄 없음 |
| 12 | 2판 2: `D2_SESSION_PRESENT` 없음, `WRONG_ACCOUNT`·`D2_APP_RUNNING`은 쉼, `app_running(HOME_ROOT)` 재사용 | PASS | grep `D2_SESSION_PRESENT`·`WTS` 0(d2 스크립트 전체). runner 226~241, LATCH_REASONS 41에 두 값 없음. `gw.check_app`(gw 2548~2555)이 `app_running(cfg.work_root)` 재사용 |
| 13 | 2판 4·5·6: 회수는 SID 하나, 다른 SID 쓰기 0, `-Remove` 두 이름 + in\STOP, 자가 시험 ps1 S4U 블록 없음·출력 줄 그대로, 등록 ps1 6b 없음 | PASS | register 326~335, 256~268; boxtest_user 94·98·107(Interactive 한 번), 출력 `logon=` 111·`verdict=` 112·`ACCOUNT_BOUNDARY` 133~135 그대로, S4U grep 0; register_gemini_d2_boxtest.ps1에서 `$LsaSource`·6b·BATCH_DENIED 사라짐(grep 0) |
| 14 | 2판 7: `t1_target` 변경은 `is_global` 거르기 한 가지 | PASS | `git diff e41f258 -- scripts/gemini_d2_box.py` = 머리 주석 12행, `import ipaddress` 34행, 845행 `is_global` 아니면 `PUBLIC_IP`(ValueError도 PUBLIC_IP). 판정 규칙·탐침 목록·상자 성질 줄 변경 0 |
| 15 | 다섯 명령 직접 실행, 각각 OK·건너뛰기 아님, 지운 시험·skip 0 | PASS | 2절 |
| 16 | 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀 경로 여는 코드 0(미끼 설정만), agy는 `run_agy_restricted` 밖에서 0 | PASS | d2 스크립트 grep `kiwoom`·`portfolio_state`·`decision_journal`·`alert_policy` 0. runner의 subprocess는 `_hidden_run` 102~109(whoami·powershell 조회만), agy는 `gw.run_child`(543·daily_usage 594)뿐. secret-paths.txt는 미끼 경로 목록 쓰기(register 383~389) |
| 17 | 새 위험은 권고로 | — | 4절 |

## 2. 시험 다섯 명령 (worktree 안에서 글자 그대로 직접 실행, 2026-12-15 KST 21~22시)

| 명령 `python -m unittest discover -s manage-us-stock-strategy/tests -p …` | 마지막 줄 |
|---|---|
| `"test_gemini_d2.py"` | `Ran 54 tests` · `OK` |
| `"test_gemini_d2_box*"` | `Ran 71 tests` · `OK` |
| `"test_gemini_worker.py"` | `Ran 631 tests in 734.022s` · `OK` (종료 코드 0; 출력 중 argparse 오류 줄 2개는 시험이 일부러 넣은 잘못된 인자) |
| `"test_dev_pipeline.py"` | `Ran 174 tests in 241.354s` · `OK` (종료 코드 0) |
| `"test_language_contract.py"` | `Ran 2 tests` · `OK` |

다섯 모두 실패 0, `skipped` 0.

## 3. Builder 해석 5개 (Builder 보고 (f))

| # | Builder 해석 | 판정 | 이유 |
|---|---|---|---|
| ① | `.py`만 manifest 대조, 그 밖은 manifest 밖 | 받아들임 | 명단 표가 `.py` 행만 가짐(gemini-sub manifest 문서 8행 '명단 (29개)'), 파싱 정규식도 `.py`(register 364) |
| ② | `hard_timeout_s` = kind 한도 × 60 + 300초 | 받아들임 | 글 창구 `PRINT_TIMEOUT 10m`·`HARD_TIMEOUT_SECONDS 900`(gw 82~83)의 같은 차이를 따랐고 kinds.json `hard_timeout_rule`에 적힘. 사전 등록 1절 표에 없는 칸이라 글자 대조 밖 |
| ③ | 고정 일감 sandbox 이름 = `gq-<오늘>-91~93` | 받아들임(권고 R10) | 이름 규칙은 맞음(common 133·241~248). 같은 날 d2 일감 번호 91~93과 겹치면 `_fresh_dir`(gw 4088~4093)가 그 폴더를 지우고 다시 만듦 — 한 실행에 하나만 돌아 동시 충돌은 없음 |
| ④ | 밀림·HOLD_MODEL은 모델 묶음 단위 | 받아들임 | 사전 등록 2절(Hydrogen low·medium 한 모델) 그대로 |
| ⑤ | 로그 자리 = STATE(`Config.repo_root`) | 받아들임 | 지시문 A절 84행(STATE를 repo_root로 넘김) 그대로, runner 84~96 |

## 4. 권고 (위반 아님 — 새 위험)

| # | 무게 | 위험 | 권하는 손질 |
|---|---|---|---|
| R1 | 높음 | 등록 순서상 Donghan2가 **이미 로그인한 뒤에**(register 297~305) 그룹 `GeminiD2Users`에 들어간다(338~343). 이미 열린 로그인 토큰에는 새 그룹이 없으므로, 그 세션의 Interactive 작업과 `--login`은 그룹 권한으로만 열리는 home(386, 그룹 M)·in(400, 그룹 RX)·out(402, 그룹 M)을 못 쓴다(Windows 표준 동작, 실측 확인 필요). 결과는 닫힌 쪽 실패(보냄 0, feeder `RUNNER_STALE`) | 마지막 `NEXT` 줄(442)을 "Donghan2 로그아웃 → 다시 로그인 → `--login`" 순서로 고치거나 V0 실측 첫 단계에 넣기 |
| R2 | 중간 | expect.json은 관리자 창이 Donghan2 작업 목록으로 만든다(419). Limited Donghan2가 관리자가 등록한 작업을 같은 목록으로 못 보면 매 실행 `EXPECT_CHANGED` 걸쇠 | 켜기 전 `--preflight` 출력의 expect 대조 줄로 확인(V0) |
| R3 | 중간 | manifest 해시 읽기가 PowerShell `& git show`(359)라 콘솔 코드 페이지(한국어 Windows 기본 949)로 풀린다. '명단' 제목(362)이 깨지면 manifest-sha.json이 빈 표 → manifest 일감 전부 `MANIFEST_SHA` 거부(닫힌 쪽) | 읽기 전 `[Console]::OutputEncoding`을 UTF-8로 두거나, 29행이 안 잡히면 멈추는 확인 줄 |
| R4 | 중간 | `add_latch`(runner 176~180)가 같은 걸쇠를 매 실행 덧붙인다(STOP·BIN_CHANGED가 남아 있으면 5분마다). 64KB를 넘으면 `LATCH_FILE_BAD`(163~173), 다음 `add_latch`가 그 줄을 빼고 새 줄 하나로 다시 써서 **앞선 `TOOL_RAN` 같은 기록이 사라진다**(풀림 규칙은 유지, 보고·감사 정보 손실) | 같은 reason은 한 줄만(첫 시각 유지 + 마지막 본 시각) |
| R5 | 중간 | 실행 중 예외가 나면 끝 heartbeat가 `state="IDLE"`로 새 시각에 써진다(runner 645~654) → feeder가 계속 죽는 실행기를 못 알아챔 | 예외 때 state를 `EXCEPTION` 같은 값으로 |
| R6 | 낮음 | feeder가 in 쓰기·READY 뒤 `append_sent` 전에 멈추면 다음부터 `IN_EXISTS`(feeder 413~415)로 그 이름이 영영 막힘 | IN_EXISTS 때 sent 줄 보충 또는 로그 경보 |
| R7 | 낮음 | bin 루트 ACL을 d2 스크립트가 다시 확인하지 않음(상자 조각이 준 Admins·SYSTEM F + Users RX에 기댐, register_gemini_d2_boxtest.ps1 118) | PY_WRITABLE과 같은 쓰기 ACE 확인을 bin 루트에도 |
| R8 | 낮음 | `REGISTER_FAILED`는 Runner 단계에만, Feeder 등록 실패는 `FAILED step=8-…`(446)로 나옴(그때 Runner는 '사용 안 함' 그대로 — 안전) | 출력 이름만 맞추기 |
| R9 | 낮음 | 켜기 전 heartbeat state는 수정안 V0 문구의 `STOP_SEEN`이 아니라 `LIMITS_MISSING`일 수 있음(gates 순서 STOP→limits), 설치 기간 feeder 로그에 `RUNNER_RESTING state=LIMITS_MISSING` | V0 확인 문구를 둘 다 정상으로 |
| R10 | 낮음 | test_gemini_d2.py 227행 한글(언어 계약은 scripts만이라 위반 아님) · feeder `read_files`에 글 창구의 빈 공개 파일 거부(gw 3282 `_load_public_files`)가 없음 · `archive_old`(runner 606~623)가 feeder가 7일 넘게 멈춘 동안 안 가져간 out 폴더도 옮김 · 이전 결과(prev)가 5개 파일 한도에 들어감 · 해석 ③ 이름 겹침 | 다음 조각에서 정리 |

## 5. 최소 수정 (FAIL 1건)

1. `gemini_d2_runner.process()`(runner 547~578): 실행 상태와 상관없이 글 창구 `meta_hook_latch` 규칙(gw 2938~2950: `hooks_after_ok` False, `HOOK_LATCH_CODES`, `HOOK_NOT_LOADED`이면서 흔적 ≥1)에 걸리면 `TOOL_RAN` 걸쇠. 같은 자리에서 `parsed["permission_mode"]`가 문자열이고 `gw.EXPECTED_PERMISSION_MODE`와 다르면 상태와 상관없이 `TOOL_RAN` 걸쇠(gw 2928~2930과 같은 뜻).
2. 시험 1개 이상: 시간 초과(또는 종료 코드 ≠ 0) 실행 + 훅 대조 실패 → `TOOL_RAN` 걸쇠, 다음 일감 안 보냄. 권한 모드 다름 + 종료 코드 ≠ 0 → 같은 결과.

VERDICT: FAIL — gemini_d2_runner.process(): latch TOOL_RAN on a hook reconcile failure (gemini_worker.meta_hook_latch rule) and on a permission mode other than strict whatever the run status (TIMEOUT/AUTH/BAD_OUTPUT/NO_RESULT/EXIT_NONZERO included), plus a test for each
