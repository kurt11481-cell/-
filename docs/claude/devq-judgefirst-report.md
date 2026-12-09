---
id: devq-judgefirst-report
title: "개발 큐 검사 순서 — 대상 시험 → Judge → 전체 시험 (B1) — Builder 보고"
date: 2026-12-09
source: "docs/claude/devq-judgefirst-builder-prompt.md (md5 0f8c94260e91021b13bbccb49cf3a666), 기준 ef4c8cf"
worktree: ".claude/worktrees/devq-judgefirst · 브랜치 worktree-devq-judgefirst (커밋·push·병합 없음)"
---

## (a) 바꾼 함수·줄 (행 번호는 작업 트리 기준)

tools/dev_pipeline/devpipe.py
- 990 `test_summary` (새 도우미): 옛 999~1011행(notices 분리·BASELINE_REGRESSED_TXT 쓰기·요약 dict)을 옮김. `full`이 None이면 요약 `full` = `{"status": "PENDING"}`.
- 1011 `run_test_checks(..., with_full=True)`: False면 전체 시험을 부르지 않고 `evaluate_tests(..., full=None, ...)`로 판정(도우미 경유).
- 1941 `run_checks`: checks-N.json에 `"stage": "pre"`, 시험은 `with_full=False`.
- 1972 `cmd_check`: 그대로(run_checks를 거쳐 앞 단계로 돎).
- 1984 `run_full_stage` (새): 기준선(load_baseline_for_check) → 전체 시험만(FULL_SUITE_PATTERN, FULL_TIMEOUT_S, attempt-N/full) → 도우미로 판정(대상 = checks-N.json 대상 요약, 스키마 = `{"result": tests.schema}`, def_changes = []) → `inspect_tree` diff_hash 대조(다르면 STOP_WORKTREE `tree_changed_after_judge`) → checks-N.json의 tests·status·최상위 reasons를 채우고 `stage` `full`. Stop이면 status·사유를 checks-N.json에 남긴다.
- 2014 `cmd_check_full` (새): checks-N.json이 status OK·stage pre가 아니면 STOP_INTERNAL `checks_not_pre_ok`, judge-N.parsed.json이 ok·PASS가 아니면(파일 없음 포함) STOP_INTERNAL `judge_not_pass`. 출력 `CHECK_FULL <status> attempt=N class=… new_failures=… reason=…`.
- 2183 `cmd_fix_prep`: stage pre면 "Other check reasons" 아래 "- 전체 시험은 이 회차에서 아직 돌지 않았다(Judge가 먼저 돈다)." 한 줄.
- 2268 `cmd_write_result`: `--status PASS`라도 마지막 checks-N.json이 status OK·stage full·`tests.full.ran` 정수(bool 제외)가 아니면 STOP_INTERNAL, 사유 맨 앞 `full_not_run`(2293행). result.json·LATEST.json 키는 그대로.
- 2592 `main-compare --name` choices에 `check-full-1`·`check-full-2`, 2597 등록 루프에 `check-full`(kw `CHECK_FULL`, attempt 1·2).
- 그대로: `cmd_judge_prep`(status OK만 봄 → stage pre 허용), `rebase_and_retest`의 `run_test_checks` 호출(기본값 with_full=True), `evaluate_tests`, TARGET_TIMEOUT_S·FULL_TIMEOUT_S, 기준선 규칙.

tools/dev-run.ps1 (Invoke-Pipeline 루프, 589~619행)
- parse-judge 코드 1 → 지금처럼 1회차 수정 / 2회차 FAIL `judge_fail_after_fix`. 코드 2 이상 → `Complete-Run $parsed.Status …` 그대로.
- 코드 0(PASS) → `Test-Records ('check-full-' + $attempt)` + Stop-RecordChanged 줄(602~603) → `main-compare --name ('check-full-' + $attempt)`(604) → `check-full`(606) → 0이면 `Complete-Run 'PASS'`(607, 파일 전체 1번) · 1이면 1회차 수정 / 2회차 FAIL `checks_failed_after_fix` · 그 밖은 `Complete-Run $full.Status ($attempt - 1) (Get-LineReason $full.Line)`. 파일 전체 ASCII·CRLF 유지.

