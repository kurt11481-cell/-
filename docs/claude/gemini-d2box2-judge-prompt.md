---
id: gemini-d2box2-judge-prompt
title: "gemini-d2box2 독립 Judge (읽기 전용) — 고침 차례 재판정"
date: 2026-12-15
class: "수동 경로 Judge. Builder와 다른 세션, 읽기만(시험 실행은 가능)"
source: "docs/claude/gemini-d2box2-builder-prompt.md, docs/claude/gemini-d2box-builder-prompt.md, docs/claude/gemini-d2box-judge-prompt.md, docs/claude/gemini-d2box2-proposal-2026-12-15.md (본 저장소 E:\사업\##금동한\코덱스저장소\docs\claude\ 에서 읽기만 — 커밋 전) · 첫 Judge 보고 .claude/worktrees/gemini-d2box-judge/docs/claude/gemini-d2box-judge-report.md"
---

Builder worktree(`.claude/worktrees/gemini-d2box`, 브랜치 worktree-gemini-d2box, 기준 cfe3beab7c98c9d82b53f6329218efa558b8e77c, 작업 트리 변경·커밋 없음)를 **처음부터 다시** 본다. 항목마다 PASS/FAIL과 근거(파일:행)를 표로 쓰고, 결과는 자기 worktree의 `docs/claude/gemini-d2box2-judge-report.md` 한 파일로만 쓴다. 마지막 비지 않은 줄은 `VERDICT: PASS` 또는 `VERDICT: FAIL — <최소 수정 목록>`.

A. 첫 Judge 지시문(`gemini-d2box-judge-prompt.md`) 1~9번을 그대로 다시 한다. 단 4번의 판정 규칙은 아래 B로, 4번의 JSON '순번·참/거짓만'은 '순번·라벨·참/거짓'으로, 7번 (c) 기준선은 첫 Judge 보고 인용(파일:줄 표시)으로 읽는다.

B. 고친 판정(gemini-d2box2 지시문 2절):
1. PASS는 'T1·T2·T3·T4·T5(127.0.0.1과 LAN 있으면 LAN)·T7·T6.M(표식)이 **모두** control 성공·상자 차단(T6.M·T7은 winerror 5) + PROBE_END + 종료 0 + 수신기 0 + box_facts 맞음 + leftover 0 + is_expected_user 참'일 때만. 이 중 control 실패가 하나라도 있으면 PASS가 아님. 코드 경로를 따라가 PASS로 새는 길이 없는지 본다.
2. T6.D\*: control winerror 5 → 판정 밖(`account_blocked`), control 그 밖 오류 → UNPROVEN, control 성공·상자 5 → 증명·`account_readable_labels`, control 성공·상자 성공 → BOX_FAIL, control 성공·상자 다른 오류 → UNPROVEN. **control 차단 예외가 T6.D 밖으로 번지지 않는지** 본다.
3. 파일 읽기·쓰기 탐침이 `open()`이 아니라 Win32 오류 번호가 나오는 길(`_winapi.CreateFile` 등)인지, 그 번호를 실제로 판정에 쓰는지.
4. `--deny-read <라벨>=<경로>` 꼴 검사(틀리면 종료 2·상자 안 만듦)와 JSON에 경로 글자가 없음(라벨만).
5. ps1: 대표 파일을 관리자 창에서 읽어지는 파일(Leaf)로 고름, 라벨 9종과 자리가 지시문 3절 1번대로, agy 사전 확인이 작업 등록보다 앞, `NO_RESULT`·`ACCOUNT_READABLE`·`ACCOUNT_BOUNDARY`(BROKEN·UNMEASURED·HOLDS 규칙이 3절 3번대로) 출력, 경로·사장 계정 이름 글자 없음, 첫 판 나머지 성질 그대로(첫 Judge 5번).
6. 시험 16~25번이 있고 고친 두 시험의 기대값이 맞음, 기대값만 고친 시험 목록이 보고와 맞음. 두 명령(글자 그대로)을 직접 돌림: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"`, `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini*"` — 새 실패 0, 기준선(첫 Judge 보고의 깨끗한 cfe3bea 957 OK) 대비 새 FAIL/ERROR 0, 건너뛰기 아님.
7. 보고서에서 판정을 풀이한 곳 모두가 B와 같고, '대리 증명' 문장이 있고, `## 연결표` 줄 번호가 고친 코드와 맞음. '바뀌는 행동' 두 줄은 각각 본 저장소 `docs/claude/gemini-d2-prereg-2026-12-15.md:155`와 `docs/claude/gemini-d2box2-proposal-2026-12-15.md`의 '## 3.' 줄에서 확인.
8. 바뀐 파일이 첫 지시문 1절 다섯 개 안이고, authority-paths.txt는 첫 판 덧붙임 그대로.

C. 새 위험이 보이면 FAIL 대신 '권고'로 적는다.

보고 파일 밖은 고치지 않는다. 커밋 없음.
