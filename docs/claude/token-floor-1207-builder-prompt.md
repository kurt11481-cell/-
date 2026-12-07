---
id: token-floor-1207-builder-prompt
title: "token-floor-1207 — CLAUDE.md Session hygiene 노력 변경·대체 모델 문구 (보호 경로 수동 경로 Builder)"
date: 2026-12-07
class: "보호 경로(CLAUDE.md) 문구 변경 — 권한·한도·승인 장소 변경 없음. Builder(Opus, 자기 작업 폴더) → 별도 읽기 전용 Judge → 병합은 사장 결정"
source: "docs/claude/token-floor-claudemd-2026-12-07.md 4절 · 사장 직접 입력 2026-12-07 20:38:22 KST 'gemini 개발이 끝나면 개발큐에 올려도 되는가? 가능하다면 그때 개정해줘'(cmsg_0137MRzn9nuDvvQmVxm6WeX9JoakZKTHr3ea9justUwtuV) · active-decisions token-floor-1207"
authority: "주문 권한·수량 권한 값 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장 쓰기 없음"
---

## 선행 조건 (하나라도 없으면 시작하지 않고 보고)
- 메인 체크아웃 `E:\사업\##금동한\코덱스저장소`의 CLAUDE.md sha256 = 5239f2e9b034a942fff57c102beb6b286b17af7632c1a9c923c5a6c29dd385ff.
- 메인 체크아웃에 docs/claude/token-floor-1207-apply.py가 있고 sha256 = 3cadcfb425e3076be23d9314901011c3572653bfaea6e3e32c178d61342f44a7.
- 메인 체크아웃에 docs/claude/token-tips-review-2026-12-04.md와 docs/claude/token-floor-claudemd-2026-12-07.md가 있다(커밋 전이어도 된다).
- Gemini 개발 작업 gemini-hk3a3이 끝났다: 이 지시를 준 스레드가 시작 직전에 workspace/outputs/dev-runs/gemini-hk3a3/log.txt 마지막 줄을 확인해 아래에 적는다. 적혀 있지 않으면 시작하지 않고 보고.
  - 시작 직전 확인(2026-12-07 22:01 KST, 이 스레드): `2026-12-07T12:51:33Z END DEV-RUN gemini-hk3a3 READY_TO_MERGE judge=PASS` — 개발 실행 끝남, _lock 없음. 병합은 따로(이 작업과 파일이 겹치지 않음).
- 해시 확인은 이 명령 하나로 한다(메인 체크아웃에서): `python -c "import hashlib,sys;[print(hashlib.sha256(open(p,'rb').read()).hexdigest(),p) for p in sys.argv[1:]]" CLAUDE.md docs/claude/token-floor-1207-apply.py` — 출력을 보고서 (a)에 그대로 적는다.

## 작업 위치
이 세션 자기 작업 폴더(worktree)에서 `git switch -C worktree-token-floor <메인 HEAD 전체 해시>`. 기준 커밋 전체 해시와 작업 폴더 경로를 보고서에 적는다.

## 할 일 (이것만)
1. 작업 폴더 루트에서 `python <메인 체크아웃>\docs\claude\token-floor-1207-apply.py .` 한 번. 출력이 `OK CLAUDE.md 0b584d372cee2fa91e88e1dbfab84cb1410b06c4775391112c940648f3e4e29a` 한 줄이 아니면 더 하지 말고 BLOCKED.md(첫 줄 = 출력)를 쓰고 멈춘다.
2. 바뀌는 내용(스크립트가 바이트로 넣음, CRLF 유지): Session hygiene 'Model and effort' 항목 147~148행 2줄 삭제·4줄 추가 한 덩어리(146행 그대로). ① 자동 대체 모델도 모델 전환으로 친다(세션은 대체 모델에서 이어짐) ② 노력 변경 캐시 유지 모델에 Fable 5.1+·Haiku 5.5 추가, 구독·API 키 조건, Fable은 v2.1.260+ ③ 근거 문서에 token-tips-review-2026-12-04.md 추가.
3. 시험(이 두 줄만, 글자 그대로, 작업 폴더에서):
   - `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_reconcile_broker_state.py"`
   - `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_cowork_to_room_k3.py"`
4. 보고서 docs/claude/token-floor-1207-report.md(작업 폴더 안 새 파일): (a) 기준 커밋·경로·브랜치 (b) 1번 출력 그대로 (c) `git diff --stat`과 `git diff -- CLAUDE.md` 출력 그대로 (d) 두 시험의 마지막 3줄 그대로. '예상'·'미실행' 같은 문장을 쓰지 않는다. 보고서용 해시를 따로 재지 않는다(선행 조건 명령과 1번 출력이 해시다).

## 지켜야 할 것
- CLAUDE.md와 보고서 말고는 바꾸지 않는다. 손으로 편집하거나 줄바꿈을 바꾸지 않는다.
- git은 status·diff·log·rev-parse·switch만. commit·push·merge·reset 금지.
- 주문·키움·일지·원장·예약·정책·상태와 무관하다. auto_core.py 실행 금지, 비밀(.env*·토큰·계좌번호·API 키) 읽기 금지.
- 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 연결표 (analysis-linkage-map 1절 8번 — 이 변경 자체)
| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| CLAUDE.md Session hygiene 'Model and effort' 항목 | Builder가 apply 스크립트로 작성, 사장 병합 결정 뒤 적용 · 읽는 쪽은 모든 Claude Code 세션 시작 때 | CLAUDE.md 145~150행(새) → code.claude.com prompt-caching 89·99·101행(token-tips-review-2026-12-04.md 2절) | Fable·Haiku 세션에서 노력 변경 시 재시작 대신 /effort, 대체 모델로 넘어간 세션을 모델 전환으로 취급 | 끊김 — 공식 문서가 바뀌어도 알리는 점검 없음. 다음 토큰 재검토(날짜 미정, 토큰 사용 검토 스레드) 때 공식 문서 재확인으로 메움 | 연결(③④) · 끊김(⑤) |
