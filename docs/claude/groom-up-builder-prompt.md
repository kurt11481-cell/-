---
id: groom-up-builder-prompt
title: "Gemini 작업방 — 띄우기(gemini_room_up.py): 시각·메모리·디스크 확인 → 지점 되돌리기 → 허용 2줄 다시·전체 대조 → 디스크 붙임 → 켬 → 꺼짐 기다림 → 떼기 → 꺼내기·검사 — groom-up"
date: 2026-12-14
class: "general(새 파일만). 단 이 코드는 사장이 관리자 PowerShell에서 해시가 맞을 때만 실행한다(설계 3절 ㉠). 큐에 올리기 전 조건: Opus xhigh 교차 검토 통과 + 관리자 방법 사장 카드 + groom-io 병합"
source: "사장 카드 2026-12-14 16:32:46 KST '개발 시작(개발 큐 3건 한도)'(결정 색인 docs/claude/active-decisions.md 250행 gemini-collab-1214) · 구현 설계 docs/claude/gemini-room-impl-design-2026-12-14.md 1·2·3절 · 설계 docs/claude/gemini-collab-redesign-2026-12-14.md 5-0-3절(띄우기 순서) · 조건 docs/claude/gemini-workroom-xreview3-2026-12-14.md C1·C3·C5·C6 · 실측 docs/claude/gemini-workroom-measure-2026-12-14.md 10·13절(ACL 8줄 모양)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · Builder는 Hyper-V·PowerShell을 실행하지 않음(시험은 가짜 실행기만) · Windows 작업 등록 없음 · agy 실행 없음"
---

## 목표

`groom-io`(병합됨)가 만든 넣기와 꺼내기 사이에서 **방을 한 번 켜고 끄는 일**을 만든다. Hyper-V 명령은 PowerShell 한 함수로만 부르고, 명령 글은 이름 붙인 고정 틀에서만 만든다. 켜기 전 확인이 하나라도 어긋나면 방을 켜지 않는다(fail-closed).

```
확인(바꾸는 것 없음)                     바꾸는 일                               끝
관리자? → pack.json 있음·3시간 안·처음   → Restore-VMCheckpoint                   → 디스크 2개 떼기·확인
→ 시간대 안(끝날 시각까지)                → 되돌린 뒤 방 상태 다시 확인              → up.json
→ in 디스크 해시 = pack, out 디스크 0     → 허용 2줄 지우고 다시 넣기
→ 방 Off, 향상된 세션 끔, 지점 있음,      → ACL 8줄 다시 읽어 전체 대조
  어댑터·방화벽 맞음
→ 남은 메모리 ≥ 하한, 디스크 안 붙어 있음  → 디스크 2개 붙이기 → Start-VM → 20초마다 상태
                                         (max_minutes+5분 넘으면 Stop-VM -TurnOff)
                                         → 떼기·확인에서 끝(꺼내기·검사는 일반 권한으로 따로)
```

## 바꿀 파일 (새 파일만)

- `manage-us-stock-strategy/scripts/gemini_room_up.py` (ASCII, 줄 120자 이하)
- `manage-us-stock-strategy/assets/gemini-room-up-config.json` (띄우기 전용 설정, 아래 값)
- `manage-us-stock-strategy/tests/test_gemini_room_up.py`
- `docs/claude/groom-up-report.md` (LF)

`gemini_room_common.py`·`gemini-room-config.json`은 import·읽기만 하고 고치지 않는다(고칠 일이 보이면 BLOCKED). `gemini_room_unpack.py`·`gemini_room_gate.py`·`tarfile`은 import하지 않는다(관리자로 방 산출물을 해석하지 않음).

