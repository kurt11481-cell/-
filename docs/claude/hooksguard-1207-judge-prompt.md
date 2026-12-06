---
id: hooksguard-1207-judge-prompt
title: "hooksguard-1207 — 읽기 전용 Judge 지시문"
date: 2026-12-07
class: "Opus 5.5 · xhigh · Worktree 끔 · 파일 수정 금지(보고서 1개만)"
---

# Judge: hooksguard-1207

- 먼저: 사장 병합을 기다리는 dev-run이 없고 Builder 기준 커밋 뒤 docs/claude 밖 커밋이 없는지 본다. 있으면 판정하지 않고 보고서 첫 줄에 적는다(VERDICT: FAIL).
- 이 세션은 파일을 고치지 않는다. 결과는 `docs/claude/hooksguard-1207-judge-report.md` 1개와 `docs/claude/_pending/hooksguard-1207-judge.txt`만 쓴다. 키움 도구·주문·비밀 읽기·apply 금지.
- 읽기: CLAUDE.md, docs/claude/code-review-2026-12-06.md 1절 N-3, hooksguard-1207-builder-prompt.md, Builder worktree(`.claude/worktrees/hooksguard-1207`)의 allowed_files 전부, 메인 `.claude/settings.json`, builder-report.

## 확인 항목 (각각 PASS/FAIL + 근거 파일:줄)
- J1 바뀐 파일이 allowed_files 안뿐(`git -C <worktree> status --porcelain`). `.claude/**`는 worktree에서도 바뀌지 않음.
- J2 제안 settings: 메인 settings.json(sha256 907325f48e52a5a45bfa8e73de9bb5db7e451fabd1982d2b794807d92f3b7e2f) 대비 `git diff --no-index` = `-` 1줄(50행 쉼표) · `+` 2줄뿐. allow·ask·deny 28줄·hooks·worktree·effortLevel 바이트 동일. `defaultMode`·`bypassPermissions`·`additionalDirectories` 없음. ASCII·CRLF.
- J3 패턴 판정: 공식 permissions 문서(code.claude.com/docs/en/permissions)의 'Where a pattern anchors'·Edit 규칙 적용 범위 문장과 best-practices의 'deny는 모든 모드에서 유지' 문장을 인용해 (a) 메인 체크아웃 세션에서 `.claude/hooks/kiwoom_order_block.py`·`worktree_base_warn.py`가 매칭됨 (b) worktree 세션에서는 그 worktree의 hooks가 매칭됨(메인 hooks는 아님 — 남은 위험으로 적었는지) (c) `docs/claude/**`·`_dev-queue`·`_pending`·`workspace/**`는 매칭되지 않음 (d) Bash가 실행한 스크립트의 직접 쓰기는 막지 못함이 보고서 '남은 위험'에 있음. 메인 `.claude/settings.local.json`과 사용자 전역 설정(읽을 수 있으면)에 hooks 편집을 여는 allow가 없는지 본다.
- J4 기존 테스트 3개 diff = 상태 1개 추가뿐(test_kiwoom_order_block_hook.py 344행 분기 1개, test_room_pc_link_settings.py 108행 허용 바이트 1개, test_dev_pipeline.py test_settings_json_p9 extra_deny 허용 집합 1개). 단언 약화·skip 0. 새 테스트가 지시문 ②(a)~(e)를 모두 단언.
- J5 병합 전(라이브 = 기준)·병합 뒤(임시 폴더에 제안 settings를 `.claude/settings.json`으로) 두 상태에서 `test_hooksguard_settings.py`·`test_kiwoom_order_block_hook.py`·`test_room_pc_link_settings.py`·`test_dev_pipeline*`·`test_approval_human_check*`·`test_auto_core.py`·`test_reconcile_broker_state.py`·`test_portfolio_exposure_judge_fixes.py`를 직접 실행, 기준선 대비 새 실패 0.
- J6 병합 스크립트: 커밋 전 테스트·실패 시 되돌리고 멈춤, 'docs/claude 밖 변경이면 멈춤', push 없음, 복사 목록이 지시문 ③과 같음, ASCII 전용, 되돌리기 줄 있음, 권한 표지 4종 글자 줄 0.
- J7 연결표 ②③⑤ 원문 행 대조(병합 뒤 행 번호).

보고서에 `base: <기준 커밋>`과 `## merge-sha256`(복사 목록 7개 + 설계 경로 2개 sha256만, 그 밖 경로 금지)을 적고 — 해시 줄은 `<소문자 64자><공백 2칸><저장소 상대 경로(/)>` 한 줄씩, `base:`는 40자 전체 커밋 — **마지막 비지 않은 줄**을 `VERDICT: PASS | PASS_WITH_FIX | FAIL`로 한다. PASS가 아니면 병합하지 않는다.
