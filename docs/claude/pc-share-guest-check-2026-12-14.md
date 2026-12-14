---
name: 회사PC 공유 폴더·Guest 계정 점검
date: 2026-12-14 (KST)
grade: A (안전)
mode: 읽기만 함. 설정 변경 없음.
---

# 회사PC 공유 폴더·Guest 계정 점검 (2026-12-14)

🟢 (14:17 갱신) Users 공유 삭제·Guest 끄기·445 등 차단 완료, 스캔 정상 — 7절.

처음 결론(🔴): 지적된 4가지가 모두 사실이다. 가장 큰 구멍은 Guest가 아니라 `Users` 공유다. 같은 사무실 망의 PC가 사장 계정이나 Donghan2 계정 암호만 알면 사장 프로필 폴더 전체(자동 운영 코드·설정·Dropbox)를 읽고 고칠 수 있다. 고치는 일은 사장이 관리자 창에서 직접 한다(이 문서는 설정을 바꾸지 않았다). 고치기 전에 스캐너가 이 PC에 저장하는 방식부터 확인해야 한다.

출처: Gemini 작업방 교차 검토 중 별건(docs/claude/gemini-workroom-xreview2-2026-12-14.md). 확인 방법: 회사PC Desktop Commander PowerShell(관리자 아님) 읽기 명령, 2026-12-14 13:55~14:05 KST. `net` 명령은 Desktop Commander가 막아 Get-Smb* 명령으로 대신함.

## 1. 확인된 사실

| 항목 | 실제 상태 | 근거 명령 |
|---|---|---|
| 공유 `Users` | C:\Users 공유. 공유 권한 Everyone=Full, Administrators=Full. 목록은 AccessBased | Get-SmbShare / Get-SmbShareAccess |
| 공유 `Scan` | C:\Users\<사장>\Desktop\Scan. 공유 권한 Everyone=Read. 파일 231개, 마지막 파일 오늘 08:51 | 같음 + Get-ChildItem |
| 관리 공유 | ADMIN$, C$, E$, IPC$ (Administrators·Backup Operators·INTERACTIVE만 Full) | 같음 |
| C:\Users\Public 폴더 | NTFS Everyone=FullControl (Codex 샌드박스 SID들만 쓰기 Deny) | Get-Acl |
| C:\Users 최상위 | Everyone·Users 읽기 | Get-Acl |
| 사장 프로필 폴더 | 본인·Donghan2만 FullControl(+SYSTEM·Admins 상속 여부 확인 필요) | Get-Acl |
| Guest 계정 | **켜짐**, 암호 필요 없음, Guests 그룹, 마지막 로그온 2026-09-11 | Get-LocalUser |
| Donghan2 계정 | 켜짐, 암호 필요 없음 표시, Users 그룹, 마지막 로그온 오늘 08:36. 사장 프로필·Scan에 FullControl | Get-LocalUser / Get-Acl |
| 관리자 그룹 | Administrator(꺼짐), 사장 계정 | Get-LocalGroupMember |
| 네트워크 | 이더넷 "DM Employee" = **공용(Public)** 프로필, 192.168.112.63/24 | Get-NetConnectionProfile |
| 방화벽 | 세 프로필 모두 켜짐 | Get-NetFirewallProfile |
| 445 규칙 | "파일 및 프린터 공유(SMB-In)" TCP 445 허용, 프로필 Private+Public, 원격 주소 LocalSubnet → 사무실 같은 망(/24) 전체에서 접속 가능. 139·137·138도 같음. 네트워크 검색(137·138)도 Public에서 허용 | Get-NetFirewallRule |
| 대기 포트 | 445(모든 주소), 139(이더넷·Hyper-V) | Get-NetTCPConnection |
| SMB 서버 | SMB1 꺼짐, 서명 필수(RequireSecuritySignature=True), 암호화 안 된 접근 거부 | Get-SmbServerConfiguration |
| 익명 제한 | LimitBlankPasswordUse=1, RestrictAnonymousSAM=1, RestrictNullSessAccess=1, EveryoneIncludesAnonymous=0 | 레지스트리 읽기 |
| 원격 UAC | LocalAccountTokenFilterPolicy 없음(기본) → 로컬 관리자 계정은 네트워크로 C$·E$ 관리자 권한 못 얻음 | 레지스트리 읽기 |
| 원격 데스크톱 | 꺼짐(fDenyTSConnections=1) | 레지스트리 읽기 |
| UNC 경로 쓰는 예약 작업 | 없음 | Get-ScheduledTask |
| Dropbox | 실행 중(C:\Program Files (x86)\Dropbox) | Get-Process |
| OS | Windows 11 Pro 빌드 26300, Defender 실시간 보호 켜짐 | |

