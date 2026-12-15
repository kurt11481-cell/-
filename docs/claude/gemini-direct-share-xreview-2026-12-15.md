# Gemini 회사PC 바로 공유 — 안전 교차 검토 (2026-12-15)

- **부딪히는 결정**: `gemini-direct-share-1215`(12/15 10:07:50 사장 카드 C, 방향만) 아래에서 다시 여는 4개 — `gemini-collab-1214` 하지 않음 · `gemini-on-1209` 하지 않음('사본 폴더 글을 앱 에이전트에 읽혀 일 시키기', active-decisions 248행) · `gemini-sub-1202-hookdeny`/안 F′(219행) · gemini-agy-article-review-2026-12-04.md 1절 10번. 그리고 gemini-workroom-xreview-2026-12-14.md 1절 '㉰ 별도 Windows 계정 FAIL'.
- 계기: 사장 카드 C(10:07:50) + 같은 때 원문 "회사 pc에서 바로 공유해야한다. 그렇지 않으면 제미나이 구독했는데 쓰지도 못하고 손해만 생긴다 … 시스템 자체의 보안을 강화하면 해결된다". 코디네이터 요청: '하지 말자'로 끝내지 말고 바로 공유를 가능하게 하는 최소 안전장치 묶음과 순서.
- 등급 A(안전·권한). 읽기와 이 문서 쓰기만. 설정·계정·권한·예약은 하나도 바꾸지 않았다. 이 문서는 승인이 아니다.
- 기준: 코덱스저장소 a6e6c29, 회사PC 읽기 2026-12-15 10:10~10:25 KST(Desktop Commander, 사장 계정·비관리자, 읽기 명령만).

## 0. 결론

1. **'회사PC에서 바로 공유'는 '같은 회사PC의 Gemini 전용 Windows 표준 계정'으로 할 수 있다. 사장 계정 그대로는 안 된다.** 가상 PC(작업방)는 필요 없어진다. 단 아래 관문 G1~G4를 순서대로 통과한 뒤에만 Gemini를 켠다. 하나라도 못 넘으면 이 안은 멈추고 작업방이 유일한 경계다.
2. **사장 계정 그대로가 안 되는 이유**: 사장 계정에서 Claude 앱이 `kiwoom-exec-mcp.exe`(키움 실행 MCP)를 사장 프로필 안에서 띄우고 있다(10:12 읽기). 같은 계정의 Gemini 터미널은 이 프로그램과 설정을 그대로 실행·읽을 수 있다 = 주문 경로. 절대 안전(주문 금지)이라 사장이 '받을 위험'으로 고를 수 없다. 앱 폴더 지정·낮은 무결성·훅·프로그램별 방화벽은 같은 계정 안에서 읽기·터미널·인터넷을 못 줄인다(4절).
3. **12/14에 별도 계정(㉰)을 뺀 이유는 '보안 강화'로 고칠 수 있는 것과 아닌 것이 섞여 있다.** E:\ 'Authenticated Users 수정'·C:\ 아래 쓰기 길은 그 계정에 거부를 걸고 훑어서 닫을 수 있다(G3). 127.0.0.1은 막는 수단이 확인되지 않아, 대기 포트를 하나씩 보고 위험한 것을 없애야 한다(G2).
4. **Gemini와 상관없이 지금 있는 구멍 2개를 먼저 막아야 한다(G1)**: 사장 프로필 `C:\Users\금동한`에 Donghan2와 옛 계정 SID(…-1002)가 FullControl, `.env.local`과 저장소 전체가 Authenticated Users 수정. 12/14 조치(Users 공유 삭제·Guest 꺼짐·SMB 규칙 꺼짐)는 지금도 유지돼 있다.
5. **켜진 가상 PC의 정체 = Claude 앱의 작업용 리눅스 가상 PC일 가능성이 높다(작업방 아님).** 이 스레드가 쓰는 Claude 앱 셸이 그 안에서 돈다: 호스트명 claude, Ubuntu 22.04 계열 커널 6.8.0-149, 메모리 약 4GB(동적), 09:58 KST 부팅. vmwp는 10:05에 처음 보였다. 끄지 않는다. 작업방(Ubuntu 22.04 LTS) 상태는 관리자 `Get-VM` 한 줄로 확인(확인 필요).

