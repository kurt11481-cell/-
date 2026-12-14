---
id: groom-up2-builder-prompt
title: "Gemini 작업방 — 띄우기(gemini_room_up.py)와 관리자 예약 작업 등록 스크립트: 관리자 폴더 사본만 실행, 확인 하나라도 어긋나면 안 켬, 끝나면 반드시 꺼지고 디스크가 떨어짐 — groom-up2(groom-up 다시 돌림)"
date: 2026-12-14
class: "authority(권한 일). 사장 카드 2026-12-14 17:16:57 KST '관리자 예약 작업'(설계 3-1절 ㉢). K3 카드 문구에 '시스템 계정 가장 높은 권한 Windows 작업 InvestmentV2-GeminiRoomUp 등록, 관리자 폴더 사본만 실행, 병합은 사장 -ApproveAuthority, 설치 한 줄은 사장 관리자 창'을 적는다. groom-up(1번째 실행, 2026-12-14 20:36 KST FAIL — Judge 2회차 G9 연결표 칸 꼴 하나, 코드·시험 항목 G1~G7·G8-1~7 PASS)을 이 판으로 다시 돌린다(같은 id는 다시 못 씀). 큐 한도 3건 중 3번째. 권한 경로 6줄은 병합 뒤 별도 수동 경로(교차 검토 P1). 새 파일 5개 + gemini_room_unpack.py 인자 1개(--disk-dir)만 예외. 큐에 올리기 전 조건: groom-io 병합(5e1f049) + 실제 응답 본(18:56) + Opus xhigh 교차 검토 G1~G7 반영(docs/claude/groom-up-xreview-2026-12-14.md) + 권한 승인(K3) 카드"
source: "groom-up 실행 기록 docs/claude/dev-runs/groom-up.md·workspace/outputs/dev-runs/groom-up/judge-2.parsed.json(min_fixes) · 사장 카드 2026-12-14 16:32:46 KST '개발 시작(개발 큐 3건 한도)'·17:16:57 KST '관리자 예약 작업(나중)'(결정 색인 docs/claude/active-decisions.md 250행 gemini-collab-1214) · 구현 설계 docs/claude/gemini-room-impl-design-2026-12-14.md 3-1·4·4-1절 · 교차 검토 docs/claude/groom-up-xreview-2026-12-14.md 2절 G1~G7 · 조건 docs/claude/gemini-workroom-xreview3-2026-12-14.md C1·C3·C5·C6 · 실측 docs/claude/gemini-workroom-measure-2026-12-14.md 10·13절"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · Builder는 Hyper-V·PowerShell을 실행하지 않음(시험은 가짜 실행기만) · Builder는 Windows 작업을 등록하지 않음(등록 스크립트는 병합·P1·P2 뒤 사장이 관리자 창에서 설치 한 줄로) · agy 실행 없음 · tools/·authority-paths.txt 수정 없음(P1은 따로)"
---

## 목표

`groom-io`(병합됨, 5e1f049)가 만든 넣기와 꺼내기 사이에서 **방을 한 번 켜고 끄는 일**을, 시스템 계정·가장 높은 권한 Windows 예약 작업이 돌릴 수 있게 만든다. 관리자 쪽은 관리자 폴더 사본 코드만 실행하고, 사용자가 쓸 수 있는 곳에는 아무것도 쓰지 않으며, 사용자 쪽에서는 두 가지만 읽는다. Hyper-V 명령은 PowerShell 한 함수로만 부르고, 명령 글은 이름 붙인 고정 틀에서만 만든다. 켜기 전 확인이 하나라도 어긋나면 방을 켜지 않는다(fail-closed). 켠 뒤에는 어떤 실패든 방이 꺼진 것을 확인한 다음에만 디스크를 뗀다.

```
막으려는 것
  사장 계정의 보통 프로그램(개발 큐 Builder·Claude 세션·악성 프로그램)
        │  쓸 수 있는 것: 저장소, workspace, C:\gemini-room, 사장 환경 변수
        ▼
  관리자 예약 작업 ── 여기서 관리자 권한이 새면 안 됨
        │  사본 코드만 실행, 사용자 쪽은 '읽기 두 개'만, 쓰기는 관리자 폴더에만
        ▼
  작업방(가상 PC) ── 사내망 못 감(ACL), 끝나면 반드시 꺼지고 디스크가 떨어짐
        │
        ▼
  꺼내기·검사(보통 권한, --disk-dir로 관리자 디스크를 읽기만) ── 방 산출물은 원래 믿지 않음
```

## 이번 판(groom-up2)에서 달라진 것

- 1번째 실행 groom-up은 코드·시험이 Judge를 통과했고(2회차 G1~G7·G8-1~7 PASS, 시험 67개, 새 실패 0), **연결표 ②③⑤ 칸에 파일:줄이 없어서**(G9) FAIL로 끝났다. 이 판은 연결표 꼴을 고치고 보고서에 `## 연결표` 절을 요구한다(아래 '보고' (f)·'연결표'). 구현 요구·시험·지켜야 할 것은 groom-up 판과 같다.
- 참고 결과물(읽기만): groom-up 작업 트리는 주 저장소의 `.claude/worktrees/groom-up/`에 남아 있다(커밋 없음, 이 작업 트리에서 보면 옆 폴더 `../groom-up/`). 같은 6개 파일 — `manage-us-stock-strategy/scripts/gemini_room_up.py`, `.../scripts/register_gemini_room_task.ps1`, `.../scripts/gemini_room_unpack.py`, `.../assets/gemini-room-up-config.json`, `.../tests/test_gemini_room_up.py`, `docs/claude/groom-up-report.md`. 읽을 수 있으면 출발점으로 써도 된다. 그래도 모든 줄을 이 지시문과 다시 맞추고, 세 시험 명령을 직접 돌린다. 1회차 Judge가 더하라고 한 시험(켠 뒤 내부 예외 `ABORT:INTERNAL`에서 켜진 방을 떼지 않음, PowerShell 5.1이 감싼 배열 풀기, `ABORT:DISK:PATH`)은 빠지면 안 된다. 그 폴더는 고치지 않는다. 읽을 수 없으면 BLOCKED로 하지 말고 이 지시문대로 새로 만든다.

## 바꿀 파일

새 파일 5개:
- `manage-us-stock-strategy/scripts/gemini_room_up.py` (ASCII, 줄 120자 이하)
- `manage-us-stock-strategy/assets/gemini-room-up-config.json` (띄우기 전용 설정, 아래 값)
- `manage-us-stock-strategy/scripts/register_gemini_room_task.ps1` (관리자 설치·등록 스크립트, ASCII — E절)
- `manage-us-stock-strategy/tests/test_gemini_room_up.py`
- `docs/claude/groom-up-report.md` (LF)

예외 수정 1곳: `manage-us-stock-strategy/scripts/gemini_room_unpack.py`에 선택 인자 `--disk-dir` 1개만 더한다 — import 1줄(`from pathlib import Path`) + `main`의 argparse 1줄 + 절대 경로 확인(`load_config` 앞, `Path(값).is_absolute()`가 아니면 종료 코드 2) + `unpack(..., disk_dir=args.disk_dir)`(받은 글자 그대로 전달). 이 밖의 줄은 바꾸지 않는다. 그 밖의 groom-io 파일(`gemini_room_common.py`·`gemini_room_pack.py`·`gemini_room_gate.py`·`gemini_room_guest.sh`·`gemini-room-config.json`·`test_gemini_room_io.py`) 수정 0 — 고칠 일이 보이면 BLOCKED.

