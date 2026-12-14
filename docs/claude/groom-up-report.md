# groom-up2 Builder 보고 — Gemini 작업방 띄우기(gemini_room_up.py)·관리자 예약 작업 등록 스크립트

- 지시문: `docs/claude/groom-up2-builder-prompt.md` (class authority). 같은 작업 트리에서 새로 만듦.
- 참고 결과물 `../groom-up/`은 이 세션에서 읽기가 막혀(작업 트리 밖 경로 권한 거부) 지시문대로 **처음부터 새로 만들었다**(지시문 31행 '읽을 수 없으면 새로 만든다'). 1회차 Judge가 요구한 세 시험(`ABORT:INTERNAL`·PS 5.1 감싼 배열·`ABORT:DISK:PATH`)은 아래 (b)에 들어 있다.
- 실행하지 않은 것: PowerShell·Hyper-V·agy·등록 스크립트(글 시험만), 키움, 정책·상태·일지 쓰기, auto_core, 전체 시험, `python -c`, git 쓰기.

## (a) 함수·틀 이름·멈춤 코드 (파일:행)

`manage-us-stock-strategy/scripts/gemini_room_up.py` (ASCII, 줄 120자 이하 — 시험으로 확인)

| 무엇 | 행 |
|---|---|
| 자기 폴더 `sys.path.append` | 32 |
| 멈춤 코드 목록(확인 단계 `STATE_CODES`, 되돌린 뒤 `AFTER_RESTORE_CODES`) | 68, 70 |
| 틀 머리(`[Console]::OutputEncoding = …UTF8;` + `$ErrorActionPreference = 'Stop'`) | 79 |
| 틀 표 `PS` 11개: state 86 · gateway 97 · firewall 101 · restore 107 · acl_reset 108 · acl_read 116 · attach 124 · start 128 · **stop 129(유일한 `Stop-VM … -TurnOff -Force`)** · detach 130 · disks 134 | 85~138 |
| `Abort`(멈춤 코드 + 칸 이름 detail) | 142 |
| `check_admin_root` · `child_env`(고정 표 17개) · `decode_output` · **`run_ps`(subprocess 유일 호출)** · `build`(틀 값 검증) | 206 · 220 · 244 · 256 · 267 |
| `validate_up_config` · `load_start`(0단계: 인자·python 자리 364행·해시 → `ABORT:HASH`) | 298 · 351 |
| `parse_ps_json` · `as_list`(PS 5.1 `{"value","Count"}` 풀기, 다른 dict → `PS_OUTPUT`) · `rows` | 391 · 403 · 413 |
| `disks_clean`(SCSI 0/0 하나 + 관리자 경로 없음) · `state_checks`(5단계 10개 코드) · `gateway_from` · `firewall_ok` | 420 · 437 · 465 · 474 |
| `acl_rows` · `expected_deny` · `expected_acl` · `acl_matches`(정확히 len(acl_deny)+2=8줄, 9칸 집합) | 503 · 516 · 521 · 529 |
| `read_pack`(`NOT_PACKED` + 칸 이름) · `pack_stale` · `in_time_window`(KST=UTC+9 고정) | 537 · 570 · 575 |
| `admin_disk_paths`(`DISK:PATH`) · `pick_job`(`--job auto`) · `stale_records`(0-1) | 587 · 606 · 629 |
| `_Run.call`·`read` · `vm_state` · **`stop_and_confirm`(stop 틀을 부르는 유일한 곳, 2분 Off 확인)** · `ensure_off` · `detach_and_verify` · `off_then_detach`(켜진 방에서 떼지 않음) | 675·687 · 697 · 710 · 721 · 726 · 743 |
| `write_abort`(up-abort-<UTC>.json, 관리자 폴더만) · `checks`(2~7단계) · `stage`(10-1) · `change`(8~14단계) · `fail_change` · `close_stale` | 768 · 782 · 812 · 835 · 872 · 880 |
| `up` · RUNNING 배타적 만들기 · 끝 기록 | 907 · 957 · 968 |
| `preflight` · `end_line` · `main` · 끝 줄 출력 | 975 · 1065 · 1069 · 1097 |