확인 못 한 것(관리자 권한 필요): 지금 붙어 있는 SMB 세션·열린 파일, 보안 로그(누가 네트워크로 로그온했는지), "네트워크에서 이 컴퓨터 액세스 거부"에 Guest가 들어 있는지, Donghan2·사장 계정 암호가 실제로 비어 있는지, 스캐너(HP M750 추정)가 어느 경로·계정으로 스캔 파일을 넣는지.

## 2. 위험 순위 (현실적인 순서)

```
같은 사무실 망(192.168.112.x)의 PC·직원·감염 PC
        │  445 포트 열림(방화벽 Public 프로필, 같은 망 전체 허용)
        ▼
① Users 공유(Everyone Full) ── 계정 암호(사장·Donghan2) ──▶ 사장 프로필 전체 읽기·쓰기
        │                                              → 자동 운영 코드 바꿔치기 가능
        ├─ ② Guest(암호 없음) ──▶ C:\Users\Public 읽기·쓰기(파일 심기)
        │      ※ SMB 서명 필수라 실제로 막힐 가능성 있음 — 확인 필요
        └─ ④ C$·E$ ── 관리자 암호 + 원격 UAC 필터 ──▶ 지금은 사실상 막힘
```

1. **Users 공유 + 계정 암호 = 사장 프로필 전체.** 공유 권한이 Everyone=Full이라 실제 방어는 폴더 권한(NTFS)뿐인데, 사장 프로필에는 사장·Donghan2가 FullControl이다. 원격 UAC 필터는 C$·E$만 막고 이 길은 못 막는다. 예약 작업이 도는 스크립트를 바꾸면 사장 권한으로 코드가 실행된다.
2. **Guest로 C:\Users\Public 읽기·쓰기.** Public은 Everyone=FullControl이고 Guest는 Everyone에 들어간다. SMB 서명 필수 설정 때문에 실제 Guest 접속은 거부될 수 있으나 보장은 아니다(확인 필요). Guest 마지막 로그온 9/11은 어떤 경로로든 한 번 쓰였다는 정황이다.
3. **445·139·137·138이 같은 망 전체에 열림.** 암호 대입과 앞으로 나올 SMB 취약점에 노출된다. 계정 잠금 정책은 확인 필요.
4. **C$·E$·ADMIN$.** 관리자 암호가 있어야 하고, 기본 Administrator가 꺼져 있고, 원격 UAC 필터가 기본값이라 지금은 낮다. 이번에 지우지 않는다.

이미 막힌 것: 익명(null) 접속, SMB1, 릴레이·변조(서명 필수). 원격 데스크톱은 꺼져 있다.

## 3. 사장이 할 일 — 한 단계씩 (관리자 PowerShell)

관리자 창 여는 법: 시작 버튼 오른쪽 클릭 → "터미널(관리자)" → 예.
미국장 시간과 예약 작업 시각을 피해, 스캔 시험이 가능한 낮에 한다. 재부팅은 필요 없다.

### 0단계 — 먼저 사장이 답할 것 (명령 아님)
- Donghan2 계정은 누구(무엇)인가? 스캐너가 쓰는 계정인가, 사장의 두 번째 계정인가?
- 복합기(HP M750 추정)의 "네트워크 폴더로 스캔" 경로·계정은? 복합기 관리 웹 화면에서 본다. 복합기 IP가 고정인가?
- 다른 직원이 이 PC 폴더(`\\이PC\Scan` 등)를 여는가?