`gemini_room_up.py`는 `gemini_room_unpack`·`gemini_room_gate`·`tarfile`을 import하지 않는다(관리자로 방 산출물을 해석하지 않음).

띄우기 설정 `gemini-room-up-config.json`(값): `{"schema": "gemini-room-up-config-1", "windows_kst": [["10:30", "12:20"], ["12:50", "13:50"], ["14:30", "16:05"], ["17:40", "19:05"], ["20:00", "21:30"]], "min_free_mb": 3072, "vm_max_memory_mb": 2048, "switch_alias": "vEthernet (Default Switch)", "switch_name": "Default Switch", "acl_deny": [["10.0.0.0/8", 100], ["172.16.0.0/12", 101], ["192.168.0.0/16", 102], ["169.254.0.0/16", 103], ["fe80::/10", 110], ["fc00::/7", 111]], "acl_allow": {"dns": [53, 200], "dhcp": [67, 199]}, "firewall_rules": ["gemini-room-block-tcp", "gemini-room-block-udp"], "poll_seconds": 20, "window_margin_minutes": 15, "stale_extra_minutes": 30, "pack_max_age_minutes": 180, "pack_json_max_bytes": 65536}`. 검증: `switch_alias`·`switch_name`·`firewall_rules` 각 `^[A-Za-z0-9 ()._-]{1,64}$`, 시간 `HH:MM` 시작 < 끝, 정수 > 0, 모르는 키는 거부. `min_free_mb` 3072는 잠정(방 꺼짐 때 남은 약 3,893MB, 5개 시간대 실측은 켜기 전 H3).

## 먼저 읽을 것

- `docs/claude/groom-up-xreview-2026-12-14.md` 0·2절(G1~G7 — 이 지시문이 반영한 원문), `docs/claude/gemini-room-impl-design-2026-12-14.md` 3-1·4·4-1절, `docs/claude/groom-io-report.md`(병합된 함수 이름).
- `manage-us-stock-strategy/scripts/gemini_room_common.py` — 쓰는 것: `SCRIPT_DIR`·`REPO_ROOT`·`CONFIG_PATH`(21~23행), `load_config`·`validate_config`, `disk_paths`, `vhdx_payload_range`, `read_payload`, `write_payload`, `zero_payload`, `JOB_ID_RE`. `gemini_room_unpack.py` 128행 `unpack(repo_root, cfg, job_id, disk_dir=None, environ=None)`, 197행 `main`.
- `manage-us-stock-strategy/assets/gemini-room-config.json`(groom-io) — 이 작업이 읽는 키: `vm_name`, `checkpoint`, `disk_dir`(사용자 디스크 자리), `in_disk`, `out_disk`, `in_bytes`, `out_bytes`, `max_minutes`, `record_root`(사용자 쪽 job 기록).
- 실제 응답 본(2026-12-14 18:56 KST 사장 관리자 창 읽기 1번, `C:\gemini-room\out\up-read.json`, 방 Off·향상된 세션 끔·허용 2줄 있는 상태). 시험의 가짜 답은 이 모양을 그대로 쓴다(한글 값은 `\u` 이스케이프로):

```
{"vm": [{"Name": "Ubuntu 22.04 LTS", "State": "Off", "MemoryMaximum": 2147483648, "DynamicMemoryEnabled": true, "AutomaticCheckpointsEnabled": false, "CheckpointType": "Standard"}], "vmhost": [{"EnableEnhancedSessionMode": false}], "snap": [{"Name": "<한글 자동 검사점 이름>", "SnapshotType": "Standard"}, {"Name": "clean-login", "SnapshotType": "Standard"}, {"Name": "clean-room-v1", "SnapshotType": "Standard"}], "hdd": [{"Path": "C:\\ProgramData\\Microsoft\\Windows\\Virtual Hard Disks\\Ubuntu 22.04 LTS_<GUID>.avhdx", "ControllerType": "SCSI", "ControllerNumber": 0, "ControllerLocation": 0}], "nic": [{"Name": "<한글 '네트워크 어댑터'>", "SwitchName": "Default Switch"}], "mem": [{"FreePhysicalMemory": 3986452}], "gw": [{"IPAddress": "192.168.160.1", "PrefixLength": 20}], "fw": [{"Name": "{<GUID>}", "DisplayName": "gemini-room-block-tcp", "Enabled": "True", "Action": "Block", "Direction": "Inbound", "Profile": "Any", "Alias": ["vEthernet (Default Switch)"]}, {"Name": "{<GUID>}", "DisplayName": "gemini-room-block-udp", (같은 값)}], "acl": [{"Direction": "Outbound", "Action": "Deny", "LocalIPAddress": "ANY", "RemoteIPAddress": "192.168.0.0/16", "LocalPort": "ANY", "RemotePort": "ANY", "Protocol": "ANY", "Weight": 102, "Stateful": false, "IdleSessionTimeout": 0, "IsolationID": 0}, {"Direction": "Outbound", "Action": "Allow", "LocalIPAddress": "ANY", "RemoteIPAddress": "192.168.160.1", "LocalPort": "ANY", "RemotePort": "53", "Protocol": "UDP", "Weight": 200, "Stateful": false, "IdleSessionTimeout": 0, "IsolationID": 0}, … 8줄(Deny 10.0.0.0/8 100·172.16.0.0/12 101·192.168.0.0/16 102·169.254.0.0/16 103·fe80::/10 110·fc00::/7 111, Allow 192.168.160.1 UDP 53/200·67/199), 순서는 가중치순이 아님]}
```

  이 응답에서 정해지는 것: ① 방화벽 규칙 `Name`은 GUID이고 `DisplayName`이 설정 이름과 같다 → DisplayName으로 맞춘다. ② ACL 포트는 문자열(`"53"`, `"ANY"`), 가중치는 정수, `Stateful` false, 허용 줄 주소는 `/32` 없이 나온다. 줄 순서는 가중치순이 아니므로 집합으로 비교한다. ③ 방 시스템 디스크는 지점 때문에 `.avhdx` 차분 디스크이고, 되돌리면 이름이 바뀔 수 있다 → '다른 디스크 없음'은 경로가 아니라 'SCSI 0/0 하나 + 관리자 in·out 경로 없음 + 전체 1개'로 본다. ④ 어댑터 `Name`은 한글이라 비교하지 않고 개수·`SwitchName`만 본다. ⑤ 남은 메모리 `FreePhysicalMemory`는 KB.
- 출력 글자: 회사PC 콘솔 코드 페이지는 한글(cp949)일 수 있다 → 모든 틀 맨 앞에 `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8;`를 두고, 파이썬은 stdout 바이트를 `utf-8`(BOM 있으면 떼고)로 푼다. 풀리지 않거나 JSON이 아니면 `ABORT:PS_OUTPUT`.

## 구현 요구

### A. 실행기 하나

