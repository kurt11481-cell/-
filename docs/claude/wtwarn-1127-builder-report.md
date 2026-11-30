worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\wtwarn-1127` · 브랜치 `worktree-wtwarn-1127` · 기준 커밋(HEAD) `26d5a79b47d0600a73128d695fa012e3ed6209cd`

# wtwarn-1127 Builder 보고서 (2026-11-27 KST 작성, 2026-11-28 KST 기준 커밋 26d5a79로 다시 확인, Claude Code Opus 5.5 · effort high)

## 0. 결론 먼저
- 지시문 ①~⑤를 모두 만들었다. 미커밋 상태다(커밋·push·병합 안 함). 허용 파일 6개만 바뀌었다(새 파일 5개 + 기존 테스트 1개).
- 훅은 경고만 한다. 맨 위에 CLAUDE.md가 없는 작업 폴더에서만 JSON 1개(ASCII)를 내고, 그 밖은 출력 0바이트다. 모든 경로에서 종료 코드 0, stderr 0바이트.
- 제안 settings는 `hooks.SessionStart` 11줄을 끼워 넣기만 했다(+11 / −0). 새 테스트 20개 통과, kiwoom 테스트 25개 통과. 병합 뒤 상태(임시 폴더)에서도 둘 다 통과한다. 기준선 대비 새 실패는 0이다.
- 2026-11-28 재실행: 메인 브랜치가 앞서 있어 시작 확인 2가 실패(BLOCKED)했고, 사장 지시로 이 worktree 브랜치만 `26d5a79`로 앞으로 감은 뒤 기준선·테스트·병합 뒤 상태 시험을 다시 했다. 결과는 같다(10절).
- 다음: Judge A(데스크톱 새 세션 **Worktree 끔**, Opus 5.5 · effort xhigh, 메인 `docs/claude/wtwarn-1127-judge-prompt.md` A절).

## 1. 시작 확인
| 확인 | 결과 |
|---|---|
| worktree 맨 위 CLAUDE.md | 있음 |
| `git merge-base --is-ancestor codex/master-recovery-expansion HEAD` | 종료 코드 0 (HEAD = 26d5a79 = 메인 브랜치 HEAD, 2026-11-28 재확인) |
| 설계 머리 `status` 사장 승인일 | 2026-11-27 16:06 KST '1번, 이대로 승인' → 경고문 `{decided}` = `2026-11-27` |
| 설계 문서 3개가 메인에 있음(설계 9절 2) | 있음(메인 커밋 a5a81fb로 올라감. 앞으로 감은 이 worktree 사본과 바이트 같음, 2026-11-28 `cmp`) |
| 현재 `.claude/settings.json` sha256 | `459cd04f0dee5aa915fafc0397af2369b9348aab19632505df953d466ea36942`(설계 F12와 같음). 이 파일은 kiwoom 제안 파일과 바이트가 같다 |

읽은 기준 문서 sha256(메인 사본):
| sha256 | 파일 |
|---|---|
| `f64299c20a5651b6c64d849b90dc712fb52ae12154a72944929ea704b9a7d3be` | docs/claude/wtwarn-1127-design.md |
| `8d7302a088534bac7a3418e57ac9b4393bca1a01294e989aae844d74d2033b13` | docs/claude/wtwarn-1127-builder-prompt.md |
| `99aa1ab15335a7602953ca630bbcb6d1006ebefc0532eca75c3bf79dfd764585` | docs/claude/wtwarn-1127-judge-prompt.md |

## 2. 파일별 요약
1. `.claude/hooks/worktree_base_warn.py`(새, 121줄, UTF-8 BOM 없음, CRLF): import는 `json`·`os`·`re`·`sys`뿐이다. `open`·`subprocess`·`socket`·`eval`·`exec`·`compile`·`__import__`·`input`·`getcwd`는 이름으로도 속성으로도 없다. `os`는 `path`·`environ.get("CLAUDE_PROJECT_DIR")`·`name`·`_exit`만 쓴다.
   - 동작: stdin을 최대 1,048,577바이트 읽고, 1,048,576바이트를 넘으면 조용히 끝낸다 → `utf-8-sig`로 디코드 → 객체가 아니면 조용히 끝낸다 → `cwd`가 비지 않은 str일 때만 진행 → `/x/…`를 `X:/…`로 바꾼다(Windows) → 폴더가 아니면 끝낸다 → 위로 64단계 안에서 `.git`(파일·폴더)을 찾는다 → 그 폴더에 `CLAUDE.md`가 파일로 있으면 끝낸다 → 없으면 JSON 1개를 `ensure_ascii=True`로 한 번 쓰고 flush한다.
   - 전체를 `try/except BaseException`으로 감싸고, flush를 한 번 더 한 뒤 `os._exit(0)`로 끝낸다.
   - 경고문 상수 3개는 설계 3절 원문과 프로그램으로 대조해 글자가 같다(`{decided}` → `2026-11-27`). 자리를 뺀 `CONTEXT_TEMPLATE`은 703자, `SYSTEM_MESSAGE`는 153자, `FALLBACK_MAIN`은 45자다. 경로 두 개를 각각 최대 200자로 줄이므로 채운 뒤 최대 길이는 703 + 7 + 200 + 200 = 1,110자(≤ 1,500)다.
2. `manage-us-stock-strategy/tests/test_worktree_base_warn_hook.py`(새, ASCII, CRLF): 테스트 20개, 지시문 ② 1~13을 모두 다룬다. 훅은 `subprocess.run([...], cwd=<가짜 메인>, env=<지정>, timeout=10)`으로 돌린다. 가짜 트리는 `TemporaryDirectory` 안의 `사업/##금동한/코덱스저장소`(`.git` 폴더 + CLAUDE.md)와, 그 아래 `old-x`·`new-y`(`.git` 파일)다. skip은 0이다. `os.name != "nt"`일 때는 skip하지 않고 분기해서 단언한다. 지시문 밖에서 더한 것: 경로에 `{root}`·`{main_claude}`·`{source}`가 들어 있어도 다시 채워지지 않는지 보는 케이스 1개.
3. `manage-us-stock-strategy/tests/test_kiwoom_order_block_hook.py`: `test_live_settings_are_the_base_or_exactly_the_proposed_file` 안에 통과 상태 1개만 더했다(아래 4절).
4. `docs/claude/wtwarn-1127-settings-proposed.json`(새, 70줄, ASCII, CRLF, 끝 CRLF 1개): 현재 settings 43행 다음에 11줄을 끼워 넣었다. 블록을 빼면 sha256이 `459cd04f…`로 돌아간다.
5. `docs/claude/wtwarn-1127-merge.ps1`(새, ASCII, CRLF, PS 5.1 파서 오류 0): 6절.
6. 이 보고서.

