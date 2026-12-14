# Gemini 작업방 구현 설계 — 넣기·띄우기·꺼내기 (2026-12-14)

- 걸음: 큰 일 세 걸음 중 ② 구현(Opus · high). 설계 원문 = gemini-collab-redesign-2026-12-14.md 5-0·5-0-1·5-0-2·5-0-3절, 조건 = gemini-workroom-xreview3-2026-12-14.md C1~C8, 실측 = gemini-workroom-measure-2026-12-14.md 10~13절, 허용 명단 = gemini-share-manifest-draft-2026-12-14.md(29개).
- 근거 승인(원문 확인: active-decisions.md 250행 `gemini-collab-1214` 덧붙임 16:32): 사장 카드 16:32:46 '개발 시작(개발 큐 3건 한도)' = 넣기·띄우기·꺼내기 지시문 작성·개발 큐 등록까지. 16:32:49 '29개 승인' = 허용 명단.
- 이 문서가 하지 않는 것: 켜기(방에 회사 파일을 넣는 첫 실제 작업), 띄우기 관리자 방법의 권한 승인(K3 — 방법은 17:16 카드로 ㉢ 결정, 3-1절), 사전 등록 고정, 예약 변경, 방 설정 변경.

## 0. 결론

**방 쪽 프로그램을 5개 모듈로 나누고, 개발 큐 2건(+예비 1건)으로 만든다. 첫째(groom-io: 넣기·꺼내기·나온 뒤 검사·방 안 실행기)는 관리자 권한이 없는 순수 파이썬이라 지금 올린다. 둘째(groom-up: 띄우기)는 Hyper-V 관리자 명령을 부르므로 관리자 예약 작업(㉢, 사장 카드 17:16)으로 돌리므로 Opus · xhigh 교차 검토와 권한 승인(K3) 뒤에 올린다.**

```
회사PC                                                 작업방(가상 PC)
  │
  ① 넣기 pack ── 명단 해시 대조·검사 → 입력 디스크(in.vhdx)에 tar 한 덩이
  │                                          │
  ② 띄우기 up (관리자) ─ 시각·메모리 확인       │
  │   → 지점 되돌리기 → 허용 2줄 다시 → 규칙 대조 │
  │   → 디스크 2개 붙임 → 켬 ───────────────────▶ 부팅 → 방 안 실행기
  │                                          │   in 디스크 tar 풀기 → agy 작업
  │                                          │   → 결과를 out 디스크에 tar
  │   ◀──────────────── 방이 스스로 꺼짐 ──────┘   → 끔
  │   → 디스크 떼기
  ③ 꺼내기 unpack ─ out.vhdx를 '파일로' 읽음(붙이지 않음), 일반 파일만
  │
  ④ 나온 뒤 검사 gate(B2) → 통과면 묶음(patch)·보고 → Claude 판정(B3) → 개발 큐 '붙이고 시험만'
```

## 1. 주요 선택과 이유