### 1단계 — 지금 누가 붙는지 보기 (읽기만)
```powershell
Get-SmbSession | ft ClientComputerName,ClientUserName,NumOpens,Dialect -AutoSize
Get-SmbOpenFile | ft ClientComputerName,ClientUserName,Path -AutoSize
# 최근 14일 네트워크 로그온: 횟수 | 계정 | 상대 IP | NTLM 버전
Get-WinEvent -FilterHashtable @{LogName='Security';Id=4624;StartTime=(Get-Date).AddDays(-14)} |
 ? { $_.Properties[8].Value -eq 3 -and $_.Properties[18].Value -notin '-','::1','127.0.0.1' } |
 group { '{0} | {1} | {2}' -f $_.Properties[5].Value,$_.Properties[18].Value,$_.Properties[14].Value } |
 sort Count -Descending | ft Count,Name -AutoSize
# 최근 스캔 파일 5개의 소유자(Donghan2면 복합기가 SMB로 쓰는 것)
gci (Get-SmbShare -Name Scan).Path -File | sort LastWriteTime -Descending | select -First 5 |
 % { [pscustomobject]@{Time=$_.LastWriteTime;Name=$_.Name;Owner=(Get-Acl -LiteralPath $_.FullName).Owner} }
```
결과 화면을 이 스레드에 붙여 주면 2~5단계 중 A/B를 정해 드린다(복합기 IP가 여기서 나온다).

### 2단계 — 백업 후 Guest 끄기 (가장 안전)
```powershell
$bk='C:\SmbFixBackup-20261214'; New-Item -ItemType Directory $bk -Force | Out-Null
netsh advfirewall export "$bk\firewall-before.wfw"
reg export "HKLM\SYSTEM\CurrentControlSet\Services\LanmanServer\Shares" "$bk\shares-before.reg" /y
Get-SmbShareAccess -Name Users,Scan | Export-Csv "$bk\share-access-before.csv" -NoTypeInformation -Encoding UTF8
Get-LocalUser | ? { $_.SID.Value -like 'S-1-5-21-*-501' } | Disable-LocalUser
```
되돌리기: `Get-LocalUser | ? { $_.SID.Value -like 'S-1-5-21-*-501' } | Enable-LocalUser`
깨질 것: 없음(9/11 이후 쓴 흔적 없음).

### 3단계 — 공유 정리 (1단계 결과에 따라 A 또는 B)
```powershell
$everyone=([Security.Principal.SecurityIdentifier]'S-1-1-0').Translate([Security.Principal.NTAccount]).Value
$admins=([Security.Principal.SecurityIdentifier]'S-1-5-32-544').Translate([Security.Principal.NTAccount]).Value
$scanPath=(Get-SmbShare -Name Scan).Path; $scanPath   # 이 값을 적어 둔다

# A: 복합기가 SMB로 저장하지 않을 때 — 둘 다 지움
Remove-SmbShare -Name Users -Force; Remove-SmbShare -Name Scan -Force

# B: 복합기가 Donghan2로 저장할 때 — Scan 공유에만 쓰기 권한
$scanUser="$env:COMPUTERNAME\Donghan2"
Grant-SmbShareAccess -Name Scan -AccountName $scanUser -AccessRight Change -Force
Revoke-SmbShareAccess -Name Scan -AccountName $everyone -Force
#   → 복합기 저장 경로를 \\192.168.112.63\Scan 으로 바꾸고 시험 스캔 1장 성공한 뒤에만:
Remove-SmbShare -Name Users -Force
```
되돌리기:
```powershell
New-SmbShare -Name Users -Path 'C:\Users' -FullAccess $everyone,$admins -FolderEnumerationMode AccessBased
New-SmbShare -Name Scan -Path $scanPath -ReadAccess $everyone                    # A를 되돌릴 때
Grant-SmbShareAccess -Name Scan -AccountName $everyone -AccessRight Read -Force  # B를 되돌릴 때
Revoke-SmbShareAccess -Name Scan -AccountName $scanUser -Force                   # B를 되돌릴 때
```
통째로 되돌리기: `reg import "C:\SmbFixBackup-20261214\shares-before.reg"` 뒤 `Restart-Service LanmanServer -Force`.

