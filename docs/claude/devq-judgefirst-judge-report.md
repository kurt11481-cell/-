---
id: devq-judgefirst-judge-report
title: "devq-judgefirst 독립 Judge 판정 (읽기 전용)"
date: 2026-12-09
judge_prompt: "docs/claude/devq-judgefirst-judge-prompt.md (md5 CD21564227F41B8C232902E49292FF02)"
target: "E:\\사업\\##금동한\\코덱스저장소\\.claude\\worktrees\\devq-judgefirst · 브랜치 worktree-devq-judgefirst · HEAD = 기준 ef4c8cf84a18cabb401ed79dccd56d4084ca8e65 (커밋 없음, 작업 트리 변경만)"
---

## 대상 파일 sha256 (2026-12-09 KST, 읽기만)

| 파일 | sha256 | 줄바꿈 |
|---|---|---|
| tools/dev_pipeline/devpipe.py | 65BC80FB33DA47D8B18DD8EA093588D4BCA104A57D8FBCA1844FD495EF4410FE | CRLF 2637 · LF만 0 |
| tools/dev-run.ps1 | 3970E030D5DAB669CBFE1D4FCA7DD16A09CE5FF336A469333B75C71209F4B21E | CRLF 675 · LF만 0 · 비ASCII 0 |
| tools/dev_pipeline/judge-prompt.md | 631AE788230983A711B551CCE06BBBA71DED0E5ECC46D842A8F5F9686C3C55CD | CRLF 40 · LF만 0 |
| tools/dev_pipeline/README.md | AAD8CF5A2830EEACFA9497F5905B1F0F4893C6FB030A3A2B419E9FF469DAC844 | CRLF 106 · LF만 0 |
| manage-us-stock-strategy/tests/test_dev_pipeline.py | DD29E6D7D59A63F2F9EDEC04D9543F09873E06DB5E21C541A9D5F50A66EB0832 | CRLF 2325 · LF만 0 |
| docs/claude/devq-judgefirst-report.md | 7F7785B3C2D0C6A6F41A26E3F4F712AF36AA7CAA0D416EECB903594BCE17C014 | CRLF 88 · LF만 0 |

6개 모두 지시된 값(65BC80FB…10FE, 3970E030…B21E, 631AE788…55CD, AAD8CF5A…C844, DD29E6D7…0832, 7F7785B3…C014)과 같다.