1. `run_ps(name, script, env, timeout=120) -> (rc, stdout_text)`: `subprocess.run([POWERSHELL_EXE, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script], capture_output=True, timeout=timeout, cwd=r"C:\Windows\System32", env=env, creationflags=CREATE_NO_WINDOW)`. `up()`은 `child_env(admin_dir)`로 만든 환경을 실행기에 묶어(예: `functools.partial`) 쓴다. `POWERSHELL_EXE = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"`. 이 모듈에서 `subprocess`는 `import subprocess` 1줄 + `run_ps` 안 호출 1곳뿐.
2. 자식 환경 `child_env(admin_dir) -> dict`는 부모 환경을 복사하지 않고 고정 표로 새로 만든다(G4): `SystemRoot`=`windir`=`C:\Windows`, `SystemDrive`=`C:`, `ComSpec`=`C:\Windows\System32\cmd.exe`, `PATH`=`C:\Windows\System32;C:\Windows;C:\Windows\System32\WindowsPowerShell\v1.0`, `PATHEXT`=`.COM;.EXE;.BAT;.CMD`, `PSModulePath`=`C:\Windows\System32\WindowsPowerShell\v1.0\Modules`, `ProgramData`=`ALLUSERSPROFILE`=`C:\ProgramData`, `ProgramFiles`=`C:\Program Files`, `ProgramFiles(x86)`=`C:\Program Files (x86)`, `PROCESSOR_ARCHITECTURE`=`AMD64`, `TEMP`=`TMP`=`LOCALAPPDATA`=`APPDATA`=`USERPROFILE`=`<AdminDir>\tmp`. 이 밖의 변수(`COR_*`, `COMPlus_*`, `DOTNET_*`, `APPDOMAIN_MANAGER_*`, `PSExecutionPolicyPreference` 등)는 없다. (병합 뒤 손 미리 보기에서 모듈이 안 뜨면 새 권한 작업으로 고친다 — Builder 일 아님, 보고서 (e)에 한계로 적음.)
3. 명령 글은 모듈 상수 `PS = {이름: 틀}`에서만 `.format(**값)`으로 만든다. 틀에 넣는 값은 모두 먼저 검증한다: `vm_name`·`checkpoint` = `^[A-Za-z0-9 ._-]{1,64}$`, 디스크 경로 = `^[A-Za-z]:\\[A-Za-z0-9 ._()~\\-]{1,200}$`이고 `admin_dir\disks` 아래 두 파일 중 하나(사용자 디스크 경로는 어떤 틀에도 들어가지 않음), 문 주소 = 점 네 개 IPv4이고 `ipaddress`로 사설(10/8·172.16/12·192.168/16) 안, 포트·가중치 = 정수. 문자열 값은 PowerShell 작은따옴표 안에 넣는다(검증이 따옴표를 막음). 읽기 틀은 enum 값을 `[string]`으로 바꿔 내고 `ConvertTo-Json -Compress -Depth 4`로 끝나며, 파이썬은 `json.loads`로만 읽는다. 하나뿐인 결과도 배열로 받게 `@(...)`로 감싼다.
4. 틀에 쓰는 cmdlet은 이것뿐: `Get-VM`, `Get-VMHost`, `Get-VMSnapshot`, `Get-VMHardDiskDrive`, `Get-VMNetworkAdapter`, `Get-VMNetworkAdapterExtendedAcl`, `Get-CimInstance`, `Get-NetIPAddress`, `Get-NetFirewallRule`, `Get-NetFirewallInterfaceFilter`, `Restore-VMCheckpoint`, `Remove-VMNetworkAdapterExtendedAcl`, `Add-VMNetworkAdapterExtendedAcl`, `Add-VMHardDiskDrive`, `Remove-VMHardDiskDrive`, `Start-VM`, `Stop-VM`, `Select-Object`, `Where-Object`, `ForEach-Object`, `ConvertTo-Json`. `Stop-VM`은 `stop` 틀 하나에만(`-TurnOff -Force`) 있고, 그 틀을 부르는 곳은 시간 초과·start 뒤 실패·죽은 실행 정리 셋뿐(G6). 틀 이름은 11개: state·gateway·firewall·restore·acl_reset·acl_read·attach·start·stop·detach·disks(붙은 디스크 다시 읽기 — 14단계·0-1·ATTACH 실패 뒤).
5. 함수 `up(repo_root, admin_dir, cfg, ucfg, job_id, ps=None, now=_utc_now, sleep=time.sleep, is_admin=_is_admin) -> dict`(`ps`가 None이면 `run_ps`에 `child_env(admin_dir)`를 묶은 것, `_utc_now`는 이 모듈의 UTC `datetime`을 돌려주는 함수 — `common.utc_now`(글자)가 아님) — 시험은 가짜 `ps`·시계·잠·임시 `admin_dir`를 넘긴다. `job_id`는 `JOB_ID_RE`로 먼저 검증.

### F. 관리자 쪽과 사용자 쪽 나누기 (G2)