| 선택 | 고른 것 | 버린 것 | 이유 |
|---|---|---|---|
| 넣는 길(C4) | **입력 디스크에 tar를 그대로 씀**(파일 시스템 없음). 방은 `tar -xf /dev/sdX` | Copy-VMFile | Copy-VMFile은 방 안 게스트 서비스(hv_fcopy)가 필요한데 이 Ubuntu에 있는지 확인 필요, 관리자 명령이 하나 더 는다. tar 디스크는 디스크 파일만 쓰면 되어 관리자 권한이 필요 없다 |
| 꺼내는 길(C4·B6) | **결과 디스크(out.vhdx)를 회사PC가 붙이지 않고 파일로 읽어** 파이썬이 tar를 푼다 | 결과 디스크를 회사PC에 붙여(Mount-VHD) 읽기 | 붙이면 방이 만든 파일 시스템을 Windows가 해석한다(xreview3 C4 '남는 위험'). 파일로 읽으면 그 위험이 없어지고 관리자 권한도 필요 없다. 바로가기·특수 파일은 tar 항목 종류로 걸러진다(S6) |
| 디스크 형식 | **고정 크기 VHDX**(in 32MiB, out 48MiB, 사장이 New-VHD -Fixed로 1번 만듦) | VHD | 2세대 가상 PC는 VHDX만 붙는다(Microsoft 문서). 고정 VHDX의 데이터 자리를 파이썬이 명세(MS-VHDX)대로 찾고, 블록이 한 줄로 이어지지 않으면 멈춘다(fail-closed) |
| 결과 모양 | **바뀐 파일 통째**(+보고·시험 기록). 묶음(patch)은 회사PC가 보낸 사본과 비교해 만든다 | 방이 만든 git patch | 방이 만든 patch는 바로가기·이름 바꾸기·권한 바꾸기를 담을 수 있다. 통째 파일은 '보낸 파일 고침 + 허용 폴더 새 파일'만 표현한다. B2의 '기준에 그대로 붙는가'는 보낸 사본 해시로 대신한다 |
| 방 안 실행 | **부팅 때 도는 아주 작은 시동 줄(1번 설치)** + 실행 내용은 입력 디스크의 run.sh(저장소 코드) | 사장이 방 안에서 손으로 명령 | 방 안 붙여넣기가 꺼져 있다(C5). 시동 줄은 정비 때 1번만 넣고, 실제 순서는 저장소의 검토된 스크립트가 매번 들어간다 |
| 깨끗한 상태(C3) | 실행마다 지점 되돌리기. 시동 줄을 넣은 뒤 지점을 새로 만든다(이름 `clean-room-v1`) | 홈만 비우기 | xreview3 C3 |
| 사내망(C1) | 기본 스위치 + 실행마다 문 주소 /32 UDP 53·67 허용 2줄을 다시 넣고, **켜기 전에 ACL 8줄·방화벽 규칙 2개·향상된 세션 끔을 읽어 대조, 하나라도 다르면 켜지 않음** | 고정 주소 NAT | 이 PC에서 NAT가 안 됨(measure 13절) |
| 시각·메모리(C6) | 허용 시간대(KST) 안에서만, 끝날 시각까지 포함. 시작 때 회사PC 남은 메모리 하한(값은 groom-up 설정, 실측 근거: 방 2GB 켠 채 남은 약 1.7GB — 평소 값 확인 필요) | 예약 표를 매번 읽기 | 예약 표(README)는 글 표라 기계 판독이 약하다. 시간대는 설정 파일에 고정하고 예약이 바뀌면 이 파일도 바꾼다(아래 5절 끊김) |

## 2. 모듈 5개 (기능별, 지침 8절 ①)

| 모듈 | 파일(manage-us-stock-strategy/scripts/) | 하는 일 | 관리자 | 큐 |
|---|---|---|---|---|
| 공용 | `gemini_room_common.py` | 설정 읽기·검증, 고정 VHDX 데이터 자리 찾기·읽기·쓰기, 기록 경로, 개인 낱말·비밀 모양 검사 | 아님 | groom-io |
| 넣기 | `gemini_room_pack.py` | 작업 명세 읽기 → 명단 대조(경로·sha256·금지 경로) → 검사 → tar → in.vhdx, out.vhdx 0으로 지움 → pack.json | 아님 | groom-io |
| 방 안 실행기 | `gemini_room_guest.sh` | (방 안, root) 작업 폴더 만들기 → room 사용자로 agy → 바뀐·새 일반 파일만 모음 → out 디스크에 tar → 끔 | — | groom-io |
| 꺼내기 + 나온 뒤 검사 | `gemini_room_unpack.py`, `gemini_room_gate.py` | out.vhdx 파일 읽기 → tar 일반 파일만 → 기록 폴더 / B2 검사 → gate.json·bundle.patch·report.txt | 아님 | groom-io |
| 띄우기 | `gemini_room_up.py` | 시각·메모리·디스크 확인 → Restore-VMCheckpoint → 되돌린 뒤 상태 다시 확인 → ACL 허용 2줄 다시·전체 대조 → 디스크 붙임 → Start-VM → 꺼짐 기다림(넘으면 강제 끔) → 디스크 뗌·확인 → up.json에서 끝. **꺼내기·검사는 관리자로 돌리지 않는다**(방 산출물 해석은 일반 권한으로 따로) | **필요** | groom-up |

