---
id: devq-judgefirst-judge-prompt
title: "devq-judgefirst 독립 Judge (읽기 전용)"
date: 2026-12-09
class: "수동 경로 Judge. Builder와 다른 세션, 읽기만(시험 실행이 필요하면 아래 두 줄만)"
source: "docs/claude/devq-judgefirst-builder-prompt.md, docs/claude/dev-queue-judge-first-proposal-2026-12-09.md"
---

Builder worktree의 diff(기준 커밋 대비)를 읽고 아래 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓴다. 결과는 docs/claude/devq-judgefirst-judge-report.md 한 파일로 쓰고(이 파일만 쓴다), 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`이다.

1. diff가 허용 파일뿐이다: devpipe.py, dev-run.ps1, judge-prompt.md, dev_pipeline/README.md, test_dev_pipeline.py, docs/claude/devq-judgefirst-report.md (+ test_dev_pipeline_api_route.py는 깨진 단언을 새 순서에 맞게 고친 경우만).
2. READY_TO_MERGE·NEEDS_APPROVAL은 Judge PASS와 전체 시험이 돈 뒤에만 나온다: dev-run.ps1에서 Complete-Run 'PASS'는 파일 전체에 1번이고 check-full 종료 0 뒤에만 있다. write-result는 checks status≠OK·stage 없음·stage pre·tests.full.ran 정수 아님에서 모두 STOP_INTERNAL full_not_run. check-full은 judge-N.parsed.json PASS를 요구한다. ff 병합은 재시험이 없어(devpipe.py 2426~2427행) 이 잠금이 마지막 관문이다.
2-1. main-compare `--name` choices에 check-full-1·2, check-full 명령 등록(kw CHECK_FULL), 둘 다 argparse 시험이 있다.
3. 판정 동일성: 앞 단계가 OK인 입력에서 앞 단계+check-full의 최종 status·reasons·new_failures·notices가 지금 한 단계 판정과 같다(앞 단계가 OK가 아니면 그 결과가 최종). evaluate_tests 규칙·문턱·timeout 상수 불변. check-full은 대상 시험·스키마 감사를 다시 돌리지 않고 저장값을 쓰며, 기준선 schema PASS run이 SCHEMA_FAIL로 바뀌지 않고 기준선 알림이 RETRYABLE을 만들지 않는다(시험으로 확인).
4. 병합 재시험(rebase_and_retest)은 전체 시험을 그대로 돈다(with_full 기본 True, 호출 불변).
5. check-full 끝의 diff_hash 재확인, stage pre·OK가 아니면 STOP_INTERNAL, 새 단계 앞 Test-Records·main-compare가 기존 형식으로 있다.
6. 수정 회차는 지금처럼 1번이다. Judge FAIL·check 실패·check-full 실패 각각 1회차는 수정, 2회차는 FAIL. fix-prep의 stage pre 안내 줄.
7. judge-prompt.md는 지시된 한 문장 추가뿐이고 G1~G9·기존 문장 불변.
8. 기존 단언 변경은 새 순서에 맞춘 것뿐이다(약화·삭제·skip 없음, 보고 (d)와 diff 대조). 기존 시험 수정이 checks-N.json에 stage를 손으로 써서 잠금을 돌아가지 않는다. result.json·LATEST.json 키 집합이 그대로다. 추가 시험이 지시문 목록 1~10을 덮고, 새 분기를 빼면 실패하는 구조다.
9. dev-run.ps1 ASCII, 바꾼 파일 줄바꿈 원래대로(CRLF 일괄 변환 없음).
10. 주문·키움·정책·상태와 무관, 새 외부 호출·파일 삭제 없음. 보고 (a)~(g)가 있고 수량·금액·표지가 없다.

시험을 직접 돌려야 확인되는 항목만 이 두 줄을 쓴다:
`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"`
`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline_api_route.py"`
보고 파일 밖은 고치지 않는다.