- 관리자 폴더 AdminDir(기본 `C:\Program Files\InvestmentV2-GeminiRoom`) 안은 저장소 모양 그대로 둔다: `AdminDir\manage-us-stock-strategy\scripts\{gemini_room_up.py, gemini_room_common.py}`, `AdminDir\manage-us-stock-strategy\assets\{gemini-room-config.json, gemini-room-up-config.json}`, `AdminDir\hashes.json`, `AdminDir\disks\{in.vhdx, out.vhdx}`, `AdminDir\records\<job_id>\`, `AdminDir\tmp\`. (그래서 `gemini_room_common.py`의 `REPO_ROOT = SCRIPT_DIR.parents[1]`·`CONFIG_PATH`가 AdminDir 안을 가리킨다. 그래도 기본값에 기대는 호출은 0 — 설정은 D절 인자로만.)
- 관리자 작업은 사용자가 쓸 수 있는 곳(저장소·workspace·`C:\gemini-room`)에 아무것도 쓰지 않고, 그곳의 VHDX를 붙이지 않는다.
- 사용자 쪽에서 읽는 것은 두 가지뿐: `<repo>\<record_root>\<job>\pack.json`(`pack_json_max_bytes` 이하, 쓰는 칸만, 칸마다 형식 검증)과 사용자 in.vhdx의 데이터 자리 바이트(`common.read_payload`). `--job auto`가 job을 고를 때 `<record_root>` 아래 폴더 이름과 pack.json을 읽는 것도 이 범위다.
- stage 단계(10단계 ACL 대조 뒤, 11단계 붙이기 앞): 4단계에서 읽어 둔 바이트의 sha256 = pack `in_payload_sha256`일 때만 그 같은 바이트를 `common.write_payload`로 `AdminDir\disks\in.vhdx`에 쓰고 다시 읽어 sha256 재확인, `common.zero_payload`로 `AdminDir\disks\out.vhdx`를 0으로(다시 읽어 확인). 실패 → `ABORT:STAGE`(방 안 켬).
- 4단계는 사용자 in 디스크 해시만 본다. `IN_DISK_CHANGED` 기록에는 코드만 쓰고 계산한 해시·읽은 글을 적지 않는다. pack.json 오류도 칸 이름만. 관리자 디스크 두 개는 4단계에서 `common.vhdx_payload_range`로 확인(실패 `DISK:<코드>`).
- 기록(up.json, up-abort-*.json)은 `AdminDir\records\<job_id>\`에만 쓴다. `ALREADY_RUN`도 여기서 본다. 바꾸는 단계 직전에 up.json을 outcome `RUNNING`(ended_utc 없음)으로 먼저 만들고(배타적 만들기, 이미 있으면 `ALREADY_RUN`) 끝에 고쳐 쓴다.
- 5·8-1·11·14단계의 디스크 경로는 `AdminDir\disks`의 두 파일.
- 꺼내기: `gemini_room_unpack.py --job <id> --disk-dir "<AdminDir>\disks"`를 보통 권한이 부른다(이 모듈은 부르지 않음).

### B. 순서와 멈춤 코드

실행 순서: 0(해시) → 1(`NOT_ADMIN`) → 0-1(죽은 실행 정리) → 0-2(job 고르기) → 2~7(확인) → 8~15(바꾸기). `HASH`·`NOT_ADMIN`은 job이 정해지기 전이라 기록 파일 없이 끝 줄과 종료 코드 2만 낸다. 0-1의 `STOP_FAILED`는 그 죽은 기록의 outcome으로 닫는다.

0. 시작 검사(D절): 해시·python 자리·인자. 실패 → `ABORT:HASH`(틀 0번).
0-1. 죽은 실행 정리(1단계 `NOT_ADMIN` 확인 바로 뒤, `--job auto`의 job 고르기보다 앞, G6): `AdminDir\records`에 ended_utc 없는 up.json이 있고 그 started_utc가 `max_minutes + stale_extra_minutes`분보다 오래됐으면, 방이 Off가 아니면 `stop` → Off 확인(최대 2분), 그 뒤 `detach` 틀 + 다시 읽기로 관리자 디스크 두 개가 떨어졌는지 확인하고 그 기록을 outcome `STALE_STOPPED`로 닫는다(그 회차는 거기서 끝, 종료 코드 2). Off 확인이 안 되면 떼지 않고 `ABORT:STOP_FAILED`.
0-2. `--job auto`: `<record_root>` 아래에서 pack.json이 있고 dry_run이 아니며 `AdminDir\records\<job>`에 up.json·up-abort가 없고 `pack_max_age_minutes` 안인 job 중 가장 새 것 1개. 없으면(죽은 기록도 없을 때) 바꾸는 틀 0번, 끝 줄 `outcome=NO_JOB`, 종료 코드 0, 기록 파일 없음.

확인 단계(순서대로, 하나라도 걸리면 `ABORT:<코드>`, 바꾸는 틀 0번):
1. `NOT_ADMIN` — `is_admin()` 거짓(기본: `ctypes.windll.shell32.IsUserAnAdmin()`, 예외면 거짓).
2. `NOT_PACKED`(pack.json 없음·dry_run·크기 초과·형식 틀림), `ALREADY_RUN`, `PACK_STALE`(`created_utc`가 `pack_max_age_minutes` 넘음 또는 미래).
3. `TIME_WINDOW` — KST = UTC+9 고정(zoneinfo 쓰지 않음). 지금 KST 시각이 `windows_kst` 한 구간 안이고, 지금 + `max_minutes` + `window_margin_minutes`(15)분이 같은 구간 끝 이하일 때만 통과.
4. `IN_DISK_CHANGED`(사용자 in 디스크 데이터 자리 sha256 ≠ pack `in_payload_sha256`), 관리자 디스크 두 개 `vhdx_payload_range` 확인 — VHDX 오류는 `DISK:<이유 코드>`.
5. 읽기 틀 `state`: 방 `State`가 `Off`가 아님 → `VM_NOT_OFF`(같은 이름 방이 1개가 아니면 `VM_COUNT`). `EnableEnhancedSessionMode`가 False가 아님 → `ENHANCED_SESSION_ON`. `checkpoint` 이름 지점이 정확히 1개가 아님 → `NO_CHECKPOINT`. 붙은 디스크가 'SCSI 0/0 하나 + 관리자 in·out 경로 없음 + 전체 1개'가 아님 → `DISK_ATTACHED`. `FreePhysicalMemory`(KB) ÷ 1024 < `min_free_mb` → `LOW_MEMORY`. 어댑터가 1개가 아니거나 `SwitchName` ≠ `switch_name` → `NET_ADAPTER`. 최대 메모리 > `vm_max_memory_mb` → `VM_MEMORY`. 자동 지점 켜짐 → `AUTO_CHECKPOINT`. `AutomaticStartAction`([string])이 `Nothing`이 아님 → `AUTO_START`.
6. 읽기 틀 `gateway`: `Get-NetIPAddress -InterfaceAlias <switch_alias> -AddressFamily IPv4` IPv4가 정확히 1개이고 사설 대역 → 아니면 `GATEWAY`.
7. 읽기 틀 `firewall`: `firewall_rules` 이름마다 DisplayName 일치 정확히 1개, Enabled True, Action Block, Direction Inbound, 인터페이스 필터 alias = `switch_alias` → 아니면 `FIREWALL`.

바꾸는 단계(들어가기 직전 up.json RUNNING):
8. `restore`: `Restore-VMCheckpoint -VMName '<vm>' -Name '<cp>' -Confirm:$false`. rc ≠ 0 → `ABORT:RESTORE`.
8-1. `state` 다시: 5단계의 방 확인(Off·어댑터·스위치·최대 메모리·자동 지점·AutomaticStartAction·붙은 디스크)을 다시 하고 어긋나면 `ABORT:AFTER_RESTORE`.
9. `acl_reset`: 가중치가 `acl_allow`의 두 가중치인 줄만 지운 뒤 `Add-VMNetworkAdapterExtendedAcl -VMName '<vm>' -Action Allow -Direction Outbound -RemoteIPAddress '<gw>' -RemotePort <p> -Protocol UDP -Weight <w>` 2번(dns·dhcp). rc ≠ 0 → `ABORT:ACL_SET`.
10. `acl_read`: 다시 읽어 **정확히 8줄**이고, (Direction, Action, LocalIPAddress, RemoteIPAddress, LocalPort, RemotePort, Protocol, Weight, Stateful) 집합이 기대 집합과 같음. 주소는 `ipaddress`로 정규화(`/32`·`/128` 없는 값과 같게), 포트는 문자열 그대로(`"53"`·`"ANY"`), Local 칸은 `ANY`, Stateful False. 다르면 `ABORT:NET_MISMATCH`(읽은 표를 up.json에).
10-1. `stage`(F절). 실패 → `ABORT:STAGE`.
11. `attach`: 관리자 in·out 디스크를 붙임(`Add-VMHardDiskDrive -VMName '<vm>' -ControllerType SCSI -Path '<AdminDir\disks\…>'`). 실패 → 붙은 것 떼고 `ABORT:ATTACH`(방은 아직 안 켬).
12. `start`: `Start-VM -Name '<vm>'`. 실패 → 아래 '켠 뒤 실패' 규칙, outcome `ABORT:START`.
13. 기다림: `poll_seconds`마다 `state`(State만). `Off`면 `DONE`. state 읽기 실패는 '아직 켜짐'으로 세고 계속 기다린다. Start-VM 성공 시각부터 `max_minutes`+5분을 넘으면 `stop` → Off 확인(최대 2분) → `TIMEOUT`.
14. `detach`: 관리자 in·out 디스크를 뗌 뒤 다시 읽어 두 경로가 없음을 확인. 아니면 `DETACH_FAILED`.
15. 여기서 끝. 꺼내기·검사는 보통 권한이 따로(F절 마지막 줄).

켠 뒤 실패 규칙(12단계부터, G6): 떼기 전에 `state`를 읽어 Off가 아니면 `stop` → Off 확인(최대 2분). Off가 확인되지 않으면 **떼지 않고** `ABORT:STOP_FAILED`(켜진 방에서 디스크를 떼지 않음 — 방 안 시동 줄은 입력 디스크가 없으면 끄지 않고 그냥 끝난다, 설계 4절 groom-boot 3행). Off면 14단계 떼기.

기록 칸: `schema` "gemini-room-up-1", `job_id`, `run_id`(pack 것), `started_utc`, `ended_utc`, `outcome`(RUNNING·DONE·TIMEOUT·STALE_STOPPED·DETACH_FAILED·ABORT:<코드>·NO_JOB은 기록 없음), `steps`[{name, rc, ok, seconds}], `gateway`, `acl_after`(10단계 표), `free_mb_before`. PowerShell 출력은 그대로 넣지 않는다(정해진 칸만). 확인 단계에서 멈추면 `AdminDir\records\<job>\up-abort-<UTC 시각>.json`. 끝 줄 `gemini-room-up job=<id> outcome=<…>`, DONE·NO_JOB이 아니면 종료 코드 2.

### C. 미리 보기 `--preflight`

`--preflight`는 0·1·3·4(관리자 디스크만, pack이 있으면 사용자 디스크도)·5·6·7단계와 지금 ACL 읽기를 하되, 걸려도 멈추지 않고 단계마다 `<코드> ok|fail` 한 줄씩과 `free_mb`를 모두 출력한다(`HASH`·`NOT_ADMIN`만 즉시 끝). 바꾸는 틀 0번, 기록 0개. 지금 ACL의 Allow 줄 문 주소가 6단계 문 주소와 다르면 `GATEWAY_STALE`(재부팅 뒤 — 정상, 실행 때 다시 넣음)로 표시. `free_mb`를 출력(H3 실측용).

### D. 실행 방식 (시작 검사, G3·G4)

- 모듈 맨 위에서 자기 폴더를 `sys.path.append`(insert 아님)로 더한다.
- `--config`·`--up-config`·`--hashes`·`--repo`·`--admin-dir`는 **필수**. 작업 동작은 AdminDir 사본을 가리킨다. 해시 대조는 각 파일을 한 번 읽은 바이트의 sha256으로 하고, 설정은 그 같은 바이트를 `json.loads` → `common.validate_config`(띄우기 설정은 이 모듈의 검증)로 푼다(다시 열지 않음). `hashes.json`에 없는 파일·다른 해시 → `ABORT:HASH`. 자기 파일(`__file__`)과 import한 `gemini_room_common` 파일도 표와 대조.
- `hashes.json`에는 python 폴더도 적는다. 시작 때 `os.path.normcase(os.path.dirname(sys.executable))`가 그 값과 같고 파일 이름이 `python.exe`·`pythonw.exe` 중 하나인지 본다(다르면 `ABORT:HASH`).
- `--admin-dir`는 `check_admin_root(path, roots=ADMIN_ROOTS)`(기본 뿌리 `C:\Program Files\`·`C:\ProgramData\`)로 검사하고, `--repo`는 절대 경로. 시험은 `up()`·`main()`에 임시 뿌리를 넘기고, 뿌리 거부는 순수 함수 시험으로 따로 본다.
- CLI: `--job <id>`·`--job auto`·`--preflight [--job <id>]`.

### E. 설치·등록 스크립트 `register_gemini_room_task.ps1` (G3·G5)

- 사장이 관리자 PowerShell에서 '설치 한 줄'로 실행한다(병합·P1·P2 뒤, 코드가 바뀔 때마다 1번). 한 줄은 스크립트를 바이트로 한 번 읽어 해시를 대조한 뒤 그 바이트를 실행한다. 그래서 스크립트 안에서 `$PSScriptRoot`·`$PSCommandPath`·`$MyInvocation`을 쓰지 않는다. 한 줄 모양(보고서 (d)에 적음): `$p='<RepoRoot>\manage-us-stock-strategy\scripts\register_gemini_room_task.ps1'; $b=[IO.File]::ReadAllBytes($p); $h=-join ([Security.Cryptography.SHA256]::Create().ComputeHash($b) | ForEach-Object { $_.ToString('x2') }); if ($h -ne '<sha256>') { throw 'REGISTER_HASH' }; & ([scriptblock]::Create([Text.Encoding]::ASCII.GetString($b))) -RepoRoot '<RepoRoot>' -PythonExe 'C:\Python315\pythonw.exe' -ExpectedSha256 '<표>'`.
- 인자: `-RepoRoot`, `-PythonExe`(기본 없음, 필수), `-AdminDir`(기본 `C:\Program Files\InvestmentV2-GeminiRoom`, `C:\Program Files\` 또는 `C:\ProgramData\` 아래만), `-ExpectedSha256 '이름=hex;이름=hex;…'`(파일 4개: gemini_room_up.py, gemini_room_common.py, 설정 2개), `-Unregister`.
- 순서: 관리자 아니면 멈춤 → python 검사: `-PythonExe` 경로가 `C:\Users\`·`WindowsApps`·`E:\` 아래면 멈춤, 그 폴더나 상위에 `pyvenv.cfg`·`*._pth`가 있으면 멈춤, 설치 폴더 전체(하위 폴더·파일 모두, 재귀)에서 소유자가 Administrators·SYSTEM·TrustedInstaller 밖인 항목 또는 그 셋 밖 계정에 Write·AppendData·CreateFiles·CreateDirectories·Delete·DeleteSubdirectoriesAndFiles·ChangePermissions·TakeOwnership·Modify·FullControl이 있는 항목이 하나라도 있으면 멈춤 → AdminDir 검사: 이미 있고 소유자가 Administrators·SYSTEM이 아니면 멈춤(사용자가 미리 만든 폴더를 이어 쓰지 않음), 없으면 만든 뒤 소유자 Administrators, 상속 끊음, SYSTEM·Administrators 전체, Users 읽기·실행만으로 두고 다시 읽어 확인 → 파일 4개를 저장소 모양대로 복사 → 사본 sha256을 `-ExpectedSha256` 값과도, 저장소 원본과도 대조(둘 다), 다르면 멈춤 → `AdminDir\disks`에 두 파일이 없을 때만 `New-VHD -Fixed`로 만든다(크기 33554432·50331648 = 설정 `in_bytes`·`out_bytes`, 사용자 디스크를 복사하지 않음; Hyper-V가 붙일 때 더하는 가상 PC 계정 권한 S-1-5-83-…만 예외) → `hashes.json`(파일 4개 해시 + python 폴더)을 씀 → `Register-ScheduledTask`(이름 `InvestmentV2-GeminiRoomUp`, `New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\SYSTEM' -LogonType ServiceAccount -RunLevel Highest`, 비밀번호 인자 없음, 트리거 = `windows_kst` 각 구간 시작 매일, 동작 = 전체 경로 글자만(%변수% 없음, 빈칸 있는 경로는 큰따옴표) `"<PythonExe>" -I -S "<AdminDir>\manage-us-stock-strategy\scripts\gemini_room_up.py" --job auto --repo "<RepoRoot>" --admin-dir "<AdminDir>" --hashes "<AdminDir>\hashes.json" --config "…" --up-config "…"`, `-ExecutionTimeLimit` = (설정 `max_minutes` + 띄우기 설정 `stale_extra_minutes`)분(두 설정 파일 사본에서 읽음), 이미 돌고 있으면 새로 시작 안 함) → 등록된 작업을 다시 읽어 주체(SID `S-1-5-18`)·권한·동작이 같은지 출력. 소유자·권한 검사는 이름 글자가 아니라 SID(`S-1-5-32-544` Administrators, `S-1-5-18` SYSTEM, TrustedInstaller SID)로 한다.
- 기존 작업이 있으면 같은 이름으로 바꿔 씀. `-Unregister`는 예약 작업만 지운다. AdminDir 지우기는 사장 손(기록·디스크를 남김) — 스크립트에 AdminDir 전체를 지우는 `Remove-Item` 없음.
- 사장 손 미리 보기 줄(보고서 (d)): `C:\Python315\python.exe -I -S "<AdminDir>\manage-us-stock-strategy\scripts\gemini_room_up.py" --preflight --repo "<RepoRoot>" --admin-dir "<AdminDir>" --hashes "<AdminDir>\hashes.json" --config "…" --up-config "…"`(저장소 파일을 관리자 창에서 돌리지 않는다).

