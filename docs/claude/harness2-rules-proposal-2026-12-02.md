---
id: harness2-rules-proposal-2026-12-02
title: "개발 큐 반복 실패 3종을 공통 규칙 3줄로 고정 (harness2-rules) — 수정안"
date: 2026-12-02
class: "비권한 보호 경로 변경(tools/). 수동 경로: 사장 직접 입력 → worktree Builder → 별도 읽기 전용 Judge → 사장 PowerShell 병합"
source: "/mnt/project-files/tool-review/harness2-apply-plan-2026-12-02.md 1절(사장 결정 카드 '1~3번 차례로 진행' 2026-12-02 09:08:39 KST), 사장 사장실 입력 'Harness 규칙 고정 실행해' 2026-12-02 09:14:03 KST"
---

## 1. 무엇을 바꾸나
기준 커밋 78d4758(codex/master-recovery-expansion). 두 파일 모두 작업 트리 CRLF, 줄 추가만.

| 파일 | 지금 sha256(작업 트리 바이트) | 바꾼 뒤 sha256 | 변경 |
|---|---|---|---|
| tools/dev_pipeline/builder-rules.md | 22604d0acb69375c60c5cea1abee10a8fc69abef8f43c77b09471b08c5f38a1d | c2fa4b97f4e27787c35afd64c2fb90aea21239466524f749cb5e463c2f013a09 | 8행 뒤 2줄 |
| tools/dev_pipeline/README.md | 1e6c4f64308bf390f9072c8721999663569ef4bbb4f78f9d84a3c295ba86e3cc | 95376034926da2b89c7e0951f22c0358354fc33dd12cec4056cc258b37f4fae7 | 18행('본문:') 뒤 1줄 |

목표본 전체: docs/claude/harness2-rules-target/builder-rules.md.txt, README.md.txt (위 '바꾼 뒤' 해시와 같은 바이트).

넣는 줄:
- builder-rules.md 9행: `- manage-us-stock-strategy/scripts/ 바로 아래 .py 파일은 주석·문자열까지 ASCII만 쓴다(시험 test_python_core_is_ascii_only·test_v25_ui_07_core_python_ascii가 본다). 이 제한은 그 폴더 .py에만 해당하고, 테스트·문서·보고 파일의 한글은 그대로 둔다.`
- builder-rules.md 10행: `- 보고 파일·주석에는 권한 표지 문자열(tools/dev_pipeline/README.md '권한 경로' 절의 이름)을 글자 그대로 쓰지 않고 '주문 표지'·'정지 스위치 키'처럼 풀어 쓴다(추가·수정·삭제한 줄에 있으면 class가 authority로 올라간다). 코드·테스트에 실제로 필요하면 쪼개거나 이어 붙여 피하지 말고 그대로 쓰고 보고에 알린다. 그 작업은 authority가 맞다.`
- README.md 19행: `- 지시문을 쓰기 전에, 바꿀 값·출력(키 추가 포함)을 기대값·dict 전체 비교·골든 해시·sha256 고정으로 붙잡은 기존 테스트·점검 파일을 `git grep`으로 찾는다. 찾은 파일마다 지시문에 '바꿔도 됨 + 새 기대값(또는 구하는 법)'을 적고 allowed_paths에 정확한 경로로 넣거나, '바꾸지 않음'이면 그 값이 움직이지 않게 범위를 줄인다. 권한 경로(authority-paths.txt, 예: tests/test_auto_core*.py) 파일을 넣으면 class가 authority가 되므로 사장 결정 기록 뒤에만 큐에 넣고, 보호 경로면 큐가 아니라 수동 경로다. 빠뜨리면 Builder가 BLOCKED로 멈춘다.`

