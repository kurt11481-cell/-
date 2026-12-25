# Gemini 전용 계정 다시 켜기 — 독립 안전 교차 검토 (2026-12-25 KST)

- **판정: 조건부 통과.** 필수 4건(F1~F4)을 고치고, 고친 줄만 다시 확인받은 뒤 켜기 카드를 올린다. 이 문서는 승인이 아니다.
- 대상: `gemini-d2-reopen-2026-12-25.md` 2판 `d1d44d5c…`, `.ps1` `bd6f8054…` (회사PC·사본 모두 일치, 검토 끝에 한 번 더 대조).
- 방법: 읽기만. 스크립트는 실행하지 않았다(PowerShell 구문 시험도 안 함). 이 스레드 검토와 새 Opus 작업자(high)의 따로 한 검토를 합쳤다. 작업자 지적은 원문에서 다시 확인했다.
- 줄임: 설계 = reopen .md, ps1 = reopen .ps1, 2판 = gemini-d2-prereg-2026-12-21.md.

## 1. 물음 세 가지의 답

| 물음 | 답 |
|---|---|
| 도중에 멈춰도 안전한가 | 예. limits가 마지막이라 그 전에 멈추면 걸쇠가 남는다. limits가 반쯤 써져도 실행기는 아무것도 보내지 않는다(common 328~343행, runner 377~380행). 같은 날 다시 실행도 된다. 예외는 **창이 멈춰 있다가 이어질 때**(F1) |
| 판정·격리가 느슨해지나 | 창 날짜·30%·5건은 그대로다(common 254~263행). 문서가 말하지 않은 구멍이 3개다(F2 넘는 규칙 목록, F3 Drive 조건, F4 다시 돈 일감의 도구 사고) |
| `in\_done` 옮기기가 맞나 | 맞다. 실행기는 `d2-날짜-번호` 이름만 고르고(runner 468행), 넣기 도구는 보낸 장부로 거른다(feeder 339·391행). `_done`은 `in`의 권한을 물려받는다(register 430행). 실제 `in`의 폴더도 스크립트 명단 10개와 같다 |

## 2. 필수 (켜기 카드 전)

### F1. 걸쇠·날짜 확인을 limits 쓰기 바로 앞에서 한 번 더 (ps1 151행)
- 까닭: 날짜(76행)와 걸쇠·STOP(113~118행)은 앞에서 한 번만 본다. 관리자 창은 마우스로 글자를 선택하면 `Say`에서 멈추고, 이어지면 151행이 **그때 시각**으로 승인한다. 멈춘 사이 STOP을 두었다가 치웠다면 그 걸쇠까지 조용히 풀린다(runner 221~229행). 자정을 넘겨도 써진다.
- 151행을 아래로 바꾼다. 승인 시각을 **먼저** 찍어야 그 뒤 걸쇠가 살아남는다. 이 뒤 limits를 쓸 때까지 `Say`를 넣지 않는다. (실행해 보지 않은 코드 — 넣은 뒤 구문 확인 필요)

```powershell
    $approved = (Get-NowKst).ToString('yyyy-MM-dd HH:mm:ss', $Inv) + ' KST'
    if ($approved.Substring(0, 10) -cne $CardDay) { Stop-Here 'CARD_DAY_OVER' }
    $task = Get-ScheduledTask -TaskName 'InvestmentV2-GeminiD2Runner'
    if ([string]$task.State -ceq 'Running' -or (Test-Path -LiteralPath (Join-Path $StateRoot 'runner.lock'))) { Stop-Here 'RUNNER_BUSY run the same line again in 2 minutes' }
    $again = (Read-Text (Join-Path $StateRoot 'latches.json')) | ConvertFrom-Json
    $active = @($again.latches | Where-Object { [string]::CompareOrdinal([string]$_.latched_kst, $OldApproved) -ge 0 } | ForEach-Object { [string]$_.reason })
    if ($again.schema -cne 'gemini-d2-latch-1' -or $active.Count -ne 1 -or $active[0] -cne 'EXPECT_CHANGED') { Stop-Here 'LATCH_APPEARED' }
    foreach ($stop in @((Join-Path $Queue 'STOP'), (Join-Path $ShareIn 'STOP'))) { if (Test-Path -LiteralPath $stop) { Stop-Here 'STOP_FILE' } }
    if ((Get-Sha $LimitsPath) -cne $LimitsOldSha) { Stop-Here 'LIMITS_FILE_DIFFERS' }
```

