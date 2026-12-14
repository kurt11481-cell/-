# Gemini 작업방 띄우기(groom-up) 안전 교차 검토 — 2026-12-14

- 부딪히는 결정: 없음. 결정 색인 `docs/claude/active-decisions.md` 250행(gemini-collab-1214 덧붙임 17:16:57)은 '관리자 예약 작업'만 정했고 계정은 정하지 않았다. 설계 3-1 ②의 '시스템 계정은 쓰지 않는 쪽을 기본으로'는 설계 기본값이며 '확정은 xhigh 검토'로 남겨 둔 것이다 — 이 문서는 시스템 계정을 권한다(1절 ⑤).
- 등급 A(권한·안전), Opus · xhigh, 구현 스레드와 따로 판단. 읽기와 이 문서 쓰기만 했다(회사PC 설정 변경·프로그램 실행 없음).
- 대상: `docs/claude/groom-up-builder-prompt.md`(md5 b2030789…, 157행) · 구현 설계 `docs/claude/gemini-room-impl-design-2026-12-14.md` 3-1·4·4-1·7절(4-1절은 프로젝트 사본 md5 956dc7be… — 8절) · `docs/claude/gemini-workroom-xreview3-2026-12-14.md` C1~C8 · 병합본(5e1f049) `gemini_room_common.py`·`gemini_room_unpack.py`·`gemini_room_guest.sh`·`gemini-room-config.json` · `tools/dev_pipeline/`(devpipe.py·README·authority-paths.txt) · CLAUDE.md 78~105·140·152행.
- 이 문서가 하지 않는 것: K3 카드·개발 큐 등록(구현 스레드 몫), 권한 승인, 방·회사PC 설정 변경.

## 0. 판정 — 조건부 통과

**지시문을 G1~G7대로 고친 뒤 K3 카드와 큐로 간다. 병합 뒤 설치 한 줄 전에 P1~P2, 켜기(첫 실제 작업) 전에 H1~H3를 끝낸다.**

방향(관리자 예약 작업 + 관리자 폴더 사본 해시 고정 + 켜기 전 확인이 하나라도 어긋나면 안 켬)은 맞다. 고쳐야 하는 이유는 셋이다: ① 관리자 작업이 사용자가 쓸 수 있는 폴더에 기록을 쓰고 그 폴더의 디스크를 붙인다(관리자 권한을 빼앗기는 흔한 길), ② 개발 큐 등급이 `general`로 적혀 있다(병합에 사장 승인 줄이 안 걸림), ③ 방이 켜진 채·디스크가 붙은 채 남는 길이 있다.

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
  꺼내기·검사(보통 권한) ── 방 산출물은 원래 믿지 않음