## 2. 근거 (회사PC workspace/outputs/dev-runs 원문, 2026-12-02 확인)
| 원인 | 실행 | 원문 |
|---|---|---|
| 보고에 권한 표지 이름을 글자 그대로 → class 상승·Judge FAIL | d10-spy, state-fixture2, first-collect, bar-isolate | 각 judge-1.json(G8 FAIL·min_fixes) |
| scripts/ .py에 한글 → ASCII 시험 새 실패 | evo-s1, postapply-d4, llm-iccheck | 각 checks-1.json reasons |
| 기대값·골든·해시 고정 파일이 범위 밖이거나 지시문이 변경 금지 → BLOCKED | dst-label, enter-window, enter-window2, recon-cap, t2rc-corefix, t2rc-eq-none | 각 result.json reasons |
시험 범위: test_language_contract.py:20-22, test_v2_5_beginner_renderer.py:51-53 = scripts/*.py만. 권한 판정: devpipe.py:148(ORDER_MARKERS)·899-921, README '권한 경로' 절.

## 3. 영향
- 읽는 곳: Builder 1회차(tools/dev-run.ps1:539), 수정 회차 프롬프트(devpipe.py:2100·2112). Judge 자료(devpipe.py:1992-1998)에는 들어가지 않는다 — Judge가 이 줄을 강제하지 않는다.
- 테스트: test_dev_pipeline.py:1791-1803의 README 문자열 단언 4개는 목표본에 그대로 있다. builder-rules 내용을 단언하는 테스트 없음(git grep, tests 폴더).
- 주문·키움·정책·상태·원장·일지·예약과 무관. 권한 표지 줄 변경 없음.

## 4. 경로와 승인
- 사장 직접 입력(이 수정안 바로 뒤, 같은 날 KST, 1회): `tools 변경 승인: harness2-rules — builder-rules.md 2줄·dev_pipeline README 1줄 (harness2-rules-proposal-2026-12-02.md)`
- Builder(회사PC Remote Control, 자기 worktree, 브랜치 worktree-harness2-rules, 기준 78d4758): 목표본 두 파일을 그대로 덮고 해시 대조, `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*"`. 지시문 docs/claude/harness2-rules-builder-prompt.md.
- Judge(별도 세션, 읽기만): docs/claude/harness2-rules-judge-prompt.md. 보고 마지막 줄 `VERDICT: PASS`.
- 병합: Judge PASS 뒤 병합 스크립트 docs/claude/harness2-rules-merge-2026-12-02.ps1(해시·경로·시간대 확인 후 커밋·merge)를 사장이 자기 PowerShell에서 한 줄로 실행.
- 되돌리기: 두 파일을 위 '지금' 해시 판으로 되돌리는 커밋(git revert <병합 커밋> -m 1).

## 5. 연결표
| ① 자료 | ② 읽는 점검 | ③ 바뀌는 행동 | ④ 끊김 알림 | 상태 |
|---|---|---|---|---|
| dev-runs result·judge·checks | builder-rules.md ← dev-run.ps1:539·devpipe.py:2100 / README 19행 ← 지시문 작성 스레드 | Builder가 scripts/ ASCII·표지 풀어쓰기를 지킴, 작성자가 고정 테스트를 범위에 넣음 | 주간 회의 집계 줄(계획 3절, 따로 승인) | ②③ 병합 뒤 연결 · ④ 끊김(메울 승인: `예약 작업 변경 승인: 주간 팀장회의`, 계획 3절) |
| 교훈 장부 ops-fixes.md '## 개발 큐 교훈'(D01~D03) | 새 지시문 작성 스레드 | 지시문 '지켜야 할 것'·'Judge 확인 항목'에 옮겨 적음 | 같은 꼬리표 3회 → builder-rules 후보 | 연결(2026-12-02 추가) |

## 6. 재검토 기록
조언(Fable) 8건 — 결론 바뀜 1(README 줄이 '넣기'만 말하면 6건 중 2건만 막음 → '바꿔도 됨+새 기대값 또는 범위 줄이기'로) · 정정 4(권한 경로 넣으면 class 상승 명시, Judge는 builder-rules를 안 읽음, 표지 쪼개기 우회 금지 명시, 한글 제한 범위 좁힘) · 보완 1(해시는 작업 트리 바이트, numstat·bare LF 확인) · 미반영 0 (147k 토큰, 4.4분).

## 7. 사장 결정 기록
- 2026-12-02 09:26:34 KST, 사장 직접 입력(이 스레드, 메시지 cmsg_0137MRzn9nuDvvQmVxm6WeX9TYhr75LoyiN53iv48gnwyA, 계정 = 프로젝트 소유자): `tools 변경 승인: harness2-rules — builder-rules.md 2줄·dev_pipeline README 1줄 (harness2-rules-proposal-2026-12-02.md)` — 바로 앞 제안(09:2x KST 이 수정안) 1건, 같은 날, 1회.
- 색인: active-decisions.md harness2-rules-1202 행.
- 2026-12-02 진행: Builder(회사PC RC) 두 파일 해시 목표 일치 → 별도 읽기 전용 Judge PASS(docs/claude/harness2-rules-judge-report.md, 8항목; 기존 실패 test_repository_switch_is_off 1건은 변경 전부터, 63f3819 스위치 켬 뒤 기대값 그대로 — 별도 안건) → 사장 PowerShell 병합 스크립트 HARNESS2_RULES_DONE(사장 보고 10:01:41 KST). 커밋 8f11549, 병합 8473c72. 메인 두 파일 sha256 c2fa4b97…·95376034… 확인.