tools/dev_pipeline/judge-prompt.md 11행: 지시문 8번 문장 한 줄 추가(기존 줄 변경 없음).
tools/dev_pipeline/README.md 10행(흐름)·91행(재시도)을 새 순서로 고치고 92행에 check-full·stage·full_not_run 한 줄.

## (b) 새 흐름과 종료 코드

check(앞 단계: 범위·보호 경로·위생·대상 시험·스키마 감사·시험 정의 변화, checks-N.json `stage` pre, `tests.full` PENDING)가 OK면 judge-prep → Judge → parse-judge. Judge FAIL이면 전체 시험(약 26분)을 건너뛰고 지금처럼 수정 회차(1번)로 간다. Judge PASS면 메인 체크아웃을 다시 비교하고 check-full이 전체 시험만 돌려 지금과 같은 규칙으로 판정한다(앞 단계 OK 입력에서 최종 status·reasons·new_failures·notices가 한 단계 판정과 같음 — 시험 `test_two_stages_give_the_one_stage_verdict`). check-full OK일 때만 write-result PASS → READY_TO_MERGE(권한 등급이면 NEEDS_APPROVAL). 그 밖의 경로로 PASS가 오면 `full_not_run` 잠금이 막는다. 기준선 알림은 notices로 남고 재시도 사유가 되지 않는다. STOP_BASELINE_REGRESSED는 앞 단계에서 나고 목록 파일도 그때 쓴다.

| 명령 | 0 | 1 | 2 |
|---|---|---|---|
| check | OK → judge-prep | RETRYABLE → 1회차 수정 / 2회차 FAIL checks_failed_after_fix | STOP_* 등 → Complete-Run 그 상태 |
| parse-judge | PASS → check-full 단계 | FAIL → 1회차 수정 / 2회차 FAIL judge_fail_after_fix | JUDGE_ERROR·STOP → Complete-Run 그 상태 |
| check-full | OK → Complete-Run PASS | RETRYABLE → 1회차 수정 / 2회차 FAIL checks_failed_after_fix | STOP_INTERNAL(checks_not_pre_ok·judge_not_pass)·STOP_WORKTREE(tree_changed_after_judge)·STOP_TESTS_DID_NOT_RUN 등 → Complete-Run 그 상태 |
| write-result | READY_TO_MERGE·NEEDS_APPROVAL | 그 밖(STOP_INTERNAL full_not_run 포함) | — |

## (c) 시험 출력 (마지막 3줄 그대로)

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`
```
Ran 174 tests in 315.117s

OK
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py"`
```
Ran 47 tests in 50.023s

FAILED (failures=1)
```
이 실패 1건은 `PickRouteTests.test_repository_switch_is_off`(test_dev_pipeline_api_route.py 257~259행)다. 저장소의 docs/claude/devq-api-route.json이 꺼짐 값이기를 단언하는데, 그 파일은 기준 ef4c8cf에서 이미 켜짐(커밋 63f3819, 2026-11-25 사장 카드로 켬)이라 이번 변경과 무관하게 기준에서도 실패한다. 이 변경은 그 파일과 그 시험을 건드리지 않았다(지시문 범위 밖이라 고치지 않음).

추가한 시험(test_dev_pipeline.py `JudgeFirstTests`, 1453행~): test_pre_stage_runs_no_full_suite · test_check_full_runs_only_the_full_suite · test_two_stages_give_the_one_stage_verdict(새 실패 없음/있음, RAN_DECREASED, SKIPPED_INCREASED, EXPECTED_FAILURES_INCREASED, TEST_TIMEOUT:full, STOP_TESTS_DID_NOT_RUN full, 기준선 schema PASS, 기준선 알림 +1 → READY_TO_MERGE·줄 끝 baseline=…) · test_baseline_regressed_stops_in_the_pre_stage · test_tree_change_during_check_full_stops · test_check_full_needs_pre_ok_and_judge_pass · test_write_result_lock · test_cli_names · test_fix_prep_notes_the_full_suite_only_in_the_pre_stage · test_merge_retest_still_runs_the_full_suite · test_dev_run_order · test_judge_prompt_says_full_runs_after. 도우미 `unit_result`(794행).

## (d) 고친 기존 단언