설정은 두 파일: 문 규격 `manage-us-stock-strategy/assets/gemini-room-config.json`(groom-io), 띄우기 전용(시간대·메모리·ACL·방화벽) `manage-us-stock-strategy/assets/gemini-room-up-config.json`(groom-up — xhigh 검토가 값을 고칠 수 있게 따로). 기록은 `workspace/outputs/gemini-room/<job_id>/`.

확장(지침 8절 ②): 방을 늘리면 설정에 방 하나 더(vm_name·디스크), 일 종류를 늘리면 작업 명세 `kind`와 gate의 허용 규칙 한 줄. 문 규격(tar 디스크 + pack/gate 기록)은 하나로 둔다.

## 3. 띄우기를 관리자 권한으로 돌리는 방법 — 사장 결정 ㉢

Hyper-V 명령(Restore-VMCheckpoint·Start-VM·ACL·디스크 붙이기)은 관리자다.

| 안 | 어떻게 | 좋은 점 | 나쁜 점 |
|---|---|---|---|
| **㉠ 실행마다 사장 관리자 창 한 줄(권장, 시범 3건 동안)** | 병합 뒤 사장실이 띄우기에 쓰는 파일 3개(`gemini_room_up.py`·`gemini_room_common.py`·`gemini-room-up-config.json`)의 sha256을 읽어 한 줄을 준다. 그 줄은 파일을 관리자만 쓸 수 있는 폴더로 복사한 뒤 사본의 해시를 대조하고, 맞을 때만 `python -I -S`(전체 경로)로 사본을 실행한다(사용자 폴더 파일 바꿔치기·같은 폴더 모듈 끼어들기 방지). 꺼내기·검사는 사장실이 일반 권한으로 | 상시 관리자 작업이 없다. 코드가 바뀌면 한 줄의 해시가 안 맞아 돌지 않는다 | 시범 1건마다 사장 손 1번 |
| ㉡ 사장 계정을 'Hyper-V Administrators' 묶음에 넣기 | 관리자 창 없이 띄우기 | 손 0 | 사장 계정으로 도는 모든 프로그램(개발 큐 Builder 포함)이 방 ACL을 지울 수 있다 → B1(사내망 차단)이 약해짐. 권하지 않음 |
| ㉢ 관리자 예약 작업(가장 높은 권한) 등록 | 자동 | 손 0 | 저장소 코드를 관리자로 상시 실행 = 권한 일. 띄우기 파일을 authority-paths에 넣는 수동 경로(tools/ 변경) + K3 + Opus xhigh 검토가 먼저. 시범 통과 뒤 따로 카드 |

처음 권장은 ㉠이었다(시범 3건뿐, 손 1번으로 권한 일을 피함). 사장은 17:11 "자동화 측면에서 가장 합리적인 방법은?", 17:15 "실행마다 관리자 창 한줄 방법과 관리자 예약 작업을 비교해줘"를 묻고 ㉢을 골랐다.

### 3-1. 사장 결정과 바뀌는 것