```

## 1. 질문 여섯 개에 대한 답

### ① python.exe 설치 폴더 쓰기 권한 — 쓸 수 있는 python이 따로 있음(확인함)

- 2026-12-14 19시대 KST 회사PC 읽기(Get-Command·py -0p·icacls·Get-Acl·Test-Path, 바꾼 것 없음): python이 둘이다.
  - `C:\Python315`(3.15.2, python.exe·pythonw.exe 있음): 소유자 Administrators, SYSTEM·Administrators 전체 / Users 읽기·실행, 하위 5,423개 중 소유자가 관리자 밖이거나 따로 붙은 권한이 있는 항목 0개, `pyvenv.cfg`·`*._pth` 없음 → **관리자 작업에 써도 된다.**
  - `C:\Users\<사용자>\AppData\Local\Programs\Python\Python313`: 사장 계정 전체 권한에 `CodexSandboxUsers` 수정 권한까지 있음 → **쓰면 안 된다**(사장 계정 프로그램이 표준 모듈을 바꾸면 관리자 권한). `WindowsApps\python.exe`도 금지.
- 지시문은 `-PythonExe`와 그 폴더만 본다(99행). 표준 모듈(`Lib`)·DLL 폴더·소유자(소유자는 언제든 권한을 바꿀 수 있음)를 안 본다 → G3.

### ② 방 사용자 room의 sudo·lxd 묶음 — 설치 전 방 정비 때 lxd는 빼고 sudo 비밀번호 확인(P2)

- 방 안 실행기는 agy를 room으로 돌리고(`gemini_room_guest.sh` 55~56행), 끝나면 room 프로세스를 모두 죽인 뒤(59행) 일반 파일만 모은다(65행). 산출물은 회사PC가 원래 믿지 않고 실행마다 지점을 되돌린다. 그래서 방 안 root는 회사PC를 지키는 벽이 아니다.
- 그래도 빼는 이유: 방 안 root는 커널 모듈을 올릴 수 있어 가상 PC 탈출(호스트 쪽 가상 장치 공격) 시도가 쉬워진다. lxd 묶음은 lxd가 깔려 있으면 비밀번호 없이 root가 되는 길이다(깔려 있는지는 확인 필요 — 4-1절은 묶음만 확인). sudo는 비밀번호가 방 안에 없으면 agy가 못 쓴다(NOPASSWD 줄 유무 확인 필요). xreview3 38행도 'sudo 없는 사용자 권함, 필수 아님'.
- groom-up 코드와 무관해 큐는 막지 않는다. 지점을 다시 만들어야 하므로 P2(자동 켜짐 끄기)와 같은 정비에서 한 번에 한다.

### ③ 권한 분류·경로 — 권한 일(authority)로 큐, 권한 경로 6줄은 병합 뒤·설치 전 수동 경로

- CLAUDE.md 85행 K3 목록(주문 단계·주문 도구·한도·승인 상품·대조 불변식·킬 스위치)에 '관리자 실행'은 글자로 없다. 그러나 상시 관리자 작업은 킬 스위치·보호 경로·방화벽을 모두 끌 수 있는 자리라 그 목록보다 위 위험이다 → **권한 일로 본다**(설계 3-1 ⑤와 같은 결론).
- 파이프라인은 블록의 `class`를 처음 등급으로 쓰고 내리지 않는다(`tools/dev_pipeline/devpipe.py` 474·926·1803행, README 37·45행). 지시문 156행이 `"class": "general"`이고 바꾸는 파일이 모두 권한 경로 밖이라, 그대로면 `READY_TO_MERGE`로 끝나 사장 `-ApproveAuthority` 없이 병합될 수 있다 → G1.
- 권한 경로(`authority-paths.txt`)에 넣지 않으면, 병합 뒤 다른 일반 작업이 `gemini_room_common.py`·설정을 고쳐도 일반 병합이 되고 사장은 다음 설치 한 줄 때 그것을 관리자로 복사한다 → P1. 다만 파이프라인 시험이 '권한 경로 줄마다 실제 파일이 있어야 함'을 본다(`tests/test_dev_pipeline.py` 2138~2141행). 아직 없는 `gemini_room_up.py` 등을 먼저 넣으면 그 시험이 깨지므로 **병합 뒤**에 넣는다. 블록이 authority면 이번 run은 그 줄 없이도 `NEEDS_APPROVAL`로 고정된다(devpipe.py 2295행).
- CLAUDE.md 140행: 권한 일은 한 번에 1개. groom-up과 P1이 둘 다 권한 일이라 순서대로(groom-up 병합 → P1). 지금 다른 권한 일이 진행 중인지는 카드 전 관제판으로 확인 필요. 카드 한 장이 두 제안을 덮는지는 CLAUDE.md 96~97행('바로 앞 제안 1건')에 맞춰 구현 스레드가 정한다(확인 필요).

### ④ 넣기·꺼내기를 누가 부르나, 실패를 누가 아나 — 큐는 막지 않음, 켜기 전 조건(H1)

- 스레드 셸은 읽기만이라(지침 3절) 스레드가 넣기·꺼내기를 돌릴 수 없다. 사장 손으로 하면 '예약이 준비된 뒤 시범'(설계 3-1 '읽은 뜻')과 어긋난다.
- 권장: 기존 보통 권한 작업들(`register_gemini_worker_task.ps1` 90행 등, 모두 `RunLevel Limited`)과 같은 모양의 **보통 권한 작업 하나**(가칭 room-io): 작업방 일 쪽지 → 넣기 → (관리자 작업이 띄움) → 관리자 기록이 DONE이면 꺼내기(`--disk-dir` 관리자 디스크 폴더) → 검사 → 관리자 기록을 workspace로 옮김 → `workspace/outputs/gemini-room/LATEST.json`. 실패 알림은 이미 사장실 첫 답에 이어진 host-status(지침 6절 ③)가 이 LATEST와 '끝 시각 없는 관리자 기록'을 읽어 WARN을 낸다.
- 새 개발 건이라 큐 3건 한도(16:32 카드)를 넘는다 → 한도 카드가 따로 필요(구현 스레드·코디네이터 몫). 그 전까지 V5는 사장 손(넣기 1줄·꺼내기 1줄)으로 한다.

### ⑤ 예약 계정 — 시스템 계정(SYSTEM), 비밀번호 없음을 권함

| | 사장 계정 + 가장 높은 권한(지시문 안) | **시스템 계정(권함)** |
|---|---|---|
| 사장 계정 프로그램이 넣을 수 있는 것 | 사장 환경 변수(HKCU\Environment)·사장 레지스트리가 관리자 프로세스로 들어감. 예: `COR_PROFILER` 환경 변수로 관리자 .NET 프로세스(PowerShell)에 DLL을 올리는 길은 공개된 기법(MITRE T1574.012). 자식 환경을 새로 만들면 이것은 막히지만, 사장 레지스트리 쪽 다른 길을 다 셀 수 없음(확인 필요) | 시스템 계정의 환경·레지스트리는 사장 계정이 못 씀 |
| 사장 계정 프로그램이 작업을 아무 때나 실행 | 기본 보안 설정상 작업 주인 계정에 읽기 권한이 있어 실행할 수 있음(공개 자료, 확인 필요) | 대개 못 함(확인 필요 — H2 시험) |
| 사장이 로그아웃했을 때 | 안 돎 | 돎(시간대·메모리 확인은 그대로) |
| 화면 | 시간대마다 콘솔 창이 뜰 수 있음 | 안 뜸 |

- 관리자와 시스템 계정은 실제 위험이 같다(관리자는 언제든 시스템이 될 수 있음). 그러면 사장 계정 쪽 입력이 들어가지 않는 시스템 계정이 낫다. 'Hyper-V 관리자 묶음 전용 계정'은 계정 관리가 늘고 그 묶음도 관리자에 가깝다는 공개 연구가 있어(확인 필요) 권하지 않는다.
- 어느 계정이든 G4(자식 환경 새로 만들기)는 넣는다.

### ⑥ min_free_mb 3072 — 그대로 시작, 켜기 전 5개 시간대 실측(H3)

- 방이 꺼진 상태 남은 메모리 3,986,452KB ≈ 3,893MB(지시문 48행이 옮긴 18:56 관리자 창 응답 — 원본 파일은 이 스레드가 열지 않음). 3072 = 방 최대 2048 + 1024라 켠 뒤 회사PC에 약 1GB가 남는다(xreview3 30행 C6 '약 1GB'와 맞음).
- 낮에 다른 프로그램이 돌면 3072 아래로 떨어져 `LOW_MEMORY`로 안 켜질 수 있다 — 안전한 쪽 실패다. `FreePhysicalMemory`가 대기 캐시를 포함한 값인지는 확인 필요 → H3 실측으로 정한다. 켜진 동안은 메모리를 안 본다 → 권고 R5.

## 2. 막는 조건 G1~G7 — 큐 전에 지시문 고침

### G1. 등급
- 156행 dev-run 블록: `"class": "general"` → `"class": "authority"`.
- Judge 확인 항목에 추가: `7. dev-run 블록 class가 authority다(아니면 class_ok=false).` (`NEEDS_APPROVAL`은 Judge 뒤에 정해져 Judge가 볼 수 없다 — devpipe.py 2282·2295행.)
- 5행 class 줄에 덧붙임: `K3 카드 문구에 '시스템 계정 가장 높은 권한 Windows 작업 InvestmentV2-GeminiRoomUp 등록, 관리자 폴더 사본만 실행, 병합은 사장 -ApproveAuthority, 설치 한 줄은 사장 관리자 창'을 적는다. 권한 경로 6줄은 병합 뒤 별도 수동 경로(P1).`

### G2. 관리자 쪽과 사용자 쪽 나누기 (새 절 F, B 순서·시험 고침)

이유: 관리자 프로세스가 사용자가 쓸 수 있는 폴더(`workspace/outputs/gemini-room/<job>`, `C:\gemini-room\disks`)에 쓰거나 그 안의 파일을 Hyper-V에 붙이면, 사장 계정 프로그램이 그 폴더를 연결 폴더(junction)로 바꿔 관리자가 엉뚱한 파일을 만들거나 덮어쓰게 할 수 있다(이 종류의 권한 탈취는 Microsoft 'RedirectionGuard' 글·CWE-1386에 정리됨). 디스크 파일은 머리글까지 사용자가 바꿀 수 있어 확인 뒤·붙이기 전 사이 바꿔치기도 된다.

넣을 문안:
```
### F. 관리자 쪽과 사용자 쪽 나누기
- 관리자 폴더 AdminDir(기본 C:\Program Files\InvestmentV2-GeminiRoom) 안은 저장소 모양 그대로 둔다:
  AdminDir\manage-us-stock-strategy\scripts\{gemini_room_up.py, gemini_room_common.py},
  AdminDir\manage-us-stock-strategy\assets\{gemini-room-config.json, gemini-room-up-config.json},
  AdminDir\hashes.json, AdminDir\disks\{in.vhdx, out.vhdx}, AdminDir\records\<job_id>\, AdminDir\tmp\.
  (gemini_room_common.py 기본값 REPO_ROOT = SCRIPT_DIR.parents[1]·CONFIG_PATH가 AdminDir 안을 가리키게 —
  사용자가 만들 수 있는 C:\ProgramData\assets 같은 곳을 가리키지 않게. 그래도 기본값에 기대는 호출은 0.)