## 3. settings diff (`git diff --no-index .claude/settings.json docs/claude/wtwarn-1127-settings-proposed.json`)
`1 file changed, 11 insertions(+)` — `+` 11줄, `-` 0줄.
```diff
@@ -41,6 +41,17 @@
     ]
   },
   "hooks": {
+    "SessionStart": [
+      {
+        "hooks": [
+          {
+            "type": "command",
+            "command": "python \"${CLAUDE_PROJECT_DIR}/.claude/hooks/worktree_base_warn.py\"",
+            "timeout": 10
+          }
+        ]
+      }
+    ],
     "PreToolUse": [
       {
         "matcher": "^(Bash|PowerShell|Monitor|mcp__.*[Kk][Ii][Ww][Oo][Oo][Mm].*|mcp__.*(device_bash|start_process|interact_with_process))$",
```
matcher·onFailure가 없고 timeout은 10이다. `permissions`·`PreToolUse`·`worktree.baseRef`·`effortLevel`은 바이트가 같다(블록을 빼면 원래 sha256).

## 4. kiwoom 테스트 바꾼 줄 (전 → 후)
전(344-349행):
```python
    def test_live_settings_are_the_base_or_exactly_the_proposed_file(self):
        # Before the merge the live file equals the base; the merge copies the proposed file byte for byte.
        raw = CURRENT_SETTINGS.read_bytes()
        if raw == PROPOSED_SETTINGS.read_bytes():
            return
        self.assertEqual(json.loads(raw.decode("utf-8")), BASE_SETTINGS)
```
후(344-363행, 349행 앞에 14줄 추가 — 함수 안의 지역 bytes 값과 통과 return 1개):
```python
    def test_live_settings_are_the_base_or_exactly_the_proposed_file(self):
        # Before the merge the live file equals the base; the merge copies the proposed file byte for byte.
        raw = CURRENT_SETTINGS.read_bytes()
        if raw == PROPOSED_SETTINGS.read_bytes():
            return
        # wtwarn-1127: the live file may also be the proposed file plus exactly this SessionStart block.
        block = (b'    "SessionStart": [\r\n'
                 b'      {\r\n'
                 b'        "hooks": [\r\n'
                 b'          {\r\n'
                 b'            "type": "command",\r\n'
                 b'            "command": "python \\"${CLAUDE_PROJECT_DIR}/.claude/hooks/worktree_base_warn.py\\"",\r\n'
                 b'            "timeout": 10\r\n'
                 b'          }\r\n'
                 b'        ]\r\n'
                 b'      }\r\n'
                 b'    ],\r\n')
        if raw.count(block) == 1 and raw.replace(block, b"") == PROPOSED_SETTINGS.read_bytes():
            return
        self.assertEqual(json.loads(raw.decode("utf-8")), BASE_SETTINGS)
```
모듈 상수·import 추가는 0이다. 마지막 BASE_SETTINGS 단언과 다른 테스트는 바뀌지 않았다. `block`의 바이트가 제안 파일에 끼운 바이트와 같은지 확인했다: 제안 파일에 정확히 1번 있고, 그것을 빼면 kiwoom 제안 파일과 바이트가 같다. 필요성도 확인했다: 병합 뒤 상태에 **원래** kiwoom 테스트(HEAD)를 두면 이 테스트 1개가 FAIL이다(`Ran 25`, `FAILED (failures=1)`).