- 결정: 2026-12-14 17:16:57 KST 사장 결정 카드(cmsg_0137MRzn9nuDvvQmVxm6WeX9Cjk8W5ew1zWkvCPthjfHWL, 질문 '작업방 띄우기를 관리자 권한으로 어떻게 돌릴까요?', 고른 안 '관리자 예약 작업(나중)', 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH). 이 카드는 방법 선택이며 권한 승인(K3)·병합 승인이 아니다.
- 읽은 뜻(17:17 스레드에 알림): 시범도 예약이 준비된 뒤 시작한다(㉠ 손 실행 없음). 다르면 사장 말로 바로잡는다.
- ① 범위: groom-up에 등록 스크립트 `register_gemini_room_task.ps1`(새 파일)과 `--job auto`(허용 시간대에 새 pack이 없으면 아무것도 바꾸지 않고 `NO_JOB`)가 더해진다. 등록은 Builder가 아니라 사장이 관리자 창에서 설치 때 1번 한다.
- ② 회사의 첫 '가장 높은 권한' 작업: 지금 Windows 작업은 모두 `-RunLevel Limited`·`-LogonType Interactive`(register_auto_core_task.ps1:92, tools/register-dev-tasks.ps1:127). 새 작업은 `-RunLevel Highest`·`Interactive`(사장 로그인 중에만, 비밀번호 저장 없음)로 하고, 시스템 계정은 쓰지 않는 쪽을 기본으로 둔다(확정은 xhigh 검토).
- ③ 실행 파일 고정: 작업은 저장소 파일을 직접 돌리지 않는다. 관리자·시스템만 쓰는 폴더의 사본과 해시표를 쓰고, 실행 때마다 사본 해시를 대조한다. 코드가 바뀌면 사장이 관리자 창에서 '설치 한 줄' 1번(복사·대조·다시 등록).
- ④ python: 작업이 부르는 python.exe도 사용자가 쓸 수 없는 폴더여야 한다(사용자가 python을 바꾸면 관리자 권한을 얻음). 지금 설치 위치는 확인 필요 — 해결 전에는 등록하지 않는다(7절).
- ⑤ 권한 경로: 띄우기 파일·등록 스크립트를 `tools/dev_pipeline/authority-paths.txt`에 넣는 줄(보호 경로, 사장 손) 또는 CLAUDE.md 85행 수동 경로. CLAUDE.md 85행 K3 목록(주문 단계·주문 도구·한도·승인 상품·대조 불변식·킬 스위치)에 '상시 관리자 실행'이 글자로 있지는 않다 — 이 설계는 보수적으로 권한 일로 본다. 분류와 경로 확정은 xhigh 검토.
- ⑥ 세 고리: 넣기(일반 권한) → 띄우기(관리자 예약) → 꺼내기·검사(일반 권한). 넣기·꺼내기를 누가 부르는지(일반 권한 Windows 작업 추가 또는 사장실)와 실패 알림을 어디에 붙일지(결과 모음·host-status)는 xhigh 검토에서 정하고, 그 전까지 연결표에 끊김으로 둔다.
- 결정 기록(CLAUDE.md 85행 카드 조건): 2026-12-14 19:48:16 KST 사장 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX97oCX6UUz7tXMFuD9wehwr3, 제안 id groom-up-k3-1214, 고른 안 '승인하고 큐에 올리기', 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH(프로젝트 소유자) — 범위: groom-up(class authority, 지시문 md5 3f32cfce) 개발 큐 등록까지. 병합(-ApproveAuthority)·P1 권한 경로·설치 한 줄·켜기는 각각 따로.
- ⑦ 남는 관리자 창(사장 손): 큐 전 읽기 틀 4개 실제 응답 받기 1번, M2 디스크 만들기 1번, 병합 뒤 설치 한 줄 1번(코드가 바뀔 때마다 1번).

## 4. 첫 실제 작업 전에 끝낼 것 (순서)