멈춤·결과 코드: `ABORT:HASH`(354~385, 912, 915) · `NOT_ADMIN`(922) · `DISK:PATH`(592) · `NOT_PACKED`(545~566) · `ALREADY_RUN`(787, 959) · `PACK_STALE`(789) · `TIME_WINDOW`(791) · `IN_DISK_CHANGED`(795) · `DISK:<VHDX 코드>`·`DISK:MISSING`·`DISK:IO`(900~904) · 5단계 10개(`state_checks` 450~461행 표, 800~802에서 첫 실패) · `GATEWAY`(805) · `FIREWALL`(808) · `PS_OUTPUT`(393~447) · `RESTORE`(839) · `AFTER_RESTORE`(842) · `ACL_SET`(847) · `NET_MISMATCH`(851) · `STAGE`(818~829) · `ATTACH`(856) · `START`(860) · `INTERNAL`(952, 967) · `STOP_FAILED`(747, 749, 868, 882~884) · `TIMEOUT`(869) · `DETACH_FAILED`(750, 869, 870, 876, 886) · `DONE`(870) · `STALE_STOPPED`(882) · `NO_JOB`(940).

`manage-us-stock-strategy/scripts/gemini_room_unpack.py` (예외 1곳, CRLF 유지): import 19 · argparse `--disk-dir` 201 · 절대 경로 확인(load_config 앞, 아니면 종료 코드 2) 203 · `unpack(…, disk_dir=args.disk_dir)` 211. 그 밖의 groom-io 파일 수정 0.

`manage-us-stock-strategy/scripts/register_gemini_room_task.ps1` (ASCII): `Stop-Register`(멈춤 출력 + throw — 한 줄 실행이라 `exit`로 창을 닫지 않음) 41 · 관리자 확인 58~62 · `-Unregister`(작업만 지움) 64~ · python 경로 자리·이름 · `pyvenv.cfg`/`*._pth` 상위까지 92~ · python 폴더 전체 재귀(소유자·쓰기 권한 SID, 연결점 멈춤) 100~114 · AdminDir 자리·글자·소유자 128·ACL 만들기·다시 읽기 · 파일 4개 복사 → `-ExpectedSha256`·저장소 원본 둘 다 대조 186~ · 디스크 없을 때만 `New-VHD -Fixed` 204 · hashes.json 209 · 트리거(시간대 시작 매일) 227 · 시간 한도(max_minutes+stale_extra_minutes) 230 · 주체 232 · 등록 233 · 다시 읽기(SID S-1-5-18·권한·동작) 그 뒤.

`manage-us-stock-strategy/assets/gemini-room-up-config.json`: 지시문 값 그대로(시험 `test_real_up_config_values`가 dict 전체 비교).

### 구현에서 정한 것 (지시문이 열어 둔 곳)

- `up()`에 키워드 `roots`(기본 `ADMIN_ROOTS`), `main()`에 시험용 `ps·now·sleep·is_admin·roots·executable`을 더했다(지시문 D절 '시험은 up()·main()에 임시 뿌리를 넘기고').
- job 이름이 `JOB_ID_RE`에 안 맞으면 `ABORT:HASH`(0단계 '인자'), 기록 없음. `DISK:PATH`도 job을 고르기 전이라 기록 없음.
- 읽기 틀 rc≠0: state → `PS_OUTPUT`, gateway → `GATEWAY`, firewall → `FIREWALL`, 8-1 state → `AFTER_RESTORE`, acl_read → `NET_MISMATCH`. 글이 안 풀리거나 JSON이 아니면 모두 `PS_OUTPUT`.
- ATTACH·START·INTERNAL 뒤 떼기 확인이 실패하면 결과는 `DETACH_FAILED`(디스크가 붙은 채 남는 쪽을 앞세움). 켠 뒤 Off가 확인 안 되면 `ABORT:STOP_FAILED`이고 떼지 않는다.
- 기록에 정해진 칸 밖으로 `detail` 하나: `NOT_PACKED`의 칸 이름만(예: `dry_run`, `size`). 해시·읽은 글은 적지 않는다.
- `hashes.json` 모양: `{"schema": "gemini-room-hashes-1", "python_dir": "<소문자 폴더>", "files": {"gemini_room_up.py": hex, "gemini_room_common.py": hex, "gemini-room-config.json": hex, "gemini-room-up-config.json": hex}}` — 등록 스크립트가 쓰고 launcher가 파일 이름으로 대조.
- `--preflight` 줄: `<코드> ok|fail [이유]`, 관리자 디스크 `ADMIN_IN_DISK`·`ADMIN_OUT_DISK`, pack이 없으면 `IN_DISK_CHANGED skip`, `free_mb=<n>`(못 읽으면 `unknown`), 지금 ACL은 `ACL_DENY ok|fail`과 `GATEWAY_STALE yes|no`(yes는 재부팅 뒤 정상 — 실행 때 다시 넣음, 전체 판정에 넣지 않음). 끝 줄 `gemini-room-up preflight job=<id|-> outcome=OK|FAIL`, OK면 종료 코드 0.
- 등록 스크립트의 python 폴더 검사는 글자 그대로 엄격하다: 세 SID 밖 계정의 Allow 쓰기 비트는 상속 전용 줄(예: CREATOR OWNER)이라도 멈춘다. 연결점(reparse point)이 하나라도 있으면 멈춘다. 실측(교차 검토 33행 '명시 권한 0')과 다르면 설치가 멈추는 쪽(fail-closed)이다.

