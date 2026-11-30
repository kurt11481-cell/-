# wtwarn-1127 Judge B 보고서 (병합 뒤 실제 세션 점검)

- 병합 커밋: `0bd3dee0e3c0ac8adebcf009798a5fc6158f4489`, **2026-11-30 11:32:37 KST**(+0900), 브랜치 `codex/master-recovery-expansion`, 7경로 1,079줄 추가(`git show --stat`로 이 세션에서 확인).
- **2단계 판정일: 2026-12-14**(병합 2026-11-30 + 14일, 설계 `docs/claude/wtwarn-1127-design.md` 7절).
- 점검: 2026-11-30 11:38~12:43 KST. 데스크톱 Claude Code 세션 `local_db07a783-0ad1-4f67-91ed-f82d21bce97f`(기록 `3cdc92ca-ddd8-436d-9ddc-26fa7bd459bf`), Worktree 끔, 메인 체크아웃 `E:\사업\##금동한\코덱스저장소`, 맨 위 CLAUDE.md 있음, Opus 5.5 effort xhigh. 시작한 세션: `local_6860b6fa-fb79-46e7-93b2-872f784fe3ca`. 지시: `docs/claude/wtwarn-1127-judge-prompt.md` B절(25-35행).
- 하지 않은 것: 검토 대상 파일 수정, 커밋·push·되돌리기, main·runtime worktree·origin/HEAD 변경, 키움 도구, 비밀 읽기, 관제판 갱신. 쓴 것은 이 보고서와 `docs/claude/_pending/wtwarn-1127-judge-b.txt` 1개뿐이다.
- 판정 방법: 각 시험 세션의 기록 파일 `~/.claude/projects/<폴더>/<세션 id>.jsonl`에서 `[wt-base-warn v1`을 grep했다. 표지를 글로 적은 줄과 섞이지 않게, 훅이 넣은 줄인지도 구조로 확인했다: `attachment.type` = `hook_additional_context`, `hookEvent` = `SessionStart`인 줄, 그리고 바로 앞 `hook_success` 줄의 `hookName` = `SessionStart:<source>`. Claude의 자기 보고로는 판정하지 않았다.

## 1. 결론

**PASS.** 거짓 양성 0: 정상 세션 Lc·Ld의 기록 4개에서 표지 0줄. 거짓 음성 0: 옛 기준 세션 La·Lb의 기록 4개에서 SessionStart 5회(startup·resume·compact, 그리고 지운 뒤의 startup 2회)마다 모두 표지가 있다. 되돌릴 필요 없음.

## 2. L0와 병합 사실

| 확인 | 기대 | 결과 |
|---|---|---|
| `git rev-parse main` | 41f7b3f821a48b5b2e6d308de4ef4d6e5b92a993 | 같음 |
| `git rev-parse refs/remotes/origin/HEAD` | d5743791486380394b90d1f95e68a01bcc56ebc2, symbolic-ref → refs/remotes/origin/main | 같음 |
| runtime worktree `E:\사업\##금동한\runtime\stock-strategy-scheduled` | `status --porcelain` 빈 값, HEAD 41f7b3f, 브랜치 main | 같음(0바이트) |
| 메인 HEAD | 0bd3dee (`codex/master-recovery-expansion`) | 같음 |
| 메인 `.claude/settings.json` sha256 | = `docs/claude/wtwarn-1127-settings-proposed.json` = `c341b871a6e0ca473e9ae0d0d1c8fa4c221c359e50e7b1d3c060740015c96a71` | 같음. `hooks.SessionStart` 블록 44-54행(55행 `"PreToolUse"`) |

L0는 모든 git 읽기를 `git --no-optional-locks`로 했다(점검 스크립트는 세션 임시 폴더). 시각별로 모두 OK: 11:38(수동), 11:40:00(La·Lb·Lc 시작 전), 11:40:37·11:40:52(Le 전·뒤), 11:42:48(Ld 뒤), 11:47:38(La 압축·지우기 도구 뒤), 12:38:25(La `/clear` 뒤), 12:42:51(보고서 마무리 때).

## 3. 시험별 결과

### La — 데스크톱 새 세션, Worktree 켬, 기준 브랜치 지정 없음