## 시험 `test_gemini_room_up.py` (가짜 ps·시계·잠·임시 폴더·groom-io 시험 도우미 `make_fixed_vhdx` 재사용)

가짜 ps는 (이름, 글)을 기록하고 이름별 답(JSON 글·rc)을 돌려준다. 답 모양은 '먼저 읽을 것'의 실제 응답 본.
- 정상: 틀 이름 순서가 정확히 state → gateway → firewall → restore → state → acl_reset → acl_read → attach → start → state(…Off) → detach → disks, stage는 attach 앞, unpack·gate를 부르지 않음, up.json이 admin_dir 안에만 생기고 RUNNING → DONE.
- 확인 단계 멈춤 코드마다 1건(`NOT_ADMIN`·`NOT_PACKED`(없음·dry_run·크기 초과)·`ALREADY_RUN`·`PACK_STALE`·`TIME_WINDOW`(구간 밖·끝 가까움 둘)·`IN_DISK_CHANGED`·`DISK:<코드>`·`VM_NOT_OFF`·`VM_COUNT`·`ENHANCED_SESSION_ON`·`NO_CHECKPOINT`·`DISK_ATTACHED`(SCSI 0/0 밖 디스크 하나 더)·`LOW_MEMORY`·`NET_ADAPTER`·`VM_MEMORY`·`AUTO_CHECKPOINT`·`AUTO_START`('StartIfRunning')·`GATEWAY`(2개·공인 주소·값 없음)·`FIREWALL`(꺼짐·없음·다른 인터페이스)·`PS_OUTPUT`(cp949 바이트)): 각각 restore·acl_reset·attach·start·stop·detach 틀이 **한 번도 불리지 않음**.
- `AFTER_RESTORE`(되돌린 뒤 어댑터 2개) → attach 없음. `NET_MISMATCH`: 7줄·9줄·Deny 가중치 다름·Allow 주소 다름·Protocol 다름 각각 → start 없음. ACL 줄 순서가 섞이고 포트가 문자열이어도 정상 통과.
- `STAGE`: 관리자 in 디스크 쓰기 실패(깨진 VHDX)·쓴 뒤 다시 읽은 해시가 다름·out 디스크 0 확인 실패 각각 → attach 0번. 4단계 뒤 사용자 디스크를 바꿔도 관리자 in 디스크에는 4단계 바이트가 들어간다(사용자 디스크 읽기 1번).
- `ABORT:ATTACH` → detach 불림·start 0번. Start-VM rc≠0인데 다음 state가 Running → stop 1번 → Off → detach. stop 뒤에도 Running → detach 0번·`ABORT:STOP_FAILED`.
- `TIMEOUT`: 시계를 넘기면 stop 1번 → detach. 기다림 중 state 읽기 실패가 섞여도 계속 기다림.
- 죽은 실행: 죽은 기록 + Running → stop·detach·`STALE_STOPPED`. 죽은 기록 + Off·디스크 붙음 → stop 0번·detach·`STALE_STOPPED`. 죽은 기록 없는 Running → `VM_NOT_OFF`·stop 0번.
- `--job auto`: 죽은 기록도 고를 job도 없음 → `NO_JOB`·틀 0번·기록 없음, 오래된 pack만 있음 → `NO_JOB`, 둘 중 새 것 선택.
- `DETACH_FAILED`(뗀 뒤 다시 읽으니 남음).
- 관리자·사용자 나누기(G2): 사용자 디스크 경로가 어떤 틀 글에도 한 번도 안 들어감, 기록이 admin_dir 밖에 안 생김(임시 repo 폴더의 파일 목록이 실행 전후 같음), `IN_DISK_CHANGED` 기록에 64자 16진 글이 없음.
- 시작 검사(G3·G4): `--hashes` 다름·표에 없는 파일·python 폴더 다름 → `ABORT:HASH`·틀 0번. `--config`·`--up-config`·`--hashes` 중 하나라도 없으면 실행 거부. 부모 환경에 `COR_ENABLE_PROFILING=1`·`COR_PROFILER_PATH`·사용자 폴더 `PSModulePath`를 넣어도 `subprocess.run`을 가짜로 바꿔 받은 `env`에 없음, `env` 키 집합이 A-2 표와 같음.
- `--disk-dir`(꺼내기 인자): `gemini_room_unpack`의 `unpack`을 가짜로 바꿔 `main(['--job', 'j1', '--disk-dir', d])`가 `disk_dir=d`를 넘기는지, 상대 경로면 종료 코드 2인지만(이 시험 파일 안에서; `test_gemini_room_io.py`는 고치지 않음).
- 틀 값 검증: `vm_name`에 따옴표·세미콜론·`$` → 설정 검증에서 거부, 문 주소 `192.168.160.1;x` 거부.
- KST 고정: UTC 01:30 = KST 10:30 경계(구간 시작 포함), 끝 = 구간 끝 − (max_minutes+15)분까지 통과.
- `--preflight`: 바꾸는 틀 0번·기록 0개, `GATEWAY_STALE` 표시, 구간 밖(`TIME_WINDOW` fail)이어도 `free_mb` 줄이 나옴.
- 소스 계약: `import subprocess` 1줄 + `subprocess.run` 호출이 `run_ps` 안 1곳, `tarfile`·`gemini_room_unpack`·`gemini_room_gate` import 없음, `PS` 틀 글 속 cmdlet 이름(정규식 `(?<![A-Za-z])[A-Z][A-Za-z]+-[A-Z][A-Za-z]+`)이 A-4 목록의 부분 집합, 금지 낱말 없음(`Set-VMHost`, `Set-VM `, `Checkpoint-VM`, `Remove-VM `, `Remove-VMSnapshot`, `New-`, `Set-NetFirewall`, `Remove-NetFirewall`, `Disable-NetFirewall`, `Mount-VHD`, `Copy-VMFile`, `Enable-`, `Invoke-Expression`, `iex `), `Stop-VM`이 틀 한 곳에만, ASCII·줄 120자, `gemini_worker` 낱말 없음.
- 등록 스크립트 글 확인(실행하지 않음): `-RunLevel Highest`·`ServiceAccount`·`NT AUTHORITY\SYSTEM` 각 1번(주체를 만드는 줄에만; 소유자·권한 검사와 등록 뒤 대조는 SID `S-1-5-32-544`·`S-1-5-18`·TrustedInstaller SID와 변수로), `-LogonType Interactive`·`-Password`·`S4U` 없음, `$PSScriptRoot`·`$PSCommandPath`·`$MyInvocation` 없음, python 폴더 재귀 검사·소유자 검사·`pyvenv.cfg`/`_pth` 검사·AdminDir 소유자 검사가 `Register-ScheduledTask`보다 앞, `-ExpectedSha256` 대조가 복사 뒤·등록 앞, AdminDir 전체를 지우는 `Remove-Item` 없음, `Invoke-Expression`·`iex `·`DownloadString`·`Start-Process` 없음, ASCII.
- 실제 powershell·Hyper-V·`C:\gemini-room`·`C:\Program Files`·실제 기록 폴더를 쓰지 않는다. 시험 표식에 권한 표지 글자·`vault`·`fake-` 금지.
- 1회차 Judge가 더하라고 한 세 시험(groom-up2에서 필수): ① `ABORT:INTERNAL` — 확인 단계의 뜻밖 예외(예: `read_payload`가 RuntimeError) → up-abort 기록 outcome `ABORT:INTERNAL`·바꾸는 틀 0·up.json 없음; start에서 예외 + 방 Running→Off → stop·상태 확인·detach·디스크 확인; 계속 Running → detach 0·`ABORT:STOP_FAILED`; attach에서 예외 → detach·디스크 확인, start 0. ② PowerShell 5.1이 감싼 꼴 `{"value": [...], "Count": n}`은 목록으로 읽고, 다른 dict 모양은 `ABORT:PS_OUTPUT`. ③ 관리자 디스크 경로가 틀 값 정규식에 안 맞으면 `ABORT:DISK:PATH`·틀 0번.

