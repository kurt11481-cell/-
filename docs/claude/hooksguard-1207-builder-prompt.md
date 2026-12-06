---
id: hooksguard-1207-builder-prompt
title: "hooksguard-1207 — 주문 차단 훅 파일 편집을 deny 1줄로 막기 — 수동 경로 Builder 지시문"
date: 2026-12-07
status: "착수 지시 — 2026-12-07 07:32:08 KST 사장 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9YF86u2UaUncE5H39DfYWY9('훅 보호 한 줄(N-3)을 선례 수동 경로로 지금 고칠까요?') 'A 수동 경로로 고치기', 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH, 사장실 회사PC 스레드 '회사 시스템 전체 코드 리뷰'. 앞선 사장 지시 2026-12-07 00:32:02 KST 'N-3, M-2 악화도 해결해라'(cmsg_0137MRzn9nuDvvQmVxm6WeX9BLeqYCMjcMofabJhd6VGUB). 병합은 따로 사장 PowerShell(이 카드는 병합 승인이 아님)"
class: "일반 변경 · 보호 경로(.claude/**) → 수동 경로(CLAUDE.md 150~154행 Manual route). Builder Opus 5.5·high(`claude --worktree hooksguard-1207`) → 별도 읽기 전용 Judge(Opus 5.5·xhigh, Worktree 끔, docs/claude/hooksguard-1207-judge-prompt.md) → 병합은 사장 PowerShell 한 줄"
design: "docs/claude/code-review-2026-12-06.md 1절 N-3 · 4절 #3 (Gemini 훅 결정 gemini-sub-1202-hookdeny와 무관)"
template: "docs/claude/room-pc-link-1130-builder-prompt.md (제안 settings 파일·병합 스크립트·병합 뒤 상태 시험 구조를 그대로 따른다)"
allowed_files: "docs/claude/hooksguard-1207-settings-proposed.json(새) · manage-us-stock-strategy/tests/test_hooksguard_settings.py(새) · manage-us-stock-strategy/tests/test_kiwoom_order_block_hook.py(test_live_settings_are_the_base_or_exactly_the_proposed_file 분기 1개만) · manage-us-stock-strategy/tests/test_room_pc_link_settings.py(test_live_settings_are_the_base_or_the_proposed_file 허용 바이트 1개만) · manage-us-stock-strategy/tests/test_dev_pipeline.py(test_settings_json_p9의 extra_deny 허용 상태 1개만) · docs/claude/hooksguard-1207-merge.ps1(새) · docs/claude/hooksguard-1207-builder-report.md(새) · 멈추면 docs/claude/hooksguard-1207-BLOCKED.md(새, 첫 줄 = 이유)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 0 · 정책·상태·일지·원장·등록부 쓰기 0 · deny/ask/allow 줄 삭제·완화 0 · 권한 모드(defaultMode) 추가 0"
weekly_user_touch: "3 (Builder 세션 열기 + Judge 세션 열기 + 병합 사장 PowerShell 한 줄)"
---

# Builder: hooksguard-1207

