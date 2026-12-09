---
title: 개발 큐 3번 안 — Judge를 전체 시험보다 먼저 (수정안)
date: 2026-12-09
status: 수정안(사장 결정 대기) — 이 문서는 아무것도 바꾸지 않는다
---

# 개발 큐 3번 안: Judge를 전체 시험보다 먼저 (수정안)

부딪히는 결정: tools/ 변경이라 devpipe 수동 경로(CLAUDE.md 85~99·152~154행, 선례 baseline-watch·baseline-sticky = active-decisions.md 69~70행). CLAUDE.md 82행 "one fix retry"(수정 회차 1번)는 바꾸지 않는다. 병합 순서는 사장 지시 2026-12-08 12:40 KST "작업 안꼬이게"를 따른다(gemini-hk3c 병합 뒤, 큐가 빌 때).
앞 문서: docs/claude/dev-queue-speed-proposal-2026-12-08.md 4절 B 줄.

## 1. 결론

- 검사 순서를 "대상 시험 → 전체 시험 → Judge"에서 "대상 시험 → Judge → 전체 시험"으로 바꾼다(B1). Judge가 FAIL이면 전체 시험(약 26분)을 건너뛰고 바로 수정 회차로 간다.
- 통과 기준은 그대로다. READY_TO_MERGE는 지금처럼 전체 시험 OK와 Judge PASS가 둘 다 있어야 나온다. 병합 때 재시험(dev-merge)도 그대로다.
- 아끼는 시간: 1회차 Judge FAIL마다 전체 시험 1번(gw-test-speed 병합 run 기준 1,557초, 약 26분). 1회차 Judge FAIL 비율은 12월 35건 중 14건(40%, 작은 표본이라 대략 24~56%), 전체 기간 92건 중 26건(28%). 그래서 1회차 Judge까지 간 run당 평균 약 7~10분(대략 6~15분 폭). 2회차 Judge FAIL(최종 FAIL, 전체 27건 중 5건)도 26분 빨리 끝난다.
- 더 드는 것: ① 1회차 검사에서 전체 시험만 깨진 run은 지금 Judge를 건너뛰는데 B1에선 Judge를 한 번 부른다(상한 6건 — 1회차 검사 RETRYABLE 전체 수, 대상 시험·범위 실패는 B1에서도 Judge 없이 수정 회차로 감). ② 2회차 전체 시험이 깨지는 run도 Judge를 한 번 더 부른다(지금은 checks_failed_after_fix로 Judge 없이 끝남, 건수 확인 필요). 회당 API 약 $1.5(hk3a $1.45·hk3b1b $1.58 기록), 2~5분.

출처: workspace/outputs/dev-runs/*/judge-1.parsed.json·judge-2.parsed.json verdict 집계(2026-12-09 07:4x KST), */log.txt JUDGE start/end 줄(12/8 API 경로 2~5분), dev-runs/gw-test-speed 'Ran 4848 tests in 1557.500s'.

## 2. 흐름

지금 (devpipe.py 990~1014행, dev-run.ps1 561~601행)

    대상 시험 (작은 파일이면 수 초)
       ↓
    전체 시험 (약 26분)
       ↓
    Judge (2~5분)
       ↓ FAIL이면
    수정 회차 → 대상 → 전체 26분 → Judge

바꾼 뒤 (B1)

    대상 시험 + 스키마 감사 + 시험 정의 변화
       ↓
    Judge (2~5분)
       ↓ FAIL이면 → 수정 회차로 (전체 시험 26분 건너뜀)
       ↓ PASS면
    전체 시험 (약 26분) + 작업 폴더 변화 재확인
       ↓ OK면
    READY_TO_MERGE (지금과 같은 조건)
       ↓ 새 실패면
    1회차 = 수정 회차 / 2회차 = FAIL

## 3. 바꿀 파일 (4개 + 시험 1개)