## 5. 테스트
| 대상 | 기준선(변경 전, 2026-11-28 기준 26d5a79의 `git archive` 사본) | 변경 뒤(2026-11-28) |
|---|---|---|
| `test_kiwoom_order_block_hook.py` | 25 OK | 25 OK |
| `test_worktree_base_warn_hook.py` | (없음) | 20 OK |
| `test_dev_pipeline*` | 209, 실패 1: `test_repository_switch_is_off (test_dev_pipeline_api_route.PickRouteTests)` | 209, 실패 1: 같은 이름(새 실패 0) |
| `test_approval_human_check*` | 28 OK | 28 OK |

실행: `python -B -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"`(명령에 auto_core 문자열 없음, `-B`라 `__pycache__`가 생기지 않음).

병합 뒤 상태 시험: 임시 폴더에 두 훅, 두 테스트, 두 제안 settings를 복사하고 `.claude/settings.json` 자리에 wtwarn 제안 파일(sha256 `c341b871…`)을 두었다. 결과는 `test_worktree_base_warn_hook.py` 20 OK, `test_kiwoom_order_block_hook.py` 25 OK. worktree의 실제 settings.json은 건드리지 않았다.

시간(old-x 꼴 입력, subprocess, 이 PC, 2026-11-28): 5회 `0.038 · 0.043 · 0.033 · 0.033 · 0.032`초, 중앙값 0.033초(2026-11-27: 중앙값 0.029초). 따로 잰 10회는 최대 0.044초다. 테스트의 상한은 느슨하게 두었다(중앙값 < 1.0초, 각 < 5.0초). 각 1.0초 미만 판정은 Judge A 7번 측정으로 한다.

직접 시도한 경계(합성 입력, 모두 종료 0·stderr 0):
- 끝 역슬래시, `\\?\` 접두, 슬래시 경로, UNC(`\\localhost\C$\…`), 소문자 드라이브: old는 경고, new는 0바이트.
- 경로에 `{x}`·한국어·`##`: 경고.
- 실제 메인 체크아웃과 이 worktree: 0바이트.
- `/e`만: 0바이트.
- `.git`에서 65단계 아래: 0바이트(설계상 판정 불가, 7절 한계).