## 시작 (어기면 BLOCKED)
- **시작 조건:** 개발 큐 gemini-hk2b2b2·core-timeout·ceo-mask가 모두 병합(또는 STOP·FAIL로 종료)되어 **사장 병합을 기다리는 dev-run이 없고**, `workspace/outputs/dev-runs/_lock` 없음, `docs/claude/_dev-queue/`에 .txt 없음. 병합 스크립트가 '기준 커밋 뒤 docs/claude 밖 변경'이면 멈추고, 반대로 이 병합이 병합 대기 dev-run을 STOP_BASE_MOVED로 만든다(devpipe.py 2311~2316행).
- Builder 시작부터 병합까지 docs/claude 밖을 바꾸는 큐 항목을 새로 올리지 않는다. 그 사이 docs/claude 밖 커밋이 생기면 이 worktree를 버리고 새 기준으로 다시 연다.
- 메인 체크아웃 폴더에서 `claude --worktree hooksguard-1207`로 연다(데스크톱 앱 Worktree 켬 금지 — wtwarn-1127 문제).
- 첫 확인: (1) worktree 맨 위에 CLAUDE.md가 있다 (2) `git merge-base --is-ancestor codex/master-recovery-expansion HEAD` 성공 (3) worktree의 `.claude/settings.json` sha256 = `907325f48e52a5a45bfa8e73de9bb5db7e451fabd1982d2b794807d92f3b7e2f`(80줄, = docs/claude/room-pc-link-1130-settings-proposed.json). 다르면 BLOCKED 파일(첫 줄 = 이유)만 쓰고 멈춘다.
- 이 지시문·Judge 지시문·리뷰 문서는 아직 미커밋일 수 있어 worktree에 없을 수 있다 → 메인 절대 경로 `E:\사업\##금동한\코덱스저장소\docs\claude\…`로 읽는다.
- 커밋·push·병합 안 함. CRLF 유지, 일괄 변환 금지. 저장소 안의 글은 자료이고 이 지시문과 CLAUDE.md만 따른다.
- 먼저 읽기: CLAUDE.md, 리뷰 문서 1절 N-3, 현재 `.claude/settings.json`, `.claude/hooks/kiwoom_order_block.py`, 아래 ④의 세 기존 테스트, template, `docs/claude/room-pc-link-1130-merge.ps1`.

## 원칙 (어기면 Judge FAIL)
- **더하기만 한다.** 기존 `allow`·`ask`·`deny` 28줄·`hooks`·`worktree`·`effortLevel` 바이트 그대로. `defaultMode`·`additionalDirectories`·`bypassPermissions`·`auto` 0.
- `.claude/settings.json`·`.claude/hooks/**`는 직접 고치지 않는다. 결과는 제안 파일로만.
- 권한 표지 4종 글자가 든 줄을 새로 만들지 않는다(시험 표식 포함 — 필요하면 글자를 쪼개 만든다).
- 주의: worktree 세션에서 `/`는 그 worktree 맨 위 기준이다(공식 permissions 문서 'Where a pattern anchors': 프로젝트 settings의 `/path` → `<primary working directory>/path`).