띄우기 설정 `gemini-room-up-config.json`(값 — xhigh 검토가 고칠 수 있음): `{"schema": "gemini-room-up-config-1", "windows_kst": [["10:30", "12:20"], ["12:50", "13:50"], ["14:30", "16:05"], ["17:40", "19:05"], ["20:00", "21:30"]], "min_free_mb": 3072, "vm_max_memory_mb": 2048, "switch_alias": "vEthernet (Default Switch)", "switch_name": "Default Switch", "acl_deny": [["10.0.0.0/8", 100], ["172.16.0.0/12", 101], ["192.168.0.0/16", 102], ["169.254.0.0/16", 103], ["fe80::/10", 110], ["fc00::/7", 111]], "acl_allow": {"dns": [53, 200], "dhcp": [67, 199]}, "firewall_rules": ["gemini-room-block-tcp", "gemini-room-block-udp"], "poll_seconds": 20, "grace_minutes": 5, "pack_max_age_minutes": 180}`. 검증: `switch_alias`·`switch_name`·`firewall_rules` 각 `^[A-Za-z0-9 ()._-]{1,64}$`, 시간 `HH:MM` 시작 < 끝, 정수 > 0. `min_free_mb` 3072는 잠정(방 최대 2GB + 1GB, 평소 남은 메모리는 확인 필요 — 첫 `--preflight`로 잼).

## 먼저 읽을 것

- `docs/claude/gemini-room-impl-design-2026-12-14.md` 1~4절, `docs/claude/groom-io-report.md`(병합된 함수 이름).
- `manage-us-stock-strategy/assets/gemini-room-config.json`(groom-io) — 이 작업이 읽는 키: `vm_name`, `checkpoint`, `disk_dir`, `in_disk`, `out_disk`, `in_bytes`, `out_bytes`, `max_minutes`, `record_root`. 나머지 띄우기 값은 이 작업이 만드는 `gemini-room-up-config.json`.
- 큐에 올리기 전(이 작업 밖): 사장 관리자 창에서 읽기 틀 4개(state·gateway·firewall·acl_read)를 1번 돌려 실제 JSON을 받아 시험의 가짜 답 본으로 이 지시문에 붙인다.
- 실측 ACL 모양(measure 10절, `Get-VMNetworkAdapterExtendedAcl` 표): 8줄 모두 Direction Outbound, Deny 6줄 = `acl_deny`(Protocol ANY, RemotePort ANY), Allow 2줄 = 문 주소(접미 `/32` 없이 표시) UDP 53 가중치 200 · UDP 67 가중치 199.

## 구현 요구

### A. 실행기 하나

1. `run_ps(name, script, timeout=120) -> (rc, stdout_text)`: `subprocess.run([POWERSHELL_EXE, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script], capture_output=True, timeout=timeout)`. `POWERSHELL_EXE = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"`(이름만 쓰면 현재 폴더를 먼저 찾음), `cwd=r"C:\Windows\System32"`, 자식 환경은 `PSModulePath`를 `C:\Windows\System32\WindowsPowerShell\v1.0\Modules` 하나로 둔 사본. 이 모듈에서 `subprocess`는 `import subprocess` 1줄 + `run_ps` 안 호출 1곳뿐.
2. 명령 글은 모듈 상수 `PS = {이름: 틀}`에서만 `.format(**값)`으로 만든다. 틀에 넣는 값은 모두 먼저 검증한다: `vm_name`·`checkpoint` = `^[A-Za-z0-9 ._-]{1,64}$`, 디스크 경로 = `^[A-Za-z]:\\[A-Za-z0-9 ._\\-]{1,200}$`, 문 주소 = 점 네 개 IPv4이고 `ipaddress`로 사설(10/8·172.16/12·192.168/16) 안, 포트·가중치 = 정수. 문자열 값은 PowerShell 작은따옴표 안에 넣는다(검증이 따옴표를 막음). 읽기 틀은 enum 값을 `[string]`으로 바꿔 내고(PowerShell 5.1 ConvertTo-Json은 enum을 숫자로 냄) `ConvertTo-Json -Compress -Depth 4`로 끝나며, 파이썬은 `json.loads`로만 읽는다. 하나뿐인 결과도 배열로 받게 `@(...)`로 감싼다.
3. 틀에 쓰는 cmdlet은 이것뿐: `Get-VM`, `Get-VMHost`, `Get-VMSnapshot`, `Get-VMHardDiskDrive`, `Get-VMNetworkAdapter`, `Get-VMNetworkAdapterExtendedAcl`, `Get-CimInstance`, `Get-NetIPAddress`, `Get-NetFirewallRule`, `Get-NetFirewallInterfaceFilter`, `Restore-VMCheckpoint`, `Remove-VMNetworkAdapterExtendedAcl`, `Add-VMNetworkAdapterExtendedAcl`, `Add-VMHardDiskDrive`, `Remove-VMHardDiskDrive`, `Start-VM`, `Stop-VM`, `Select-Object`, `Where-Object`, `ForEach-Object`, `ConvertTo-Json`. `Stop-VM`은 시간 초과 틀 하나에서만 `-TurnOff -Force`로.
4. 함수 `up(repo_root, cfg, ucfg, job_id, ps=run_ps, now=utc_now, sleep=time.sleep, is_admin=_is_admin, disk_dir=None) -> dict` — 시험은 가짜 `ps`·시계·잠을 넘긴다. `job_id`는 `JOB_ID_RE`로 먼저 검증.