## 지켜야 할 것

1. 허용 파일 밖은 손대지 않는다. groom-io 파일·설정 수정 0(예외: `gemini_room_unpack.py` `--disk-dir` 인자 1개).
2. Builder는 powershell·Hyper-V·agy를 실행하지 않는다. 등록 스크립트도 실행하지 않는다(글 시험만).
3. 키·비밀을 읽지 않는다. 주문·키움·일지·원장·예약·정책·상태와 무관. auto_core.py 실행 금지. git은 status·diff·log만. `python -c` 쓰지 않음. `tools/`·`authority-paths.txt`를 고치지 않는다(P1은 따로).
4. 시험 명령(그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room_up.py"`, `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room_io.py"`, `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"`. 전체 시험은 돌리지 않는다.
5. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유).

## 보고 docs/claude/groom-up-report.md

- (a) 함수·틀 이름·멈춤 코드 목록(파일:행) · (b) 시험 이름과 단언 요약 · (c) 세 시험 명령 결과 마지막 3줄씩(직접 돌린 출력 그대로), `git status --short`, `git diff --stat`
- (d) 병합 뒤 순서(이 작업 밖): P1 권한 경로 6줄(수동 경로) → P2 방 정비(AutomaticStartAction Nothing, lxd 빼기, NOPASSWD 확인, clean-room-v1 다시) → 사장실이 (a) `git status --porcelain -- <5개>`가 비었고 (b) 5개의 마지막 커밋이 병합 커밋 이하임을 읽기로 확인한 뒤 (c) 작업 트리 파일 sha256(CRLF 그대로)을 적어 설치 한 줄(E절 모양)을 줌 → 사장 관리자 창 설치 한 줄 → 손 미리 보기 줄(E절) → H2(보통 창에서 작업 시작·끄기가 막히는지) → H3(5개 시간대 free_mb) → V5(재부팅 뒤 빈 작업) → H1(room-io·host-status) → 사전 등록 → 켜기 카드.
- (e) 남는 한계: 실제 Hyper-V 응답 모양은 가짜로만 시험(첫 손 미리 보기·V5가 첫 실측, 실제 응답 본에 없던 `AutomaticStartAction` 칸은 가짜 답에 더한 값) · 시스템 계정에서 cmdlet 동작·Program Files 아래 VHDX 붙이기는 V5가 첫 확인 · 고정 환경 표로 모듈이 안 뜨면 더한 변수 · 사장 계정 프로그램은 시간대 안에 pack을 만들어 방에서 코드를 돌릴 수 있음(교차 검토 6절, 알고 받는 위험).
- (f) `## 연결표` 절(필수, groom-up FAIL 원인): 아래 '연결표'의 5줄을 같은 6칸으로 옮기고, **②③⑤ 칸마다 파일:줄 또는 `끊김(빠진 것 · 메울 변경 · 승인 경로)`** 꼴로만 적는다. 새 코드는 실제 줄 번호(예: `gemini_room_up.py:<줄>`), 있던 문서는 아래 표에 적힌 줄을 쓴다. 적기 전에 그 줄을 직접 열어 칸 내용과 맞는지 본다. '이 작업', 'N단계', '위 줄과 같음'처럼 줄 없는 말만 있는 칸은 두지 않는다. 한 칸에 둘이면 `;`로 잇는다. 연결표 줄 번호는 코드·시험을 다 끝낸 뒤 마지막에 적고, 그 뒤 코드를 한 줄이라도 고치면(재시도 회차 포함) 표의 줄을 모두 다시 열어 맞춘다.
- 수량·금액·키 값·사용자 이름·실제 경로의 사용자 부분, 권한 표지 문자열을 적지 않는다('권한 표지 4종 줄 변경 없음').