- 관리자 작업은 사용자가 쓸 수 있는 곳(저장소·workspace·C:\gemini-room)에 아무것도 쓰지 않고, 그곳의 VHDX를 붙이지 않는다.
- 사용자 쪽에서 읽는 것은 두 가지뿐: pack.json(64KB 이하, 쓰는 칸만, 칸마다 형식 검증)과
  사용자 in.vhdx의 데이터 자리 바이트(common.read_payload).
- stage 단계(10단계 ACL 대조 뒤, 11단계 붙이기 앞): 읽어 둔 바이트의 sha256 = pack in_payload_sha256일 때만
  그 같은 바이트를 common.write_payload로 AdminDir\disks\in.vhdx에 쓰고 다시 읽어 sha256 재확인,
  common.zero_payload로 AdminDir\disks\out.vhdx를 0으로(다시 읽어 확인). 실패 → ABORT:STAGE(방 안 켬).
- 4단계는 사용자 in 디스크 해시만 본다. IN_DISK_CHANGED 기록에는 코드만 쓰고 계산한 해시·읽은 글을 적지 않는다
  (사용자가 못 읽는 파일의 해시를 기록으로 알아내 다음 pack에 맞춰 넣는 길을 막음). pack.json 오류도 칸 이름만.
  OUT_DISK_DIRTY는 뺀다. 관리자 디스크 두 개는 4단계에서 common.vhdx_payload_range로 확인(실패 DISK:<코드>).