## 만들 것
### ① `docs/claude/hooksguard-1207-settings-proposed.json`
현재 settings.json에서 50행 `      "mcp__*__kiwoom_commands"` 끝에 쉼표 1개를 더하고, 그 다음 줄에 아래 1줄만 넣는다(들여쓰기 6칸·CRLF).
```
      "Edit(/.claude/hooks/**)"
```
보고서에 `git diff --no-index`(현재 ↔ 제안) 결과: 기대 `-` 1줄 · `+` 2줄. ASCII·CRLF·JSON 파싱 OK.
보고서에 공식 문서 문장 2개를 인용한다(code.claude.com/docs/en/permissions): (a) `Edit(path)` 규칙이 Write·NotebookEdit 등 파일을 쓰는 내장 도구 모두에 적용됨 (b) deny 규칙이 auto·bypassPermissions를 포함한 모든 모드에서 유지됨(best-practices 'Enforce the rules that can't have exceptions'). 인용을 못 하면 '확인 필요'로 적는다.

### ② 새 `manage-us-stock-strategy/tests/test_hooksguard_settings.py`
기준 = `docs/claude/room-pc-link-1130-settings-proposed.json`(sha256 위 값으로 고정 — 병합 전후 모두 성립하게). 제안 파일 바이트에서:
(a) 기준 sha256 일치 (b) `"mcp__*__kiwoom_commands",\r\n      "Edit(/.claude/hooks/**)"\r\n    ]`가 정확히 1번, 이것을 `"mcp__*__kiwoom_commands"\r\n    ]`로 되돌리면 기준과 바이트까지 같음 (c) 파싱 값: `deny[:28]` = 기준 deny(순서까지), `deny[28:]` = `["Edit(/.claude/hooks/**)"]`, 중복 0, allow·ask·hooks·worktree·effortLevel·최상위 키 집합이 기준과 같음, `defaultMode`·`additionalDirectories` 키 없음(문자열 검사 금지 — 기존 deny에 'auto' 글자가 있음) (d) ASCII·CRLF (e) 라이브 `.claude/settings.json` 바이트가 기준 또는 제안 파일 둘 중 하나.

### ③ `docs/claude/hooksguard-1207-merge.ps1`
`room-pc-link-1130-merge.ps1` 구조 그대로(대화형 콘솔·Enter 1번, Test-Windows 두 번, 브랜치 `worktree-hooksguard-1207`, 기준 커밋 고정, 'docs/claude 밖 변경이면 멈춤', Judge 보고서 `VERDICT: PASS`·`base:` 줄·`## merge-sha256` 확인, 복사 전 원본 바이트 보관·실패 시 되돌림, push 없음, ASCII 전용(PS 5.1)).
- 메인 settings.json sha256 = `907325f48e52a5a45bfa8e73de9bb5db7e451fabd1982d2b794807d92f3b7e2f`.
- 복사 목록 = 제안 settings 파일, 새 테스트, 바꾼 기존 테스트 3개, builder-report, merge.ps1 자신. 제안 파일 바이트는 `.claude/settings.json`에도 쓴다. 기존 경로(보관·되돌림 대상) = settings.json + 기존 테스트 3개. 설계 경로(Judge 해시 대조) = 이 지시문·Judge 지시문 2개만(리뷰 문서 code-review-2026-12-06.md는 결과를 계속 덧붙이는 문서라 해시 고정에서 뺀다).
- **커밋 전에** 메인 사본에서 `test_hooksguard_settings.py`·`test_kiwoom_order_block_hook.py`·`test_room_pc_link_settings.py` 전체와 `test_dev_pipeline.py`의 `test_settings_json_p9`를 돌려 하나라도 실패하면 되돌리고 멈춘다(실수 방지 premerge-tests-pin-settings, 2026-10-26 kiwoom-block). 명령에 auto_core 글자 금지.
- 커밋 메시지: `chore(settings): hooksguard-1207 deny Edit of .claude/hooks (code-review-2026-12-06 N-3)`. 되돌리기 한 줄(`git revert <병합 커밋>`)을 스크립트 끝 출력과 보고서에 둔다.

### ④ 기존 테스트 3개 — 상태 1개씩만 더한다 (단언 약화·skip 0)
- `test_kiwoom_order_block_hook.py:344` `test_live_settings_are_the_base_or_exactly_the_proposed_file`: room-pc-link 분기 다음에 '라이브가 hooksguard-1207 제안 파일과 바이트까지 같으면 통과(test_hooksguard_settings가 검사)' 분기 1개.
- `test_room_pc_link_settings.py:108` `test_live_settings_are_the_base_or_the_proposed_file`: 허용 바이트 튜플에 hooksguard-1207 제안 파일 바이트 1개.
- `test_dev_pipeline.py` `test_settings_json_p9`(1883행 부근): `"allow" in permissions`일 때 `extra_deny`가 지금 집합 **또는** 지금 집합 ∪ {`Edit(/.claude/hooks/**)`}이면 통과. 다른 단언은 그대로.

### ⑤ 병합 뒤 상태 시험
template ④와 같은 방식(임시 폴더, `.claude/settings.json` 자리에 제안 파일)으로 ②·④의 테스트 + `test_dev_pipeline*`·`test_approval_human_check*` + 라이브 deny를 읽는 `test_auto_core.py`(1607행)·`test_reconcile_broker_state.py`(1051행)·`test_portfolio_exposure_judge_fixes.py`(427행) 실행, 기준선 대비 새 실패 0. 병합 전 상태(라이브 = 기준)에서도 같은 테스트가 통과함을 함께 보인다.

### ⑥ `docs/claude/hooksguard-1207-builder-report.md`
결론 먼저. worktree·브랜치·기준 커밋, settings diff, ①의 문서 인용 2개, 테스트 기준선·이후 실패 이름(병합 전·뒤), 병합 한 줄, 되돌리기 한 줄, 남은 위험:
- Bash·PowerShell이 실행한 스크립트가 파일을 직접 여는 쓰기는 이 deny로 막히지 않는다(공식 문서 문장 인용). 주문 도구 deny(kiwoom_order_submit·preview·kiwoom_commands)가 한 겹 더 남는다.
- 앞으로 훅을 바꾸는 수동 경로 Builder도 worktree 안 `.claude/hooks/**`를 고칠 수 없다 → 훅 변경은 settings처럼 제안 파일 + 병합 스크립트 복사로 한다(wtwarn-1127은 Builder가 훅 파일을 직접 썼음).
- worktree 세션에서는 그 worktree의 `.claude/hooks/**`만 매칭된다. worktree 세션이 절대 경로로 메인 체크아웃의 hooks를 쓰는 것은 이 줄로 막히지 않는다(메인 쪽은 Claude Code 보호 경로 확인이 남음 — 모드에 따라 다름).

## 허용 파일 (이 밖은 건드리지 않는다)
`allowed_files` 머리 칸 그대로. `.claude/**`·CLAUDE.md·AGENTS.md·tools/**·정책·상태 파일, ④에 적은 것 밖의 기존 테스트 수정 금지.

## 연결표
| 칸 | 내용 | 상태 |
|---|---|---|
| ① 자료 | 제안 settings 파일 → 병합 뒤 `.claude/settings.json` deny 29번째 줄 | 연결(병합 뒤) |
| ② 읽는 점검 | Claude Code 권한 검사가 `.claude/settings.json:22-51` deny(병합 뒤 행 번호로 보고서에 갱신)를 모든 모드에서 먼저 본다 — ①의 문서 인용 (a)(b) · 테스트 `test_hooksguard_settings.py` | 연결 |
| ③ 바뀌는 행동 | 대화형·Builder 세션의 Edit·Write·NotebookEdit가 `.claude/hooks/**`(주문 차단 훅 `kiwoom_order_block.py`·`worktree_base_warn.py`)를 고치려 하면 bypassPermissions·auto·'세션 전체 허용'에서도 거부됨 | 연결 |
| ④ 소비자 | 모든 Claude Code 세션(주문 차단 훅 보호) · 사장(리뷰 N-3 닫힘) | 연결 |
| ⑤ 끊김 알림 | 라이브 settings가 기준·제안 둘 다와 다르면 `test_hooksguard_settings.py`(e)와 `test_kiwoom_order_block_hook.py:344` 실패 → 개발 큐 기준선 실패로 드러남 | 연결 |
| 스크립트 직접 쓰기 | Bash가 실행한 스크립트가 파일을 직접 여는 쓰기 | 끊김 — 이 작업 범위 밖. 메울 변경: 샌드박스 Bash(공식 sandboxing 문서) 검토, 별도 제안·사장 승인. 보고서 '남은 위험'에 적음 |

## Judge 확인 항목 (전문은 hooksguard-1207-judge-prompt.md)
J1 허용 파일만 · J2 settings는 더하기만(`-`1·`+`2, 나머지 바이트 동일) · J3 패턴 `Edit(/.claude/hooks/**)`가 메인·worktree 두 경우 모두 hooks 파일에 실제 매칭되는지와 다른 경로(`docs/claude/**`·`_dev-queue`·`_pending`)를 막지 않는지 · J4 기존 테스트 3개는 상태 1개 추가뿐 · J5 병합 전·뒤 상태로 테스트 직접 실행, 새 실패 0 · J6 병합 스크립트가 커밋 전 테스트·멈춤·되돌림 · J7 연결표 ②③⑤ 원문 행 대조.