## 연결표

새 산출 = 관리자 기록(AdminDir\records의 up.json·up-abort)과 관리자 예약 작업 1개(설치는 병합 뒤 사장 손). 아래 표의 `[새 줄]`은 새 코드라 줄 번호를 미리 쓸 수 없다 → Builder가 보고서 (f) 표에 실제 파일:줄로 바꿔 적는다(Judge G9는 diff 기준으로 그 줄을 연다, 선례 `docs/claude/dev-runs/groom-io.md:87`). 있던 파일의 줄은 2026-12-14 21시대 KST에 열어 확인했다.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 관리자 기록 up.json·up-abort | `gemini_room_up.py:[새 줄 — 기록 쓰기 함수]`; `register_gemini_room_task.ps1:[새 줄 — 트리거 등록]`(`windows_kst` 구간 시작) | 끊김(기록을 읽는 점검 없음 · 메울 변경: room-io `docs/claude/groom-up-xreview-2026-12-14.md:212` H1 · 승인 경로: 큐 한도 카드·병합, 켜기 전 조건) | DONE이면 꺼내기·검사 | 끊김(host-status 줄 없음 · 메울 변경: host-status 한 줄 `docs/claude/groom-up-xreview-2026-12-14.md:212` H1 · 승인 경로: 같은 카드); `gemini_room_up.py:[새 줄 — 끝 줄 출력]` | 끊김(메울 변경: room-io + host-status 한 줄 · 승인: 큐 한도 카드·병합, 켜기 전 조건) |
| 사용자 in.vhdx·pack.json | `manage-us-stock-strategy/scripts/gemini_room_pack.py:189`(`_pack`, groom-io) — H1 전에는 사장 손 넣기 1줄 | `gemini_room_up.py:[새 줄 — pack 읽기·해시 대조]`; `gemini_room_up.py:[새 줄 — stage 쓰기·다시 해시]` | 해시가 다르면 안 켬 | 끊김(host-status 줄 없음 · 메울 변경: H1 `docs/claude/groom-up-xreview-2026-12-14.md:212` · 승인 경로: 큐 한도 카드·병합); `gemini_room_up.py:[새 줄 — 멈춤 기록]` | 끊김(같은 변경) |
| python 설치 폴더 권한 | 사장 관리자 설치 — 읽기 기록 `docs/claude/groom-up-xreview-2026-12-14.md:30; :33`(① 절 제목과 `C:\Python315` 소유자 Administrators 읽기) | `register_gemini_room_task.ps1:[새 줄 — python 폴더 검사]`; `gemini_room_up.py:[새 줄 — 시작 검사 실행 파일 경로]` | 쓰기 가능하면 등록 안 함(실행 때는 경로·이름이 다르면 `ABORT:HASH`) | `register_gemini_room_task.ps1:[새 줄 — 검사 실패 출력]`(설치 때, 사장 관리자 창); 끊김(실행 때 `ABORT:HASH`는 작업 마지막 결과 코드 2뿐 · 메울 변경: H1 host-status가 작업 마지막 결과도 읽음 · 승인 경로: 큐 한도 카드·병합) | 설치 때 연결 · 실행 때 끊김 |
| 방 자동 켜짐·지점·ACL·방화벽 | 사장 정비 — `docs/claude/gemini-room-impl-design-2026-12-14.md:123`(4-1절 지점·향상된 세션 실측); `docs/claude/gemini-workroom-measure-2026-12-14.md:82`(10절 ACL·방화벽 실측); `docs/claude/groom-up-xreview-2026-12-14.md:208`(P2) | `gemini_room_up.py:[새 줄 — 방 상태 확인]`; `gemini_room_up.py:[새 줄 — ACL 8줄 대조]`; `gemini_room_up.py:[새 줄 — 되돌린 뒤 재확인]` | 다르면 안 켬 | 끊김(host-status 줄 없음 · 메울 변경: H1 `docs/claude/groom-up-xreview-2026-12-14.md:212` · 승인 경로: 큐 한도 카드·병합) | 끊김(H1과 같음) |
| 시간대 `windows_kst` | `gemini-room-up-config.json:[새 줄 — windows_kst]`(근거 `docs/claude/gemini-room-impl-design-2026-12-14.md:39`); `register_gemini_room_task.ps1:[새 줄 — 트리거]` | `gemini_room_up.py:[새 줄 — 시간대 확인]` | 밖이면 켜지 않음 | 끊김(host-status 줄 없음 · 메울 변경: H1 `docs/claude/groom-up-xreview-2026-12-14.md:212` · 승인 경로: 큐 한도 카드·병합) | 끊김(H1과 같음; 예약 표가 바뀌면 손으로 맞춤) |