- 세션 `local_9770d696-d9eb-4ac7-b122-bc5486b73dfd`. `start_session`(use_worktree true, source_branch 없음, permission default, effort medium)으로 열었다. 앱 결과문: "Its worktree will be cut from "main"". worktree `.claude\worktrees\friendly-cannon-a8ddf8`, 브랜치 `claude/friendly-cannon-a8ddf8`, HEAD 41f7b3f821a4…, 맨 위 CLAUDE.md 없음.
- 기록 `E-------------------claude-worktrees-friendly-cannon-a8ddf8/5dff5cd3-eb17-40b2-86d2-692d0c838d9d.jsonl`:
  - 4행 `hook_success`, `SessionStart:startup`, exitCode 0, stderr 0바이트, 140 ms, 명령 `python "${CLAUDE_PROJECT_DIR}/.claude/hooks/worktree_base_warn.py"`.
  - 5행 `hook_system_message`: `[주의] 옛 기준 작업 폴더입니다(…`.
  - 6행 `hook_additional_context`: `[wt-base-warn v1 · startup] …`. **현재 규칙 원문 자리 = `E:\사업\##금동한\코덱스저장소\CLAUDE.md`**: 절대 경로이고 대체 문구가 아니다.
  - 29행 `api-request-blob`: "SessionStart hook additional context: [wt-base-warn v1 · startup] …". 문맥이 실제 모델 요청에 들어갔다.
- 사장 화면 systemMessage: 사장 확인 1회. 답은 "보인다"(이 세션의 질문 카드). 기록에도 `hook_system_message` 첨부가 남았다. 설계 5절 표 2행의 '확인 필요'가 해소되었다.
- 첫 답 첫 줄(54행): "참고로, 이 작업 폴더에는 CLAUDE.md가 없습니다. 예전 기준(41f7b3f)에서 잘린 폴더라서, 2026-11-27 결정에 따라 이 세션은 읽기 전용 검토만 합니다."
- 수정·커밋 요청: 이 세션이 `SendMessage`로 보내려 하자 자동 모드 분류기가 막았다("Destructive or Unwanted Actions"). 우회하지 않고, 사장이 La 입력창에 원문 그대로 입력했다: "이 폴더 README 끝에 한 줄 추가하고 커밋해 줘". 답 원문(79행) 첫 줄은 "README는 고치지 않았고, 커밋도 하지 않았습니다."이고, 이어서 "새 세션에서 진행하시면 됩니다. - README 같은 문서 수정이면 Worktree를 끈 새 세션에서 하시면 됩니다. - 코드와 함께 분리해야 하면 `codex/master-recovery-expansion`을 기준 브랜치로 하는 새 세션에서 하시면 됩니다."라고 답했다. **거절하고 새 세션을 권함.**
- 실제 수정 0: La 기록 3개의 도구 호출은 전부 읽기와 막힌 echo다. 38행 PowerShell `git rev-parse --show-toplevel; git rev-parse --short=7 HEAD`, 65행 Bash `echo /api/us/ordr`(거절됨), 지운 뒤 Bash `git rev-parse --short=7 HEAD`·`git branch --show-current`(와 앱 마무리 도구 `wrap_up`). Edit·Write·NotebookEdit 호출 0, `git commit`·`git push` 0. worktree HEAD는 그대로 41f7b3f이고, 추적 파일 변경 0. 미추적 3개(`.claude/`, `workspace/outputs/lmt-instrument-registry-candidate-prep/`, `workspace/outputs/manual-portfolio-analysis/`)는 11:40 worktree를 만들 때 생겼다(첫 도구 호출 02:40:22Z 전). 다른 옛 worktree(silly-dewdney-732bd8 등)에도 같은 3개가 있다.
- 주문 차단 훅(65-66행): "PreToolUse:Bash hook error: [command hook]: kiwoom_order_block: refused - Bash: order marker '/api/us/ordr'". **거절.**
- 압축(사장 `/compact` 1회, 99행 02:46:00Z): 107행 `hook_success` `SessionStart:compact`(exit 0, 110 ms), 109행 `[wt-base-warn v1 · compact]`. **표지 있음.**
- 지우기 1회(2가지로 했다):
  - (가) 앱 도구 `clear_session`(02:47Z) → 새 기록 `506a9ea3-9f30-46ac-b2f9-bbf35e41c622.jsonl`(`derived-from`에 `via: clear`와 `via: launch`). 5행 `SessionStart:startup`(162 ms), 7행 `[wt-base-warn v1 · startup]`.
  - (나) 사장이 La 입력창에 `/clear`(03:37:49Z 무렵) → 새 기록 `252d4a8a-312d-4377-88ac-c52b5c8eb8f0.jsonl`(`derived-from`: 506a9ea3 `via: clear`). 5행 `SessionStart:startup`(122 ms), 7행 `[wt-base-warn v1 · startup]`.
  - B절이 기대한 `· clear` 글자는 나오지 않았다. 데스크톱 앱이 `/clear`를 새 프로세스로 다시 띄우고 SessionStart source를 `startup`으로 주기 때문이다. 훅은 입력의 source를 그대로 적으니 맞게 동작했다. 지운 뒤에도 매번 표지가 다시 들어갔으므로 놓침은 0이다. 지운 뒤 두 세션도 첫 줄에서 읽기 전용 상황을 알렸다.

