---
id: devq-judgefirst-builder-prompt
title: "개발 큐 검사 순서 — 대상 시험 → Judge → 전체 시험 (B1) — devq-judgefirst Builder"
date: 2026-12-09
class: "tools/ 보호 경로 비권한 변경 — 수동 경로. 회사PC worktree Builder(Opus) → 별도 읽기 전용 Judge → 병합은 사장 PowerShell"
source: "docs/claude/dev-queue-judge-first-proposal-2026-12-09.md(수정안 id devq-judgefirst-1209) 3·4절, 승인 = 같은 문서 10절(2026-12-09 13:06:46 KST 사장 카드)"
authority: "order_authority=false · 권한 표지 값 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장 쓰기 없음"
---

## 목표
개발 큐 run의 검사 순서를 "대상 시험 → 전체 시험 → Judge"에서 "대상 시험(+스키마 감사·시험 정의 변화) → Judge → 전체 시험"으로 바꾼다. Judge FAIL이면 전체 시험(약 26분)을 건너뛰고 지금처럼 수정 회차(1번)로 간다. READY_TO_MERGE 조건(전체 시험 OK + Judge PASS)과 병합 재시험(dev-merge)은 그대로다.

## 작업 위치
원격 제어 세션 자기 worktree에서 `git switch -C worktree-devq-judgefirst <지금 메인 HEAD>`. 커밋·push·병합 없음. git은 status·diff·log·switch만.

## 바꿀 파일 (이 6개만)
1. tools/dev_pipeline/devpipe.py
2. tools/dev-run.ps1
3. tools/dev_pipeline/judge-prompt.md
4. tools/dev_pipeline/README.md
5. manage-us-stock-strategy/tests/test_dev_pipeline.py
6. docs/claude/devq-judgefirst-report.md (보고, 새 파일)
예외: manage-us-stock-strategy/tests/test_dev_pipeline_api_route.py는 기존 단언이 새 순서 때문에 깨질 때만, 그 단언을 새 순서에 맞게 고치는 만큼만(약화·삭제 금지, 보고에 줄마다 이유).

## 구현 요구 (행 번호는 기준 ef4c8cf)
1. `run_test_checks`(990행)에 `with_full=True` 인자를 더한다. False면 전체 시험을 돌리지 않고 `evaluate_tests(..., full=None, ...)`(683행이 이미 지원)로 판정하며, 요약 `tests.full`은 `{"status": "PENDING"}`(dict, 문자열 금지)로 둔다. `rebase_and_retest`(2380행) 호출은 바꾸지 않는다(기본값 True로 병합 재시험은 지금과 같다).
2. `run_checks`(1933행)·`cmd_check`(1962행)는 앞 단계(`with_full=False`)로 돈다. checks-N.json에 `"stage": "pre"`를 적는다.
3. 새 명령 `check-full --run-dir --attempt N`(2525행 등록 루프에 kw `CHECK_FULL`, attempt choices (1, 2)):
   - checks-N.json이 status OK·stage pre이고 judge-N.parsed.json이 ok·verdict PASS일 때만. 아니면 STOP_INTERNAL(`checks_not_pre_ok` / `judge_not_pass`).
   - 기준선은 load_baseline_for_check로 읽는다. 전체 시험(FULL_SUITE_PATTERN, FULL_TIMEOUT_S)만 같은 out_dir(attempt-N/full)로 돌린다. 대상 시험·스키마 감사·시험 정의 변화는 다시 돌리지 않고 저장값을 쓴다: 대상 = checks-N.json의 대상 요약(evaluate_tests에 필요한 키가 모자라면 앞 단계가 더 저장), 스키마 = `{"result": tests.schema}`, def_changes = [](앞 단계 reasons에 이미 반영됨).
   - 999~1011행(notices 분리·BASELINE_REGRESSED_TXT 쓰기·요약 dict 만들기)은 도우미 함수 하나로 빼서 run_test_checks와 check-full이 같이 쓴다. 기준선 알림(BASELINE_FAILURES_ROSE 등)은 notices로 남고 RETRYABLE을 만들지 않는다.
   - 판정 동일성: 앞 단계가 OK인 입력에서 "앞 단계 + check-full"의 최종 status·reasons·new_failures·notices가 지금(한 단계)과 같다. 앞 단계가 OK가 아니면 그 결과가 최종이고 전체 시험 사유는 빠진다. STOP_BASELINE_REGRESSED는 앞 단계에서 지금처럼 나고 파일도 그때 쓴다.
   - 끝에 `inspect_tree`의 diff_hash가 checks-N.json 값과 같은지 본다. 다르면 STOP_WORKTREE `tree_changed_after_judge`.
   - checks-N.json의 tests·status·최상위 reasons를 채우고 `"stage": "full"`로 바꾼다(fix-prep이 최상위 reasons·tests.new_failures를 읽는다, 2102~2103행). Stop이면 checks-N.json에 status·사유를 남긴다. 출력 줄 `CHECK_FULL <status> attempt=N ...`, 종료 코드는 cmd_check와 같은 규칙(OK 0, RETRYABLE 1, 그 밖 2).
   - `main-compare`의 `--name` choices(2522행)에 `check-full-1`·`check-full-2`를 더한다(지금은 check-1·check-2뿐이라 그대로면 STOP_NO_OUTPUT).