1. tools/dev_pipeline/devpipe.py
   - run_checks(1933행)·run_test_checks(990행): 대상 시험·스키마 감사·시험 정의 변화만 재는 앞 단계. run_test_checks는 병합 재시험(rebase_and_retest 2380행)도 쓰므로 `with_full=True` 기본값을 두고 앞 단계만 False로 부른다(2380행 호출은 그대로, 'merge-tests.json의 full.ran이 채워진다' 시험 추가). evaluate_tests(670행)는 이미 full=None을 받는다(683행).
   - checks-N.json에 `stage: pre|full`을 적고 tests.full은 `{"status": "PENDING"}` 꼴로 둔다(문자열이면 write-result 2230~2236행 full.get에서 죽는다). Judge가 전체 시험이 뒤에 돈다는 것을 안다.
   - 새 명령 check-full --attempt N: 전체 시험을 돌리고 evaluate_tests로 대상+전체를 다시 판정한다. 끝에 inspect_tree의 diff_hash가 checks-N.json 값과 같은지 본다(다르면 STOP_WORKTREE tree_changed_after_judge). checks-N.json의 tests·status·stage를 채운다.
   - write-result(2206행) 잠금: 지금은 --status PASS면 class만 보고 READY_TO_MERGE를 쓴다(2224~2225행). PASS인데 stage가 full이 아니거나 tests.full.ran이 숫자가 아니면 STOP_INTERNAL full_not_run으로 닫는다. 전체 시험 전에 끝나는 경로(2회차 Judge FAIL·Judge TIMEOUT·judge-prep STOP)에서도 PENDING을 읽고 죽지 않고 result.json을 쓴다.
   - fix-prep(2089행): Judge FAIL로 온 수정 회차에는 "전체 시험은 아직 안 돔" 한 줄. Judge PASS 뒤 전체 시험 실패로 온 수정 회차는 지금처럼 min_fixes 비고 새 실패가 실린다(2098~2103행).
2. tools/dev-run.ps1 561~601행 루프: check → judge-prep → judge → parse-judge → (PASS면) check-full → OK면 PASS. check-full이 RETRYABLE이면 1회차는 수정 회차, 2회차는 FAIL checks_failed_after_fix. 새 단계 앞에도 Test-Records와 main-compare를 그대로 둔다.
3. tools/dev_pipeline/judge-prompt.md 10행 뒤 한 줄: "checks.json의 tests.full이 PENDING이면 전체 시험은 네 판정 뒤에 스크립트가 돌려 병합을 막는다. 전체 시험 결과가 없다는 이유로 FAIL하지 않는다." 22행(expected failures) 문장은 남긴다(check-full이 잡는다).
4. tools/dev_pipeline/README.md 흐름 설명.
5. manage-us-stock-strategy/tests/test_dev_pipeline.py 새 시험: 순서, PENDING 표시, check-full이 checks-N.json을 채우고 작업 폴더 변화를 잡음, 전체 시험 실패 때 1회차 수정·2회차 FAIL, write-result가 check-full 결과를 읽음.
   바뀌어도 되는 기존 단언(후보 — Builder가 run_checks·run_test_checks·cmd_check·judge-prep·check-·judge-prompt로 시험 두 파일 전체를 grep해 채운다, 12/8 hk3b1 교훈):
   - test_dev_pipeline.py 1743~1761행 test_baseline_runs_next_to_the_builder(순서 목록 — 단계 추가로는 안 깨질 가능성 큼)
   - 같은 파일 1764~1776행 test_records_checked_before_every_step(새 Test-Records 줄을 기존과 같은 두 줄 꼴로 써야 개수 단언이 유지됨)
   - 같은 파일 1796~1797행 judge-prompt 문장 단언(지우지 않고 문장 추가만)
   - test_dev_pipeline_api_route.py 726행~ dev-run.ps1 정적 시험(확인 필요)

## 4. 약해지는 것·위험

| 항목 | 지금 | B1 | 판단 |
|---|---|---|---|
| 병합 통과 기준 | 전체 시험 OK + Judge PASS | 같음 | 안 약해짐 |
| 병합 판정 잠금 | dev-run.ps1 분기 + checks status OK | + write-result가 stage=full·full.ran을 직접 확인 | 하나 늘어남 |
| Judge가 보는 자료 | 전체 시험 OK 확인값(ran·skipped·기존 실패 목록). Judge는 checks가 OK일 때만 불려(1953·1985~1986행) 새 실패가 든 checks를 본 적은 없음 | 그 확인값 없음, 전체는 PENDING | Judge 자료가 줄어든다. @expectedFailure·skip 추가는 diff로 보고(G6), 전체 시험 실패는 뒤 단계가 막는다 |
| 수정 기회 | 1번 | 1번 | 횟수는 같다. 단 1회차 Judge FAIL 뒤 수정은 전체 시험 결과 없이 한다(fix-1.md에 full.err 없음). 전체 시험에서만 나는 실패는 2회차에 처음 드러나 수정 기회 없이 FAIL. 지금도 시험 실패와 Judge 지적이 함께 있으면 한쪽만 고친 뒤 FAIL이 날 수 있어, B1은 보이는 순서를 바꾼다 |
| 작업 폴더 변화 | judge-prep에서 diff_hash 재확인(1988~1990행) | + check-full 끝에서 재확인 | 하나 늘어남 |
| 첫 실제 실행 | — | Builder는 dev-run을 돌릴 수 없다(CLAUDE.md 155행). ps1 루프는 정적 시험뿐이라 병합 뒤 첫 run이 첫 실행 | 첫 run을 지켜보고, 이상하면 큐가 빌 때 병합 커밋 하나를 되돌린다 |
| 도는 run과 섞임 | — | devpipe.py는 단계마다 새로 읽힌다 | 큐가 비고 READY 대기 run이 없을 때만 병합 |