## (b) 시험 `manage-us-stock-strategy/tests/test_gemini_room_up.py` (103개)

가짜 PowerShell(`FakePS` — 2026-12-14 18:56 실제 응답 모양, 한글 값은 `\u` 이스케이프, `AutomaticStartAction` "Nothing"은 더한 값), 가짜 시계·잠, 임시 폴더, groom-io 시험 도우미 `make_fixed_vhdx` 재사용.

- `NormalRunTests`: 틀 순서가 정확히 state→gateway→firewall→restore→state→acl_reset→acl_read→attach→start→state(Off)→detach→disks, stage는 attach 앞(attach 때 관리자 in 디스크 해시 = pack 해시), restore 때 up.json이 RUNNING, 끝에 DONE·칸 값(run_id, gateway, free_mb_before, acl_after 8줄, ended_utc), 관리자 기록은 up.json 하나, repo·사용자 디스크 폴더 파일 목록 전후 같음, out 디스크 0. 사용자 디스크 경로가 어떤 틀 글에도 없음·unpack 안 부름·gate import 없음. ACL 줄 순서 섞임·문자열 포트 통과. **PS 5.1 감싼 꼴(vm·nic·Alias)은 목록으로 읽고 DONE, 다른 dict 모양은 `ABORT:PS_OUTPUT`**(1회차 Judge ②).
- `CheckStopTests`(확인 단계 멈춤마다, 각 건 restore·acl_reset·attach·start·stop·detach 0번·up.json 없음·up-abort 있음): NOT_ADMIN(틀 0·기록 0) · NOT_PACKED(없음·dry_run·크기 초과·칸 형식, detail=칸 이름) · ALREADY_RUN · PACK_STALE(오래됨·미래) · TIME_WINDOW(구간 밖 — 틀 0, 끝 가까움) · IN_DISK_CHANGED(기록에 64자 16진 없음) · DISK:BAD_SIGNATURE · VM_NOT_OFF · VM_COUNT(0·2) · ENHANCED_SESSION_ON · NO_CHECKPOINT · DISK_ATTACHED(SCSI 0/1 하나 더·관리자 디스크) · LOW_MEMORY · NET_ADAPTER(2개·다른 스위치) · VM_MEMORY · AUTO_CHECKPOINT · AUTO_START('StartIfRunning') · GATEWAY(2개·공인·없음·`192.168.160.1;x`) · FIREWALL(꺼짐·없음·다른 인터페이스) · PS_OUTPUT(실제 `run_ps`에 cp949 바이트, state 1번 뒤 멈춤).
- `ChangeStopTests`: AFTER_RESTORE(어댑터 2개 → attach·start 없음) · NET_MISMATCH 7줄·9줄·Deny 가중치·Allow 주소·Protocol(각각 attach·start 없음, acl_after 기록) · RESTORE · ACL_SET · STAGE 3종(깨진 관리자 in·다시 읽은 해시 다름·out 0 아님 → attach 0) · 4단계 뒤 사용자 디스크를 바꿔도 관리자 in = 4단계 바이트, 사용자 디스크 읽기 1번 · ATTACH(detach·disks, start 0) · START rc≠0인데 Running → stop 1번 → Off → detach · stop 뒤에도 Running → detach 0·`ABORT:STOP_FAILED` · TIMEOUT(stop 1번 → detach, 45분 이상 흐름) · 기다림 중 state 실패(rc·예외) 섞여도 계속 · DETACH_FAILED.
- `InternalErrorTests`(1회차 Judge ①): 확인 단계 `read_payload` RuntimeError → up-abort `ABORT:INTERNAL`·바꾸는 틀 0·up.json 없음 · start 예외 + Running→Off → stop·state·detach·disks · 계속 Running → detach 0·`ABORT:STOP_FAILED` · attach 예외 → detach·disks, start 0.
- `StaleAndAutoTests`: 죽은 기록 + Running → state·stop·state·detach·disks·`STALE_STOPPED`(그 기록 닫힘) · 죽은 기록 + Off·디스크 붙음 → stop 0·detach·`STALE_STOPPED` · stop 실패 → detach 0·그 기록 `ABORT:STOP_FAILED` · 30분 된 RUNNING 기록은 죽은 기록 아님 → `VM_NOT_OFF` · 죽은 기록 없는 Running → `VM_NOT_OFF`·stop 0 · `--job auto` 없음 → `NO_JOB`·틀 0·기록 0 · 오래된 pack만 → `NO_JOB` · dry_run·이미 up-abort 있는 job 건너뜀 · 둘 중 새 것.
- `StartCheckTests`: `main()`이 해시 고정 사본으로 DONE(종료 0) · hashes 다름 · 해시 뒤 설정 바뀜 · 표에 없는 파일 · python 폴더 다름 · python 이름 다름 · admin-dir 뿌리 밖 → 모두 `ABORT:HASH`·틀 0 · `--config`·`--up-config`·`--hashes` 하나라도 없으면 SystemExit 2 · **관리자 디스크 경로가 틀 정규식에 안 맞음(`#`) → `ABORT:DISK:PATH`·틀 0**(1회차 Judge ③) · `check_admin_root` 순수 함수(Program Files·ProgramData 아래만, 뿌리 자체·x86·`..`·상대·UNC 거부).
- `RunnerTests`: 부모 환경에 `COR_ENABLE_PROFILING`·`COR_PROFILER_PATH`·사용자 `PSModulePath`를 넣어도 `subprocess.run`이 받은 env 키 집합 = A-2 표, 인자·cwd·CREATE_NO_WINDOW·timeout 120, BOM 떼기 · `up(ps=None)`도 같은 고정 env · 시간 초과 → (-1, None), cp949 → None · 틀 값 검증(따옴표·세미콜론·`$`, 문 주소 `;x`·공인, 디스크 경로 따옴표, 방화벽 이름) · 설정 검증(vm_name 따옴표·세미콜론·`$`, switch_alias 따옴표, 시간 순서·형식, 0·bool, 모르는 키) · 실제 설정 값 · KST 경계(UTC 01:30 = 10:30 포함, 01:29:59 거부, 11:25 통과·11:25:01 거부, 20:00 통과, 21:00 거부).
- `PreflightTests`: 읽는 틀만(state·gateway·firewall·acl_read), 기록 0, `GATEWAY_STALE yes`, `IN_DISK_CHANGED ok`, `free_mb` · 구간 밖이어도 `TIME_WINDOW fail`과 `free_mb` 줄 · `main(--preflight)` 종료 0.
- `UnpackDiskDirTests`: `main(['--job','j1','--disk-dir',d])`가 `disk_dir=d` 전달, 상대 경로 → 종료 2·unpack 안 부름, 인자 없으면 None.
- `SourceContractTests`: ASCII·120자 · `import subprocess` 1줄·`subprocess.run` 호출은 `run_ps` 안 1곳 · tarfile·unpack·gate import 없음 · 틀 11개 이름·머리글·cmdlet 부분 집합·읽기 틀 끝 ConvertTo-Json · `Stop-VM` 틀 하나·소스 전체 1번 · 금지 낱말 없음 · stop 틀을 부르는 함수는 `stop_and_confirm` 하나 · `sys.path.append`.
- `RegisterScriptTests`(실행하지 않고 글만): `-RunLevel Highest`·`ServiceAccount`·`NT AUTHORITY\SYSTEM` 각 1번이고 주체 만드는 한 줄에만, `-LogonType Interactive`·`-Password`·`S4U` 없음, SID 세 개 있음 · `$PSScriptRoot`·`$PSCommandPath`·`$MyInvocation`·`Invoke-Expression`·`iex `·`DownloadString`·`Start-Process`·`Remove-Item` 없음 · python 재귀·소유자·쓰기 권한·자리·`pyvenv.cfg`·`._pth`·AdminDir 소유자·두 해시 대조가 `Register-ScheduledTask`보다 앞, 복사 뒤에 `-ExpectedSha256` 대조 · `--job auto`·`-I -S`·IgnoreNew·시간 한도 식·`New-VHD … -Fixed`·기본 AdminDir · ASCII.