## Judge 확인 항목

1. diff가 새 파일 5개 + `gemini_room_unpack.py`의 `--disk-dir` 인자(import 1줄·argparse 1줄·절대 경로 확인·`unpack` 전달)뿐.
2. 확인 단계에서 멈추면 바꾸는 틀(restore·acl_reset·attach·start·stop·detach)이 하나도 불리지 않음(시험으로 확인).
3. `acl_read` 대조가 정확히 8줄·9칸 집합 비교이고, 다르면 start 없음.
4. 틀 값 검증(따옴표·세미콜론·`$` 불가), cmdlet 부분 집합, 금지 낱말 없음, `subprocess`가 `run_ps`에만, 자식 환경이 고정 표.
5. stop 틀은 하나, 부르는 곳은 시간 초과·start 뒤 실패·죽은 실행 셋. 켜진 방에서 떼지 않음, 떼기 뒤 다시 확인, 꺼내기·검사를 부르지 않음, 되돌린 뒤 상태 재확인.
6. 관리자·사용자 나누기: 사용자 쪽 쓰기 0·사용자 디스크 붙이기 0, 기록은 admin_dir 안, stage 해시 재확인. 등록 스크립트: python 폴더·AdminDir 검사와 해시 대조가 등록보다 먼저, `NT AUTHORITY\SYSTEM`·`ServiceAccount`·`Highest`, 비밀번호 없음, 동작이 관리자 폴더 사본만 부름, AdminDir 전체 삭제 없음.
7. dev-run 블록 class가 authority다(아니면 class_ok=false).
8. 시험 세 명령 새 실패 0, 지운 시험·skip 0. 보고서 (a)~(f), 표지 문자열·키·사용자 이름 없음. 1회차 Judge가 요구한 세 시험(`ABORT:INTERNAL`에서 켜진 방을 떼지 않음·PS 5.1 감싼 배열·`ABORT:DISK:PATH`)이 있음.
9. **보고서** `## 연결표` 5줄의 ②③⑤ 칸이 모두 파일:줄(연 줄과 내용이 맞음) 또는 `끊김(빠진 것 · 메울 변경 · 승인 경로)` 꼴이고, 보고서 표에 `[새 줄]` 글자가 남지 않음(G9). 이 지시문 표의 `[새 줄 — …]`은 새 코드라 줄을 미리 못 쓴 자리표시이므로 G9는 보고서 표로 판정한다(선례 `docs/claude/dev-runs/groom-io.md:87`).

## 재검토 기록

- [등급 A] 교차 검토(Opus · xhigh, 새 스레드) 조건부 통과 — docs/claude/groom-up-xreview-2026-12-14.md, G1~G7 이 판에 반영(2026-12-14 19시대 KST).
- [등급 A] 조언(Fable · medium, 형식 점검) 1번 — 결론 바뀜 0 · 정정 8(STAGE 시험 모순, 실행 순서·기록 자리, 연결표 python 줄, 임시 admin_dir 검증, 등록 스크립트 '각 1번'과 SID, 틀 이름·환경·시계 서명, --disk-dir 예외 범위, --preflight 멈추지 않음) · 미반영 0. 원문 확인: gemini_room_unpack.py 12~21·197~216행, test_task_window_hidden.py 17~24행(등록 스크립트 고정 목록 — 새 스크립트는 안 걸림). (작업자 약 16만 토큰, 4.3분)
- [등급 A] groom-up2 판(2026-12-14 21시대 KST): groom-up FAIL(Judge 2회차 G9, `workspace/outputs/dev-runs/groom-up/judge-2.parsed.json` min_fixes)을 받아 '이번 판에서 달라진 것'·보고 (f)·연결표·Judge 8~9번만 고침. 구현 요구·시험(1회차 Judge 세 시험만 더함)·지켜야 할 것·설정 값은 groom-up 판(sha256 42c63c9f…)과 같음.
- [등급 A] 조언(Fable · medium, 형식 점검) 1번 — 결론 바뀜 0 · 정정 5(Judge 9번 판정 대상=보고서 표, 세 시험 정의 본문에, 참고 트리 경로 `../groom-up/`, python 줄 :30→:30;:33, 줄 번호는 마지막에) · 미반영 0 · 확인 필요 2(Builder가 작업 트리 밖을 읽을 수 있는지 — 못 읽으면 새로 만듦, ACL·방화벽 출처 → measure:82 더함). 큐 한도: groom-io 1·groom-up 2·groom-up2 3번째(사장 카드 16:32:46 '3건 한도'). (작업자 약 13만 토큰, 1.5분)

```dev-run
{"task_id": "groom-up2", "class": "authority", "builder_model": "opus", "builder_effort": "high", "max_turns": 300, "builder_timeout_min": 120, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_room_up.py", "manage-us-stock-strategy/scripts/register_gemini_room_task.ps1", "manage-us-stock-strategy/scripts/gemini_room_unpack.py", "manage-us-stock-strategy/assets/gemini-room-up-config.json", "manage-us-stock-strategy/tests/test_gemini_room_up.py", "docs/claude/groom-up-report.md"], "target_tests": ["test_gemini_room_up.py", "test_gemini_room_io.py", "test_language_contract.py"], "commit_message": "feat(groom-up): Gemini room launcher for a SYSTEM elevated task - admin-folder hash-pinned copies, admin/user split, fixed child env, fail-closed checks, stop before detach"}
```
