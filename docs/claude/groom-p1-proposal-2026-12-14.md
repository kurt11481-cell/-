# 수정안 groom-p1-1214 — Gemini 작업방 띄우기 파일 6개를 권한 경로에 넣기 (P1, 수동 경로)

- 부딪히는 결정: 없음. active-decisions.md 250행 gemini-collab-1214 덧붙임(19:48:16·20:42:43 카드)이 '이 카드만으로 권한 경로 6줄' 하지 않음이라 적었으므로, 이 수정안에 따로 카드를 받는다.
- 등급 A(권한), Opus. 근거: docs/claude/groom-up-xreview-2026-12-14.md 3절 P1(196~206행)·1절 ③(43~49행).
- 기준 커밋: d04e7637d0966f877103b7430709ec6c3181c24a (groom-up2 병합, 사장 2026-12-14 21:52 KST).
- 지금 tools/dev_pipeline/authority-paths.txt: 68행, sha256 a60a5f5f7c3a223285b5a781251aa82bbdc4186ce1f93011cab9e3c81d4d03b1(작업 트리, CRLF), 저장은 LF.

## 1. 바꾸는 것 (한 파일, 끝에 8줄 덧붙임 = 빈 줄 1 + 주석 1 + 경로 6, 최종 76행)

출처: 기준 커밋의 docs/claude/groom-up-xreview-2026-12-14.md 200~206행과 글자가 같다.

```
# Gemini room launcher, run by an elevated Windows task (groom-up, 2026-12-14)
manage-us-stock-strategy/scripts/gemini_room_up.py
manage-us-stock-strategy/scripts/gemini_room_common.py
manage-us-stock-strategy/scripts/register_gemini_room_task.ps1
manage-us-stock-strategy/assets/gemini-room-config.json
manage-us-stock-strategy/assets/gemini-room-up-config.json
manage-us-stock-strategy/tests/test_gemini_room_up.py
```

- 위 줄 앞에 빈 줄 1개(다른 묶음과 같은 꼴). 기존 68행은 그대로.
- 기대 결과(2026-12-14 22:01 KST 회사PC에서 계산): 작업 트리 CRLF면 76행 4,544바이트 sha256 706bd6bd7dec8040384a22551f4de52f503b1ec1470f6c59b0d74bc032124a09, LF면 76행 4,468바이트 sha256 46111fc75f21963e167259a441c8de427ed1c5639ef411e0739db50e51a46de1. 저장본(LF) git blob = 645100bffb2bda35d36ab47c507b7d64a711f45c.
- 범위 확인: 관리자 작업이 복사·해시 대조하는 파일은 up.py·common.py·config json 2개(register_gemini_room_task.ps1 34~39행). unpack·guest.sh는 보통 권한·방 안에서 돌아 범위 밖(Fable 조언, 원문 확인).
- 효과: 앞으로 개발 큐 일이 이 6개 파일을 고치면 Builder·시험·Judge는 그대로 돌지만 끝이 NEEDS_APPROVAL이 되어 사장 `-ApproveAuthority` 한 줄 없이는 병합되지 않는다(파일 머리 1~3행). 관리자 예약 작업이 복사해 실행하는 코드를 일반 병합으로 바꾸는 길을 닫는다(xreview 1절 ③).
- 바뀌지 않는 것: 프로그램 동작, 주문·키움·정책·상태·예약·방 설정, 다른 권한 경로 줄.

## 2. 시험

- `tests/test_dev_pipeline.py` test_authority_paths_file(2122~2141행)은 줄마다 실제 파일이 있어야 통과 — 6개 모두 병합본(d04e763)에 있음(2026-12-14 21:5x KST ls 확인).
- Builder·Judge·병합 스크립트가 `python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*"`를 돌린다. 기준 커밋에서 이미 실패하는 시험은 Builder 보고에 이름으로 적고, 새 실패 0이어야 한다.

## 3. 길 (CLAUDE.md 85~99·152~154행)