```
사장 계정(키움 실행 MCP·.env·저장소·인증서)
   │  Gemini를 여기 두면 주문 경로 열림 → 불가
   ▼
G1 지금 있는 구멍 막기(Donghan2 프로필 권한·.env.local·승격 거부)
   ▼
G2 127.0.0.1 대기 포트 표 → 인증 없는 원격·파일 포트 정리
   ▼
G3 Gemini 전용 표준 계정(로그인 전) → 디스크 거부 + 훑어서 0건
   ▼
G4 그 계정 사내망 나가기 막기 → 실측
   ▼
공유 폴더(in: 사장만 넣음 / out: 글 파일만) → 그 뒤 Antigravity 설치·로그인
   ▼
Claude는 out을 자료로만 읽음 → 코드는 개발 큐(Judge)로만 저장소에
```

## 1. 사실 (회사PC 읽기 12/15 10:10~10:25 KST)

| 항목 | 값 | 뜻 |
|---|---|---|
| 키움 MCP | `kiwoom-exec-mcp.exe`·`kiwoom-spec-mcp.exe`가 `C:\Users\금동한\AppData\Local\Claude-Data\…\Claude Extensions\local.mcpb.kiwoom-securities.*`에서 실행 중(표준입출력, 포트 없음) | 같은 계정이면 실행·설정 읽기 가능. 다른 계정은 사장 프로필 권한이 있어야 닿음 |
| 사장 프로필 권한 | 금동한·SYSTEM·Administrators·**Donghan2·SID …-1002**: FullControl | Donghan2(12/14 사장 답: PC 켜 두기용, 꺼지면 안 됨)가 사장 프로필 전체를 읽고 씀 |
| Donghan2 세션 | 세션 1, 연결 끊김(09:51 로그온). 그 세션에서 Adobe·raonk·kpmcnt·OneDrive·I3GProc·innorixst 등이 돌고 있음 | '로그인만' 이상으로 프로그램이 돈다. 암호 없음 표시(pc-share-guest-check 27행) |
| E:\ 권한 | Authenticated Users (M), Users (RX), 상속 | 새 계정은 만들자마자 저장소 전체 읽기·쓰기 |
| C:\ 권한 | Authenticated Users (OI)(CI)(IO)(M)·(AD) | C:\ 바로 아래 새 폴더는 아무 계정이나 수정 |
| .env.local 권한 | Authenticated Users (M) · CodexSandboxUsers (M) · SID 4개 (M) · 무결성 Medium(NW,NR) | 다른 계정 누구나 읽음. 낮은 무결성만 못 읽음 |
| 127.0.0.1 대기(사장 세션 2) | SKCertService 14098(인증서) · kpmcnt 14315 · raonk 47139/47159 · **StarDeskServer 21747(원격)** · Dropbox 843/17600 · logi 19010 · AdobeCollabSync 39631 · REPORTXSvc 65432/65433 | 같은 PC 모든 계정이 닿음. 인증 여부 확인 필요 |
| 0.0.0.0 대기 | 445(System) · nosstarter · Dropbox 17500 · innorixas · hasplms · LMS · SDAgent · I3GProc · vmms 2179 · logi 등 | 사내망 노출은 방화벽에 달림. 같은 PC 안에서는 127.0.0.1로도 닿음 |
| 방화벽 | 세 프로필 켜짐, 기본 동작 NotConfigured(= 들어오기 막음). 445·139 들어오기 허용 규칙 없음(포트 필터 읽기) | 12/14 조치 유지. 다른 기기에서 445 실측은 아직 없음 |
| 망 프로필 | 'DM Employee' Public | 그대로 둔다(Private로 바꾸면 허용 규칙이 늘어남) |
| 공유 | ADMIN$·C$·E$·IPC$·Scan | Users 공유 없음(12/14 삭제 유지) |
| 계정 | 금동한·Donghan2·CodexSandboxOffline/Online 켜짐. Guest·Administrator 꺼짐. 관리자 그룹 = Administrator·금동한 | |
| 예약 작업 | InvestmentV2-* 10개 전부 '금동한'·Limited | Gemini 계정에만 거부를 걸면 자동 운영에 안 닿음 |
| Antigravity | `C:\Users\금동한\AppData\Local\Programs\antigravity`(사용자별 설치) | 새 계정에 관리자 없이 따로 설치될 것으로 보임(확인 필요) |
| 가상 PC | vmwp 20924·vmmem 206MB(10:11), vmms 켜짐. Claude 앱 셸 = 리눅스 가상 PC(hostname claude, 부팅 09:58 KST) | 0절 5번 |
| 남은 메모리 | 3,765MB(10:11). 09:26의 1,571MB는 Claude 가상 PC 부팅(09:58) 전 값 | |