- 기록(up.json, up-abort-*.json)은 AdminDir\records\<job_id>\에만 쓴다. ALREADY_RUN도 여기서 본다.
  바꾸는 단계 직전에 up.json을 outcome RUNNING(ended_utc 없음)으로 먼저 만들고(배타적 만들기) 끝에 고쳐 쓴다.
- 5·8-1·11·14단계의 디스크 경로는 AdminDir\disks의 두 파일.
- up() 서명에 admin_dir를 더한다(시험은 임시 폴더).
- 꺼내기: gemini_room_unpack.py main에 선택 인자 --disk-dir 1개만 더한다(argparse 한 줄 + unpack(..., disk_dir=값),
  값은 Path(값).is_absolute()만 확인). 그 밖의 groom-io 파일 수정 0.
```
- 등록 스크립트(E절)에 추가: `AdminDir\disks에 두 파일이 없을 때만 New-VHD -Fixed로 만든다(크기 33554432·50331648 = 설정 in_bytes·out_bytes). 사용자 디스크를 복사하지 않는다. AdminDir 권한: 소유자 Administrators, 상속 끊음, SYSTEM·Administrators 전체, Users 읽기·실행만(꺼내기가 읽음). Hyper-V가 붙일 때 디스크 파일에 더하는 가상 PC 계정 권한(S-1-5-83-…)만 예외.`
- 시험: 사용자 디스크 경로가 attach 틀 글에 한 번도 안 들어감, 기록이 admin_dir 밖에 안 생김, `IN_DISK_CHANGED` 기록에 64자 16진 글이 없음, stage 실패면 attach 0번, `--disk-dir`는 test_gemini_room_up.py에서 unpack 모듈의 `unpack`을 가짜로 바꿔 `main([... '--disk-dir', d])`가 disk_dir를 넘기는지만(test_gemini_room_io.py는 허용 경로 밖).

### G3. python 고정과 폴더 전체 검사 (E절 99행 바꿈)
```
- 작업 동작 = C:\Python315\pythonw.exe(2026-12-14 확인: 소유 Administrators, 하위 5,423개 명시 권한 0,
  Users 읽기·실행, pyvenv.cfg·*._pth 없음, 3.15.2). 등록 스크립트는 python 설치 폴더 전체(하위 폴더·파일 모두)에서
  소유자가 Administrators·SYSTEM·TrustedInstaller 밖인 항목, 또는 그 셋 밖 계정에 Write·AppendData·CreateFiles·
  CreateDirectories·Delete·DeleteSubdirectoriesAndFiles·ChangePermissions·TakeOwnership·Modify·FullControl이
  있는 항목이 하나라도 있으면 멈춘다. 경로가 C:\Users\·WindowsApps·E:\ 아래이거나, 그 폴더·상위에 pyvenv.cfg 또는
  *._pth가 있으면 멈춘다.