### B. 순서와 멈춤 코드 (바꾸는 일 전에 멈추면 아무것도 바꾸지 않음)

확인 단계(순서대로, 하나라도 걸리면 `ABORT:<코드>`, 이 단계까지 바꾸는 틀은 하나도 부르지 않음):
1. `NOT_ADMIN` — `is_admin()` 거짓(기본: `ctypes.windll.shell32.IsUserAnAdmin()`, 예외면 거짓).
2. `NOT_PACKED`(pack.json 없음·dry_run), `ALREADY_RUN`(up.json 있음), `PACK_STALE`(pack `created_utc`가 3시간 넘음 또는 미래).
3. `TIME_WINDOW` — KST = UTC+9 고정(zoneinfo 쓰지 않음). 지금 KST 시각이 `windows_kst` 한 구간 안이고, 지금 + `max_minutes` + 5분이 같은 구간 끝 이하일 때만 통과(자정 넘는 구간 없음).
4. `IN_DISK_CHANGED`(in 디스크 데이터 자리 sha256 ≠ pack `in_payload_sha256`), `OUT_DISK_DIRTY`(out 데이터 자리가 0이 아님) — `gemini_room_common.read_payload`로. VHDX 오류는 `DISK:<이유 코드>`.
5. 읽기 틀 `state`: 방 `State`가 `Off`가 아님 → `VM_NOT_OFF`(같은 이름 방이 1개가 아니면 `VM_COUNT`). `Get-VMHost` `EnableEnhancedSessionMode`가 False가 아님 → `ENHANCED_SESSION_ON`. `Get-VMSnapshot`에 `checkpoint` 이름이 정확히 1개가 아님 → `NO_CHECKPOINT`. `Get-VMHardDiskDrive` 중 경로가 in·out 디스크와 같은 것이 있음 → `DISK_ATTACHED`. `Get-CimInstance Win32_OperatingSystem` `FreePhysicalMemory`(KB) ÷ 1024 < `min_free_mb` → `LOW_MEMORY`. 방 네트워크 어댑터가 1개가 아니거나 `SwitchName`이 `switch_name`이 아님 → `NET_ADAPTER`. 방 최대 메모리 > `vm_max_memory_mb` → `VM_MEMORY`. 자동 지점이 켜짐 → `AUTO_CHECKPOINT`.
6. 읽기 틀 `gateway`: `Get-NetIPAddress -InterfaceAlias <switch_alias> -AddressFamily IPv4` IPv4가 정확히 1개이고 사설 대역 → 아니면 `GATEWAY`.
7. 읽기 틀 `firewall`: `firewall_rules` 이름마다(Name 또는 DisplayName 일치) 정확히 1개, Enabled True, Action Block, Direction Inbound, 인터페이스 필터 alias = `switch_alias` → 아니면 `FIREWALL`.