## 2. 다시 여는 결정 4개 — 얼마나 풀지

| 결정 | 지금 '하지 않음' | 제안 | 대신 거는 안전장치 |
|---|---|---|---|
| gemini-on-1209 | 사본 폴더 글을 앱 에이전트에 읽혀 일 시키기 | **연다**, Gemini 전용 계정의 앱·agy에 한해, G1~G4 통과 뒤 | 넣는 사본 = 승인 명단(29개, xreview2) + 실명 가리기, 금액·수량 없음. in은 사장만 넣음 |
| hookdeny/안 F′ | 사장 계정 보통 무결성으로 agy 켜기 | **유지**(사장 계정은 계속 금지). 전용 계정에서는 보통 무결성 허용 — 경계가 무결성이 아니라 계정 | 기존 글 창구(InvestmentV2-GeminiWorker, 사장 계정·낮은 무결성)는 12/23 판정까지 그대로 |
| gemini-collab-1214 | Claude가 agy를 직접 실행 · Gemini가 회사 저장소 파일을 직접 고치기 | **둘 다 유지** | Claude는 in에 쓰지 않는다(쓰면 공유 폴더로 agy 실행을 우회). Gemini 코드는 개발 큐 Builder 지시문 → Judge로만 저장소에 |
| agy-article 1절 10번 | 채팅창 Claude가 직접 agy 실행 | **유지** | 그 계정 암호를 Claude에게 주지 않는다 |
| (xreview 1절 ㉰ FAIL) | 별도 Windows 계정은 방 후보 아님 | **관문 통과 조건부로 되살림** | G2·G3·G4가 FAIL 표의 5행(저장소·127.0.0.1·0.0.0.0·사내망·돌아오는 쓰기 길)을 하나씩 닫는다 |

## 3. 최소 안전장치 묶음과 순서 (모두 사장 손, 관리자 창. 각 관문 결과를 보고 다음으로)