## 판정표

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | diff가 허용 파일뿐 | PASS | `git status --short --untracked-files=all`: M 5개(test_dev_pipeline.py, dev-run.ps1, README.md, devpipe.py, judge-prompt.md) + ?? docs/claude/devq-judgefirst-report.md뿐. test_dev_pipeline_api_route.py·docs/claude/devq-api-route.json은 `git diff --stat ef4c8cf -- …` 출력 없음(변경 없음). |
| 2 | PASS 결과는 Judge PASS + 전체 시험 뒤에만 | PASS | dev-run.ps1: `Complete-Run 'PASS'`는 파일 전체에 607행 1번, `@('check-full', …)`(606행) 종료 0 뒤에만. 옛 590행(parse-judge 0 → PASS)은 지워지고 599행 `if ($parsed.Code -ne 0) {…}` 다음 601~617행 check-full 단계. devpipe.py 2287~2295: write-result PASS라도 checks status≠OK·stage≠"full"(키 없음 포함)·tests.full.ran이 bool이거나 int 아님이면 STOP_INTERNAL, 사유 맨 앞 full_not_run(2313). devpipe.py 2019~2025 cmd_check_full: checks OK·stage pre 아니면 checks_not_pre_ok, judge-N.parsed.json ok·PASS 아니면(파일 없음 포함) judge_not_pass. |
| 2-1 | CLI 등록 | PASS | devpipe.py 2592: main-compare `--name` choices에 check-full-1·check-full-2. 2597~2598: 등록 루프에 ("check-full", cmd_check_full, "CHECK_FULL"), attempt choices (1, 2). 시험 test_cli_names(main-check-full-1/2.json 생성, check-full 인자 해석, --attempt 3 SystemExit). |
| 3 | 판정 동일성 | PASS | test_summary(990~1008)가 옛 999~1011행을 그대로 옮김(evaluate_tests 670~709 불변, 상수 불변). 앞 단계 OK ⇒ 트리 retryable·대상·스키마·def 사유 모두 없음 ⇒ check-full이 저장된 대상 요약(evaluate_tests가 쓰는 pattern·ran·status·failures·timed_out 모두 저장, 999행)·`{"result": schema}`·def [] ·같은 baseline.json(load_baseline_for_check, cmd_check 1975와 같은 함수)으로 다시 판정하면 한 단계 판정과 같은 status·reasons·new_failures·notices가 나옴(손으로 따라가 확인: 정지 경로는 앞 단계 reasons 비어 있어 [stop 사유]만, notices는 정지 시 둘 다 없음). 기준선 schema PASS는 저장값 "PASS"로 다시 판정돼 SCHEMA_FAIL 안 남. 기준선 알림은 notices로 분리돼 RETRYABLE을 만들지 않음. 시험 test_two_stages_give_the_one_stage_verdict(9개 경우, 한 단계 run_test_checks와 직접 비교)·test_check_full_runs_only_the_full_suite(run_schema_audit 호출 시 AssertionError 모의, 호출 패턴 [FULL_SUITE_PATTERN]만). |
| 4 | 병합 재시험 불변 | PASS | rebase_and_retest 2450행 `run_test_checks(moved, baseline, …/merge-tests, collect_changes(…))` 호출 diff 없음, run_test_checks 기본 with_full=True(1011). 시험 test_merge_retest_still_runs_the_full_suite(merge-tests.json full.ran 정수 > 0). |
| 5 | diff_hash 재확인·정지·Test-Records 줄 | PASS | devpipe.py 1997~1999 inspect_tree diff_hash ≠ checks 값 → STOP_WORKTREE tree_changed_after_judge(시험 test_tree_change_during_check_full_stops). 2019~2020 stage pre·OK 아니면 STOP_INTERNAL. dev-run.ps1 602~603 `$changed = Test-Records ('check-full-' + $attempt)` + `if ($changed -ne '') { return (Stop-RecordChanged $changed) }` 기존 두 줄 꼴, 604~605 main-compare `('check-full-' + $attempt)`. 참고: 옛 흐름의 judge-prep(2048~2050)도 전체 시험 뒤 같은 diff_hash 대조를 했으므로 새 노출 위험은 없음. |
| 6 | 수정 회차 1번 | PASS | dev-run.ps1: check 1 → 1회차 수정/2회차 checks_failed_after_fix(568~576), parse-judge 1 → judge_fail_after_fix(590~598), check-full 1 → 1회차 수정/2회차 checks_failed_after_fix(608~616), 그 밖 Complete-Run $full.Status(617). devpipe.py 2182~2183 fix-prep stage pre 안내 줄(시험 test_fix_prep_notes_the_full_suite_only_in_the_pre_stage: pre면 있음, full이면 없고 새 실패 실림). |
| 7 | judge-prompt.md 한 문장 추가뿐 | PASS | diff = 11행 `+` 1줄(지시 문장과 글자 같음), 삭제·수정 0. G1~G9·22행 줄 불변. 시험 test_judge_prompt_says_full_runs_after. |
| 8 | 기존 단언 변경·키 집합·추가 시험 | PASS | 고친 기존 시험 2건(test_class_ok_false_makes_authority 551~569, test_warning_keeps_status_and_shows_in_line_and_summary 1393~1406): 기존 단언 삭제·약화 없음, 사이에 cmd_check_full(run_unittest 모의)을 넣어 stage full에 이름 — checks-N.json에 stage를 손으로 쓰지 않음(보고 (d)와 diff 일치). 손으로 checks를 고치는 곳은 test_write_result_lock의 음성 시험(stage 없음·ran None → STOP_INTERNAL 확인)뿐이라 잠금을 돌아가는 용도가 아님. result.json 키 추가 없음(2314~ 불변, extra_reasons는 reasons 값만). api_route 시험 437행 키 집합 단언 통과(47개 중 실패는 아래 1건뿐). 추가 시험이 지시문 시험 1~10을 덮음(test_pre_stage_runs_no_full_suite·…·test_judge_prompt_says_full_runs_after). |
| 9 | ASCII·줄바꿈 | PASS | dev-run.ps1 비ASCII 바이트 0. 바뀐 5파일 모두 LF만 줄 0. `git diff --stat`(CR 무시 없이)가 `--ignore-cr-at-eol --stat`과 같은 393+/22− → 줄바꿈 일괄 변환 없음. |
| 10 | 주문·키움·정책·상태 무관, 보고 (a)~(g) | PASS | diff에 주문·키움·정책·상태 경로, 새 외부 호출, 파일 삭제 없음(새 쓰기는 기존 checks-N.json뿐). 보고에 (a)~(g) 모두 있음, 수량·금액 수치와 권한 표지 문자열 없음. |

## 시험 실행 (Builder worktree에서, Judge 지시문의 두 줄만)

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`
```
Ran 174 tests in 299.567s

OK
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py"`
```
Ran 47 tests in 38.789s

FAILED (failures=1)
```
실패 1건 = PickRouteTests.test_repository_switch_is_off(259행). 기준에서도 이미 실패하는 것으로 확인:
- 기준 ef4c8cf의 docs/claude/devq-api-route.json = `"judge_enabled": true`(git show). 시험은 꺼짐 값(OFF)을 단언.
- 그 파일을 켠 커밋 63f3819(2026-11-25 16:30:08 +0900, "switch on dev-queue Judge API route")는 ef4c8cf의 조상(`git merge-base --is-ancestor` 0).
- Builder worktree에서 이 시험 파일과 스위치 파일은 기준 대비 diff 없음.
→ 이번 변경과 무관한 기존 실패. 시험 실행 뒤 Builder worktree 상태 변화 없음(status 동일).

## 남는 점 (판정에 영향 없음)

- test_dev_pipeline_api_route.py의 스위치 시험은 2026-11-25 사장 결정 이후 계속 실패하는 상태이므로, 별도 정리 안건으로 올릴 일이다(이 변경 범위 밖).

## 바뀔 조건

대상 6파일의 sha256이 위 값과 달라지거나, 병합 전 기준 ef4c8cf 이후 tools/ 아래 다른 변경이 들어오면 이 판정은 다시 해야 한다.

VERDICT: PASS
