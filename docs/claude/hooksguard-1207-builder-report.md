worktree E:\사업\##금동한\코덱스저장소\.claude\worktrees\hooksguard-1207 · 브랜치 worktree-hooksguard-1207 · 기준 커밋 7cfa65d2fc8f17d8139b119446ff0e9e61fddff4

# hooksguard-1207 Builder 보고서 (2026-12-07 KST)

## 결론
**READY_FOR_JUDGE.** 지시문 ①~⑥을 마쳤다. 제안 settings는 deny 끝에 `Edit(/.claude/hooks/**)` 1줄만 더한다(`git diff --no-index` = `-`1 · `+`2). 병합 전·뒤 두 상태에서 지시문 ⑤의 테스트 묶음이 기준선 대비 새 실패 0(남은 실패 1 `test_repository_switch_is_off`는 기준선에도 있던 것, room-pc-link-1130 보고서에도 같은 실패). 커밋·push·병합·Judge는 하지 않았다. 다음은 별도 읽기 전용 Judge(Opus 5.5·xhigh, Worktree 끔, `docs/claude/hooksguard-1207-judge-prompt.md`).

## 시작 확인 (2026-12-07 KST, 이 세션에서 직접 확인)
- (1) worktree 맨 위 CLAUDE.md 있음 (2) `git merge-base --is-ancestor codex/master-recovery-expansion HEAD` 성공, HEAD = `codex/master-recovery-expansion` = 7cfa65d2 (3) worktree `.claude/settings.json` sha256 907325f48e52a5a45bfa8e73de9bb5db7e451fabd1982d2b794807d92f3b7e2f, 80줄 = 메인 `.claude/settings.json` = 메인 `docs/claude/room-pc-link-1130-settings-proposed.json`.
- 병합 대기 dev-run 없음: `workspace/outputs/dev-runs/_merge/`에 `20261206T223312Z-gemini-hk2b2b2`·`20261207T003603Z-core-timeout`·`20261207T033445Z-ceo-mask2` 병합 기록, `LATEST.json` = `DEV-MERGE ceo-mask2 MERGED sha=7cfa65d2`(= 기준 커밋). ceo-mask(1차)는 `result.json` BLOCKED로 종료. `_lock` 없음, `docs/claude/_dev-queue/`에 .txt 없음.
- 메인 `docs/claude/_room-inbox/`에는 README.md만 있음(열린 항목 0).
- 지시문·Judge 지시문은 메인에 미커밋 상태라 메인 절대 경로에서 읽기만 했다. sha256: builder-prompt 37f237c33d2e01563dda9d47cdc4d324d620fdd01a3e0af3bcdfbfc546a4a932 · judge-prompt 2808c1c80566570a07cdd4a88d5c26d7975b8bd8e0c84e0c4121308194cfe05e.

## 만든 것·바꾼 것
| 파일 | 내용 | sha256 (CRLF 그대로) |
|---|---|---|
| docs/claude/hooksguard-1207-settings-proposed.json (새) | 현재 settings 50행 끝 쉼표 1개 + 51행 `"Edit(/.claude/hooks/**)"`. 81줄, ASCII·CRLF·JSON OK, deny 29줄 | 92ae2877276341db344c5561d05fc3a6fb907009fbfd8bd9a79bc14277dcbc9e |
| manage-us-stock-strategy/tests/test_hooksguard_settings.py (새) | 7개 테스트, 지시문 ②(a)~(e) | bdead12ec8309ae6e4816d4eea6c0017222dcd226e88d589e6cb41eec87f9d99 |
| manage-us-stock-strategy/tests/test_kiwoom_order_block_hook.py | 344행 함수에 통과 분기 1개(+3줄) | 158e3a0b4434f514d35ff1b1744cf1fd8fcb5edd03eb4e565a90313441dcd1e6 |
| manage-us-stock-strategy/tests/test_room_pc_link_settings.py | 108행 함수의 허용 바이트에 1개(+3/−1) | b927cdc953f61cb0a3d2da1af7980690040b53a1399ab457edbda03b0bd51c0b |
| manage-us-stock-strategy/tests/test_dev_pipeline.py | 1883행 `test_settings_json_p9` extra_deny 허용 상태 1개(+3/−1) | b1b697475255a775a5e9e4e51d7d68d731f559b07f3bf846e943e7dbac2a78ce |
| docs/claude/hooksguard-1207-merge.ps1 (새) | 병합 스크립트, ASCII·CRLF, PS 파서 오류 0 | 22290fa61fb179f562cf0956c469134ba38d8ee5ff6628491c6bcafa4d84faba |
| docs/claude/hooksguard-1207-builder-report.md (새) | 이 보고서 | Judge가 적음 |
`.claude/**`·CLAUDE.md·AGENTS.md·tools/**·정책·상태 파일은 바꾸지 않았다. BLOCKED 파일 없음.

## ① settings diff (`git diff --no-index .claude/settings.json docs/claude/hooksguard-1207-settings-proposed.json`)
```
@@ -47,7 +47,8 @@
       "Bash(*overseas orders*)",
       "PowerShell(*overseas orders*)",
       "Read(**/.env*)",