## 5. 다른 선택지

- B2 동시 실행: Judge와 전체 시험을 같이 돌리고 Judge FAIL이면 전체 시험을 멈춘다. PASS 회차에서도 Judge 시간(2~5분)을 더 아낀다. 대신 PowerShell에서 두 프로세스 관리·멈춤 정리·STOP_WORKTREE 오탐 확인이 더 든다. 보류(B1 뒤 필요하면).
- 그대로 두기: 전체 시험이 26분이라 시간 제한(대상 1,800초·전체 3,600초, devpipe.py 73~74행) 여유는 충분하다. Judge FAIL 비율이 낮으면 이것도 맞다.

## 6. 연결표

새 산출 없음(기존 checks-N.json 칸에 PENDING 값 하나, 기존 result.json·_queue 로그로 끊김 알림 그대로) — 연결표 해당 없음.

## 7. 승인·진행 절차

    ① gemini-hk3c 병합 확인, 개발 큐 빔·READY 대기 없음 확인
       ↓
    ② 사장 승인: 이 스레드가 올린 결정 카드 탭(기록: 카드 메시지 id·제안 id·고른 선택지·소유자 계정 id·KST 시각) 또는 같은 날 직접 입력 한 줄 중 하나(CLAUDE.md 91~97행)
       ↓
    ③ 같은 날 이 스레드가 Builder worktree(claude --worktree) 시작 → 별도 읽기 전용 Judge 세션(CLAUDE.md 98~99·152~154행). 같은 날 시작 못 하면 승인은 소멸, 새로 받는다
       ↓
    ④ 병합 한 줄 직전에 '도는 run 없음·큐 빔·READY 대기 없음' 다시 확인 → 사장 PowerShell 병합 한 줄

하지 않음: 위 5개 파일 밖 수정(test_dev_pipeline_api_route.py는 단언 갱신이 필요할 때만 예외), 시간 제한·수정 회차 수·통과 기준·기준선 규칙 변경, 사장 결정 전 커밋·병합.

## 8. 바뀔 조건

- 1회차 Judge FAIL 비율이 10% 아래로 내려가면 효과가 run당 약 3분 미만이라 보류해도 된다.
- 전체 시험이 다시 길어지면(예: 40분 이상) 효과는 커진다.

## 8-1. 다음 tools/ 개정 때 함께 볼 안건 (이 수정안 범위 밖)

- 메인 보호 건너뛰기 창이 코어 쓰기를 다 덮지 못한다. README.md 90행·devpipe.py 1892~1909행은 실행이 06:10~06:40 KST에 걸칠 때만 `stock-strategy-system/` 비교를 건너뛴다. gemini-hk3c(07:05 KST 시작)는 07:53 KST main-compare-1에서 `stock-strategy-system/decision_journal.json` 변화로 STOP_MAIN_TOUCHED가 났다(workspace/outputs/dev-runs/gemini-hk3c/log.txt 22:53:00Z 줄). 코디네이터 확인으로는 07:45 KST 코어 결정 기록 쓰기 때문이다(시각은 확인 필요). 같은 내용을 gemini-hk3c2로 다시 돌렸다.
- 볼 것: 코어·예약이 `stock-strategy-system/`에 쓰는 시각 전체 목록(확인 필요), 그 시각을 창에 더할지 또는 정해진 파일만 비교에서 뺄지. 메인 보호를 약하게 하는 변경이라 B1과 같은 tools/ 수동 경로와 사장 승인이 필요하다. B1 범위(5개 파일·순서 변경)에는 넣지 않는다.

## 9. 재검토 기록

조언(Fable) 8건 — 결론 바뀜 2(write-result 잠금 추가·큐 확인을 병합 직전으로) · 정정 6(run_test_checks 병합 재시험 공용·승인 조건 문구·Judge 추가 비용·절감 표본 폭·Judge 자료 줄·행 번호와 첫 실행 위험) · 미반영 0. 확인 필요로 남긴 것: check-full이 checks-N.json을 다시 쓸 때 Test-Records 대상인지, verify_for_merge가 checks tests를 읽는지, test_dev_pipeline_api_route.py 726행~ 정적 시험 (작업자 약 12.7만 토큰, 4분)

## 10. 사장 결정 기록 (2026-12-09)

