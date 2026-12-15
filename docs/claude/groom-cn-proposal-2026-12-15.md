# 수정안 groom-cn-1215 — Gemini 작업방 띄우기 고정 환경에 컴퓨터 이름(COMPUTERNAME) 넣기 (수동 경로)

- 부딪히는 결정: 없음. active-decisions.md 250행 gemini-collab-1214 덧붙임(22:11:30 카드 groom-p1-1214)으로 gemini_room_up.py와 test_gemini_room_up.py가 권한 경로가 되었으므로, 이 고침은 따로 카드를 받는다. 250행 '하지 않음'(켜기 카드 전 방에 회사 파일 넣기, V5 전 첫 실제 작업)은 이 카드로도 그대로다.
- 등급 A(권한 경로 코드), Opus · xhigh. 개발 큐 한도 3건은 12/14에 다 썼으므로 수동 경로(CLAUDE.md 85~99·152~154행).
- 기준 커밋: 5601403e53b0729e65e7e70b3ec9423091c367c1 (2026-12-14 23:30 KST 문서 자동 커밋, 그 아래 P1 병합 a4ffcdd).

## 1. 원인 (진단 2026-12-14 23:31~23:36 KST, 읽기만)

```
손 미리 보기(--preflight, 23:31)
  │  STATE fail PS_OUTPUT · ACL_DENY fail NET_MISMATCH
  ▼
diag-ps.py (sha256 46acb33f…) — 같은 Hyper-V 읽기 2개를 두 환경에서
  │  고정 환경(child_env 17개): rc=1 "Value cannot be null. Parameter name: name"
  │  보통 환경: rc=0
  ▼
diag-ps2.py (sha256 eaf51c09…) — 고정 환경 + COMPUTERNAME(platform.node()='DONGHAN')
  │  state rc=0, acl_read rc=0 · 상태(Off·Nothing·clean-room-v1·향상 세션 꺼짐·Default Switch)·ACL 8줄 기대와 같음
  ▼
결론: Hyper-V cmdlet은 기본 -ComputerName을 환경 변수 COMPUTERNAME에서 읽는다. 고정 환경에 그 키가 없어서 실패.
```

- 원문: C:\gemini-room\out\diag-ps.txt, diag-ps2.txt(2026-12-14), 코드 gemini_room_up.py 220~241행(child_env), 931·992행(up·preflight가 child_env로 실행).
- 같은 시각 남은 메모리 2,914MB < min_free_mb 3,072 — 이번 고침과 별개(H3에서 다시 봄).

## 2. 바꾸는 것 (두 파일, 권한 경로)

1) manage-us-stock-strategy/scripts/gemini_room_up.py (+32 −2)
- `COMPUTER_NAME_RE = ^[A-Za-z0-9_-]{1,15}$` 상수.
- `_api_computer_name()`: ctypes `kernel32.GetComputerNameExW(4)`(ComputerNamePhysicalNetBIOS)로 이 PC의 NetBIOS 이름을 읽음. 4번을 쓰는 까닭: 기본 GetComputerNameW는 환경 변수 `_CLUSTER_NETWORK_NAME_`이 있으면 그 값을 돌려준다(Fable 조언 2번, Microsoft 문서 — 실측은 확인 필요). 이름은 환경 변수로만 넘어가고 PowerShell 명령 글에는 들어가지 않는다.
- `computer_name(api=...)`: API 값만 쓰고 부모 환경 변수는 읽지 않음. API가 없거나 실패하거나 이름 꼴이 어긋나면 None.
- `child_env()`: 기존 17개 고정표 그대로 + 이름이 있으면 `COMPUTERNAME` 1개. None이면 키를 넣지 않음 → Hyper-V 읽기가 지금처럼 실패해 멈춤(PS_OUTPUT, fail closed).
- 바뀌지 않는 것: PowerShell 틀(PS), 점검 순서, 바꾸기 단계, 기록, 다른 환경 키, 해시 대조, 관리자 확인.

2) manage-us-stock-strategy/tests/test_gemini_room_up.py (+32 −4)
- CHILD_ENV_KEYS에 COMPUTERNAME.
- 고정표 시험 2개: 자식 COMPUTERNAME이 가짜 API 값(TESTPC)인지 본다. 첫째는 부모 환경에 `COMPUTERNAME=ATTACKER`를 둔다.
- 새 시험 3개: 이름 없으면 키 없음 · 이름 꼴 검사(빈 값·16자·공백·줄바꿈·끝 줄바꿈·점·따옴표·None·숫자·예외) · Windows에서 실제 API가 이름을 주고 부모 환경 값(COMPUTERNAME·_CLUSTER_NETWORK_NAME_ = ATTACKER)이 아님(Windows 밖에서는 건너뜀).