## (c) 시험 결과 (직접 돌린 출력, 마지막 3줄)

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room_up.py"`
```
Ran 103 tests in 17.548s

OK
```
`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room_io.py"`
```
Ran 77 tests in 10.440s

OK
```
`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"`
```
Ran 2 tests in 0.048s

OK
```

`git status --short`
```
 M manage-us-stock-strategy/scripts/gemini_room_unpack.py
?? docs/claude/groom-up-report.md
?? manage-us-stock-strategy/assets/gemini-room-up-config.json
?? manage-us-stock-strategy/scripts/gemini_room_up.py
?? manage-us-stock-strategy/scripts/register_gemini_room_task.ps1
?? manage-us-stock-strategy/tests/test_gemini_room_up.py
```
`git diff --stat` (추적 중인 파일만 — 새 파일 5개는 untracked)
```
 manage-us-stock-strategy/scripts/gemini_room_unpack.py | 7 ++++++-
 1 file changed, 6 insertions(+), 1 deletion(-)
```

## (d) 병합 뒤 순서 (이 작업 밖)

1. **P1** 권한 경로 6줄(수동 경로: 작업 트리 Builder + 별도 Judge + 사장 병합) — `docs/claude/groom-up-xreview-2026-12-14.md` 198~207행 목록.
2. **P2** 방 정비 1번(AutomaticStartAction Nothing, lxd 빼기, NOPASSWD 확인, `clean-room-v1` 다시 만들기) — 같은 문서 208행.
3. 사장실이 (a) `git status --porcelain -- <5개>`가 비었고 (b) 5개의 마지막 커밋이 병합 커밋 이하임을 읽기로 확인한 뒤 (c) 작업 트리 파일 sha256(CRLF 그대로)을 적어 설치 한 줄을 준다.
4. 사장 관리자 PowerShell 창 설치 한 줄(모양):
```
$p='<RepoRoot>\manage-us-stock-strategy\scripts\register_gemini_room_task.ps1'; $b=[IO.File]::ReadAllBytes($p); $h=-join ([Security.Cryptography.SHA256]::Create().ComputeHash($b) | ForEach-Object { $_.ToString('x2') }); if ($h -ne '<sha256>') { throw 'REGISTER_HASH' }; & ([scriptblock]::Create([Text.Encoding]::ASCII.GetString($b))) -RepoRoot '<RepoRoot>' -PythonExe 'C:\Python315\pythonw.exe' -ExpectedSha256 'gemini_room_up.py=<hex>;gemini_room_common.py=<hex>;gemini-room-config.json=<hex>;gemini-room-up-config.json=<hex>'
```
5. 손 미리 보기 줄(관리자 창, 관리자 사본만 실행 — 저장소 파일을 관리자 창에서 돌리지 않음):
```
C:\Python315\python.exe -I -S "C:\Program Files\InvestmentV2-GeminiRoom\manage-us-stock-strategy\scripts\gemini_room_up.py" --preflight --repo "<RepoRoot>" --admin-dir "C:\Program Files\InvestmentV2-GeminiRoom" --hashes "C:\Program Files\InvestmentV2-GeminiRoom\hashes.json" --config "C:\Program Files\InvestmentV2-GeminiRoom\manage-us-stock-strategy\assets\gemini-room-config.json" --up-config "C:\Program Files\InvestmentV2-GeminiRoom\manage-us-stock-strategy\assets\gemini-room-up-config.json"
```
6. H2(보통 창에서 `Start-ScheduledTask`·`Disable-ScheduledTask`가 막히는지) → H3(5개 시간대 `free_mb`) → V5(재부팅 뒤 빈 작업, 첫 실측) → H1(room-io·host-status) → 사전 등록 → 켜기 카드.