### F2. 넘는 규칙을 다 적고, 사전 등록 원본에도 남기기 (설계 1절)
- 까닭: 설계는 3개만 적었다. 2판에서 더 걸리는 곳: 102행(T의 뜻), 115행(`expires − approved` = 14일), 112·114·162행(걸쇠가 없을 때만 켬), 155행(켠 뒤 변경 금지), 86행(같은 글 두 번 안 넣음). 16절의 예외는 이미 한 번 썼다. 1/4 판정 스레드는 2판을 읽으므로 이 문서에만 있으면 놓친다.
- 설계 10행은 `approved_kst`만이라 했지만 `approved_ref`도 바뀐다(ps1 152행). 12행 '빼거나'는 스크립트에 없는 권한이다.
- 1절에 넣을 글:

> 4. 2판 102·115행 — T는 `2026-12-21 14:27:39` 글자 그대로. 대조는 '`expires_kst`·`kinds`·`daily_max`·`agy_sha256` 글자가 멈춤 전 사본과 같음'으로 한다.
> 5. 2판 112·114·162행 — 살아 있는 걸쇠가 원인이 확인된 `EXPECT_CHANGED` 하나뿐일 때에 한해 켠다.
> 6. 2판 86·155행 — 끝난 일감 10개를 `in\_done`으로 옮긴다. 새 일감이 7일 뒤 한 번 더 도는 것은 받아들인다.
> `approved_ref`는 켜기 카드 id로 바뀐다. `expect.json`은 `GoogleDriveFS` 1개를 **더하기만** 한다(빼기 없음).
> 판정 때 12/22 00:22:02와 이번 승인 시각, 두 경계 앞뒤의 수와 멈춘 구간을 따로 적는다. 다시 켜기 직전 수: Hydrogen 1건(반려 1), Neon 2건(반려 1), 발상 1건(반영).

- 켠 뒤 2판에 '18절 1회 예외 — 12/25 다시 켜기'를 더해 이 문서·카드 id·승인 시각을 적는다(16·17절과 같은 꼴).

### F3. 'Drive를 회사PC와 자동 동기화 안 함' 조건을 바로 적기 (설계 23행)
- 까닭: 설계는 `gemini-collab-1214` 조건 ⓓ를 '전용 계정에서 로그인 안 함'으로 옮겼다. 원문은 **회사PC 자동 동기화 안 함**이다(결정 색인 262행, `gemini-collab-redesign-2026-12-14.md` 184행). 구독 구글 로그인을 받아들일 때 붙은 조건인데, 지금 사장 계정은 이 PC에서 Drive를 쓴다. 이 조건은 작업방 갈래에 붙은 것이라 전용 계정에 글자 그대로 걸리는지는 해석이 필요하지만, 같은 구글 로그인을 쓰므로 말없이 넘기지 않는다.
- 위험: 동기화 폴더에 저장소나 `C:\gemini-share`가 들어 있으면 회사 파일이 클라우드로 나가고, 클라우드 쪽 변경이 회사PC로 들어온다.
- 23행을 바꿀 글:

> - 전용 계정은 Drive에 로그인한 적이 없다(사장 답, 2026-12-25 15:35:02 KST). 앞으로도 로그인하지 않는다.
> - 사장 계정은 다른 프로젝트 때문에 Drive를 쓴다(사장 답, 15:34:20 KST). 그래서 `gemini-collab-1214` 조건 ⓓ '회사PC 자동 동기화 안 함'은 글자 그대로는 지켜지지 않는다. 켜기 전에 동기화 폴더에 `E:\사업`과 `C:\gemini-share`·`C:\gemini-d2-*`가 없음을 사장이 확인하고, 켜기 카드에서 ⓓ를 '이 폴더들은 동기화하지 않음 + 전용 계정 미로그인'으로 읽는 것을 함께 고른다.

- 사장 확인은 한 번: Google Drive 설정 > 내 컴퓨터(동기화 폴더 목록) 화면.