```
카드(사장 탭) → 결정 기록(이 문서 6절·결정 색인)
      │
      ▼
Builder(원격 세션, 자기 worktree, 브랜치 worktree-groom-p1, 기준 d04e763)
  authority-paths.txt 8줄 + 보고 docs/claude/groom-p1-report.md
      │
      ▼
Judge(따로 원격 세션, 읽기 전용) → docs/claude/groom-p1-judge-report.md, 끝줄 VERDICT
      │
      ▼
사장 PowerShell 한 줄: docs/claude/groom-p1-merge-2026-12-14.ps1 (해시·시험 확인 뒤 병합)
```

- 하지 않음: 이 카드로 설치 한 줄·P2·켜기·큐 등록. dev-run·dev-merge·dev-queue는 세션이 돌리지 않음.
- 권한 일 동시 1개(CLAUDE.md 140행): 카드 전 22:01 KST 확인 — 개발 큐 0건, dev-run 잠금 없음, LATEST = groom-up2 병합(12:52Z). 관제판 표의 진행 중 권한 일은 확인 필요.
- 날짜(CLAUDE.md 96~97행): 이 카드 승인은 탭한 날(KST)에만 쓴다. 탭·Builder 시작·Judge 시작·병합이 모두 그날 안이어야 하고, 병합 스크립트는 그날로 잠그며 23:20~23:45(문서 자동 커밋)에는 스스로 멈춘다. 자정을 넘기면 날짜를 고쳐 다시 내지 않고, 다음 날 새 제안 id(groom-p1-<MMDD>)에 끝난 단계의 sha256을 적어 새 카드를 받은 뒤 안 끝난 단계만 잇는다.
- 병합 스크립트 확인: worktree 커밋 뒤·merge 전에 `git diff --numstat <base> HEAD -- tools/dev_pipeline/authority-paths.txt` = `8 0`, `git rev-parse HEAD:tools/dev_pipeline/authority-paths.txt` = 645100bf…가 아니면 병합하지 않는다.
- 되돌리는 법: 병합 커밋을 `git revert -m 1 <병합>` — 8줄만 빠짐, 다른 파일 영향 없음.

## 4. 함께 올리기로 한 안건 K1·K2 — 이번 카드 밖

- 2026-12-10 17:50 KST 사장 요청("그때 제안서에 넣어줘", orchestration-redesign-2026-12-10.md 10절): 다음 tools/ 수동 경로 제안서에 K1(Judge API 월 상한 devpipe.py 120행 60 → 85)·K2(ops-fixes D07을 README '## 지시문' 줄로)를 같이 올린다.
- 이번에는 묶지 않는다: P1은 교차 검토가 그대로 정한 줄이라 작게 두고, K1·K2는 일반(권한 아닌) tools/ 변경이라 P1 병합 뒤 같은 수동 경로로 따로 카드를 올린다. 승인 아님.

## 5. 결론을 바꿀 조건

- 6개 중 하나라도 병합본에 없거나 이름이 다르면 그 줄을 빼지 않고 멈추고 보고.
- test_authority_paths_file 또는 다른 test_dev_pipeline* 시험에 새 실패가 나오면 병합하지 않음.

## 6. 결정 기록 (CLAUDE.md 93~95행 5칸, 카드 탭 뒤 하네스 원문에서 적음)

| 카드 메시지 id | 제안 id | 고른 선택지 | 탭 계정 id | 탭 시각(KST) |
|---|---|---|---|---|
| cmsg_0137MRzn9nuDvvQmVxm6WeX9WNZYvGT28wTo3iQjVLCUcA | groom-p1-1214 | 승인하고 오늘 밤 진행 (option_index 0) | user_01KuMGKfZu1SBYxtMmg4vAiH (프로젝트 소유자) | 2026-12-14 22:11:30 |

## 7. 재검토 기록

- [등급 A] 조언(Fable) 8건 — 결론 바뀜 1(날짜 넘김 규정) · 정정 7(지시문에 줄 넣기·줄 끝 바이트 확인·Judge 시험 폴더·병합 전 blob 확인·보고 해시·카드 전 확인·줄 수) · 미반영 0 (작업자 약 15만 토큰, 5분 22초)