- hashes.json에 python 폴더를 적고, up.py는 시작 때 os.path.normcase(os.path.dirname(sys.executable))가 그 값과 같고
  파일 이름이 python.exe·pythonw.exe 중 하나인지 본다(다르면 ABORT:HASH).
- 사장 손 미리 보기 줄은 같은 폴더 python.exe로 관리자 사본만 돌린다:
  C:\Python315\python.exe -I -S "<AdminDir>\manage-us-stock-strategy\scripts\gemini_room_up.py" --preflight
  --hashes "<AdminDir>\hashes.json" --config "<AdminDir>\...\gemini-room-config.json" --up-config "<AdminDir>\...\gemini-room-up-config.json"
  (저장소 파일을 관리자 창에서 돌리지 않는다.)
```
- 시험(118행)에 '등록 스크립트 글에 python 폴더 재귀 검사·소유자 검사·pyvenv.cfg/_pth 검사가 Register-ScheduledTask보다 앞'을 더한다.

### G4. 자식 환경·설정 경로 (A-1 56행, D 92행 바꿈)
```
- run_ps의 자식 환경은 부모 환경을 복사하지 않고 고정 표로 새로 만든다:
  SystemRoot=windir=C:\Windows, SystemDrive=C:, ComSpec=C:\Windows\System32\cmd.exe,
  PATH=C:\Windows\System32;C:\Windows;C:\Windows\System32\WindowsPowerShell\v1.0, PATHEXT=.COM;.EXE;.BAT;.CMD,
  PSModulePath=C:\Windows\System32\WindowsPowerShell\v1.0\Modules, ProgramData=ALLUSERSPROFILE=C:\ProgramData,
  ProgramFiles=C:\Program Files, ProgramFiles(x86)=C:\Program Files (x86), PROCESSOR_ARCHITECTURE=AMD64,
  TEMP=TMP=LOCALAPPDATA=APPDATA=USERPROFILE=<AdminDir>\tmp.
  이 밖의 변수(COR_*, COMPlus_*, DOTNET_*, APPDOMAIN_MANAGER_*, PSExecutionPolicyPreference 등)는 없다.
  creationflags=CREATE_NO_WINDOW. 첫 --preflight에서 PowerShell·Hyper-V 모듈이 안 뜨면 고정 값으로만 더한다.
- --config·--up-config·--hashes는 필수 인자로 하고 작업 동작은 AdminDir 사본을 가리킨다. 해시 대조는 파일을 한 번 읽은
  바이트의 sha256으로 하고, 설정은 그 같은 바이트를 json.loads → common.validate_config로 푼다(다시 열지 않음).
```
- 시험: 부모 환경에 `COR_ENABLE_PROFILING=1`·`COR_PROFILER_PATH`·사용자 폴더 `PSModulePath`를 넣어도 `subprocess.run`을 가짜로 바꿔 받은 env에 없음, 세 인자 중 하나라도 없으면 실행 거부.

### G5. 설치 한 줄·사본 출처·작업 주체 (E절 98~101행 바꿈)
```
- 등록 스크립트는 -ExpectedSha256 '이름=hex;이름=hex;…'(파일 4개: gemini_room_up.py, gemini_room_common.py,
  설정 2개)을 받아 사본의 sha256을 이 값과 대조하고(저장소 원본과도 대조 — 둘 다), 다르면 멈춘다.
  사장실은 병합 뒤 (a) git status --porcelain -- <5개>가 비었고 (b) 5개의 마지막 커밋이 병합 커밋 이하임을 읽기로
  확인한 뒤 (c) 작업 트리 파일 sha256(CRLF 그대로)을 적어 설치 한 줄을 준다.
- 등록 스크립트 자신의 해시는 설치 한 줄이 본다. 한 줄은 스크립트를 바이트로 한 번 읽어 해시를 대조한 뒤 그 바이트를
  실행한다(파일을 다시 열지 않음). 그래서 스크립트 안에서 $PSScriptRoot·$PSCommandPath·$MyInvocation을 쓰지 않는다.
  $p='<RepoRoot>\manage-us-stock-strategy\scripts\register_gemini_room_task.ps1'; $b=[IO.File]::ReadAllBytes($p);
  $h=-join ([Security.Cryptography.SHA256]::Create().ComputeHash($b) | ForEach-Object { $_.ToString('x2') });
  if ($h -ne '<sha256>') { throw 'REGISTER_HASH' };
  & ([scriptblock]::Create([Text.Encoding]::ASCII.GetString($b))) -RepoRoot '<RepoRoot>' -PythonExe 'C:\Python315\pythonw.exe' -ExpectedSha256 '<표>'