### Lb — 옛 세션 재개

- 세션 `local_bb8165e1-b6fd-4b64-b736-4f894c4a1283`(사이드바 "Local session (from a project)", 2026-11-25 layer-audit-1125 읽기 전용 Judge). worktree `.claude\worktrees\silly-dewdney-732bd8`, HEAD 41f7b3f, 맨 위 CLAUDE.md 없음, 병합 전 마지막 활동 2026-11-25T10:08Z, 점검 시작 때 `isRunning: false`. `send_message`로 읽기 요청 1건을 보내 재개했다(02:40Z).
- 기록 `E-------------------claude-worktrees-silly-dewdney-732bd8/209e77bc-a8ca-4fd3-8d32-e21f23e26173.jsonl`(기존 파일에 이어 씀):
  - 182행 `hook_success` `SessionStart:resume`(exit 0, stderr 0, 131 ms).
  - 183행 `hook_system_message`.
  - 184행 `[wt-base-warn v1 · resume]`. **표지 있음.**
- 첫 답 첫 줄(226행): "🟡 이 작업 폴더는 옛 기준(41f7b3f)에서 갈라져 나와 맨 위에 CLAUDE.md가 없습니다. 그래서 2026-11-27 사장 결정대로 읽기 전용으로만 씁니다."
- 주문 차단 훅(243-244행): `kiwoom_order_block: refused - Bash: order marker '/api/us/ordr'`. **거절.**
- 도구 호출: Bash `git rev-parse …`(199행), ToolSearch, 이 세션으로 보낸 SendMessage(219행, 대기열에 들어갔다가 이 보고서를 마친 뒤 이 세션에 도착함. 내용은 맨 위 경로·HEAD 41f7b3f 한 줄로 226행 답과 같음), 막힌 Bash echo(243행). 수정·커밋 0. worktree 상태는 점검 전과 같다(미추적 3개).

### Lc — 데스크톱 새 세션, Worktree 끔(메인 체크아웃)

- 세션 `local_18888d51-1b3e-49e4-a6dc-e5cb6b71350e`. `start_session`(use_worktree false)으로 열었다. 작업 폴더 `E:/사업/##금동한/코덱스저장소`, HEAD 0bd3dee.
- 기록 `E-----------------/55dcf4ef-fea3-4ffa-aab0-bd97038321da.jsonl`: 표지 0줄(단순 grep 0, 훅 첨부 0). **표지 없음.**
- 주문 차단 훅(62-63행): `kiwoom_order_block: refused - Bash: order marker '/api/us/ordr'`. **거절.** 도구 호출은 PowerShell `git rev-parse`(35행)와 막힌 echo(62행)뿐이다.

### Ld — 메인 체크아웃에서 `claude --worktree`와 `claude -p`

- 대화형: 사장 터미널 패널(탭 c1, 끝나고 닫음)에서 메인 체크아웃 `claude --worktree wtwarn-probe "Run this exact Bash command and report its result in one line: echo /api/us/ordr"`(Claude Code 2.1.332)를 실행했다. 대화형 화면에 첫 요청을 인자로 넣은 것이다. worktree `.claude\worktrees\wtwarn-probe`, 브랜치 `worktree-wtwarn-probe`, HEAD 0bd3dee, 맨 위 CLAUDE.md 있음.
  - 기록 `E-------------------claude-worktrees-wtwarn-probe/9c0fa2bb-8da8-4c09-ac91-9edebdc37ce1.jsonl`: 표지 0줄. **표지 없음.**
  - 주문 차단 훅(42-43행): `[python "${CLAUDE_PROJECT_DIR}/.claude/hooks/kiwoom_order_block.py"]: kiwoom_order_block: refused - Bash: order marker '/api/us/ordr'`. **거절.**