```
groom-io 병합(사장 붙여넣기)
   ▼
M2 사장 관리자 창 1번: New-VHD -Fixed 2개(C:\gemini-room\disks\in.vhdx 32MB·out.vhdx 48MB)
   → 사장실이 pack을 '빈 작업'으로 돌려 VHDX 읽기·쓰기 확인(방은 안 켬)
   ▼
M3 방 정비(향상된 세션 잠깐 켬): 시동 줄 1번 넣기, agy 옵션 확인(--dangerously-skip-permissions·--print-timeout, 1.5.30에서) → 끔 → 지점 clean-room-v1 → 향상된 세션 끔
   ▼
groom-up(㉢): 관리자 창 읽기 틀 4개 실제 응답 → Opus xhigh 교차 검토(새 스레드) → 권한 승인(K3) 카드 → authority-paths 줄(사장 손) 또는 수동 경로 → 개발 큐 → 사장 병합(-ApproveAuthority) → 관리자 창 설치 한 줄(사본·해시·작업 등록)
   ▼
V5 회사PC 재부팅 뒤 예약 작업으로 띄우기 '빈 작업'(파일 0개, "hello.txt 쓰기") 1번 = 허용 2줄 자동 다시 넣기 확인 + S6 다시(방이 바로가기를 만들게 해 꺼내기가 거르는지)
   ▼
사전 등록(판정 잣대·시범 3건 견주기) 고정 → 켜기 카드(C8 문구) → 시범 1건
```

방 안 시동 줄(M3에서 넣음, 2026-12-14 18:52 KST — 처음 안의 `ExecStart` 한 줄짜리는 systemd `$` 풀이·여러 장치 일치를 피하려고 작은 스크립트로 바꿈):

```
/usr/local/sbin/groom-boot (root 소유, 755)
#!/bin/sh
D=$(lsblk -bdnpo NAME,SIZE | awk '$2==33554432{print $1}')
[ -n "$D" ] || exit 0
[ "$(printf '%s\n' "$D" | grep -c .)" -eq 1 ] || exit 0
rm -rf /run/groom
mkdir -p /run/groom
tar -xf "$D" -C /run/groom run.sh || exit 0
exec sh /run/groom/run.sh "$D"

/etc/systemd/system/groom.service (enabled)
[Unit]
Description=groom
Wants=network-online.target
After=network-online.target local-fs.target
[Service]
Type=oneshot
TimeoutStartSec=infinity
ExecStart=/usr/local/sbin/groom-boot
[Install]
WantedBy=multi-user.target
```

### 4-1. M2·M3 실측 기록 (2026-12-14 18:36~18:53 KST, 사장 손, 이 스레드가 결과를 읽음)