적용은 패치 스크립트 docs/claude/groom-cn-patch.py(ASCII, sha256 아래 4절)로 한다. 옛 글이 정확히 한 번 있어야 하고, 아니면 아무것도 쓰지 않고 멈춘다. 줄 끝은 파일마다 그대로(CRLF 또는 LF).

기대 결과(2026-12-15 07:44 KST 2판, 기준 커밋 파일로 계산):

| 파일 | CRLF(작업 트리) | LF(저장) |
|---|---|---|
| gemini_room_up.py | 1,132행 48,368바이트 sha256 ba93a5c974ba60cf67de35338cb6218554e1a885e8ffdb5e402818fd627f6dc6 | 47,236바이트 3b8aa37f84ce51643c29593f4be465407df80b27e698138bbb23bf4ecf712e2e, git blob f69d30d7d7d2b147c76a2b7286d61b6f731672a3 |
| test_gemini_room_up.py | 1,353행 62,249바이트 sha256 f8d2cd3667e17673284c7a544b9ae12158ef2cfbc5cc554337b7daecd12063b9 | 60,896바이트 7bf74ea622b940e34555a6dd0e3bcc8fc1f729042338c9b1361d5ced6172f4fc, git blob 8101a62fc3cf4b4d15a3e2acfbee9ad44660706e |

- 지금(기준) 작업 트리 gemini_room_up.py sha256 b60c16f9…(어젯밤 설치 한 줄에 쓴 값), test 19680dc7….
- `git diff --ignore-cr-at-eol --numstat` 기대: up.py `32 2`, test `32 4`.

## 3. 시험

- Windows python(C:\Python315)으로 Builder worktree에서:
  - `python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room*"` — 기준선 대비 새 실패 0, 새 시험 3개 포함 통과.
  - `python -B -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline*"` — 기준선 실패는 test_repository_switch_is_off 1건(P1 때 확인), 새 실패 0.
- 원본 코드 대조(SourceContractTests): ASCII·120자·subprocess 1곳·금지어("New-" 등) — 패치 뒤 글에 금지어 없음, ASCII, 120자 이하(07:44 확인).
- 이 시험들은 진짜 PowerShell·Hyper-V를 부르지 않는다. 진짜 확인은 병합 뒤 손 미리 보기(5절).

## 4. 길 (CLAUDE.md 85~99·152~154행, P1과 같은 꼴)

```
카드(사장 탭, 12/15) → 결정 기록(이 문서 7절·결정 색인 250행 덧붙임)
      │
      ▼
Builder(원격 세션, 자기 worktree, 브랜치 worktree-groom-cn, 기준 5601403)
  패치 스크립트 1회 + 시험 + 보고 docs/claude/groom-cn-report.md
      │
      ▼
Judge(따로 원격 세션, 읽기 전용) → docs/claude/groom-cn-judge-report.md, 끝줄 VERDICT
      │
      ▼
사장 PowerShell 한 줄: docs/claude/groom-cn-merge-2026-12-15.ps1 (해시·시험 확인 뒤 병합, 09:00 뒤)
      │
      ▼
설치 한 줄 다시(관리자, 새 해시 ba93a5c9…) → 손 미리 보기(작업 시간대 안)
```

