# Z6 안내 한 장 — Donghan2가 다른 Gemini 로그인 파일을 못 읽게 막기 (2026-12-15)

- 왜: 지금 Donghan2 계정이 글 창구·작업방의 Gemini(agy) 로그인 파일을 **읽을 수 있다**(안전 검토 `docs/claude/gemini-d2-auto-xreview-2026-12-15.md` 1절 표, 12/15 15:0x icacls 실측 — 세 폴더가 Users RX, Donghan2는 쓰기만 거부). 완전 자동과 상관없이 지금 있는 구멍이다(Z6, '지금 권장').
- 바뀌는 것: 아래 세 폴더에 'Donghan2 읽기 거부' 한 줄씩. 사장 계정·글 창구 워커·작업방은 그대로(다른 계정이라 영향 없음).
- 바뀌지 않는 것: 주문·키움·예약·글 창구 켜기 상태. 폴더 안 파일은 건드리지 않는다.
- 되돌리기: 같은 창에서 `icacls "<폴더>" /remove:d Donghan2` (거부 줄만 지움).

```
관리자 PowerShell 열기
  │
  ▼
① 세 폴더에 거부 줄 더하기 (명령 3줄)
  │
  ▼
② 다시 읽어 확인 (명령 1줄 — 'Donghan2:(OI)(CI)(DENY)' 보이면 됨)
  │
  ▼
③ 결과를 사장실 스레드에 붙여 넣기 → 스레드가 글 창구 정상 여부 확인
```

## ① 관리자 PowerShell에서 (시작 → PowerShell 오른쪽 클릭 → 관리자로 실행)

```powershell
icacls "C:\gemini-work" /deny "Donghan2:(OI)(CI)(RX)"
icacls "C:\gemini-room" /deny "Donghan2:(OI)(CI)(RX)"
icacls "C:\GeminiSetupBackup-20261215" /deny "Donghan2:(OI)(CI)(RX)"
```

- 각 줄 끝에 `Successfully processed 1 files` 비슷한 말이 나오면 된다. 하위 파일이 많아도 수 초~수 분이면 끝난다(드라이브 전체가 아니라서).
- `Failed`가 나오면 거기서 멈추고 그 화면을 스레드에 붙여 넣는다.

## ② 확인 (같은 창)

```powershell
foreach ($p in "C:\gemini-work","C:\gemini-room","C:\GeminiSetupBackup-20261215") { icacls $p | Select-String "Donghan2" }
```

- 폴더마다 `Donghan2:(OI)(CI)(DENY)(RX)` 줄과 기존 `Donghan2:(OI)(CI)(DENY)(...)` 쓰기 거부 줄이 보이면 된다.

## ③ 그다음

- 결과 화면을 사장실 스레드에 붙여 넣는다. 스레드가 글 창구 다음 실행(10분마다) 로그가 정상인지 읽기로 확인한다.
- 남는 것(Z6 둘째 줄, 나중): C:\ 전체에서 Donghan2가 읽을 수 있는 비밀 모양 파일 훑기 — 설치(S6) 전에 스레드가 읽기 명령으로 따로 한다.