## 6. 병합 스크립트 (`docs/claude/wtwarn-1127-merge.ps1`)
- 경로는 모두 `$PSScriptRoot`에서 계산한다. Builder worktree = `$PSScriptRoot\..\..`, 메인 = 그 `\..\..\..`, runtime = 메인 `\..\runtime\stock-strategy-scheduled`. 메인·runtime·Builder worktree를 읽는 git은 모두 `git --no-optional-locks`이고, `--`가 PowerShell에 먹히지 않도록 인자를 배열로 넘긴다. 쓰는 git은 메인의 `add`·`commit`·`reset`(되돌리기)뿐이다.
- `$PSCommandPath`가 Builder worktree의 이 파일이 아니면 멈춘다. 병합 뒤 메인에 복사된 사본을 실행하면 아무것도 하지 않는다.
- 바꾸기 전 확인. 하나라도 어긋나면 `WTW_STOP <이유>`를 내고 종료 2, 아무것도 바꾸지 않는다.
  1. 대화형 콘솔(4조건 + 두 표준 핸들) 확인 뒤 Enter 한 번.
  2. `Test-Windows`(화~토 05:45–09:00 KST, 매일 23:05–23:45 KST, `_lock`, `_dev-queue\*.txt`, 예약 작업 5개 Running) — 시작 때와 복사 직전 두 번. 날짜 잠금은 없다.
  3. 메인 브랜치 `codex/master-recovery-expansion`. Builder 브랜치 `worktree-wtwarn-1127`, HEAD `26d5a79…`(스크립트 54행 `$baseCommit`). 기준이 메인 HEAD의 조상이고, 기준 이후 메인에서 바뀐 경로는 `docs/claude/`뿐.
  4. Judge 보고서(메인 `docs/claude/wtwarn-1127-judge-report.md`): 마지막 비지 않은 줄이 `VERDICT: PASS`, `base: 26d5a79b47d0600a73128d695fa012e3ed6209cd` 줄이 있음. `## merge-sha256` 절에서 `^[0-9a-f]{64}  \S+$` 줄만 읽고, 9개 경로가 각각 정확히 1번 있어야 한다(지시문보다 엄격하게 중복·목록 밖 경로도 멈춘다). 실제 파일(자기 자신 포함)과 비교하며, 고정 해시 상수는 없다.
  5. 메인 설계 문서 3개 = Judge 해시. 메인 settings sha256 = `459cd04f…`. 메인 kiwoom 테스트 = 기준(`diff --quiet <기준> --`, 미추적·스테이지 없음). 새 경로 5개가 메인에 없음. 메인 스테이지가 비어 있음.
  6. Builder worktree 변경 집합이 복사 목록 6개와 정확히 같음.
  7. `main` = 41f7b3f…, `origin/HEAD` → `refs/remotes/origin/main` = d574379…, runtime이 깨끗하고 HEAD = 41f7b3f.
  8. 훅 시험: 임시 폴더 (가) `.git` 폴더 + CLAUDE.md, (나) `.git` 파일. stdin은 UTF-8 파일로 쓰고 `Start-Process -RedirectStandardInput`으로 넘긴다. (가)는 0바이트·종료 0, (나)는 표지 JSON·종료 0. 임시 폴더는 finally에서 지운다.
- 두 번째 `Test-Windows` 뒤에 5와 해시를 다시 확인하고, 원래 settings·kiwoom 바이트를 메모리에 보관한다(sha256 재확인).
- 바꾸기: 복사 6개(새 경로는 복사에 성공한 것만 지울 목록에 넣음) → 제안 바이트를 메인 `.claude/settings.json`에 씀 → 복사본 sha256을 Judge 해시와 대조 → 메인에서 두 테스트 → `git add -- <7경로>` → 스테이지 집합이 정확히 7경로인지 확인 → 경로 지정 커밋 1개(ASCII 메시지, 끝 `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`).
- 커밋 전 어느 실패·중단(Ctrl+C 포함, try/finally)에도 `Restore-Main`이 돈다: `git reset -q -- <경로들>` → 보관 바이트로 settings·kiwoom 복원 → 지울 목록만 삭제 → 경로 상태가 비지 않으면 `ROLLBACK_INCOMPLETE <목록>` → `WTW_STOP <이유> (rolled back)`.
- 바꾼 뒤 확인: 7의 값들, 메인 settings = 제안 파일, 경로가 깨끗한지. 어긋나면 `WTW_AFTER_FAIL`과 되돌리기 줄을 내고 종료 3(자동 되돌리기 없음).
- 마지막 출력: `COMMITTED <sha>`, `git show --stat --oneline`, 되돌리기 한 줄 `git -C '<메인>' revert --no-edit <sha>`, Judge B 시작 안내, `WTW_DONE`.
- 하지 않음: push, `main`·`origin/HEAD`·runtime 변경, dev-merge·dev-run·dev-queue, `-ApproveAuthority`, Judge 보고서 복사·커밋, 키움.
- Builder 확인 범위: 스크립트 전체는 실행하지 않았다(실행하면 병합된다). PS 5.1 파서 오류 0을 확인했고, 읽기 전용 부분(배열 인자 `Git-Read`, 3·5·7의 값, 8의 훅 시험 블록)을 따로 떼어 PS 5.1에서 돌려 기대값을 확인했다.