바꾸는 단계:
8. `restore`: `Restore-VMCheckpoint -VMName '<vm>' -Name '<cp>' -Confirm:$false`. rc ≠ 0 → `ABORT:RESTORE`.
8-1. `state` 다시(되돌린 뒤): 5단계의 방 확인(Off·어댑터 1개·스위치·최대 메모리·자동 지점 끔·운영 디스크 외 붙은 디스크 없음)을 다시 하고 어긋나면 `ABORT:AFTER_RESTORE`(지점이 설정까지 되돌리므로).
9. `acl_reset`: 가중치가 `acl_allow`의 두 가중치인 줄만 지움(`Get-VMNetworkAdapterExtendedAcl -VMName … | Where-Object Weight -in …  | Remove-VMNetworkAdapterExtendedAcl`) 뒤 `Add-VMNetworkAdapterExtendedAcl -VMName '<vm>' -Action Allow -Direction Outbound -RemoteIPAddress '<gw>/32' -RemotePort <p> -Protocol UDP -Weight <w>` 2번(dns·dhcp). rc ≠ 0 → `ABORT:ACL_SET`.
10. `acl_read`: 다시 읽어 **정확히 8줄**이고, (Direction, Action, LocalIPAddress, RemoteIPAddress, LocalPort, RemotePort, Protocol, Weight, Stateful) 집합이 기대 집합과 같음. 주소는 `ipaddress`로 정규화(`/32`·`/128` 없는 값과 같게), Local 칸은 ANY·빈 값, Stateful은 False(실측과 다르면 첫 `--preflight` 출력으로 고정 — 확인 필요). Deny 6줄 = `acl_deny`(Protocol·RemotePort는 `ANY`), Allow 2줄 = 문 주소·UDP·53/200, 67/199. 다르면 `ABORT:NET_MISMATCH`(방을 켜지 않음, 읽은 표를 up.json에).
11. `attach`: in·out 디스크를 붙임(`Add-VMHardDiskDrive -VMName '<vm>' -ControllerType SCSI -Path '<경로>'`). 실패 → 붙은 것 떼고 `ABORT:ATTACH`.
12. `start`: `Start-VM -Name '<vm>'`. 실패 → 떼고 `ABORT:START`.
13. 기다림: 20초마다 `state`(State만). `Off`면 `DONE`. 시작부터 `max_minutes`+5분을 넘으면 `stop` 틀(`Stop-VM -Name '<vm>' -TurnOff -Force`) 뒤 Off 확인(최대 2분), `TIMEOUT`.
14. `detach`: in·out 디스크를 뗌(`Get-VMHardDiskDrive … | Where-Object Path -in … | Remove-VMHardDiskDrive`) 뒤 다시 읽어 두 경로가 없음을 확인. 아니면 `DETACH_FAILED`.
15. 여기서 끝. 꺼내기·검사는 사장실이 일반 권한으로 `gemini_room_unpack.py --job <id>`를 따로 부른다(이 모듈은 부르지 않음).

기록: 바꾸는 단계에 들어갔으면 `<record_dir>/up.json`, 확인 단계에서 멈췄으면 `<record_dir>/up-abort-<UTC 시각>.json`(같은 job을 나중에 다시 띄울 수 있게; `ALREADY_RUN`은 up.json만 봄): `schema` "gemini-room-up-1", `job_id`, `run_id`(pack 것), `started_utc`, `ended_utc`, `outcome`(DONE·TIMEOUT·ABORT:<코드>·DETACH_FAILED), `steps`[{name, rc, ok, seconds}], `gateway`, `acl_after`(10단계에서 읽은 표), `free_mb_before`. PowerShell 출력은 기록에 그대로 넣지 않는다(정해진 칸만 뽑아 넣음). 끝 줄 `gemini-room-up job=<id> outcome=<…>`, DONE이 아니면 종료 코드 2.

### C. 미리 보기 `--preflight`

`--preflight`는 1·3·4·5·6·7단계와 지금 ACL 읽기만 하고(2단계는 pack이 없으면 건너뜀) 결과를 출력한다. 바꾸는 틀을 하나도 부르지 않는다. 지금 ACL의 Allow 줄 문 주소가 6단계 문 주소와 다르면 `GATEWAY_STALE`(재부팅 뒤 — 정상, 실행 때 다시 넣음)로 표시. V5 실측과 교차 검토용.

### D. 실행 방식 (사장 줄)

- 모듈 맨 위에서 자기 폴더를 `sys.path.append`(insert 아님 — 표준 모듈이 먼저)로 더한다. 설정 두 파일 경로는 `--config`·`--up-config`로 받을 수 있게 한다(기본 = 저장소 assets). 사장 줄(이 작업 밖, 병합 뒤 사장실이 만듦): `gemini_room_up.py`·`gemini_room_common.py`·두 설정 파일을 관리자만 쓰는 폴더로 복사 → 사본 sha256 대조 → 맞을 때만 `python -I -S`(전체 경로)로 사본 실행, 저장소 경로는 `--repo`로. python 설치 폴더가 사용자 쓰기 가능인지는 확인 필요(xhigh 검토).
- CLI: `--job <id>` 또는 `--preflight [--job <id>]`.