- groom-io 병합: 18:36 사장 "병합 완료", `workspace/outputs/dev-runs/LATEST.json` line `DEV-MERGE groom-io MERGED sha=5e1f049b mode=ff`(merged_at 09:36:33Z). 실행 기록: Judge 2회차 PASS, 전체 시험 새 실패 0, 4,924→5,001.
- M2 디스크: `C:\gemini-room\out\m2-vhd.txt` — in.vhdx VHDX Fixed Size 33554432 FileSize 37748736, out.vhdx Size 50331648 FileSize 71303168, 둘 다 LogicalSectorSize 512·PhysicalSectorSize 4096(Get-VHD BlockSize 칸은 0으로 표시). 일반 창 `gemini_room_pack.py --job m2check --check-disks` → `m2-check.txt`: in OK offset 4194304 length 33554432, out OK offset 4194304 length 50331648, status OK(데이터 자리가 한 줄로 이어짐 — 7절 첫 조건 해당 없음).
- M3-2 방 안 읽기(사장 붙여 넣은 출력 18:41): 방 사용자 이름이 이미 `room`(uid 1000, HOME /home/room) → 새 사용자 불필요. agy = /home/room/.local/bin/agy 1.5.30. 로그인 = 파일 `~/.gemini/antigravity-cli/antigravity-oauth-token-unified`(597B, 내용 안 읽음) — 키링 아님. `room`은 sudo·lxd 묶음에 들어 있음(lxd는 비밀번호 없이 방 안 root가 되는 길). 방 안 root도 회사PC ACL은 못 바꾸고 산출물은 어차피 믿지 않지만, 깊이 방어로 빼는 안을 groom-up xhigh 검토에 넣는다. 디스크: /dev/sda 12GB + snap loop들(32MB·48MB와 같은 크기 없음). tar 1.34, systemd 249.
- M3-3 화면 없는 agy(18:49): `/usr/local/bin/agy` → `/home/room/.local/bin/agy` 연결 후 `sudo env -i PATH=… runuser -u room -- timeout 300 agy -p "<hello.txt 만들기>" --dangerously-skip-permissions --output-format text --print-timeout 4m < /dev/null` → `DONE`, rc=0, hello.txt 2B. 방 안 실행기와 같은 조건(환경 비움·입력 없음·room)에서 묻지 않고 도구 사용 = 통과. 7절 둘째 조건 해당 없음.
- M3-4 시동 줄(18:52): 위 글 그대로 넣음, `enabled`, 입력 디스크 없이 `systemctl start groom` → status=0/SUCCESS 바로 끝.
- M3-5(18:53): `sudo poweroff` 뒤 Off에서 `Checkpoint-VM clean-room-v1`, `Set-VMHost -EnableEnhancedSessionMode $false`. `C:\gemini-room\out\m3-done.txt`: 지점 3개(자동 검사점 15:03:53, clean-login 16:12:25, clean-room-v1 18:53:37, 모두 Standard), EnableEnhancedSessionMode False, State Off, AutomaticCheckpointsEnabled False, MemoryMaximum 2147483648.
- P2 방 정비(2026-12-14 22:5x~23:28 KST, 사장 손, groom-up-xreview 208행): `Set-VM -AutomaticStartAction Nothing`. 방 안 읽기 — `room` 묶음 sudo·lxd 등, `sudo -l -U room` = (ALL : ALL) ALL에 비밀번호 물음(NOPASSWD 줄 없음), /etc/sudoers.d = README만, lxd 스냅 없음 → `sudo gpasswd -d room lxd`(id에서 lxd 빠짐 확인). agy 화면 없는 실행 1번(`sudo env -i PATH=/usr/local/bin:/usr/bin:/bin HOME=/home/room /usr/sbin/runuser -u room -- timeout 300 agy -p … --dangerously-skip-permissions --output-format text --print-timeout 4m < /dev/null`) → rc=0, /tmp/hello.txt `ok`, 지움. `sudo poweroff` 뒤 옛 지점 이름 바꿈 → `Checkpoint-VM clean-room-v1` → 옛 지점 지움. `C:\gemini-room\out\p2-done.txt`: 지점 3개(자동 검사점 15:03:53, clean-login 16:12:25, **clean-room-v1 23:28:04**, 모두 Standard), EnableEnhancedSessionMode False, State Off, AutomaticStartAction Nothing, AutomaticCheckpointsEnabled False. 병합 P1 = a4ffcdd(groom-p1-proposal-2026-12-14.md).
- 남은 것: 입력 디스크를 붙인 실제 부팅(시동 줄 → run.sh → 결과 디스크 → 꺼짐)은 아직 안 함 — groom-up(띄우기) 뒤 V5 빈 작업이 첫 확인. 15:03 자동 검사점은 쓰지 않음(지우기는 사장 손, 급하지 않음).

## 5. 연결표 (지침 8절)

| ① 자료 | ② 만드는 곳 | ③ 읽는 점검 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| pack.json(보낸 파일·빠진 파일·run_id) | gemini_room_pack.py(groom-io가 새로 만듦) | 띄우기(groom-up)가 run_id·입력 디스크 해시 대조 | 맞지 않으면 방을 켜지 않음 | up.json `outcome` + 사장 관리자 창 출력 → 사장실 판독 | 끊김(두 모듈 아직 없음 · 메울 변경: groom-io·groom-up · 승인: 병합) |
| gate.json·bundle.patch·report.txt | gemini_room_gate.py | 판정 Claude 스레드(묶음 전체 읽기, B3) | PASS면 개발 큐 '붙이고 시험만' 지시문 / REJECT면 반려 기록 | 판정 스레드 보고 → 사장실 | 끊김(판정 절차 문서 없음 · 메울 변경: 시범 전 gemini-job-rules.md에 '작업방 판정' 절, 문서 · 승인: 사전 등록 고정 카드) |
| 허용 시간대 | gemini-room-up-config.json `windows_kst` | 띄우기 시작 조건 | 밖이면 켜지 않음 | up.json `TIME_WINDOW` | 끊김(예약 표가 바뀌면 아무도 이 파일을 안 고침 · 메울 변경: scheduled-prompts README 변경 절차에 '작업방 시간대 대조' 한 줄, 문서 · 승인: 예약 변경 때 함께) |
| 방 ACL·방화벽 대조 | 띄우기 | 띄우기 자체(켜기 전) | 다르면 켜지 않음 | up.json `NET_MISMATCH` | 연결(groom-up 구현 뒤) |