사장 실행 줄(Judge A PASS 뒤, 사장 PowerShell에서):
```powershell
& 'E:\사업\##금동한\코덱스저장소\.claude\worktrees\wtwarn-1127\docs\claude\wtwarn-1127-merge.ps1'
```

## 7. 새 파일 sha256 (CRLF 그대로 — 병합 스크립트와 이 보고서는 Judge A가 적음)
| sha256 | 파일 |
|---|---|
| `85c9b089d752e96371e4f5f925641f38964cece9e18f23efa1a7cb9be65bf131` | .claude/hooks/worktree_base_warn.py |
| `17b05bbb8613ba2830cdb0beaff510f856f8748d20140d09c3bd3e5ded273def` | manage-us-stock-strategy/tests/test_worktree_base_warn_hook.py |
| `19869c6e98eb96de07a6d40fd263ce0fb28934e5e2310d8c08c7f7df5ed0dc11` | manage-us-stock-strategy/tests/test_kiwoom_order_block_hook.py |
| `c341b871a6e0ca473e9ae0d0d1c8fa4c221c359e50e7b1d3c060740015c96a71` | docs/claude/wtwarn-1127-settings-proposed.json |

## 8. 한계
설계 2-6 그대로:
- 덮는 범위는 데스크톱 앱 worktree 세션이다. 옛 worktree 폴더에서 터미널로 `claude`를 바로 켜면 그 폴더 설정(없음)을 읽어 훅이 없다.
- 경고는 문맥일 뿐 막지 않는다. Claude가 따르지 않을 수 있다 → 설계 7절 2단계 판정.
- 옛 세션이 `.git` 없는 추가 작업 폴더로 `cd`한 뒤 압축되면 조용하다. 정상 세션이 옛 worktree로 `cd`한 채 압축되면 경고가 뜬다.
- 훅은 base 커밋을 모른다(git 호출 없음). "CLAUDE.md 없음 = 옛 기준"으로 판단한다.

이번에 새로 정한 것·찾은 것:
- `/x`(드라이브만)는 `X:` 대신 `X:/`로 바꾼다. `X:`는 그 드라이브의 '현재 폴더'라는 뜻이 되어 훅 프로세스 폴더(메인)에 따라 판정이 바뀌기 때문이다. 지시문의 'X: + 나머지'에서 나머지가 빈 경우만 다르다.
- 자리 채우기는 `str.replace`만 쓰되, 먼저 자리를 NUL/SOH 표지로 바꾼 뒤 main_claude → root 순서로 넣는다. 경로에 `{root}`·`{main_claude}` 글자가 있어도 다시 채워지지 않는다(테스트 있음).
- 정규식은 `re.match(<문자열>, …)`로 쓴다. `compile`이라는 이름이 속성으로도 나오지 않게 하려는 것이다.
- `.git`에서 64단계보다 깊은 하위 폴더에서 시작하면 판정 불가(조용함)다. 실제 깊이에서는 일어나기 어렵다.
- `test_dev_pipeline_api_route.PickRouteTests.test_repository_switch_is_off`는 이 작업 전부터 실패한다(기준선). 이 작업과 무관해서 손대지 않았다.
- 병합 스크립트는 Builder worktree가 남아 있어야 돈다(복사 원본). 병합 전에 worktree를 지우면 멈춘다.