## 시험 `test_gemini_room_up.py` (가짜 ps·시계·잠·임시 폴더·groom-io 시험 도우미 `make_fixed_vhdx` 재사용)

가짜 ps는 (이름, 글)을 기록하고 이름별 답(JSON 글·rc)을 돌려준다.
- 정상: 틀 이름 순서가 정확히 state → gateway → firewall → restore → state → acl_reset → acl_read → attach → start → state(…Off) → detach → disks, unpack·gate를 부르지 않음, up.json 칸. `AFTER_RESTORE`(되돌린 뒤 어댑터 2개) → attach 없음.
- 확인 단계 멈춤 코드마다 1건(`NOT_ADMIN`·`NOT_PACKED`·`ALREADY_RUN`·`PACK_STALE`·`TIME_WINDOW`(구간 밖·끝 가까움 둘)·`IN_DISK_CHANGED`·`OUT_DISK_DIRTY`·`VM_NOT_OFF`·`VM_COUNT`·`ENHANCED_SESSION_ON`·`NO_CHECKPOINT`·`DISK_ATTACHED`·`LOW_MEMORY`·`NET_ADAPTER`·`GATEWAY`(2개·공인 주소·값 없음)·`FIREWALL`(꺼짐·없음·다른 인터페이스)): 각각 restore·acl_reset·attach·start·stop 틀이 **한 번도 불리지 않음**.
- `NET_MISMATCH`: 읽은 표가 7줄·9줄·Deny 가중치 다름·Allow 주소 다름·Protocol 다름 각각 → start 없음.
- `ABORT:ATTACH`·`ABORT:START` → detach 불림, start 뒤 실패면 stop 없음.
- `TIMEOUT`: 시계를 넘기면 stop 1번 → detach.
- `DETACH_FAILED`(뗀 뒤 다시 읽으니 남음).
- 문 주소 검증·틀 넣기: `vm_name`에 따옴표·세미콜론·`$` → 설정 검증에서 거부, 문 주소 `192.168.160.1;x` 거부.
- KST 고정: UTC 01:30 = KST 10:30 경계(구간 시작 포함), 끝 = 구간 끝 − (max+5)분까지 통과.
- `--preflight`: 바꾸는 틀 0번, `GATEWAY_STALE` 표시.
- 소스 계약: `import subprocess` 1줄 + `subprocess.run` 호출이 `run_ps` 안 1곳, `tarfile`·`gemini_room_unpack`·`gemini_room_gate` import 없음, `PS` 틀 글 속 cmdlet 이름(정규식 `(?<![A-Za-z])[A-Z][A-Za-z]+-[A-Z][A-Za-z]+`)이 위 목록의 부분 집합, 금지 낱말 없음(`Set-VMHost`, `Set-VM `, `Checkpoint-VM`, `Remove-VM `, `Remove-VMSnapshot`, `New-`, `Set-NetFirewall`, `Remove-NetFirewall`, `Disable-NetFirewall`, `Mount-VHD`, `Copy-VMFile`, `Enable-`, `Invoke-Expression`, `iex `), `Stop-VM`이 틀 한 곳에만, ASCII·줄 120자, `gemini_worker` 낱말 없음.
- 실제 powershell·Hyper-V·`C:\gemini-room`·실제 기록 폴더를 쓰지 않는다. 시험 표식에 권한 표지 글자·`vault`·`fake-` 금지.

## 지켜야 할 것

