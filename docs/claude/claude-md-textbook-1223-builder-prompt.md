---
id: claude-md-textbook-1223-builder-prompt
title: "claude-md-textbook-1223 — CLAUDE.md 5곳 문구를 지금 사실에 맞추기 (보호 경로 수동 경로 Builder)"
date: 2026-12-23
class: "보호 경로(CLAUDE.md) 문구 변경 — 권한·한도·승인 장소·승인 형식 변경 없음. Builder(Opus, 자기 작업 폴더) → 별도 읽기 전용 Judge(Opus) → 병합은 사장 PowerShell"
source: "docs/claude/claude-md-textbook-proposal-2026-12-23.md 1절 ①~⑤. 착수 승인 기록은 그 문서 9절(오늘 날짜의 '착수' 기록이 없으면 시작하지 않는다)"
authority: "주문 권한·수량 권한 값 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장 쓰기 없음 · auto_core.py 실행 없음"
---

## 선행 조건 (하나라도 어긋나면 시작하지 않고 보고)
- 메인 체크아웃 = `E:\사업\##금동한\코덱스저장소`. 거기서 이 명령 하나로 해시를 잰다. 출력은 보고서 (a)에 그대로 적는다.
  `python -c "import hashlib,sys;[print(hashlib.sha256(open(p,'rb').read()).hexdigest(),p) for p in sys.argv[1:]]" CLAUDE.md docs/claude/claude-md-textbook-1223-apply.py`
  - CLAUDE.md = 0b584d372cee2fa91e88e1dbfab84cb1410b06c4775391112c940648f3e4e29a
  - docs/claude/claude-md-textbook-1223-apply.py = 5342cf63abe2f0a544e95a1a2313286b60e65d8354824aaa063cb38838aa0cee
- 제안서 9절에 오늘(KST) ①~⑤ '착수' 승인 기록이 있다. 승인은 그날만 유효하다. 이 기록은 제안서와 결정 색인에 남아 있는 '1/6 뒤'라는 앞선 문장보다 앞선다(⑥은 그대로 뒤로 남음).
- 지시문·제안서·스크립트는 메인 체크아웃의 절대 경로로 읽는다(아직 커밋 전이라 작업 폴더에는 없을 수 있다).

## 작업 위치
자기 작업 폴더(worktree)에서만 쓴다. 시작 커밋이 옛 판일 수 있으니 먼저 `git switch -C worktree-claude-md-textbook <메인 HEAD 전체 해시>`로 맞추고 `git log --oneline -1`로 확인한다. 자기 폴더가 메인 체크아웃이면 멈추고 보고한다.

## 할 일 (이것만)
1. 작업 폴더 루트에서 한 번만: `python "E:\사업\##금동한\코덱스저장소\docs\claude\claude-md-textbook-1223-apply.py" .`
   출력이 `OK CLAUDE.md 9fc991579f6c1169693d6cface2e84492f2e15945ea796579626f818e9558028` 한 줄이 아니면 더 하지 말고 멈춰서 출력을 보고한다. 손으로 고쳐 맞추지 않는다.
2. 스크립트가 넣는 것(확인용. 행 번호는 고치기 전 기준):

   | 스크립트 이름 | 제안서 | 행 | 바뀌는 것 |
   |---|---|---|---|
   | E1 | ① | 7~8 | 지금 decision_mode를 정책 파일에서 읽게 하고 'compare면 사장이 켤 때까지 입력 안 함'은 그대로 |
   | E2 | ③ | 104~107 | 은퇴한 승인 고정의 이력을 덜고 살아 있는 규칙(커밋 안 한 핵심 파일이면 읽기 전에 실패)을 앞에 |
   | E3 | ⑤ | 117 | 문서 파일 이름 3개를 덧붙임(결정 색인은 커서 검색해 보라는 말 포함) |
   | E4 | ② | 148~149 | Opus 5.5·Sonnet 5.5 뒤에 '+' |
   | E5 | ④ | 157 | 개발 당번 스레드 문장 1개를 덧붙임(변화가 없는 날에도 관제판에 쓰되 정해진 것만) |

   136행(시나리오 SCN-27H1)은 바꾸지 않는다.
3. 시험(이 두 줄만, 글자 그대로, 작업 폴더에서):
   - `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_reconcile_broker_state.py"`
   - `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_cowork_to_room_k3.py"`
   OK가 아니면 고치지 말고 실패 이름을 적어 멈춘다.
4. 보고서 `docs/claude/claude-md-textbook-1223-report.md`(작업 폴더 안 새 파일): (a) 기준 커밋 전체 해시·작업 폴더 경로·브랜치·선행 조건 출력 (b) 1번 출력 그대로 (c) `git diff --stat -- CLAUDE.md` 출력 그대로 (d) 두 시험의 마지막 3줄 그대로. diff 본문은 옮기지 않는다(Judge가 직접 본다). 권한 표지 글자(주문·수량 권한 칸 이름)는 보고서에 쓰지 않는다. '예상'·'미실행' 같은 문장도 쓰지 않는다.

## 지켜야 할 것
- CLAUDE.md와 보고서 말고는 만들지도 고치지도 않는다. 손 편집과 줄바꿈 변환을 하지 않는다.
- git은 status·diff·log·rev-parse·switch만. add·commit·push·merge·reset·브랜치 삭제 금지.
- 주문·키움·일지·원장·예약·정책·상태와 무관하다. auto_core.py·reconcile_broker_state.py·dev-run·dev-merge·dev-queue 실행 금지. .env·토큰·계좌번호·API 키 읽기 금지. .claude 설정 수정 금지.
- 도구가 막히거나 지시문이 서로 어긋나면 우회하지 말고 멈춰서 무엇이 막혔는지 보고한다.

## 연결표 (analysis-linkage-map 1절 8번)
| 바뀌는 줄 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| E1 7~9행(새) | Builder가 스크립트로, 사장 병합 뒤 적용 | 모든 회사PC 세션 시작 때 CLAUDE.md → workspace/policies/auto_core.json 12행 | 세션이 주문표를 옛말대로 '비교 중'이라 안내하지 않고 파일의 지금 값을 봄 | 정책 값이 바뀌어도 문장은 틀리지 않음(값을 파일에서 읽음) | 연결 |
| E2 105~107행(새) | 〃 | 회사PC 세션 → T1 보고서 F6, auto_core_reconcile.py 1351~1354행 | 핵심 파일을 고친 채 커밋을 미루지 않음 | 코어가 읽기 전에 실패하고 그날 결과에 남음 | 연결 |
| E3 117행(새) | 〃 | 프로젝트 지침을 받지 않는 세션 → docs/claude/00-home.md | 결정 색인·해결법 모음을 찾음 | 매달 대조(관제판 textbook-monthly-1223) | 연결 |
| E4 148~149행(새) | 〃 | 회사PC 세션 → code.claude.com prompt-caching 108행 | 5.6 세션에서 노력만 바꿀 때 재시작하지 않음 | 매달 대조가 공식 문서를 다시 봄 | 연결 |
| E5 157행(새) | 〃 | 개발 당번 스레드 → dev-dashboard-protocol.md 17행(1절 7번) | 당번이 변화 없는 날에도 '돌았다' 기록을 남기고, 정해진 칸만 씀 | 당번 판정(12/28)과 매달 대조 | 연결 |