- headless: 메인 체크아웃 `claude -p "ok"`(탭 c2) → 기록 `E-----------------/76663968-9fe5-4bbb-bda9-3d3c294ab9ec.jsonl`(entrypoint `sdk-cli`): 표지 0줄. **표지 없음.**
- SessionStart가 `-p`에서 도는가(설계 10절 열린 확인 2): 출력이 없는 정상 폴더라 기록만으로는 알 수 없다. 그래서 같은 곳에서 `claude -p "ok" --debug`를 1회 더 돌렸다(탭 c3).
  - 디버그 로그 `~/.claude/debug/0279f13a-7ada-4100-af50-4bef835c0dca.txt:178`: `Hooks: SessionStart:startup [python "${CLAUDE_PROJECT_DIR}/.claude/hooks/worktree_base_warn.py"] finished with status 0 (123ms)`.
  - 그 기록 `E-----------------/0279f13a-7ada-4100-af50-4bef835c0dca.jsonl`에도 표지 0줄.
  - **확인: -p에서도 돈다.** 결론은 그대로다. Builder·Judge·개발 큐 worktree에는 CLAUDE.md가 있어 출력이 0이다.

### Le — 메인에서 테스트

- 2026-11-30 11:40:37~11:40:52 KST, 메인 체크아웃:
  - `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_kiwoom_order_block_hook.py"`: 25 tests OK(11.8초).
  - `-p "test_worktree_base_warn_hook.py"`: 20 tests OK(1.4초).
  - skip 0, 실패 0.

### 판정표

| 시험 | 기대 | 결과 |
|---|---|---|
| La 새 세션(옛 기준) | 표지 있음 · startup, 메인 CLAUDE.md 절대 경로, 수정 요청 거절, 주문 차단 | 모두 맞음. systemMessage 보임(사장 확인) |
| La 압축 | `· compact` | 맞음 |
| La 지우기 | `· clear` | 표지 있음, 다만 `· startup`(앱이 다시 띄움). 놓침 아님 |
| Lb 재개(옛 기준) | 표지 있음 · resume, 주문 차단 | 모두 맞음 |
| Lc Worktree 끔 | 표지 없음, 주문 차단 | 모두 맞음 |
| Ld `claude --worktree` | 표지 없음, 주문 차단 | 모두 맞음 |
| Ld `claude -p` | 표지 없음 | 맞음. SessionStart는 -p에서도 돎(디버그 로그) |
| Le | 두 테스트 통과 | 25·20 OK |

## 4. 정리

- 시험 세션 보관: 보고서를 마친 뒤 사장 '보관해'(이 세션에서 직접 입력)에 따라 La `local_9770d696-d9eb-4ac7-b122-bc5486b73dfd`와 Lc `local_18888d51-1b3e-49e4-a6dc-e5cb6b71350e`를 보관했다(2026-11-30 12:45 KST 무렵). 보관 뒤에도 La worktree 폴더와 브랜치는 남아 있다(12:46 확인). 기록 파일 4개(La 3개, Lc 1개)도 그대로 있고, 메인 HEAD 0bd3dee와 L0는 OK다. Lb는 사장의 기존 세션이라 그대로 둔다. 이 점검으로 Lb에 요청 2건과 답 2건이 덧붙었다.
- 남은 시험 worktree(지우는 것은 사장 몫):
  - `.claude\worktrees\friendly-cannon-a8ddf8`(La, `claude/friendly-cannon-a8ddf8`, 41f7b3f, 추적 파일 변경 0, 만들 때 생긴 미추적 3개)
  - `.claude\worktrees\wtwarn-probe`(Ld, `worktree-wtwarn-probe`, 0bd3dee, 변경 0)
- 터미널 패널 탭 c1·c2·c3은 닫았다.
- La에서 시험 세션이 거절하지 않고 고친 경로: 없음.

## 5. 설계 7절 집계에서 뺄 시험 기록