1. 허용 파일 밖은 손대지 않는다. groom-io 파일·설정 수정 0.
2. Builder는 powershell·Hyper-V·agy를 실행하지 않는다. Windows 작업 등록 없음.
3. 키·비밀을 읽지 않는다. 주문·키움·일지·원장·예약·정책·상태와 무관. auto_core.py 실행 금지. git은 status·diff·log만. `python -c` 쓰지 않음.
4. 시험 명령(그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room_up.py"`, `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room_io.py"`. 전체 시험은 돌리지 않는다.
5. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유).

## 보고 docs/claude/groom-up-report.md

- (a) 함수·틀 이름·멈춤 코드 목록(파일:행) · (b) 시험 이름과 단언 요약 · (c) 두 시험 명령 결과 마지막 3줄씩(직접 돌린 출력 그대로), `git status --short`, `git diff --stat`
- (d) 병합 뒤 순서(이 작업 밖): 사장실이 5개 파일 sha256을 읽어 사장 줄 작성 → 사장 관리자 창 `--preflight` → V5(회사PC 재부팅 뒤 `--preflight`에 `GATEWAY_STALE` → 빈 작업 1번 실행으로 허용 2줄 자동 다시·사내망 닫힘 다시 재기) → 사전 등록 → 켜기 카드.
- (e) 남는 한계: 실제 Hyper-V 출력 모양(JSON 칸 이름·값 꼴)은 가짜로만 시험 — 첫 `--preflight`가 첫 실측 · 사장 줄의 해시 고정이 코드 바꿔치기를 막는 유일한 장치(상시 관리자 작업 없음) · 방이 스스로 꺼지지 않으면 시간 초과까지 메모리를 씀.
- 수량·금액·키 값·사용자 이름·실제 경로의 사용자 부분, 권한 표지 문자열을 적지 않는다('권한 표지 4종 줄 변경 없음').

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| pack.json·in/out 디스크 | `gemini_room_pack.py`(groom-io, 사람이 부를 때) | 이 작업 `gemini_room_up.py` 2·4단계 | 안 맞으면 켜지 않음 | up-abort/up.json `outcome`·끝 줄 → 사장 관리자 창 → 사장실 | 연결(이 작업 뒤) |
| 방 ACL·방화벽·향상된 세션 상태 | 사장 손 설정(`docs/claude/gemini-workroom-measure-2026-12-14.md` 10·13절) | 이 작업 `gemini_room_up.py` 5·7·8-1·10단계 | 다르면 켜지 않음 | up.json `ABORT:NET_MISMATCH`·`FIREWALL`·`ENHANCED_SESSION_ON` → 사장실 | 연결(이 작업 뒤) |
| 시간대 `windows_kst` | `gemini-room-up-config.json`(이 작업) | 이 작업 `gemini_room_up.py` 3단계 | 밖이면 켜지 않음 | 끝 줄 `ABORT:TIME_WINDOW` → 사장 관리자 창 | 끊김(예약 표가 바뀌면 손으로 맞춤 · 메울 변경: `docs/claude/scheduled-prompts/README.md` 변경 절차에 한 줄, 문서 · 승인: 예약 변경 때) |
| up.json(DONE) | 이 작업 | 사장실이 `gemini_room_unpack.py --job`(groom-io)을 일반 권한으로 부름 → 판정 스레드(`docs/claude/gemini-workroom-xreview-2026-12-14.md:102`) | PASS면 개발 큐 '붙이고 시험만' | 끝 줄 `outcome=DONE` → 사장실 | 끊김(판정 절차가 `docs/claude/gemini-job-rules.md:54`에 없음 · 메울 변경: `docs/claude/gemini-job-rules.md` 작업방 판정 절 · 승인: 사전 등록 고정 카드) |

## Judge 확인 항목

1. diff가 새 파일 4개뿐.
2. 확인 단계에서 멈추면 바꾸는 틀(restore·acl_reset·attach·start·stop·detach)이 하나도 불리지 않음(시험으로 확인).
3. `acl_read` 대조가 정확히 8줄·6칸 집합 비교이고, 다르면 start 없음.
4. 틀 값 검증(따옴표·세미콜론·`$` 불가), cmdlet 부분 집합, 금지 낱말 없음, `subprocess`가 `run_ps`에만.
5. 시간 초과 때만 `Stop-VM -TurnOff`, 떼기 뒤 다시 확인, 꺼내기·검사를 부르지 않음, 되돌린 뒤 상태 재확인.
6. 시험 두 명령 새 실패 0, 지운 시험·skip 0. 보고서 (a)~(e), 표지 문자열·키·사용자 이름 없음. 연결표 ②③⑤ 칸 꼴.

```dev-run
{"task_id": "groom-up", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 300, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_room_up.py", "manage-us-stock-strategy/assets/gemini-room-up-config.json", "manage-us-stock-strategy/tests/test_gemini_room_up.py", "docs/claude/groom-up-report.md"], "target_tests": ["test_gemini_room_up.py", "test_gemini_room_io.py"], "commit_message": "feat(groom-up): Gemini room launcher - fail-closed preflight, checkpoint restore and recheck, DNS allow lines reset with full ACL compare, attach, start, wait, detach"}
```
