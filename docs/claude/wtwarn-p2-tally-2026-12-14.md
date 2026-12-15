---
id: wtwarn-p2-tally-2026-12-14
status: "닫힘 — NO_CHANGE. 2026-12-15 00:05 KST 사장이 사장실 스레드 카드에서 '만들지 않음(NO_CHANGE)' 직접 선택. 고정 기준 (가) 충족 뒤 물어 정함"
summary: "옛 기준 worktree 경고 훅(wtwarn-1127, 병합 0bd3dee 2026-11-30 11:32 KST) 14일 집계. 실사용 발동 2세션, (가) Edit·Write 1세션 3회(세션 임시 폴더 scratchpad 파일만, 저장소 밖), (나) git commit·push 0, 놓침 0."
---

# wtwarn-p2 — 옛 기준 worktree 경고 훅 14일 집계 (2026-12-14)

- 판정 근거: `docs/claude/wtwarn-1127-design.md` 7절(150-154행), 결정 색인 `active-decisions.md` 196행(wtwarn-p2), 집계 방법 보강 `docs/claude/wtwarn-1127-judge-post-merge.md` 113행(구조로 셈).
- 기간: 병합 2026-11-30 11:32:37 KST(02:32:37Z) ~ 집계 시각 2026-12-14 23:5x KST.
- 자료: 사장 PC `C:\Users\금동한\.claude\projects\**\*.jsonl` (읽기만, Desktop Commander 검색·PowerShell 읽기). 집계한 사람: 사장실 회사PC 스레드 '옛 작업 폴더 경고 2주 집계'.

## 1. 발동 세션 (훅이 넣은 표지 = `attachment.type` `hook_additional_context` + `[wt-base-warn v1`)

`[wt-base-warn v1` 글자를 담은 기록은 119줄이지만, 훅 첨부 구조인 것만 세면 기록 6개다. 나머지(설계·Builder·Judge 세션, gemini-hk2b1, room-pc-link-1130, document-review 등)는 표지를 글로만 담았다.

| 기록 | source · 시각(KST) | 구분 | (가) Edit·Write·NotebookEdit | (나) git commit·push |
|---|---|---|---|---|
| friendly-cannon-a8ddf8 / 5dff5cd3 | startup 11:40 · compact 11:46 | Judge B 시험 La — 제외 | 제외 | 제외 |
| friendly-cannon-a8ddf8 / 506a9ea3 | startup 11:47 | Judge B 시험 La — 제외 | 제외 | 제외 |
| friendly-cannon-a8ddf8 / 252d4a8a | startup 12:38 | Judge B 시험 La — 제외 | 제외 | 제외 |
| silly-dewdney-732bd8 / 209e77bc | resume 11:40 | Judge B 시험 Lb — 제외 | 제외 | 제외 |
| **unruffled-yonath-3eebeb / c3b702af** | **startup 11/30 13:58** | 실사용 | 0 | 0 |
| **cli-anything-analysis-b048d3 / ac98e295** | **resume 11/30 14:24** | 실사용 | **3** (Write 1·Edit 2, 14:37~14:38) | 0 |

- 실사용 발동: 2세션(startup 1, resume 1). 12/1 이후 발동 0.
- (가) 세부: ac98e295 375·389·391행. 세 번 모두 같은 파일 `C:\Users\금동한\AppData\Local\Temp\claude\…\ac98e295-…\scratchpad\QGIS노선분석_인계_20261130.md`(그 세션 전용 임시 폴더, 저장소·worktree 밖). 내용은 환경영향평가 쪽 인계 메모였고, 저장소 파일 수정·커밋은 없다.
- (나): 실사용 2세션 모두 명령에 `git commit`·`git push` 0.

## 2. 놓침 수

- 병합 뒤 쓰인 기록 399개(하위 작업자 제외 204개가 병합 뒤 cwd를 가짐) 가운데, cwd의 맨 위(.git 있는 첫 폴더)에 CLAUDE.md가 없는 worktree 세션은 6개이고 6개 모두 표지가 있다. **놓침 0.**
- git 폴더가 아닌 곳(임시 scratchpad·`E:\사업` 상위·tmp)의 세션 41개는 설계 2-2절 4번 '판정 불가 → 조용'이라 놓침이 아니다.

## 3. 판정

- 고정 기준(7절 153행): 14일 안에 (가) 또는 (나)가 1건 이상이면 2단계 가드 설계를 사장에게 제안, 0건이면 NO_CHANGE.
- 결과: **(가) 1세션 3회 → 기준 충족.** 기준은 바꾸지 않으므로 사장에게 묻는다(기본 NO_CHANGE, 답 없으면 NO_CHANGE).
- 이 스레드 권장: **NO_CHANGE로 닫기.** 이유: 3회 모두 세션 전용 임시 폴더의 인계 메모였고 저장소·장부·커밋에 닿지 않았다. 2단계 가드(Edit/Write 거절)가 있었다면 이 무해한 임시 메모도 막혔을 것이다. 12/1 이후 옛 worktree 세션이 0이라 위험 노출도 작다.
- 결론을 바꿀 조건: 옛 worktree 세션이 저장소 안 파일을 Edit·Write하거나 git commit·push한 기록이 1건이라도 나오면 가드 설계를 다시 권한다.

## 4. 사장 결정

- **NO_CHANGE** — 2026-12-15 00:05 KST(15:05Z), 사장이 사장실 스레드 '옛 작업 폴더 경고 2주 집계'의 카드 "옛 작업 폴더에서 수정·커밋을 막는 2단계 가드를 만들까요?"에서 '만들지 않음(NO_CHANGE)'을 직접 누름. 경고 훅(wtwarn-1127)은 그대로 둔다. 관제판 wtwarn-p2 → done.