꺼내기(보통 권한): `python manage-us-stock-strategy/scripts/gemini_room_unpack.py --job <id> --disk-dir "C:\Program Files\InvestmentV2-GeminiRoom\disks"`.

## (e) 남는 한계

- 실제 Hyper-V·방화벽·ACL 응답 모양은 가짜로만 시험했다. 첫 손 미리 보기·V5가 첫 실측이다. 실제 응답 본에 없던 `AutomaticStartAction` 칸은 가짜 답에 더한 값이다. `Remove-VMNetworkAdapterExtendedAcl`이 파이프 입력을 받는지, `Get-NetFirewallInterfaceFilter`의 `InterfaceAlias` 모양도 실측 전이다.
- 시스템 계정에서의 cmdlet 동작, `C:\Program Files` 아래 VHDX 붙이기, `New-VHD -Fixed`로 만든 디스크가 groom-io 고정 VHDX 검사를 통과하는지는 V5가 첫 확인이다.
- 고정 환경 표(17개)로 PowerShell·Hyper-V 모듈이 안 뜨면 더할 변수는 새 권한 일로 고친다(Builder 일 아님).
- 사장 계정 프로그램은 시간대 안에 pack.json·입력 디스크를 만들어 방에서 코드를 돌릴 수 있다(교차 검토 6절, 알고 받는 위험).
- 등록 스크립트의 python 폴더 검사는 엄격하다((a) 끝). 실제 `C:\Python315`에서 상속 전용 줄이나 연결점 때문에 멈추면 검사 기준을 바꾸는 것은 새 권한 일이다.
- 관리자 작업이 사용자 쪽에서 읽는 pack.json·입력 디스크·`<record_root>` 폴더 목록은 연결 폴더를 따라갈 수 있다. 읽기만 하고, 읽은 바이트를 해시로 대조한 뒤 그 바이트만 관리자 디스크에 쓰므로 바꿔치기는 막히지만, 어느 파일을 읽을지는 사용자 쪽이 정할 수 있다.
- 이 PC의 임시 폴더 경로에 ASCII 밖 글자가 있고 짧은 이름(8.3)이 없어서, 시험은 그럴 때 공용 프로필 폴더 아래 임시 폴더를 쓰고 끝나면 지운다(`ascii_tempdir`). 실제 관리자 폴더·`C:\gemini-room`·실제 기록 폴더는 쓰지 않는다.