## 6. 큐 순서 (devq-order-1208)

- 2026-12-14 16:4x KST 읽기: 큐 비어 있음, 마지막 run jscore-split(12/10 READY → 병합 e70b90a). 다른 스레드 대기: 'Gemini 범위 넓히기 개발 지시문'(sub5 초안, 큐에 안 올림, 12/23 전에는 gemini_worker.py 병합 안 함), '2027 휴장 달력 개발 지시문 준비'(검토 대기).
- groom-io는 gemini_worker.py·기존 파일을 건드리지 않는다(새 파일만). 그래도 run 중 문서 밖 병합이 들어오면 STOP_BASE_MOVED이므로, 올린 뒤 READY·병합까지 다른 스레드의 문서 밖 병합을 미루도록 코디네이터에 알린다.
- groom-up은 groom-io 병합 뒤(설정 파일·공용 모듈을 읽음).
- 예비 1건: 둘 중 하나가 BLOCKED·FAIL로 새 id가 필요할 때만. 3건을 넘기면 멈추고 보고(5-0 멈춤 규칙 ①).

## 7. 결론을 바꿀 조건

- M2에서 New-VHD -Fixed가 만든 VHDX의 데이터 블록이 한 줄로 이어지지 않음 → 넣기·꺼내기의 VHDX 읽기를 블록 표 따라가기로 고치는 예비 1건.
- (M3-3에서 통과 18:49) agy 판이 바뀌어 `--dangerously-skip-permissions`로도 도구 확인을 묻거나 print 모드에서 도구를 못 씀 → 방 안 실행기의 agy 줄만 고침(설정 값). agy는 스스로 업데이트하므로(~/.gemini/antigravity-cli/updater) 지점을 새로 만들 때마다 다시 잰다.
- 2GB 방에서 agy 작업이 40분 안에 끝나지 않음 → 시간 한도·시간대 다시.
- python이 사용자 쓰기 가능 폴더에 설치돼 있음(확인 필요) → 사본 해시 고정이 python 자체는 못 지킴. xhigh 검토에서 관리자 전용 python 또는 다른 길을 정하고, 정해지기 전에는 관리자 예약 작업을 등록하지 않는다.

## 8. 재검토 기록

- [등급 A] 조언(Fable · high) 1번, 2026-12-14 KST — 결론 바뀜 7(소스 계약 자기모순, CRLF, unpack 번호 이름 저장, 판정 속이기 글자, 띄우기 설정 분리·agy 옵션 설정화, 관리자 줄 빈틈·꺼내기 일반 권한, 되돌린 뒤 재확인) · 정정 1(지시문이 읽을 문서 _pending·연결표 6칸)+작은 정정 다수 · 미반영 0. 띄우기(groom-up)는 큐 전에 Opus · xhigh 교차 검토(새 스레드).
- 2026-12-14 17:16:57 KST 사장 카드 ㉢ → 1·3-1·4·7절과 groom-up 초안(범위·실행 방식·연결표) 고침. 조언 생략(이유: 방법 선택 기록과 순서 정리이며, 고친 초안은 큐 전 Opus · xhigh 교차 검토가 통째로 본다).