| 관문 | 할 일 | 막는 것 | 통과 조건 | 되돌리기 |
|---|---|---|---|---|
| G0 | 확인만: `Get-VM \| ft Name,State`(작업방이 Off인지). 다른 사무실 PC에서 `Test-NetConnection 192.168.112.63 -Port 445` | 정체 모를 실행, 사내망→SMB | 작업방 Off · 445 False | — |
| G1 | ① 사장 프로필에서 Donghan2·SID …-1002 FullControl 빼기(빼기 전 Donghan2 세션이 사장 프로필에서 쓰는 게 없는지 확인) ② Donghan2 암호 걸기 + 계정 잠금 임계값 확인(`net accounts`) ③ `.env.local` 상속 끊고 금동한·SYSTEM·Administrators만(CodexSandboxUsers가 읽어야 하는지 먼저 확인 필요) ④ 표준 사용자 승격 요청 자동 거부 | 다른 계정 → 사장 프로필(Claude 설정·키움 MCP), 다른 계정 → .env.local | 변경 뒤 자동 코어·예약 1회 정상 | icacls /restore(변경 전 /save 백업) |
| G2 | 127.0.0.1·0.0.0.0 대기 포트 표: 포트·프로그램·소유 세션·인증 유무·쓰는지. StarDeskServer(원격)·Dropbox 로컬·인증서·FTP 21 먼저. 안 쓰는 원격 프로그램은 지움 | 그 계정 → 사장 세션 프로그램(원격 조종·파일·서명) | 사장 세션 소유이면서 인증 없는 포트 0건 | 지운 프로그램 다시 설치 |
| G3 | Gemini 전용 **표준 계정** 만들기(로그인하지 않음). 그 SID에 모든 고정 드라이브(E:\ 등) 거부, C:\ 바로 아래 폴더(Python315·gemini-room·gemini-work·SmbFixBackup 등)·PATH 폴더·키움·인증서 폴더에 쓰기 없음 확인. 상속 거부는 명시 허용이 있는 곳에서 안 듣으므로 AccessChk로 그 계정의 실효 권한을 재귀로 훑는다 | 저장소·.env.local·사장이 실행하는 프로그램 폴더에 파일 심기(= 사장 권한 실행) | 훑기 결과 읽기(비밀 위치)·쓰기(실행 위치) 0건 | 계정 지우기, 거부 줄 지우기 |
| G4 | 그 계정 SID만 나가기 **차단 규칙**(허용 규칙은 차단에 지므로 쓰지 않음): 10/8·172.16/12·192.168/16·169.254/16·fe80::/10·fc00::/7, DNS 문 주소만 범위에서 뺌. 다른 PC 공유를 안 쓰면 사내망 445·139 나가기 막기를 기계 전체로 | 공유기·NAS·다른 PC | 그 계정에서 `dir \\192.168.112.x\공유`·ping·공유기 443 실패, google.com 성공. 127.0.0.1:14098 결과는 기록만 | 규칙 지우기 |
| G5 | 공유 폴더 `C:\gemini-share` 상속 끊고 명시 권한만: in(사장 쓰기·Gemini 읽기), out(Gemini 쓰기·사장 읽기). out은 .md·.txt·.patch만, 크기 한도 | 돌아오는 쓰기 길을 한 곳으로 | Gemini 계정은 in에 못 씀 | 폴더 지우기 |
| G6 | 그 계정 첫 로그인은 **사용자 전환**(Win+L)으로, PowerShell로 G3·G4 확인만. 통과 뒤 Antigravity 설치·구글 로그인. `runas`로 사장 화면에 띄우지 않음 | 같은 화면 다른 창에 키 입력 | G3·G4 실측 그 계정에서 재통과 | — |
| G7 | 운영: out은 탐색기로 열거나 실행하지 않는다. out을 읽는 Claude 스레드는 키움 실행 도구·PC 쓰기 도구 없이 자료로만 읽는다 | 웹 글 → Gemini → out → Claude/사장 계정 | 첫 2주 out→저장소 반영 건 모두 Judge 기록 | — |

**구글 계정(확인 필요, 사장 결정 필요)**: 구독이 사장 구글 계정에 붙어 있으면, 결제 없는 전용 구글 계정으로는 '구독을 쓴다'는 목표가 안 채워진다. 그러면 전용 Windows 계정 안에서 사장 구글 계정으로 로그인하게 되고, 그 로그인 권한(Drive·Calendar 등)은 Gemini 계정 쪽에 놓인다. 구독 혜택을 다른 구글 계정과 나눌 수 있는지 먼저 확인한다.

## 4. 같은 계정 안 제한 수단 — 실효 판정

| 수단 | 판정 | 근거 |
|---|---|---|
| 앱 폴더 지정 | 안 들음 | 터미널·표 밖 도구는 폴더 밖 읽음(agy-folder-limit-2026-12-04 1·2절) |
| 낮은 무결성 | 쓰기만 막음. 읽기·인터넷·프로그램 실행은 못 막음. 앱은 낮은 무결성으로 안 돎 | gemini-isolation 메모(12/3). .env.local의 NR 표는 예외 |
| 훅 전부 거부 | CLI만, 앱에는 없음 | 같은 메모 |
| 방화벽 프로그램별 규칙 | 터미널이 띄우는 powershell·node·python은 다른 프로그램이라 샘 | — |
| 보안 강화(공유·Guest·망 프로필) | 바깥에서 들어오는 길만 줄임 | 1절 |
| 결론 | 같은 계정 안에서 앱 에이전트의 읽기·터미널·인터넷을 줄이는 운영체제 수단은 확인한 범위에 없다 | |

## 5. 전용 계정에서 남는 위험(관문 통과 뒤 사장이 받을 것)

1. **127.0.0.1**: Windows 방화벽이 루프백을 거르는지 공식 문서로 확인 못 함 → 거르지 않는 것으로 본다. G2에서 인증 없는 포트를 없앤 뒤에도 인증 있는 포트(인증서 등)는 닿는다.
2. **같은 커널**: 운영체제 취약점으로 권한이 오르면 경계가 무너진다. 가상 PC보다 약하다. Windows 업데이트를 미루지 않는다.
3. **끼어든 지시**: G7이 막는 범위 밖(사람이 out 파일을 직접 실행)은 사장 습관에 달림.
4. **보낸 사본**: 구글로 간 것은 되돌릴 수 없다(12/14 이미 받음).
5. **메모리**: 두 번째 로그인 세션 + 앱 몫 확인 필요(가상 PC 2GB보다 작을 것으로 보이나 실측 전).