## 9. 하지 않은 것
커밋·push·병합, `.claude/settings.json`·settings.local.json·CLAUDE.md·AGENTS.md·tools/**·정책·상태 파일 수정, 허용 밖 기존 테스트 수정, `main` ref·runtime worktree·`origin/HEAD` 변경, CLAUDE.md 복사·생성, user-global 설정, dev-run·dev-merge·dev-queue·auto_core·apply 실행, 키움 도구·CLI, 비밀 읽기. 메인 체크아웃은 읽기만 했다(`--no-optional-locks`). 관제판 갱신도 하지 않았다(Builder는 하지 않음).

## 10. 2026-11-28 재실행 (기준 커밋 ea3763f → 26d5a79)
- 이유: 2026-11-27 산출 뒤 메인 브랜치가 `26d5a79`(policy-a 병합, docs/claude 밖 14경로)까지 앞서, 시작 확인 2(`git merge-base --is-ancestor codex/master-recovery-expansion HEAD`)가 종료 코드 1이었다. 지시문대로 `wtwarn-1127-BLOCKED.md`만 쓰고 멈췄다. 이대로면 병합 스크립트 확인 3에서도 멈춘다.
- 사장 지시(2026-11-28, 이 대화): 이 worktree 브랜치만 `git merge --ff-only codex/master-recovery-expansion`으로 앞으로 감고, BLOCKED 파일을 지운 뒤 다시 시험하고, 병합 스크립트·보고서의 기준 커밋을 26d5a79로 고친다. 메인·main·runtime은 건드리지 않는다.
- 한 일: `Updating ea3763f..26d5a79 Fast-forward`(커밋 0개였으므로 미커밋 산출 6개 그대로). 시작 확인 2 → 종료 코드 0. `docs/claude/wtwarn-1127-BLOCKED.md` 삭제.
- 범위 `ea3763f..26d5a79`에서 `.claude/settings.json`·`.claude/hooks/`·`test_kiwoom_order_block_hook.py`는 바뀌지 않았다(`git diff --quiet` 종료 코드 0). 그래서 훅·두 테스트·제안 settings는 손대지 않았다. sha256이 7절 표와 같다(2026-11-28 재계산).
- 병합 스크립트 바꾼 줄(54행, 이 한 줄만 — 26d5a79를 ea3763f로 되돌리면 2026-11-27 sha256 `edc179ed…`와 같음, CRLF·ASCII 유지, PS 5.1 파서 오류 0):
  - 전: `$baseCommit = 'ea3763f840b5d2816b48351921dbfcb1afca4047'`
  - 후: `$baseCommit = '26d5a79b47d0600a73128d695fa012e3ed6209cd'`
- 기준선(26d5a79의 `git archive` 사본, 변경 없음) → 변경 뒤(이 worktree):
  - `test_kiwoom_order_block_hook.py` 25 OK → 25 OK
  - `test_worktree_base_warn_hook.py` (없음) → 20 OK
  - `test_approval_human_check*` 28 OK → 28 OK
  - `test_dev_pipeline*` 209, 실패 1 `test_repository_switch_is_off (test_dev_pipeline_api_route.PickRouteTests)` → 209, 실패 1 같은 이름. 새 실패 0.
- 병합 뒤 상태 시험(임시 폴더: 두 훅, 두 테스트, 두 제안 settings, `.claude/settings.json` 자리에 wtwarn 제안 파일 sha256 `c341b871…`): `test_worktree_base_warn_hook.py` 20 OK, `test_kiwoom_order_block_hook.py` 25 OK. 같은 자리에 원래(HEAD) kiwoom 테스트를 두면 `test_live_settings_are_the_base_or_exactly_the_proposed_file` 1개 FAIL(더한 통과 상태가 필요함을 다시 확인).
- 병합 스크립트 확인 값 읽기(2026-11-28, 읽기 전용): 메인 브랜치 `codex/master-recovery-expansion` = `26d5a79…`(= 기준, `26d5a79..` 바뀐 경로 0), `main` = `41f7b3f821a48b5b2e6d308de4ef4d6e5b92a993`, `origin/HEAD` → `refs/remotes/origin/main` = `d5743791486380394b90d1f95e68a01bcc56ebc2`, 메인 `.claude/settings.json` sha256 `459cd04f…`, 메인 kiwoom 테스트 sha256 = 26d5a79 사본과 같음(`87c055b7…`), 메인 `.claude/hooks/`에 새 훅 없음. 메인 작업 폴더의 git 상태(스테이지·미추적)와 runtime worktree 상태는 이 세션의 worktree 격리로 `git -C`를 쓸 수 없어 확인하지 않았다(병합 스크립트 확인 5·7이 실행 때 본다).
- 주의: 메인이 이 기준 뒤로 docs/claude 밖 경로를 다시 바꾸면 병합 스크립트 확인 3에서 멈춘다. 그때는 같은 방식(앞으로 감기 → 재시험 → 기준 커밋 갱신 → Judge A)을 다시 해야 한다.