- 패치 스크립트 sha256 6db8cdfeee108045ec747a07796a8f14e212a2c550749f2ffe0b1df9ac7bd77d(8,049바이트, LF). Builder는 실행 전 이 값을 대조한다.
- 권한 일 동시 1개: P1 병합(a4ffcdd)으로 끝남. 개발 큐 0건·dev-run 잠금 없음·HEAD 5601403(카드 직전 2026-12-15 07:44:56 KST 확인). dev-run 잠금·관제판 진행 중 권한 일은 병합 스크립트가 다시 확인.
- 날짜: 이 카드 승인은 탭한 날(KST)에만. 병합 스크립트는 그날로 잠그고 06:00~09:00(화~토 멈춤 창)·23:20~23:45(문서 자동 커밋)에는 스스로 멈춘다. 자정을 넘기면 다음 날 새 제안 id(groom-cn-<MMDD>)로 끝난 단계 sha256을 적어 새 카드.
- 병합 스크립트 확인: 커밋 뒤 blob이 up f69d30d7…, test 8101a62f…여야 병합한다(줄 끝과 무관). 병합 뒤 main 작업 트리 gemini_room_up.py sha256을 찍고, ba93a5c9…(CRLF)일 때만 설치 한 줄을 안내한다. 다른 값이면 멈추고 그 값으로 다시 계산한다.
- 병합 뒤 설치 한 줄: 등록 스크립트(sha256 a1ef87a0…)에 gemini_room_up.py=ba93a5c9…, 나머지 3개는 어젯밤 값 그대로. 관리자 폴더 사본이 바뀌는 사장 손 단계라 이 카드와 별도로 안내한다(카드 승인은 병합까지). 병합만 하고 설치하지 않으면 관리자 폴더의 옛 사본이 그대로 돌 뿐 새 위험은 없다.
- 병합 뒤 미리 보기 성공 기준: 전체 outcome이 FAIL이어도(TIME_WINDOW·LOW_MEMORY 등) STATE가 PS_OUTPUT이 아닌 항목별 줄로 나오고 ACL_DENY가 NET_MISMATCH가 아니면 이 고침은 성공. 작업 시간대(KST) 10:30~12:20·12:50~13:50·14:30~16:05·17:40~19:05·20:00~21:30 안에서 돌린다. 손 미리 보기는 사장 관리자 계정이라 SYSTEM 예약 작업 경로는 V5에서 확인.
- 하지 않음: 이 카드로 켜기·첫 실제 작업·큐 등록·방 설정 변경·예약 작업 일정 변경. dev-run·dev-merge·dev-queue는 세션이 돌리지 않음. 주문·키움 없음.
- 되돌리는 법: `git revert -m 1 <병합>` 뒤 설치 한 줄을 옛 해시(b60c16f9…)로 다시. 두 파일 밖 영향 없음. 되돌리기도 권한 경로 변경이라 같은 수동 경로(새 제안 id + 카드 + 사장 병합)로 한다.

## 5. 연결표

| 칸 | 내용 | 원문 | 상태 |
|---|---|---|---|
| 자료 | Windows API GetComputerNameW (부모 환경 아님) | gemini_room_up.py 새 `_api_computer_name` | 연결 |
| 읽는 점검 | 미리 보기·띄우기의 STATE·ACL 읽기(PowerShell 자식) | gemini_room_up.py 931·992행(기준판) | 연결 |
| 바뀌는 행동 | 이름이 있으면 읽기 통과 → 다음 점검으로, 없으면 ABORT:PS_OUTPUT로 방 안 켬 | 같은 파일 child_env | 연결 |
| 끊김 알림 | 미리 보기 줄 `STATE fail PS_OUTPUT` / 띄우기 기록 outcome | 같은 파일 preflight·write_abort | 연결(기존) |

## 6. 결론을 바꿀 조건

- Builder 결과 해시가 2절 표와 다르거나, 새 시험 실패가 나오면 병합하지 않고 멈춤.
- 병합 뒤 미리 보기에서도 STATE가 PS_OUTPUT이면 원인이 이름만이 아님 → 새 진단(이 카드로 더 고치지 않음).
- SYSTEM 계정 예약 작업에서 GetComputerNameExW(4)가 다른 이름을 주면(확인 필요, 보통 같음) V5 때 다시 본다.

## 7. 결정 기록 (CLAUDE.md 93~95행 5칸, 카드 탭 뒤 하네스 원문에서 적음)

| 카드 메시지 id | 제안 id | 고른 선택지 | 탭 계정 id | 탭 시각(KST) |
|---|---|---|---|---|
| cmsg_0137MRzn9nuDvvQmVxm6WeX9RUhrpxbU9U8jDdCXkewSHd | groom-cn-1215 | 승인하고 오늘 진행 (option_index 0) | user_01KuMGKfZu1SBYxtMmg4vAiH (프로젝트 소유자) | 2026-12-15 07:49:08 |

## 8. 재검토 기록

- [등급 A] 조언(Fable, high) 8건 — 결론 바뀜 1(API를 GetComputerNameExW(4)로, 패치·해시 2판) · 정정 6(Judge 시험 글, 계산 시각, 병합 스크립트 blob·설치 해시 확인, 미리 보기 성공 기준·시간대, 되돌리기 경로, 시험 끝 줄바꿈) · 미반영 1(병합 스크립트 검토 — Judge 뒤 해시가 정해져야 써서 이번엔 못 봄, P1 스크립트 꼴 그대로 씀) (작업자 약 15만 토큰, 4분 34초)