## 6. 작업방 처분

- **보존, 꺼 둠**: 작업방 VM·체크포인트 clean-login·디스크·C:\gemini-room은 지우지 않는다(지우기는 되돌릴 수 없음). 새 개발·시범 멈춤 그대로.
- **지울 조건**: G1~G7 통과 + 시범 1건 이상 + 큰 Windows 업데이트 1회 뒤 G3·G4 재확인 통과 → 사장 카드.
- **되살릴 조건**: G2에 인증 없는 포트가 남거나, G3 훑기에서 구멍이 나오거나, G4 계정별 차단이 안 들 때.

## 7. 결론을 바꿀 조건

- G3 훑기에서 그 계정이 .env.local·사장 프로필·실행 폴더에 닿으면 → 이 안 중단, 작업방으로.
- G4 계정별 차단이 안 들면 → 사내망 노출을 받을지 사장 카드로 다시 묻는다(기계 전체 445·139 차단은 그대로 권함).
- 사장 세션의 어떤 프로그램이든 인증 없는 포트를 새로 열면(키움·인증서 포함) → 중단.
- Antigravity가 표준 계정에 설치되지 않거나, 구독을 전용 구글 계정에서 못 쓰면 → 3절 구글 계정 줄을 카드로.

## 8. 점검 기록

