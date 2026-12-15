# 수정안 gemini-d2box5-1215 — 자가 시험 T1 접속 대상 고침 + 실행 방식 결정 기록 (수동 경로)

- 부딪히는 결정(active-decisions 'gemini-d2' 검색 2026-12-15 20시대 KST): `gemini-d2-auto-1215`(254행) — 측정 고침이라 부딪히지 않는다. 실행 방식 결정은 같은 행 19:46 '암호를 걸지 않는다'와 맞춘 것이다.
- 근거: 2026-12-15 20:41 KST Donghan2 자가 시험 출력 `S4U_REGISTER_FAILED hr=0x80131500 msg=액세스가 거부되었습니다. native=Failed/1` · `logon=Interactive` · `verdict=BOX_UNPROVEN unproven=T1` · `ACCOUNT_READABLE: none` · `ACCOUNT_BOUNDARY: HOLDS`. 같은 때 사장 계정 TCP 443 실측(5초): 1.1.1.1 연결 안 됨, www.microsoft.com·8.8.8.8 연결됨.
- 일 등급 A. 기준 codex/master-recovery-expansion 2714b48. 이 문서는 승인이 아니다(6절).

## 1. 무엇이 틀렸나

1. T1 대상 `1.1.1.1`이 이 회사망에서 막혀 상자 밖 대조가 실패 → '상자 안에서 막힘'을 증명 못 함. 상자 결함이 아니다.
2. 일반 사용자는 자기 S4U 작업도 등록하지 못한다(이 PC 실측). 암호 없이 자동 실행하려면 Donghan2 세션을 유지하고 Interactive 작업으로 돌린다.

## 2. 고치는 것

T1 대상 = 부모가 방금 풀이한 www.microsoft.com IPv4(실패 → 8.8.8.8). 결과에 `t1_ip` 기록. 그 밖은 그대로.

## 3. 결과를 보고 하는 일

- `BOX_PASS` + `ACCOUNT_BOUNDARY: HOLDS` → 본 자동화 조각(Interactive 작업 + Donghan2 로그인 유지) 착수.
- 그 밖 → gemini-d2box2-proposal 3절·3-2절 그대로.

## 4. 길·조건

Builder → 새 Judge → 사장 PowerShell 병합(`gemini-d2box5-merge-2026-12-15.ps1`, 같은 날 잠금). 되돌리기 `git revert -m 1 <병합>`.

## 5. 연결표 (지침 8절)

| 칸 | 내용 | 원문 | 상태 |
|---|---|---|---|
| 자료 | `t1_target`·결과 `t1_ip` | gemini_d2_box.py(줄은 Builder 보고) | 연결(구현 뒤) |
| 읽는 점검 | 판정 함수 T1 처리 | 같은 파일 | 연결 |
| 바뀌는 행동 | 본 조각 착수 / 켜기 멈춤 | 이 문서 3절 | 연결 |
| 끊김 알림 | Donghan2 창 출력 → 실행 스레드가 사장실 보고 | 사용자 ps1 | 연결(1회, 사람 보고) |

## 6. 결정 기록

| 카드 메시지 id | 제안 id | 고른 선택지 | 탭 계정 id | 탭 시각(KST) |
|---|---|---|---|---|
| cmsg_0137MRzn9nuDvvQmVxm6WeX9JRsGNa9cwfTYU5W85qxJsu | gemini-d2-runmode-1215 | 0 'Donghan2 로그인 유지 (권장)' — 질문 'Donghan2 자동 실행 방식을 무엇으로 할까요?' | user_01KuMGKfZu1SBYxtMmg4vAiH | 2026-12-15 20:43:13 |
| cmsg_0137MRzn9nuDvvQmVxm6WeX9U3kmEEtxbLwuAB32pCTapv | gemini-d2box5-1215 | 0 '승인하고 오늘 진행 (권장)' — 질문 '마지막 남은 T1 시험 대상 고침(d2box5)을 오늘 진행할까요?' | user_01KuMGKfZu1SBYxtMmg4vAiH | 2026-12-15 20:43:14 |

로그인 유지의 뜻: Donghan2를 로그아웃하지 않고 '사용자 전환'으로 둔다. 재부팅 뒤에는 사장이 Donghan2에 한 번 로그인한다. Donghan2 세션에서 Antigravity 화면 앱은 켜 두지 않는다(글 창구 워커 APP_RUNNING 미룸 방지).

## 7. 재검토 기록

- 조언 생략(이유: 사장 19:49 '낭비 없게' 지시, 원인이 실측으로 확정된 한 줄 고침, 독립 Judge가 점검). 등급 A.