## (f) 연결표

새 산출 = 관리자 기록(AdminDir\records의 up.json·up-abort)과 관리자 예약 작업 1개(설치는 병합 뒤 사장 손). 아래 줄 번호는 코드·시험을 다 끝낸 뒤 각 줄을 직접 열어 맞췄다.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 관리자 기록 up.json·up-abort | `manage-us-stock-strategy/scripts/gemini_room_up.py:768`(`write_abort` — up-abort); `manage-us-stock-strategy/scripts/gemini_room_up.py:957`(RUNNING 배타적 만들기); `manage-us-stock-strategy/scripts/gemini_room_up.py:968`(끝 기록); `manage-us-stock-strategy/scripts/register_gemini_room_task.ps1:227`(트리거 — `windows_kst` 구간 시작 매일) | 끊김(기록을 읽는 점검 없음 · 메울 변경: room-io `docs/claude/groom-up-xreview-2026-12-14.md:212` H1 · 승인 경로: 큐 한도 카드·병합, 켜기 전 조건) | DONE이면 꺼내기·검사 | 끊김(host-status 줄 없음 · 메울 변경: host-status 한 줄 `docs/claude/groom-up-xreview-2026-12-14.md:212` H1 · 승인 경로: 같은 카드); `manage-us-stock-strategy/scripts/gemini_room_up.py:1097`(끝 줄 `gemini-room-up job=… outcome=…` 출력) | 끊김(메울 변경: room-io + host-status 한 줄 · 승인: 큐 한도 카드·병합, 켜기 전 조건) |
| 사용자 in.vhdx·pack.json | `manage-us-stock-strategy/scripts/gemini_room_pack.py:189`(`_pack`, groom-io) — H1 전에는 사장 손 넣기 1줄 | `manage-us-stock-strategy/scripts/gemini_room_up.py:537`(`read_pack`); `manage-us-stock-strategy/scripts/gemini_room_up.py:793`(사용자 디스크 데이터 읽기 1번); `manage-us-stock-strategy/scripts/gemini_room_up.py:794`(pack 해시 대조); `manage-us-stock-strategy/scripts/gemini_room_up.py:819`(stage 쓰기); `manage-us-stock-strategy/scripts/gemini_room_up.py:821`(다시 읽은 해시 대조) | 해시가 다르면 안 켬 | 끊김(host-status 줄 없음 · 메울 변경: H1 `docs/claude/groom-up-xreview-2026-12-14.md:212` · 승인 경로: 큐 한도 카드·병합); `manage-us-stock-strategy/scripts/gemini_room_up.py:768`(멈춤 기록 up-abort) | 끊김(같은 변경) |
| python 설치 폴더 권한 | 사장 관리자 설치 — 읽기 기록 `docs/claude/groom-up-xreview-2026-12-14.md:30`; `docs/claude/groom-up-xreview-2026-12-14.md:33`(① 절 제목과 `C:\Python315` 소유자 Administrators 읽기) | `manage-us-stock-strategy/scripts/register_gemini_room_task.ps1:100`(python 폴더 전체 재귀 — 소유자·쓰기 권한 검사 101~114); `manage-us-stock-strategy/scripts/gemini_room_up.py:364`(시작 검사 실행 파일 폴더·이름) | 쓰기 가능하면 등록 안 함(실행 때는 경로·이름이 다르면 `ABORT:HASH`) | `manage-us-stock-strategy/scripts/register_gemini_room_task.ps1:42`(검사 실패 출력 `gemini-room-register outcome=STOP reason=…`, 설치 때 사장 관리자 창); 끊김(실행 때 `ABORT:HASH`는 작업 마지막 결과 코드 2뿐 · 메울 변경: H1 host-status가 작업 마지막 결과도 읽음 · 승인 경로: 큐 한도 카드·병합) | 설치 때 연결 · 실행 때 끊김 |
| 방 자동 켜짐·지점·ACL·방화벽 | 사장 정비 — `docs/claude/gemini-room-impl-design-2026-12-14.md:123`(4-1절 지점·향상된 세션 실측); `docs/claude/gemini-workroom-measure-2026-12-14.md:82`(10절 ACL·방화벽 실측); `docs/claude/groom-up-xreview-2026-12-14.md:208`(P2) | `manage-us-stock-strategy/scripts/gemini_room_up.py:437`(`state_checks` 방 상태 확인); `manage-us-stock-strategy/scripts/gemini_room_up.py:529`(`acl_matches` ACL 8줄 대조); `manage-us-stock-strategy/scripts/gemini_room_up.py:840`(되돌린 뒤 재확인); `manage-us-stock-strategy/scripts/gemini_room_up.py:474`(`firewall_ok`) | 다르면 안 켬 | 끊김(host-status 줄 없음 · 메울 변경: H1 `docs/claude/groom-up-xreview-2026-12-14.md:212` · 승인 경로: 큐 한도 카드·병합) | 끊김(H1과 같음) |
| 시간대 `windows_kst` | `manage-us-stock-strategy/assets/gemini-room-up-config.json:3`(근거 `docs/claude/gemini-room-impl-design-2026-12-14.md:39`); `manage-us-stock-strategy/scripts/register_gemini_room_task.ps1:227`(트리거) | `manage-us-stock-strategy/scripts/gemini_room_up.py:575`(`in_time_window`); `manage-us-stock-strategy/scripts/gemini_room_up.py:790`(3단계 확인) | 밖이면 켜지 않음 | 끊김(host-status 줄 없음 · 메울 변경: H1 `docs/claude/groom-up-xreview-2026-12-14.md:212` · 승인 경로: 큐 한도 카드·병합) | 끊김(H1과 같음; 예약 표가 바뀌면 손으로 맞춤) |