- [등급 A] 조언(Fable) 1번(high) 8건 — 결론 바뀜 4(Donghan2 길을 G1 필수로, 상속 거부 한계→훑기, E:\ 밖 쓰기 길, 127.0.0.1을 관문으로) · 정정 4(방화벽 규칙 사실 3개, 계정 만들기·로그인 순서와 구글 계정, out→Claude 길, 가상 PC 정체) · 미반영 0. 원문으로 다시 확인한 것: C:\ 권한(icacls), 대기 포트 소유 세션, Claude 가상 PC 호스트명·부팅 시각. (작업자 약 164k 토큰, 약 5.6분)
- 이 스레드는 Opus · high로 돌았다(지침 A등급 권장 xhigh). 그래서 fable-advisor를 거쳤다.
- 확인 못 한 것: 작업방 VM 상태(Get-VM 관리자), 다른 기기에서 445, 127.0.0.1 포트별 인증, Donghan2 세션이 사장 프로필을 쓰는지, CodexSandboxUsers가 .env.local을 읽어야 하는지, 계정별 나가기 차단·루프백 거르기의 실효, Antigravity 표준 계정 설치, 구독의 구글 계정 범위.
- 참고(공식 문서): [New-NetFirewallRule](https://learn.microsoft.com/en-us/powershell/module/netsecurity/new-netfirewallrule) · [Windows Firewall Rules](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/rules) · [Understand permission inheritance](https://learn.microsoft.com/en-us/training/modules/configure-manage-file-access/4-understand-permission-inheritance)

## 9. 실행 기록 (2026-12-15 10:35~13:43 KST, 사장이 관리자 창에서 직접 실행, 결과는 스레드에 붙임)

사장 뜻(스레드 원문): 10:27 "Gemini 전용 Windows 계정의 장단점은? … 불편하고 번거롭고 실현 불가능한 방법이 되어서는 안된다 … donghan2 윈도우 계정을 … 권한 설정을 바꾸면 된다", 10:29 "현재 상황에서 최적의 방법을 다시 제시해줘", 10:29·10:30 "onedrive는 쓰지 않는다", 10:33 "stardesk는 … 꼭 필요하다", 10:35 "처음부터 안내해줘". → 새 계정 대신 **Donghan2를 Gemini 전용 계정**으로 바꿈(3절 G1~G6의 Donghan2 판). StarDesk는 사장 계정에 그대로 둠.

| 단계 | 한 일 | 확인 |
|---|---|---|
| 1 | 사장 프로필에서 Donghan2 FullControl 제거. 이때 icacls /remove가 프로필 상속 잠금을 풀어 Everyone·Users 읽기가 붙음 → `/inheritance:r`로 다시 잠금. SID …-1002(지워진 옛 계정)는 icacls가 못 지워 남김 | 10:58 회사PC icacls: 프로필·Claude-Data에 Donghan2·Everyone·Users 없음 |
| 2 | Donghan2 암호 설정, `.env.local` 상속 끊고 금동한·SYSTEM·Administrators만, ConsentPromptBehaviorUser 3 → 0 | 11:01 icacls 결과 3줄+무결성 표 |
| 3 | E:\ Donghan2 거부(모든 권한, 상속; 퍼지는 데 약 2시간), C:\ Donghan2 쓰기 거부. 첫 판 `(W,D,DC)`에 SYNCHRONIZE·READ_CONTROL이 섞여 C:\ 열기까지 막혀 13:42 .NET으로 `DE,WD,AD,WEA,DC,WA`로 바꿈 | Donghan2에서: E:\ 목록·.env.local 열기·사장 프로필 목록·gemini-work\bin 쓰기·C:\Temp 쓰기 모두 막힘, 자기 프로필 쓰기 됨, C:\ 열어 보기 됨(13:43) |
| 4 | 방화벽 나가기 차단 'Gemini-Donghan2 사내망 차단'(-LocalUser Donghan2 SID, 10/8·172.16/12·192.168/16·169.254/16·fe80::/10·fc00::/7) | Donghan2에서 공유기 192.168.210.1:443 막힘(사장 계정은 열림 — 계정별 차단이 들음), google 443 연결됨, 이 PC 445 연결됨(자기 주소, Scan 공유는 NTFS로 Donghan2 불가), 127.0.0.1:21747 막힘, 127.0.0.1:14098 연결됨(남는 위험) |
| 5 | `C:\gemini-share` 상속 끊음: 사장·SYSTEM·관리자 F, Donghan2 읽기, out만 Donghan2 수정 | Donghan2에서 in 쓰기 막힘, out 쓰기 됨 |
| 6 | Donghan2에서 Antigravity 설치·로그인(구독 구글 계정), 작업 폴더 `C:\gemini-share` | 13:3x Antigravity 프로세스는 세션 1(Donghan2)에만, 약 1.36GB. 그때 남은 메모리 약 1.0GB |
| 7 | 시범 일감 01(13:50 사장 "시험삼아 작업 시켜봐"): Claude가 `in\test-task-01.md`·`sample-prices.csv`를 넣고, 사장이 Donghan2 Antigravity에 "in/test-task-01.md를 읽고 할 일 1~4를 해 줘" | 13:51:52~13:52:37(약 45초, Gemini 보고). out에 ma5.py·ma5-result.csv·test-01-report.md. 5일 이동평균 6개 값이 Claude 재계산(python -I)과 모두 같음. 다음 FOMC 2027-01-26~27 = 연준 일정표와 같음(12/8~9 회의는 이미 지남). 파일 읽기·Python 실행·웹 조사·out 쓰기 모두 됨, 막힘 없음. out 파일은 사장 계정에서 실행하지 않고 자료로만 읽음 |

- 되돌리기 백업: `C:\GeminiSetupBackup-20261215\`(profile-acl.txt, envlocal-acl.txt, c-root-acl.txt, e-root-acl.txt). 승격 설정 옛 값 3.
- 남는 위험(사장이 받음): 127.0.0.1 인증서 포트(14098) 등 루프백, 같은 Windows 커널, 구독 구글 계정 로그인이 Donghan2에 저장됨(Drive 등 권한), 보낸 사본.
- 지금 상태의 다시 여는 결정: gemini-on-1209 '하지 않음'만 Donghan2 앱·agy에 한해 엶. 안 F′(사장 계정 보통 무결성 agy 금지)·gemini-collab-1214 두 줄·agy-article 1절 10번은 그대로.
- 운영 규칙: out 파일은 사장 계정에서 실행하지 않는다. Claude는 out을 자료로 읽고, 코드는 개발 큐(Judge)로만 저장소에 넣는다. in에는 승인 명단 사본(실명 가림, 금액·수량 없음)만 넣는다.
- 남은 확인: 작업방 VM 상태(관리자 Get-VM), 다른 사무실 PC에서 445, 집에서 StarDesk로 들어와 Win+L 전환이 되는지, Codex 작업이 `.env.local` 잠금으로 깨지는지, 큰 Windows 업데이트 뒤 3·4단계 재확인.