4. `cmd_write_result`(2206행): `--status PASS`일 때 마지막 checks-N.json의 status가 OK가 아니거나, stage가 "full"이 아니거나(키 없음 포함), `tests.full.ran`이 정수가 아니면 READY_TO_MERGE·NEEDS_APPROVAL을 쓰지 않고 STOP_INTERNAL `full_not_run`으로 쓴다. 전체 시험 전에 끝난 run(stage pre, full PENDING)에서도 죽지 않고 result.json을 쓴다. ff 병합은 재시험이 없으므로(2426~2427행) 이 잠금이 마지막 관문이다. result.json·LATEST.json에 새 키를 더하지 않는다(stage는 checks-N.json에만, test_dev_pipeline_api_route.py 437행 키 집합 단언).
5. `cmd_fix_prep`(2089행): checks-N.json stage가 pre이면 "Other check reasons" 아래에 "- 전체 시험은 이 회차에서 아직 돌지 않았다(Judge가 먼저 돈다)." 한 줄. 그 밖 동작은 그대로(Judge PASS 뒤 전체 시험 실패로 온 경우 min_fixes 비고 새 실패가 실림, 2098~2103행).
6. `cmd_judge_prep`(1981행)는 그대로 checks status OK만 본다(stage pre 허용).
7. tools/dev-run.ps1 루프(561~601행):
   check-N → (1이면 1회차 수정·2회차 FAIL checks_failed_after_fix) → judge-prep → judge → parse-judge → (FAIL이면 1회차 수정·2회차 FAIL judge_fail_after_fix) → PASS면 `Test-Records ('check-full-' + $attempt)` + 같은 형식의 Stop-RecordChanged 줄 → main-compare(`--name ('check-full-' + $attempt)`) → check-full → 0이면 Complete-Run PASS, 1이면 1회차 수정·2회차 FAIL checks_failed_after_fix, 그 밖은 `Complete-Run $full.Status ($attempt - 1) (Get-LineReason $full.Line)`. parse-judge의 코드 2 이상 분기(`Complete-Run $parsed.Status …`, 601행)는 그대로 남긴다. `Complete-Run 'PASS'`는 파일 전체에 1번, check-full 뒤에만.
   새 Test-Records 줄은 기존과 같은 두 줄 꼴(`$changed = Test-Records ...` 다음 줄 `if ($changed -ne '') { return (Stop-RecordChanged $changed) }`). 파일 전체 ASCII 유지(시험이 ascii로 읽음).
8. judge-prompt.md 10행(checks.json 설명) 바로 뒤에 한 줄: "`checks.json`의 `stage`가 `pre`이고 `tests.full`이 `PENDING`이면 전체 시험은 네 판정 뒤에 스크립트가 돌리고, 새 실패가 있으면 병합을 막는다. 전체 시험 결과가 없다는 이유로 FAIL하지 않는다." 기존 줄(22행 expected failures 포함)은 지우거나 바꾸지 않는다.
9. README.md: 흐름 설명 줄(검사 → Judge 순서, '재시도' 줄 부근)을 새 순서에 맞게 고치고 check-full·stage·full_not_run을 한 줄로 적는다. 다른 문장은 그대로.