### 4단계 — 방화벽 좁히기
규칙 이름은 2026-12-14 읽기로 확인함(FPS-SMB-In-TCP 등, Private+Public 프로필, LocalSubnet).
```powershell
$names='FPS-SMB-In-TCP','FPS-NB_Session-In-TCP','FPS-NB_Name-In-UDP','FPS-NB_Datagram-In-UDP','NETDIS-NB_Name-In-UDP','NETDIS-NB_Datagram-In-UDP'
Get-NetFirewallRule -Name $names | select Name,Enabled,Profile,@{n='RemoteAddress';e={($_|Get-NetFirewallAddressFilter).RemoteAddress -join ';'}} |
 Export-Csv 'C:\SmbFixBackup-20261214\fw-smb-rules-before.csv' -NoTypeInformation -Encoding UTF8

# A: 복합기가 SMB를 안 쓸 때 — 전부 끔
Disable-NetFirewallRule -Name $names

# B: 복합기만 445 허용, 나머지 끔
Set-NetFirewallRule -Name 'FPS-SMB-In-TCP' -RemoteAddress '192.168.112.xxx'   # xxx = 복합기 IP
Disable-NetFirewallRule -Name ($names | ? { $_ -ne 'FPS-SMB-In-TCP' })
```
되돌리기(A·B 공통):
```powershell
Import-Csv 'C:\SmbFixBackup-20261214\fw-smb-rules-before.csv' | % { Set-NetFirewallRule -Name $_.Name -RemoteAddress ($_.RemoteAddress -split ';') -Enabled $_.Enabled }
```
최후 수단: `netsh advfirewall import "C:\SmbFixBackup-20261214\firewall-before.wfw"`(백업 뒤 생긴 규칙까지 덮어씀).
B에서는 복합기에 PC 이름 대신 192.168.112.63을 넣는다(137을 끄면 이름 찾기가 안 될 수 있음). 이 PC IP가 DHCP로 바뀌면 복합기 저장이 끊긴다(고정 여부 확인 필요).

### 5단계 — Donghan2 계정 (0단계 답을 들은 뒤)
"암호 필요 없음" 표시는 빈 암호를 허용한다는 뜻이고, 실제로 비었는지는 모른다(확인 필요).
```powershell
Disable-LocalUser -Name Donghan2                     # 안 쓰는 계정일 때. 되돌리기: Enable-LocalUser -Name Donghan2
Set-LocalUser -Name Donghan2 -PasswordNeverExpires $true -Password (Read-Host -AsSecureString '새 암호')   # 복합기용일 때
```
복합기용이면 복합기 설정에도 새 암호를 넣는다. 암호 변경은 옛 암호를 알아야 되돌릴 수 있다. 암호는 채팅에 쓰지 않는다.
사장 프로필에서 Donghan2 권한을 빼는 일은 이번에 하지 않는다(상속으로 Scan 쓰기까지 끊길 수 있음, 따로 다룸).

### 6단계 — 고친 뒤 확인
- 다른 PC에서: `Test-NetConnection 192.168.112.63 -Port 445` → False(B면 복합기만 통과). 이 PC 안에서 하는 시험은 방화벽을 안 거쳐 의미 없음.
- 시험 스캔 1장.
- 이 PC에서: `Get-SmbShare | select Name,Path; Get-LocalUser | ? { $_.SID.Value -like '*-501' } | select Name,Enabled`

## 4. 고친 뒤 깨질 수 있는 것