- 카드: cmsg_0137MRzn9nuDvvQmVxm6WeX9TVSF6A6WZAvRcYCPwSu7vz(스레드 '개발 큐 시간 줄이기 검토'가 올린 카드), 질문 "Judge 먼저 돌리는 수정(devq-judgefirst-1209, B1)을 오늘 시작할까요?"
- 수정안 id: devq-judgefirst-1209 (이 문서)
- 고른 항목: "승인, 오늘 수정 시작" (option_index 0)
- 누른 계정: user_01KuMGKfZu1SBYxtMmg4vAiH (프로젝트 소유자 = 사장)
- 시각: 2026-12-09 13:06:46 KST
- 범위: 이 수정안 1건, 2026-12-09 KST 하루, 1회. Builder·Judge 실행까지. 병합은 Judge `VERDICT: PASS` 뒤 병합 직전 큐 빔 재확인과 사장 PowerShell 한 줄.
- 시작 조건 확인(2026-12-09 13:06 KST): gemini-hk3c3 병합 ef4c8cf(LATEST.json DEV-MERGE MERGED 04:04:46Z), docs/claude/_dev-queue/ 비어 있음, 이 문서 커밋 7fef947.
- 지시문 점검(2026-12-09 13:2x KST): Builder·Judge 지시문 devq-judgefirst-builder-prompt.md·devq-judgefirst-judge-prompt.md. 조언(Fable) 8건 — 결론 바뀜 2(main-compare --name choices에 check-full 추가 없으면 STOP_NO_OUTPUT, devpipe.py 2522행 / ff 병합은 재시험이 없어 write-result 잠금 강화, 2426~2427행) · 정정 6(깨질 기존 단언 549~567·1369~1389행, check-full 판정 입력, 판정 동일성 문구, ps1 정적 시험, result.json 키 집합, Judge 항목) · 미반영 0 (작업자 약 17.8만 토큰, 5분). 9절 '확인 필요' 3건은 풀림(checks-N.json은 Test-Records 대상 아님 devpipe.py 101행, verify_for_merge는 checks를 읽지 않음).

## 11. 실행·병합 기록 (2026-12-09)

- Builder: 회사PC 원격 제어 세션, worktree `.claude/worktrees/devq-judgefirst`(브랜치 worktree-devq-judgefirst, 기준 ef4c8cf). 바뀐 파일 5개 + 보고 docs/claude/devq-judgefirst-report.md. test_dev_pipeline.py 174건 OK, test_dev_pipeline_api_route.py 47건 중 1건 실패(test_repository_switch_is_off — 63f3819 스위치 켠 뒤 기존 실패, 기준에서도 실패).
- Judge: 별도 원격 제어 세션(읽기 전용), docs/claude/devq-judgefirst-judge-report.md(sha256 b7058a8a…24a1, 8,312 B), 10개 항목 PASS, 기존 실패 1건이 기준부터 있던 것임을 확인, 마지막 줄 `VERDICT: PASS`.
- 병합 방법: 사장 PowerShell `.\docs\claude\devq-judgefirst-merge-2026-12-09.ps1`(2026-12-09 KST에만, 큐 빔·잠금·예약 작업 실행 중 아님·파일 6개와 Judge 보고 해시·시험(기존 실패 1건만 허용) 확인 뒤 병합).
- 병합 결과(2026-12-09 15:42 KST 사장 "병합 완료"): 병합 커밋 b7809a5(15:35:00 KST, 부모 ca7bea1·edbb1bf). 본 저장소 작업 트리 파일 해시가 검토 값과 같음(devpipe.py 65bc80fb…, dev-run.ps1 3970e030…, judge-prompt.md 631ae788…, README aad8cf5a…, test_dev_pipeline.py dd29e6d7…, 보고 7f7785b3…). Judge 보고는 커밋된 blob이 b7058a8a…(작업 트리는 CRLF 변환본). tools/ 파일이 git status에 M으로 보이는 것은 줄바꿈뿐(`git diff --ignore-cr-at-eol` 빈 결과).
- 남은 확인: 병합 뒤 첫 개발 큐 run의 log.txt에서 check → judge → check-full 순서와 결과 줄.
- 첫 run 확인(2026-12-09 20:1x KST, 출처 workspace/outputs/dev-runs/gemini-sub4d/log.txt): check-1 OK 10:30:23Z → Judge(API) 10:30:31~10:34:00Z PASS → main-compare-full-1 OK → check-full-1 OK 11:05:16Z(전체 4,917건 1,853.9초) → READY_TO_MERGE. checks-1.json stage full. 새 순서대로 돌았다. 참고: 이 run은 target_tests에 test_gemini_worker.py(631건 917초)를 넣어 ops-fixes D04(큰 시험 파일을 대상으로 쓰지 않기)와 어긋났다.
