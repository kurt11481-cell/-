# Harness² 아이디어 적용 계획 — 1~3번 차례로 (2026-12-02 KST)

근거: 사장 결정 카드 '1~3번 차례로 진행'(2026-12-02 09:08:39 KST, 스레드 'Harness2 도구 도입 검토'). 검토 문서 tool-review/harness2-review-2026-12-02.md 7절 2판.
이 문서는 클라우드 조사 스레드가 쓴 수정안이다. 저장소 쓰기·tools/ 수정·예약 변경은 회사PC 실행 스레드와 사장 직접 입력으로만 한다.

## 1. 공통 교훈 3줄 고정 (tools/ 비권한 변경 — 사장 직접 입력 필요)
기준: 브랜치 codex/master-recovery-expansion, HEAD 78d4758 (12/2 09:1x KST 읽음).
- tools/dev_pipeline/builder-rules.md — 지금 sha256 22604d0a…f5c38a1d, 10행, **CRLF**.
- tools/dev_pipeline/README.md — 지금 sha256 1e6c4f64…a86e3cc.

근거(회사PC dev-runs 원문 직접 확인):
| 원인 | 실행 | 원문 |
|---|---|---|
| 보고 파일에 권한 표지 이름을 글자 그대로 써서 class가 올라가 Judge FAIL | d10-spy, state-fixture2, first-collect, bar-isolate | 각 judge-1.json min_fixes |
| 파이썬 코어 ASCII 시험 새 실패 | evo-s1, postapply-d4, llm-iccheck | 각 checks-1.json reasons `test_python_core_is_ascii_only` |
| 바꿀 값의 기대값을 가진 테스트가 allowed_paths 밖이라 BLOCKED | dst-label, recon-cap 외 4건(조언 작업자 셈) | 각 result.json reasons |

넣을 줄(초안 — 실행 스레드가 원문 대조 뒤 확정):
- builder-rules.md 8행 다음에 2줄
  - `- 파이썬 코어 파일도 ASCII만 쓴다(테스트 test_python_core_is_ascii_only). 한글은 문서·보고 파일에만.`
  - `- 보고 파일·주석에 권한 표지 문자열(ORDER_MARKERS·authority-paths.txt에 있는 이름)을 글자 그대로 쓰지 않는다. 쓰면 class가 올라간다. '권한 표지 4종'처럼 풀어 쓴다.`
- README.md '## 지시문' 본문 항목 다음에 1줄
  - `- 지시문을 쓰기 전에 바꿀 값의 기대값·골든 해시를 가진 기존 테스트를 rg로 찾아 allowed_paths에 넣는다. 빠지면 Builder가 BLOCKED로 멈춘다.`
확인 필요(실행 스레드): ASCII 시험이 보는 파일 범위의 정확한 경로, builder-rules.md에 표지 이름을 쓰지 않고도 뜻이 통하는지.

경로: devpipe-change-route 선례(수정안 → 사장 직접 입력 → 같은 날 회사PC 실행 스레드 → Builder worktree → 별도 읽기 전용 Judge → 사장 PowerShell 병합). 지시문에 '## 연결표'·'## Judge 확인 항목' 필수.
사장 직접 입력 문장(실행 스레드에서): `tools 변경 승인: harness2-rules — builder-rules.md 2줄·dev_pipeline README 1줄 (harness2-apply-plan-2026-12-02.md 1절)`
되돌리기: 두 파일을 위 sha256 판으로 되돌림.

## 2. 개발 큐 교훈 절 (문서만 — 승인 불필요)
- 자리: docs/claude/ops-fixes.md 안에 '## 개발 큐 교훈' 절 1개(새 파일 안 만듦 — 'LLM 위키' 스레드와 겹침 조정, 나중에 RUNBOOK으로 합칠 때 함께 옮김).
- 형식: `### D01 <원인 꼬리표>` — 언제(상황) → 이렇게(규칙) · 실행 id · 원문(result/judge/checks 파일) · 확인 날짜. 첫 줄은 1절 세 원인으로 채움.
- 적는 때: 개발 큐 결과가 재시도·BLOCKED·STOP이면 그 결과를 읽은 스레드가 1줄. 같은 꼬리표 3회 → builder-rules.md 후보(ops-fixes 승격 규칙 그대로).
- 옮겨 적는 자리: 새 지시문의 기존 '## 지켜야 할 것 (어기면 Judge FAIL)'과 '## Judge 확인 항목'.
- 함께: ops-fixes 사본(프로젝트 파일 claude/ops-fixes.md) 갱신, make-index.py 실행 규칙은 ops-fixes 머리대로.

## 3. 주간 회의 집계 한 줄 (예약 작업 변경 승인 1건 + H1)
- 지금: ceo.py:151은 dev-runs/LATEST.json 1건만 읽음.
- 바꿀 것: 지난 7일 dev-runs result.json을 세어 '실행 N · 재시도 뒤 통과 N · BLOCKED N · 같은 원인 2회 이상: <꼬리표>' 한 줄(LLM 문장 아님).
- 경로: 지침 4절 ①~⑥(지시문·ceo.py 보관, 지금·바꿀 sha256, diff, 일정·모델·폴더·권한 불변, 되돌리는 법, 연결표) + H1 옛판·새판 대조(playbooks/README.md:51~58) + 사장 `예약 작업 변경 승인: 주간 팀장회의` 한 줄. 첫 실행 확인은 다음 일요일.

## 4. 연결표 (6칸)
| ① 자료 | ② 누가 적나 | ③ 읽는 점검 | ④ 바뀌는 행동 | ⑤ 끊김 알림 | ⑥ 메울 승인 |
|---|---|---|---|---|---|
| dev-runs result·judge·checks (연결) | 결과 읽은 스레드가 ops-fixes 1줄 (2절, 연결 예정) | Builder: builder-rules.md(dev-run.ps1:539, 1절 뒤 연결) · 작성자: README 1줄(1절 뒤 연결) | 지시문 '지켜야 할 것' 줄 (연결 예정) | 주간 회의 집계 줄 (3절 뒤 연결) | 1절 직접 입력 1건 · 3절 예약 변경 승인 1건 |

## 5. 순서
1절 실행 스레드(같은 날 직접 입력) → 2절(같은 스레드, 문서만) → 3절 수정안·카드(따로).