| 대상 | 영향 | 근거 |
|---|---|---|
| 복합기 네트워크 폴더 저장 | **깨질 수 있음(가장 큼)** — 0·1단계로 먼저 확인 | 스캔 파일 오늘 08:51, Donghan2 로그온 08:36 |
| 직원이 이 PC 폴더를 여는 것 | 끊김 | 공유 삭제·445 차단 |
| 네트워크 목록에 이 PC 표시 | 안 보이게 됨 | 137·138 차단 |
| 파이썬 예약 작업·자동 코어 | 영향 없음 | UNC 경로 쓰는 예약 작업 없음 |
| Claude 데스크톱·Desktop Commander·원격 연결 | 영향 없음 | 나가는 HTTPS 사용, 원격 데스크톱은 원래 꺼짐 |
| Dropbox | 영향 없음 | 인터넷 동기화. LAN 동기화(17500)는 별도 규칙 |
| Codex 샌드박스 계정 | 영향 없음 | 로컬 계정·로컬 권한 |
| 이 PC에서 프린터 인쇄, 다른 공유 접속 | 영향 없음 | 나가는 연결 |

## 5. 이번에 하지 않을 것
- C$·E$ 지우기(AutoShareWks=0): 이득 작고, 4단계 방화벽이 함께 가린다.
- 네트워크 프로필을 "개인"으로 바꾸기: 더 열린다. "공용" 그대로.
- C:\Users\Public·프로필 폴더 권한 손대기: Codex 샌드박스 Deny 항목이 얽혀 있다.
- 복합기가 안 된다고 SMB 서명 끄기·SMB1 켜기·"암호로 보호된 공유" 끄기: Guest 구멍이 실제로 열린다. 금지.

## 6. 함정
1. 탐색기에서 폴더를 "공유"하거나 "파일 및 프린터 공유 켜기"를 누르면 Users 공유와 방화벽 규칙이 되살아난다. 빌드 26300(Insider 계열)은 업데이트가 기본 규칙을 되돌릴 수도 있다(확인 필요). 큰 업데이트 뒤 6단계 확인을 다시 한다.
2. Guest만 끄고 끝내면 1위 위험이 그대로다.

## 7. 실제 조치 결과 (2026-12-14 14:05~14:17 KST, 사장이 관리자 창에서 직접 실행)
- 사장 답: Donghan2는 작업용이 아니라 PC 켜 두기용으로 로그인만 하는 계정(꺼지면 안 됨). 복합기 스캔은 이 PC에 저장.
- 1단계 확인: 최근 스캔 파일 주인 = 사장 계정, 최근 14일 원격 네트워크 로그온(유형 3) 0건 → 복합기는 SMB 공유를 쓰지 않음(PC 안 스캔 프로그램/WSD로 받음).
- 백업 C:\SmbFixBackup-20261214 (firewall-before.wfw, shares-before.reg, fw-smb-rules-before.csv).
- Guest 꺼짐. Donghan2는 실수로 꺼졌다가 다시 켬(14:17 확인 Enabled=True).
- `Users` 공유 삭제. `Scan` 공유는 유지(공유 권한 Everyone 읽기, NTFS 좁음).
- 방화벽 FPS-SMB-In-TCP, FPS-NB_Session-In-TCP, FPS-NB_Name-In-UDP, FPS-NB_Datagram-In-UDP, NETDIS-NB_Name-In-UDP, NETDIS-NB_Datagram-In-UDP 꺼짐(14:17 확인). WSD(5357) 규칙은 유지.
- 시험 스캔 2회 모두 정상(14:15, 14:17 파일 확인).
- 남은 선택: Donghan2 암호 걸기(사장 결정, 자동 로그인 꺼져 있어 지금 방식에 지장 없음), 사장 프로필에서 Donghan2 FullControl 빼기(따로 검토), 다른 PC에서 `Test-NetConnection 192.168.112.63 -Port 445` False 확인.

## 재검토 기록
[등급 A] 조언(Fable) 1건(항목 8) — 결론 바뀜 1(1위 위험을 Guest → Users 공유+계정 암호로) · 정정 3(복합기 소유자 확인 명령, Guest SID 501 선택, 백업 단계 추가) · 미반영 1(방화벽 포트 필터 선택 대신 읽기로 확인한 규칙 이름 사용 — 더 정확) (작업자 112k 토큰, 4.5분)