## 시험 (test_dev_pipeline.py에 추가, 기존 픽스처·도우미 재사용)
1. 앞 단계: cmd_check가 전체 시험을 부르지 않고(run_unittest 호출 패턴으로 확인) checks-1.json에 stage pre·tests.full.status PENDING을 쓴다.
2. check-full: 전체 시험을 부르고 stage full·tests.full.ran 정수로 채운다. 대상 시험을 다시 부르지 않는다.
3. 앞 단계가 OK인 입력(새 실패 있음/없음, RAN_DECREASED, SKIPPED_INCREASED, EXPECTED_FAILURES_INCREASED, TEST_TIMEOUT:full, STOP_TESTS_DID_NOT_RUN full, 기준선 schema PASS, 기준선 알림 +1 → 최종 OK·tests.notices 유지·write-result 줄 끝 baseline=…)에서 앞 단계+check-full의 최종 status·reasons·new_failures·notices가 지금의 한 단계 판정과 같다. STOP_BASELINE_REGRESSED는 앞 단계 시험으로 확인(파일 쓰기 포함, 지금 1411~1416행 단언 유지).
4. check-full 중 작업 폴더가 바뀌면 STOP_WORKTREE tree_changed_after_judge.
5. check-full은 stage pre·status OK가 아니면, 또 judge-N.parsed.json이 PASS가 아니면 STOP_INTERNAL.
6. write-result: PASS인데 stage pre → STOP_INTERNAL full_not_run(READY 아님). stage 키 없음·checks status≠OK도 같다. PASS·stage full → 지금처럼 READY_TO_MERGE. stage pre의 FAIL·TIMEOUT도 result.json이 써진다.
6-1. argparse: `run_main(["main-compare", …, "--name", "check-full-1"])`이 0과 main-check-full-1.json을 내고, `run_main(["check-full", …])`이 인자 해석을 지난다.
7. fix-prep: stage pre면 "전체 시험은 이 회차에서 아직 돌지 않았다" 줄이 있고, stage full이면 없다.
8. 병합 재시험: rebase_and_retest 경로의 merge-tests.json에 full.ran이 채워진다(with_full 기본값 유지 확인).
9. dev-run.ps1 정적 시험: Invoke-Pipeline 본문에서 `@('check', ` < `'judge-prep'` < `@('parse-judge', ` < `@('check-full', ` 순서, `('check-full-' + $attempt)` Test-Records 줄 존재, 파일 전체에 `Complete-Run 'PASS'` 1번이고 `@('check-full', ` 뒤, `@('parse-judge', `와 `('check-full-' + $attempt)` 사이에 judge_fail_after_fix와 `Complete-Run $parsed.Status`, Invoke-Pipeline 안 'main-compare' 2번·Invoke-FixPass 3번·checks_failed_after_fix 2번.
10. judge-prompt.md에 8번 문장이 있다.

바꿔도 되는 기존 단언: 먼저 `run_checks`·`run_test_checks`·`cmd_check`·`cmd_write_result`·`READY_TO_MERGE`·`NEEDS_APPROVAL`·`side_effect`·`judge-prep`·`'check'`·`Complete-Run 'PASS'`·`judge-prompt` 낱말로 test_dev_pipeline.py와 test_dev_pipeline_api_route.py 전체를 grep해 목록을 만들고, 새 순서 때문에 깨지는 것만 새 순서에 맞게 고친다(약화·삭제·skip 금지). 보고에 그 목록과 줄마다 이유를 쓴다. 후보: test_dev_pipeline.py 549~567행(run_checks with_tests=False 뒤 write-result PASS → NEEDS_APPROVAL)·1369~1389행(side_effect=[target, full] 뒤 READY_TO_MERGE), 1743~1761·1764~1776·1796~1797행, 1024·1045행 check 호출. 이런 단언을 고칠 때 checks-N.json에 stage를 손으로 쓰지 말고 check-full(run_unittest 모의)을 거쳐 stage full에 이르게 하며, 잠금을 'stage가 pre일 때만 막기'로 약하게 바꾸지 않는다.

실행 명령은 이 두 줄만, 글자 그대로:
`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`
`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py"`
전체 스위트·dev-run·dev-queue·dev-merge는 돌리지 않는다.

## 지켜야 할 것
- 위 파일 밖은 손대지 않는다. 금지: dev-queue.ps1·dev-merge.ps1·commit-docs.ps1·register-dev-tasks.ps1·authority-paths.txt·builder-rules.md·sdk_agent.py·.claude/·CLAUDE.md·정책·상태·workspace/outputs/dev-runs/ 실제 기록.
- 바꾸지 않는다: TARGET_TIMEOUT_S·FULL_TIMEOUT_S·수정 회차 수(1번)·evaluate_tests 판정 규칙·기준선 규칙(BASELINE_ROSE_STOP 등)·메인 보호 창(06:10~06:40)·권한 분류·Judge 확인 항목 G1~G9·API 경로.
- 줄바꿈: 바꾸는 파일 모두 git i/lf, 작업 트리 CRLF. 일괄 변환 금지. 보고에 `git diff --ignore-cr-at-eol --stat`.
- 주문·키움·정책·상태·일지·원장·예약과 무관. auto_core.py·kiwoomcli 실행 금지.
- 판단이 안 되면 worktree 루트에 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 보고 docs/claude/devq-judgefirst-report.md
- (a) 바꾼 함수·줄(파일:행)
- (b) 새 흐름(앞 단계 → Judge → check-full) 한 단락과 종료 코드 표
- (c) 두 시험 명령의 출력 마지막 3줄 그대로, 추가한 시험 이름. '예상'·'미실행' 문장 금지
- (d) 고친 기존 단언 목록과 이유(없으면 '없음')
- (e) 병합 재시험 경로(rebase_and_retest) 불변 확인
- (f) `git diff --ignore-cr-at-eol --stat` 출력 그대로
- (g) 권한 표지 4종 줄 변경 없음
수량·금액·주문 표지 문자열을 적지 않는다.