- AdminDir가 이미 있고 소유자가 Administrators·SYSTEM이 아니면 멈춘다(사용자가 미리 만든 폴더를 이어 쓰지 않음).
  AdminDir 값은 C:\Program Files\ 또는 C:\ProgramData\ 아래만.
- 작업 주체: New-ScheduledTaskPrincipal -UserId 'NT AUTHORITY\SYSTEM' -LogonType ServiceAccount -RunLevel Highest.
  비밀번호 인자 없음. 동작은 전체 경로 글자만(%변수% 없음), 빈칸 있는 경로는 큰따옴표.
- -ExecutionTimeLimit = (max_minutes + 30)분(시간대 길이가 아님). 이미 돌고 있으면 새로 시작 안 함.
- -Unregister는 예약 작업만 지운다. AdminDir 지우기는 사장 손(기록·디스크를 남김).
```
- 시험(118행) 바꿈: `-RunLevel Highest`·`ServiceAccount`·`NT AUTHORITY\SYSTEM` 각 1번, `-LogonType Interactive`·`-Password`·`S4U` 없음, `$PSScriptRoot`·`$PSCommandPath`·`$MyInvocation` 없음, `-ExpectedSha256` 대조가 복사 뒤·등록 앞, `Remove-Item`이 AdminDir 전체를 지우지 않음.

### G6. 방이 켜진 채·디스크가 붙은 채 남지 않게 (B 3·5·12~14단계, 기록 바꿈)
```
- start 단계부터 뒤의 어떤 실패든(Start-VM 실패 포함): 떼기 전에 state를 읽어 Off가 아니면 stop 틀 → Off 확인(최대 2분).
  Off가 확인되지 않으면 떼지 않고 ABORT:STOP_FAILED(켜진 방에서 디스크를 떼지 않음 — 방 안 시동 줄은 입력 디스크가
  없으면 끄지 않고 그냥 끝난다, 설계 4절 groom-boot 3행).
- 기다림 중 state 읽기 실패는 '아직 켜짐'으로 세고 계속 기다린다(시간 초과 때 stop).
- 3단계: 지금 + max_minutes + 15(되돌리기·붙이기·강제 끔·떼기 여유)분 ≤ 구간 끝.
- 죽은 실행 정리(--job auto의 job 고르기보다 앞): AdminDir\records에 ended_utc 없는 up.json이 있고 그 started_utc가
  max_minutes+30분(작업 시간 한도와 같음)보다 오래됐으면, 방이 Off가 아니면 stop → Off 확인, 그 뒤 detach 틀 + 다시 읽기로
  관리자 디스크 두 개가 떨어졌는지 확인하고 그 기록을 outcome STALE_STOPPED로 닫는다(그 회차는 거기서 끝).
  그 밖의 VM_NOT_OFF·DISK_ATTACHED는 지금처럼 멈춤만(사장 정비 중일 수 있음).
- 5·8-1단계 state 틀에 방 AutomaticStartAction을 [string]으로 더해 'Nothing'이 아니면 ABORT:AUTO_START
  (회사PC가 실행 중 재부팅되면 방이 시간대 밖에서 혼자 켜지는 길).