먼저 지시문 낱말(run_checks·run_test_checks·cmd_check·cmd_write_result·READY_TO_MERGE·NEEDS_APPROVAL·side_effect·judge-prep·'check'·Complete-Run 'PASS'·judge-prompt)로 두 시험 파일을 grep한 목록:
- test_dev_pipeline.py 97, 139, 555~567, 618~630, 1180, 1247, 1373~1385, 1395~1417, 1747, 1769, 1796~1800, 1925, 1971 / test_dev_pipeline_api_route.py 95, 418~437, 540, 583, 960.

그중 새 순서 때문에 깨지는 것만 고쳤다(약화·삭제·skip 없음, checks-N.json에 stage를 손으로 쓰지 않고 check-full을 거침):
1. `ParseJudgeTests.test_class_ok_false_makes_authority`(549행~): `run_checks(..., with_tests=False)` 뒤 write-result PASS → NEEDS_APPROVAL을 단언했으나, 이제 전체 시험 없이는 `full_not_run`으로 막힌다. 바꿈: baseline.json을 load_baseline_for_check가 받는 꼴(base·python·method)로 쓰고, run_unittest·run_schema_audit 모의로 앞 단계 run_checks → parse-judge(class_ok=false) → `cmd_check_full`(모의) → write-result. 기존 단언(JUDGE 줄, NEEDS_APPROVAL, authority, JUDGE_CLASS_OK_FALSE, 요약·_pending 파일)은 모두 그대로.
2. `BaselineWatchCheckTests.test_warning_keeps_status_and_shows_in_line_and_summary`(1393행~): parse-judge 뒤 write-result PASS → READY_TO_MERGE를 단언. 바꿈: 그 사이에 `cmd_check_full`(모의, 코드 0)을 넣음. 이를 위해 도우미 `baseline()`(1380행~)에 python·method 키를 더함(check-full이 baseline.json을 load_baseline_for_check로 읽기 때문). 기존 단언(OK·reasons 없음, READY_TO_MERGE, 줄 끝 baseline=…, 요약 사유, 목록 파일 없음)은 그대로.
- 깨지지 않아 그대로 둔 것: 1373행 `side_effect=[target, full]`(앞 단계는 첫 값만 씀, 단언 불변), 1411~1428행, 1743~1761·1764~1776행(새 Test-Records 줄도 같은 두 줄 꼴이라 개수 단언 성립), 1796~1797행, 1024·1045행 check 호출, test_dev_pipeline_api_route.py 전부(437행 키 집합 단언 — result.json에 새 키 없음).

## (e) 병합 재시험 경로 불변

`rebase_and_retest`(devpipe.py)의 `run_test_checks(moved, baseline, run_dir / "merge-tests", ...)` 호출은 한 글자도 바꾸지 않았고, `with_full` 기본값이 True라 대상+전체 시험을 함께 돈다. 시험 `test_merge_retest_still_runs_the_full_suite`가 docs 커밋으로 base가 움직인 rebase 병합에서 merge-tests.json `full.ran`이 0보다 큰 정수임을 확인한다. ff 병합은 재시험이 없으므로 write-result 잠금이 마지막 관문이다.

## (f) `git diff --ignore-cr-at-eol --stat`

```
 .../tests/test_dev_pipeline.py                     | 286 ++++++++++++++++++++-
 tools/dev-run.ps1                                  |  21 +-
 tools/dev_pipeline/README.md                       |   5 +-
 tools/dev_pipeline/devpipe.py                      | 102 ++++++--
 tools/dev_pipeline/judge-prompt.md                 |   1 +
 5 files changed, 393 insertions(+), 22 deletions(-)
```
(이 보고 파일은 추적 전 새 파일이라 위 stat에 없다.) 줄바꿈: 바꾼 파일 모두 작업 트리 CRLF 유지(LF만인 줄 0), dev-run.ps1 비ASCII 바이트 0. test_dev_pipeline_api_route.py는 고치지 않았다.

## (g) 권한 표지

주문 표지·수량 권한 표지·실행 수량 표지·정지 스위치 키 4종이 들어간 줄은 추가·수정·삭제하지 않았다. 권한 경로(authority-paths.txt) 목록 파일도 건드리지 않았다. 키움·주문·정책·상태·일지·원장·예약과 무관하다.
