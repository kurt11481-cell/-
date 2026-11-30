---
id: room-pc-link-1130-judge-prompt
title: "room-pc-link-1130 — 읽기 전용 Judge 지시문"
date: 2026-11-30
class: "Opus 5.5 · xhigh · Worktree 끔 · 파일 수정 금지(보고서 1개만)"
---

# Judge: room-pc-link-1130

- 이 세션은 파일을 고치지 않는다. 결과는 `docs/claude/room-pc-link-1130-judge-report.md` 1개와 `docs/claude/_pending/room-pc-link-1130-judge.txt`만 쓴다. 키움 도구·주문·비밀 읽기·apply 금지.
- 읽기: CLAUDE.md, docs/claude/room-pc-link-proposal-2026-11-30.md 4절, room-pc-link-1130-builder-prompt.md, Builder worktree(`.claude/worktrees/room-pc-link-1130`)의 allowed_files 전부, 메인 `.claude/settings.json`, builder-report.

## 확인 항목 (각각 PASS/FAIL + 근거 파일:줄)
- J1 바뀐 파일이 allowed_files 안뿐(`git -C <worktree> status --porcelain`).
- J2 제안 settings: 메인 settings.json 대비 기존 ask·deny·hooks·worktree·effortLevel 바이트 동일, 추가는 allow 8줄 + deny 2줄뿐. `defaultMode`·`bypassPermissions`·`auto` 없음.
- J3 allow 8줄 각각에 대해 우회 시나리오를 시험: 꼬리 와일드카드 없음, Bash/PowerShell 줄은 정확 일치라 인자 덧붙이기가 매칭되지 않음(공식 permissions 문서 규칙 인용), `Edit(/docs/claude/_room-outbox/**)`가 `_dev-queue`·`_pending`·코어 입력·헌법 경로와 겹치지 않음, WebFetch는 도메인 한정. 허용 2줄이 실행하는 `validate_schema_contracts.py`와 `validation_common.py`에 파일 쓰기·네트워크·subprocess가 없는지 확인하고, 두 파일 Edit를 ask에 더할지(강화) 남은 위험으로 둘지 판정한다. 메인 `.claude/settings.local.json`과 사용자 전역 설정(읽을 수 있으면)에 더 넓은 allow가 없는지 본다. `mcp__*__kiwoom_commands` 가운데 와일드카드가 deny에서 실제 매칭되는지 실측한다.
- J4 deny 추가 `mcp__*__kiwoom_commands`가 기존 kiwoom 훅 테스트·예약 작업 지시문과 충돌하지 않는지(kiwoom_commands 사용 여부를 docs/claude/scheduled-prompts·CLAUDE.md·스킬·tools/**·manage-us-stock-strategy/** 에서 grep; test_kiwoom_order_block_hook.py:286 기록 포함).
- J5 CLAUDE.md diff = Session hygiene 끝 1항목 추가뿐, 문안이 지시문 ②와 같은 바이트.
- J6 병합 뒤 상태(임시 폴더에 제안 settings를 `.claude/settings.json`으로)에서 `test_room_pc_link_settings.py`·`test_kiwoom_order_block_hook.py`·`test_dev_pipeline*`·`test_approval_human_check*`를 직접 실행, 기준선 대비 새 실패 0.
- J7 병합 스크립트: 커밋 전 테스트·실패 시 멈춤, push 없음, 복사 목록이 Builder ⑤ 목록(+merge.ps1·builder-report)과 같음, 되돌리기 줄 있음.
- J8 연결표 ②③⑤ 원문 행 대조(병합 뒤 행 번호).

보고서에 `base: <기준 커밋>`과 `## merge-sha256`(복사 목록 각 파일 sha256)을 적고, **마지막 비지 않은 줄**을 `VERDICT: PASS | PASS_WITH_FIX | FAIL`로 한다. PASS가 아니면 병합하지 않는다.