```
- 시험: Start-VM rc≠0인데 다음 state가 Running → stop 1번 → Off → detach. stop 뒤에도 Running → detach 0번·`ABORT:STOP_FAILED`. 죽은 기록 + Running → stop·detach·`STALE_STOPPED`. 죽은 기록 + Off·디스크 붙음 → stop 0번·detach·`STALE_STOPPED`. 죽은 기록 없는 Running → `VM_NOT_OFF`·stop 0번. AutomaticStartAction 'StartIfRunning' → `AUTO_START`·바꾸는 틀 0번. '고를 job 없음 → NO_JOB·틀 0번'(117행)은 '죽은 기록이 없을 때'로.

### G7. 지시문에서 함께 고칠 행 (옛 문안이 새 문안과 부딪힘)

| 지시문 행 | 지금 | 고칠 것 |
|---|---|---|
| 5·26·34·123 | '새 파일만', 'groom-io 파일·설정 수정 0' | 'unpack.py --disk-dir 인자 1개만 예외'(G2) |
| 58·109·151 | 'Stop-VM은 시간 초과 틀 하나', 'start 뒤 실패면 stop 없음', '시간 초과 때만' | 'stop 틀은 하나, 부르는 곳은 시간 초과·start 뒤 실패·죽은 실행'(G6) |
| 59·82·84·143 | 기록 위치 record_dir, unpack 호출 | AdminDir\records, 꺼내기는 room-io가 `--disk-dir`로(G2·H1) |
| 60 | up() 서명 | admin_dir 추가(G2) |
| 68·107 | OUT_DISK_DIRTY | 뺌, STAGE·AUTO_START·STOP_FAILED·STALE_STOPPED 추가 |
| 92·94 | --config·--up-config 선택 | 필수(G4) |
| 98~101·118 | Interactive, 저장소 원본과만 대조, 시간 한도 = 구간 길이 | G3·G5 |
| 114 | '(max+5)분' | '(max+15)분'(G6) |
| 132(d) | 등록 → 해시 대조 → --preflight 순서 | P1·P2를 설치 전에, 손 미리 보기 줄은 G3의 줄 |
| 147·152·156 | Judge 1번 '새 파일 5개', 5-1 'Interactive·시스템 계정 없음', allowed_paths | '새 파일 5개 + unpack.py 인자 1개', 'SYSTEM·ServiceAccount·Highest, 비밀번호 없음', allowed_paths에 unpack.py |

## 3. 병합 뒤·설치 한 줄 전 조건 P1~P2

- **P1 권한 경로 6줄**: 수동 경로(작업 트리 Builder + 별도 Judge + 사장 병합, CLAUDE.md 152~154행)로 `tools/dev_pipeline/authority-paths.txt`에 넣는다. 병합 뒤라 파일이 있어 파이프라인 시험(2138~2141행)이 통과한다.
```
# Gemini room launcher, run by an elevated Windows task (groom-up, 2026-12-14)
manage-us-stock-strategy/scripts/gemini_room_up.py
manage-us-stock-strategy/scripts/gemini_room_common.py
manage-us-stock-strategy/scripts/register_gemini_room_task.ps1
manage-us-stock-strategy/assets/gemini-room-config.json
manage-us-stock-strategy/assets/gemini-room-up-config.json
manage-us-stock-strategy/tests/test_gemini_room_up.py
```
- **P2 방 정비 1번**(사장 관리자 창 + 방 안): `Set-VM -Name 'Ubuntu 22.04 LTS' -AutomaticStartAction Nothing` → 방 켜서 읽기 `id room`·`sudo -l -U room`·`ls -l /etc/sudoers.d`·`snap list lxd` → `sudo gpasswd -d room lxd`, NOPASSWD 줄이 있으면 지움 → agy 화면 없는 실행 1번(M3-3과 같게) → 끔 → 기존 `clean-room-v1` 지우고 같은 이름으로 다시 만듦 → 만든 시각을 설계 4-1절에 적음 → 향상된 세션 끔 확인.

## 4. 켜기 전 조건 H1~H3 (큐는 막지 않음)

- **H1 넣기·꺼내기·알림(④)**: 보통 권한 작업 room-io + host-status 한 줄. 큐 한도 카드가 먼저.
- **H2 작업 권한 시험**: 설치 뒤 보통 PowerShell 창(관리자 아님)에서 `Start-ScheduledTask -TaskName InvestmentV2-GeminiRoomUp`와 `Disable-ScheduledTask -TaskName InvestmentV2-GeminiRoomUp`가 둘 다 오류로 끝나고 작업 상태가 안 바뀌어야 한다('찾을 수 없음'도 통과). 실행되면 시간대 밖이라 `TIME_WINDOW`로 끝나고(무해), 꺼지면 사장 관리자 창에서 다시 켜고 7절 첫 조건으로.
- **H3 메모리 실측(⑥)**: G3의 손 미리 보기 줄을 5개 시간대에서 1번씩(평일 낮 포함) 돌려 free_mb를 적는다. 하나라도 3,584MB(3072+512) 아래면 시간대·하한을 다시 본다.

## 5. 권고(막지 않음)

- R1 방화벽 규칙 대조에 포트·주소 필터(`Get-NetFirewallPortFilter`·`Get-NetFirewallAddressFilter`를 cmdlet 목록에 추가). 지금은 규칙 범위가 좁혀져도 통과한다.
- R2 방 장치 대조: COM 포트 경로 비어 있음·DVD 경로 없음(`Get-VMComPort`·`Get-VMDvdDrive`).
- R3 지점 만든 시각을 띄우기 설정에 고정(`checkpoint_created_utc`, P2 뒤 값) → 다르면 `NO_CHECKPOINT`.
- R4 나중(수동 경로): devpipe가 새 줄의 `RunLevel Highest`·`ServiceAccount`를 권한 표지로 보게 해, 앞으로 관리자 작업이 일반 등급으로 들어오지 못하게.
- R5 켜진 동안 20초 확인에 남은 메모리도 읽어 512MB 아래가 3번 이어지면 stop(같은 stop 틀).

## 6. 남는 위험(알고 받는 것)

- 사장 계정 프로그램은 시간대 안에 pack.json·입력 디스크를 만들어 방에서 아무 코드나 돌릴 수 있다(room 권한, P2 전에는 root 가능성). 방 안 agy 로그인(사장 구독 계정, 14:40 카드로 위험 수락)을 읽을 수 있다. 같은 계정 로그인이 회사PC 쪽 agy·앱에도 있으면 새로 생기는 위험은 아니다(확인 필요).
- 실제 Hyper-V 응답 모양은 가짜로만 시험된다. 첫 손 미리 보기·V5가 첫 실측이고, Program Files 아래 VHDX 붙이기와 시스템 계정에서의 cmdlet 동작도 V5가 첫 확인이다.

## 7. 연결표 (G2·H1 반영 뒤 모양)

| ① 자료 | ② 만드는 곳 | ③ 읽는 점검 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 관리자 기록 up.json·up-abort | `gemini_room_up.py`(groom-up) → AdminDir\records | room-io(새, H1)가 읽어 workspace로 옮김 | DONE이면 꺼내기·검사 | host-status WARN(새 줄, H1) → 사장실 첫 답(지침 6절 ③) | 끊김(메울 변경: room-io + host-status 한 줄 · 승인: 큐 한도 카드·병합) |
| 사용자 in.vhdx·pack.json | `gemini_room_pack.py`(groom-io) | groom-up 4단계·stage | 해시가 다르면 안 켬 | 위 줄과 같음 | 끊김(같은 변경) |
| python 설치 폴더 권한 | 사장 관리자 설치(C:\Python315) | 등록 스크립트(G3)·up.py 시작 검사 | 쓰기 가능하면 등록 안 함 | 설치 한 줄 출력 → 사장실 | 연결(G3 뒤) |
| 방 자동 켜짐·지점 | 사장 정비(P2) | up.py 5·8-1단계(G6) | 다르면 안 켬 | 관리자 기록 → H1 길 | 끊김(H1과 같음) |

## 8. 따로 발견한 것

- 회사PC `docs/claude/gemini-room-impl-design-2026-12-14.md`가 17,553B(md5 e29c5aaf…, 137행)로 4-1절이 없다. 프로젝트 사본은 20,575B(md5 956dc7be…, 4-1절 있음). 둘 다 2026-12-14 18:54 KST에 쓰였다. `_pending/groom-m3-1214.txt`가 지금 커밋되면 4-1절(M2·M3 실측)이 git에 남지 않는다 → 구현 스레드가 사본으로 다시 써야 한다.

## 9. 결론을 바꿀 조건

- H2에서 보통 창이 작업을 바꿀 수 있음 → 작업 보안 설정을 직접 지정하는 안으로 다시 검토.
- Hyper-V가 Program Files 아래 VHDX를 못 붙임 → AdminDir를 C:\ProgramData 아래(소유자·권한 검사 그대로)로.
- 시스템 계정에서 Hyper-V·방화벽 읽기 cmdlet이 안 됨 → 사장 계정 + 가장 높은 권한으로 돌아가되 G4는 그대로.
- C:\Python315가 나중에 사용자 쓰기 가능으로 바뀜 → 등록 다시 금지.

## 10. 재검토 기록

- [등급 A] 조언(Fable · high) 1번 — CLAUDE.md V5 내장 재검토 겸(fable-advisor 2번). 8건: 결론 바뀜 3(죽은 실행 정리에 떼기·한도 숫자 통일, 관리자 디스크 만들기, 권한 경로 6줄을 병합 뒤로) · 정정 4(함께 고칠 행 표·Judge 7번 문구, python 폴더 검사·손 미리 보기 줄, 등록 스크립트 자기 해시는 한 줄에서·경로 따옴표, --disk-dir 검증·시험 위치) · 확인 필요 묶음 1(환경 변수 더함·시험 문구·H2 문구 반영, 자동 켜짐은 권고가 아니라 G6로 올림) · 미반영 0. 반영 전 원문 확인: unpack.py 197~216행, test_dev_pipeline.py 2122~2141행, pythonw.exe 있음, 지시문 해당 행. (작업자 약 20만 토큰, 7.6분)
- 검토 완결: 원문 확인 22/31 · 내장 재검토 1회(반영 8건) · 미해결 0 · 확인 필요 9(lxd 설치 여부, NOPASSWD 유무, 작업 실행 권한(두 계정), 시스템 계정 cmdlet 동작, FreePhysicalMemory 뜻, Hyper-V 관리자 묶음 위험 연구, 회사PC 쪽 같은 구글 로그인, Program Files VHDX 붙이기, 최소 환경 PowerShell) · 자료 시점 2026-12-14 19시대 KST(회사PC 읽기)·병합 5e1f049 · 바뀔 조건 9절.