-      "mcp__*__kiwoom_commands"
+      "mcp__*__kiwoom_commands",
+      "Edit(/.claude/hooks/**)"
     ]
   },
   "hooks": {
```
`-` 1줄 · `+` 2줄. allow 6줄·ask 8줄·기존 deny 28줄·hooks·worktree·effortLevel 바이트 동일(새 테스트가 "제안에서 추가분을 되돌리면 기준과 바이트까지 같음"으로 단언). `defaultMode`·`additionalDirectories`·`bypassPermissions` 없음. 병합 뒤 행: permissions 3~53, deny 22~52(새 줄 51행).

### 공식 문서 인용 (code.claude.com, 2026-12-07 이 세션에서 WebFetch로 엶)
- (a) permissions 문서 'Read and Edit': "`Edit` rules apply to all built-in tools that edit files." 같은 문서: "**`Write`, `NotebookEdit`, or legacy `MultiEdit`**: use `Edit(docs/**)` in place of `Write(docs/**)`." → Edit·Write·NotebookEdit 모두 이 한 줄로 막힌다. (참고: 같은 문서 "NotebookEdit isn't covered, so add an `Edit` deny rule for paths no tool may change."는 `Read` deny 이야기이며, 그래서 `Edit` deny를 쓰라는 문장이다.)
- (b) best-practices 'Enforce the rules that can't have exceptions': "`deny` rules hold in every permission mode, including auto and `bypassPermissions`, …" 그리고 permissions 문서: "Rules are evaluated in order: deny, then ask, then allow. The first match in that order determines the outcome, and rule specificity doesn't change the order." · "PreToolUse hook decisions don't bypass permission rules."
- 앵커(permissions 'Where a pattern anchors'): 표 "Project settings at `.claude/settings.json` | `<primary working directory>/path`", 그리고 "in a worktree session, a shared rule such as `Edit(/src/**)` matches that worktree's own `src/` directory."

## ② 새 테스트 `test_hooksguard_settings.py`
기준 = `docs/claude/room-pc-link-1130-settings-proposed.json`(sha256 907325f4… 고정 단언 — 병합 전후 모두 같은 파일이 있어 성립).
- (a) `test_base_file_is_the_pinned_pre_merge_settings`: 기준 sha256 일치.
- (b) `test_proposed_minus_the_addition_is_the_base_byte_for_byte`: `"mcp__*__kiwoom_commands",\r\n      "Edit(/.claude/hooks/**)"\r\n    ]`가 정확히 1번, 되돌리면 기준과 바이트 동일.
- (c) `test_deny_is_the_base_deny_plus_exactly_one_line`(deny[:28] = 기준 deny 순서까지, deny[28:] = 새 1줄, 중복 0) · `test_allow_ask_hooks_worktree_effort_and_keys_are_unchanged`(allow·ask·permissions 키·hooks·worktree·effortLevel·최상위 키 집합) · `test_no_mode_or_extra_directory_keys`(키 검사만 — 기존 deny에 'auto' 글자가 있어 문자열 검사 안 함).
- (d) `test_proposed_file_is_ascii_crlf_json`. (e) `test_live_settings_are_the_base_or_the_proposed_file`.

## ④ 기존 테스트 3개 (상태 1개씩 추가, 단언 약화·skip 0)
- `test_kiwoom_order_block_hook.py:344` — room-pc-link 분기 다음, 마지막 `assertEqual(... BASE_SETTINGS)`(이제 369행) 앞에 3줄:
  ```
          # hooksguard-1207: the live file may also be exactly that proposed file (checked by test_hooksguard_settings).
          if raw == (ROOT / "docs" / "claude" / "hooksguard-1207-settings-proposed.json").read_bytes():
              return
  ```
- `test_room_pc_link_settings.py:108` — `assertIn(live, (self.base_raw, self.raw))` → 같은 튜플에 hooksguard 제안 파일 바이트 1개(지역 변수 1줄 + 주석 1줄).
- `test_dev_pipeline.py:1883` `test_settings_json_p9` — `"allow" in permissions`일 때 `assertEqual(extra_deny, KIWOOM_BLOCK_DENY | room_deny)` → `assertIn(extra_deny, (KIWOOM_BLOCK_DENY | room_deny, KIWOOM_BLOCK_DENY | room_deny | {"Edit(/.claude/hooks/**)"}))`. allow 목록 단언·else 분기·나머지 단언 그대로.
- `git diff --stat`: 3 files, +9/−2. 모듈 상수·import 추가 0.

## ⑤ 테스트 (명령에 auto_core 글자 없이 실행)
| 묶음 | 기준선(수정 전 worktree) | 병합 전(수정 후 worktree, 라이브 = 기준) | 병합 뒤(스크래치 사본, settings 자리에 제안 파일) |
|---|---|---|---|
| test_hooksguard_settings.py | (없음) | 7 OK | 7 OK |
| test_kiwoom_order_block_hook.py | 25 OK | 25 OK | 25 OK |
| test_room_pc_link_settings.py | 9 OK | 9 OK | 9 OK |
| test_dev_pipeline* (209) | 실패 1: test_repository_switch_is_off | 실패 1: test_repository_switch_is_off(같음) | 실패 1: test_repository_switch_is_off(같음) |
| test_approval_human_check* (28) | OK | OK | OK |
| test_auto_core.py (89, 1607행 라이브 deny) | OK | OK | OK |
| test_reconcile_broker_state.py (57, 1051행) | OK | OK | OK (skip 1 — 아래) |
| test_portfolio_exposure_judge_fixes.py (29, 427행) | OK | OK | OK |
- 새 실패 0. `test_repository_switch_is_off`(test_dev_pipeline_api_route.PickRouteTests)는 기준선에도 있던 실패이며 settings와 무관.
- 병합 뒤 사본의 skip 1 = `RepositoryRuleTests.test_state_backups_ledger_and_outputs_are_git_ignored` 'git checkout not available'(사본에 `.git`을 넣지 않음). 사본 방식 때문이고 settings와 무관 — worktree(병합 전)에서는 실행되어 통과.
- 라이브 deny를 읽는 세 시험(test_auto_core 1607행·test_reconcile_broker_state 1051행·test_portfolio_exposure_judge_fixes 427행)은 모두 '필요한 줄 ⊆ deny' 검사라 1줄 추가로 깨지지 않는다(원문 확인).
- 기준선 주의: 기준선 실행은 수정 작업과 겹쳐 돌았다(kiwoom·room 시험은 수정 전에 끝났고, test_dev_pipeline 묶음 시작 시점은 수정과 겹칠 수 있음). 라이브 = 기준 상태에서는 p9의 두 분기 모두 같은 결과라 판정에 영향 없음; '병합 전' 열이 수정 후 파일로 다시 돈 결과다.
- 병합 뒤 사본: 스크래치 폴더에 worktree를 `.git`·`__pycache__` 없이 복사하고 `.claude/settings.json` 자리에 제안 파일(sha256 92ae2877… 확인). worktree의 실제 settings.json은 건드리지 않음.

## ③ 병합 스크립트 `docs/claude/hooksguard-1207-merge.ps1`
- 틀: `room-pc-link-1130-merge.ps1` 그대로(대화형 콘솔·Enter 1번 → Test-Windows → 브랜치 `worktree-hooksguard-1207`·worktree HEAD = 기준 커밋 7cfa65d2 고정·기준이 메인 HEAD의 조상·**기준 뒤 docs/claude 밖 변경이면 멈춤** → Judge 보고서 마지막 비지 않은 줄 `VERDICT: PASS`·`base: <40자>`·`## merge-sha256`(복사 7 + 설계 2, 그 밖 경로·중복이면 멈춤) → 메인 상태(settings sha256 907325f4…, 기존 테스트 3개 = 기준·깨끗, 새 경로 없음, staged 없음) → worktree 변경 집합 = 복사 목록 정확히 → Test-Windows 두 번째·재확인 → 원본 바이트 보관 → 복사·해시 재확인 → **커밋 전 테스트** → 경로 지정 커밋 → 바꾼 뒤 확인). push 없음, ASCII 전용(PS 5.1).
- 복사 목록(7): 제안 settings, test_hooksguard_settings.py, 기존 테스트 3개, 이 보고서, merge.ps1 자신. 제안 settings 바이트는 `.claude/settings.json`에도 씀. 보관·되돌림 대상 = settings.json + 기존 테스트 3개. 설계 경로(Judge 해시) = builder-prompt·judge-prompt 2개(리뷰 문서는 계속 덧붙는 문서라 뺌).
- 커밋 전 테스트(메인 사본): `test_hooksguard_settings.py`·`test_kiwoom_order_block_hook.py`·`test_room_pc_link_settings.py` 전체, `test_dev_pipeline.py -k test_settings_json_p9`. 하나라도 실패하면 Restore-Main(원본 바이트 되쓰기·새 파일 삭제·unstage) 뒤 멈춤.
- 커밋 메시지: `chore(settings): hooksguard-1207 deny Edit of .claude/hooks (code-review-2026-12-06 N-3)`.
- 템플릿 대비 바뀐 것: 이름·기준값·복사/보관 목록(CLAUDE.md·README 빠지고 room 테스트 들어감)·커밋 전 테스트 4개·멈춤 표식 `HOOKSGUARD_STOP`/`HOOKSGUARD_DONE`. 권한 표지 4종 글자·auto_core 글자 줄 0(grep 확인).

## 병합 한 줄 (Judge `VERDICT: PASS` 뒤 사장 PowerShell에서만)
```
& 'E:\사업\##금동한\코덱스저장소\.claude\worktrees\hooksguard-1207\docs\claude\hooksguard-1207-merge.ps1'
```
## 되돌리기 한 줄
`git revert <병합 커밋>` — 스크립트가 끝에 `Revert line: git -C '<저장소>' revert --no-edit <sha>`로 정확한 줄을 출력한다.

## 연결표 갱신 (병합 뒤 행 번호)
- ① 자료: 제안 파일 → 병합 뒤 `.claude/settings.json:51` deny 29번째 줄.
- ② 읽는 점검: `.claude/settings.json:22-52` deny(병합 뒤). 근거 문장은 위 '공식 문서 인용' (a)(b). 테스트 `test_hooksguard_settings.py`.
- ③ 바뀌는 행동: Edit·Write·NotebookEdit가 세션 primary working directory 기준 `.claude/hooks/**`(`kiwoom_order_block.py`·`worktree_base_warn.py`)를 고치려 하면 모든 모드에서 거부.
- ⑤ 끊김 알림: 라이브 settings가 기준·제안 둘 다와 다르면 `test_hooksguard_settings.py` `test_live_settings_are_the_base_or_the_proposed_file`와 `test_kiwoom_order_block_hook.py:344-369` 실패.
- 스크립트 직접 쓰기: 끊김 — 범위 밖(아래 남은 위험).

## 남은 위험
- **스크립트 직접 쓰기는 막지 못한다.** permissions 문서 경고: "Read and Edit deny rules apply to Claude's built-in file tools. In a Bash command Claude Code can analyze, they also apply to redirection targets and file commands it recognizes, such as `cat`, `head`, `tail`, `sed`, and `tee`." 그리고 "In Bash, some commands can still read or change a denied file. … A subprocess that reads or writes files indirectly, like a Python or Node script that opens files itself". 주문 도구 deny(`mcp__*__kiwoom_order_submit`·`mcp__*__kiwoom_order_preview`·`mcp__*__kiwoom_commands`)가 한 겹 더 남는다. 메울 변경: 샌드박스 Bash 검토(공식 sandboxing 문서) — 별도 제안·사장 승인.
- **앞으로 훅을 바꾸는 수동 경로 Builder도 worktree 안 `.claude/hooks/**`를 Edit/Write로 고칠 수 없다** → 훅 변경은 settings처럼 제안 파일 + 병합 스크립트 복사로 한다(wtwarn-1127은 Builder가 훅 파일을 직접 썼음).
- **worktree 세션에서는 그 worktree의 `.claude/hooks/**`만 매칭된다**(앵커 = primary working directory). worktree 세션이 절대 경로로 메인 체크아웃의 hooks를 쓰는 것은 이 줄로 막히지 않는다 — 메인 쪽은 Claude Code 보호 경로(`.claude`) 확인이 남는다(모드에 따라 다름; bypassPermissions에서는 보호 경로도 묻지 않음 — permissions 문서 "In `bypassPermissions` mode, Claude Code skips permission prompts, including for writes to protected paths such as `.git` and `.claude`.").
- 메인 `.claude/settings.local.json`·사용자 `~/.claude/settings.json`에 hooks 편집을 여는 allow·`defaultMode`·bypass 줄 없음(이 세션 grep, 0건). deny가 allow보다 먼저라 있어도 막히지만 Judge J3가 다시 본다.

## 하지 않은 것
커밋·push·병합, `.claude/settings.json`·`.claude/hooks/**` 수정, dev-run·dev-merge·dev-queue·apply, 키움 도구·주문·인증, 비밀 읽기, 정책·상태·일지·원장·등록부 쓰기.