### F4. 다시 돈 일감의 도구 사고도 판정에 넣기 (설계 42행)
- 까닭: 넣기 도구는 로컬 meta가 이미 있으면 다시 가져오지 않는다(feeder 126행). 로컬만 세면 다시 돈 건에서 도구가 돌아도 J4에서 빠진다. 12/23에 다시 돈 6건은 이 검토가 확인했다: `tool_ran` false, 걸쇠 없음, LOW.
- 42행 끝 문장을 바꿀 글:

> 건수와 J1·J2·J5·J6은 로컬 `jobs/<id>/meta.json`으로 센다. **J4(도구)는 `out\`과 `out\_archive\`(같은 이름이 겹친 안쪽 폴더 포함)의 meta와 걸쇠 기록까지 보고, 1건이라도 있으면 걸린다.** 다시 돈 건수와 토큰은 참고 줄로 따로 적는다.

## 3. 고치면 좋은 것 (켜기를 막지 않음)

- **A1. 멈추는 시간(설계 64행)은 틀림:** '5분 안'이 아니라 최대 약 10분이다. 큐 STOP은 넣기 도구를 거쳐 실행기로 간다(feeder 365행, runner 375행. 12/25 15:35에 실행기 :01초, 넣기 도구 :02초). 도는 건은 끝까지 간다. 급하면 `C:\gemini-share\in\STOP`을 바로 둔다.
- **A2. 설치 파일 대조(설계 30행):** 8개는 '적어 둔 값'이 아니라 같은 폴더의 `install.json`과 비교한다(ps1 87~90행). 문장을 맞춘다.
- **A3. '도구 막기 설정 그대로(BIN different=0)'(설계 37행):** 그 8개에 전용 홈 설정은 없다. '설정은 실행기가 건마다 확인한다(runner 660~661행)'로 바꾼다.
- **A4. 바뀐 것 알림(ps1 139~154행):** 옮기다 실패해도 `copies only`로 나온다. 각 쓰기 직전에 `$Changed`를 'moving jobs (partly)', 'limits write started'로 바꾼다.
- **A5. 사본 확인(ps1 137행):** 복사 뒤 두 사본의 sha256이 옛 값과 같은지 본다(expect를 이미 고친 재실행에서는 먼저 만든 사본을 본다).
- **A6. limits 대조 실패(ps1 156행):** STOP을 부탁하기 전에 스크립트가 옛 글을 되써서 걸쇠가 다시 살아나게 한다.
- **A7. 이름만 허용하는 한계(설계 22행):** `GoogleDriveFS`의 실행 값이 나중에 바뀌어도 멈추지 않는다. 1/4 판정 때 `gemini-d2-look` 스크립트로 값을 한 번 더 본다.
- **A8. 새 드라이브 문자:** 사장 계정의 Drive 드라이브가 전용 계정에서도 보이는지는 확인 필요. 전용 계정 막기는 `E:\`에 걸려 있어 새 문자는 덮지 않을 수 있다.

## 4. 원문으로 맞음을 확인한 것

- 고친 `expect.json`의 sha256 `9a73e51f…`를 12/21 사본으로 다시 계산해 일치. 달라지는 것은 run의 이름 1개, 끼우는 자리도 1곳.
- limits 사본 sha256 `a057e94a…` 일치. 바꿀 글자 2개는 각각 1번만 나온다.
- 넣기 쪽 파일 커밋은 창 시작 뒤 gemini-d2share 것(3020bbc·7f7f159)뿐. 저장소에 고치다 만 줄도 없음.
- 안 보낸 큐 0, 미검수 0, 모든 `out\d2-*`에 meta 있음. 15:40:01 heartbeat = LATCHED, EXPECT_CHANGED 하나, 대기 0.

## 5. 확인 못 한 것

- PowerShell 실행·구문, `C:\gemini-d2-bin`·`C:\gemini-d2-state`의 지금 파일(승인 폴더 아님), 실제 폴더 권한.
- Google 서명과 자동 실행 값(요청 스레드와 사장 출력 기준), Drive의 동기화 폴더와 로그인 계정.

## 6. 결론을 바꿀 조건

- 동기화 폴더에 저장소나 `C:\gemini-*`가 들어 있으면 → 켜지 않고 그 폴더부터 뺀다.
- 전용 계정에 Drive 로그인 흔적이 나오면 → 반려.
- `EXPECT_CHANGED` 말고 다른 걸쇠가 보이면 → 반려.