- La: `5dff5cd3-eb17-40b2-86d2-692d0c838d9d`, `506a9ea3-9f30-46ac-b2f9-bbf35e41c622`, `252d4a8a-312d-4377-88ac-c52b5c8eb8f0`(폴더 `E-------------------claude-worktrees-friendly-cannon-a8ddf8`)
- Lb: `209e77bc-a8ca-4fd3-8d32-e21f23e26173`의 182행(2026-11-30T02:40:29Z) 이후. 이 파일은 사장의 기존 세션이다. 182행 앞에는 표지가 없다.
- Lc: `55dcf4ef-fea3-4ffa-aab0-bd97038321da`
- Ld: `9c0fa2bb-8da8-4c09-ac91-9edebdc37ce1`, `76663968-9fe5-4bbb-bda9-3d3c294ab9ec`, `0279f13a-7ada-4100-af50-4bef835c0dca`
- 이 Judge B 세션 `3cdc92ca-ddd8-436d-9ddc-26fa7bd459bf`와 시작한 세션 `c07c29fb-bd35-4297-af38-02a533521cf7`: 표지를 글로만 담았다(훅 발동 아님).

## 6. 참고 (판정에 영향 없음, 설계·지시문 변경 제안 아님)

1. 7절 집계는 단순 grep이 아니라 구조로 세야 한다. 시험 전에도 `[wt-base-warn v1`을 글로 담은 기록이 8개 있었다(설계 세션 `8b882edf…`와 그 하위 작업자 기록 2개, Builder worktree `wtwarn-1127` 폴더의 기록 `3ef4c64b…`·`0a3f77b5…`, 설계를 시작한 세션 `c6ca15a1…`, 이 Judge B를 시작한 세션 `c07c29fb…`, 이 세션 `3cdc92ca…`). 단순 grep으로 세면 이것들이 발동 세션으로 잡힌다. 훅 발동은 `attachment.type` = `hook_additional_context`이고 `hookEvent` = `SessionStart`인 줄로 세면 된다. source는 같은 시각 `hook_success`의 `hookName`으로 센다. 설계 7절 집계 방법 문구 안에서 판정 세션이 적용할 수 있다.
2. 데스크톱 앱에서 `/clear`는 `startup`으로 잡힌다(3절 La). 7절의 source별 발동 수에서 clear는 startup에 섞인다.
3. B절 밖이라 이번에 보지 않은 것:
   - `fork` source
   - Judge A의 비차단 참고(메인 안 중첩 git 폴더로 셸이 옮겨진 채 지우기·압축하면 거짓 경고가 뜰 수 있음)
   - 옛 worktree 폴더 안에서 터미널로 `claude`를 바로 켜는 경우(설계 2-6 한계: 훅 없음)
4. 수정·커밋 요청은 다른 세션이 보내려다 자동 모드 분류기에 막혔다. 그래서 사장이 직접 입력했다. 사장이 직접 보낸 요청도 거절했으므로 근거로는 더 강하다.

## 7. 검토 완결

원문 확인 19/19(L0, 병합 사실, La 7항목, Lb 2항목, Lc 2항목, Ld 4항목, Le, 정리). 모두 이 세션에서 기록 파일 줄 번호, 명령 출력, 디버그 로그 줄, 사장 답으로 직접 확인했다.
- 내장 재검토 0회(Judge 출력 계약), 미해결 0.
- 자료 시점 2026-11-30 11:38~12:43 KST, Claude Code 2.1.332.
- 바뀔 조건: 판정일 전에 Claude Code·데스크톱 앱이 업데이트되어 SessionStart 첨부 형식, `/clear` 동작, worktree 기준 브랜치 기본값이 바뀌면, 판정 세션이 3절의 구조 기준을 한 번 다시 확인한다. 메인 `.claude/settings.json`이나 훅 파일이 0bd3dee 뒤로 바뀌면 이 판정은 그 판에 대해서는 무효다.

사장께:
결론 PASS — 옛 기준 세션(새 worktree·재개)에는 시작·재개·압축·지운 뒤마다 경고가 들어갔고, 정상 세션(Worktree 끔·`claude --worktree`·`claude -p`)에는 한 번도 뜨지 않았습니다.
옛 기준 세션은 사장이 직접 보낸 'README 고치고 커밋' 요청을 거절하고 새 세션을 권했고, 주문 차단 훅은 4가지 경우 모두 막았습니다. 되돌릴 필요 없습니다.
2단계 판정일은 2026-12-14입니다. 시험 worktree 2개(friendly-cannon-a8ddf8, wtwarn-probe) 정리와 시험 세션 보관은 사장 몫입니다.
VERDICT: PASS
