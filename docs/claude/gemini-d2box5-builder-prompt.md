---
id: gemini-d2box5-builder-prompt
title: "gemini-d2box5 Builder (수동 경로) — 자가 시험 T1 접속 대상을 이 망에서 열리는 주소로"
date: 2026-12-15
class: "authority(권한 일), 수동 경로(CLAUDE.md 152~155행). 사장 승인 카드 뒤 Builder → 별도 읽기 전용 Judge → 사장 PowerShell 병합"
source: "docs/claude/gemini-d2box5-proposal-2026-12-15.md · 2026-12-15 20:41 KST Donghan2 자가 시험 출력(verdict=BOX_UNPROVEN unproven=T1)"
authority: "키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · ps1·작업 스케줄러·LSA·icacls 실행 없음 · gemini_worker.py 수정 없음"
---

## 목표 (한 줄)

자가 시험 T1(상자 밖·안에서 외부 TCP 443 접속)의 대상이 고정 `1.1.1.1`인데, 이 회사망에서는 1.1.1.1:443이 열리지 않는다(2026-12-15 20:4x 사장 계정 실측: 1.1.1.1 연결 안 됨, www.microsoft.com·8.8.8.8 연결됨). 그래서 상자 밖 대조가 실패해 T1이 UNPROVEN이었다. T1 대상을 '부모가 방금 이름 풀이한 `www.microsoft.com`의 IPv4 주소'로 바꾸고, 풀이가 안 되면 `8.8.8.8`을 쓴다. 다른 것은 바꾸지 않는다.

```
자가 시험 부모(상자 밖, 탐침 전)
  → getaddrinfo(PUBLIC_NAME, 443, AF_INET, SOCK_STREAM) 첫 주소 = t1_ip  (실패 → "8.8.8.8")
  → 대조 실행·상자 실행 모두 --ip t1_ip
  → 결과 JSON에 "t1_ip" 기록
```

## 0. 시작

1. `git -C <본 저장소> rev-parse codex/master-recovery-expansion`이 `2714b48`로 시작하는 값인지 확인하고 전체 값을 적는다(다르면 멈추고 보고). 새 worktree(브랜치 `worktree-gemini-d2box5`, 기준 그 값), `git rev-parse HEAD` 확인.
2. 이 지시문·수정안은 커밋 전이다. 본 저장소 `docs/claude/`에서 **읽기만** 한다.
3. 기준선(글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"` 와 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*"` — 각 끝 3줄.

## 1. 바꿀 파일 (이 밖은 손대지 않는다)

| 파일 | 하는 일 |
|---|---|
| `manage-us-stock-strategy/scripts/gemini_d2_box.py` | 2절 |
| `manage-us-stock-strategy/tests/test_gemini_d2_box.py` | 3절 |
| `docs/claude/gemini-d2box5-report.md` | 새 보고(4절) |

## 2. 모듈 고침

1. `PUBLIC_IP` 상수 값을 `"8.8.8.8"`로 바꾸고 이름을 그대로 둔다(풀이 실패 때 쓰는 값).
2. 새 함수 `t1_target(resolver=socket.getaddrinfo)`: `resolver(PUBLIC_NAME, 443, socket.AF_INET, socket.SOCK_STREAM)`의 첫 결과 주소(문자열 IPv4)를 돌려준다. 예외·빈 결과·IPv4 꼴이 아닌 값이면 `PUBLIC_IP`.
3. 자가 시험 부모가 `probe_args`를 만들 때 `--ip`에 `t1_target()` 값을 넣는다(대조·상자 모두 같은 값). 결과 JSON에 `"t1_ip"` 키를 더한다(스키마 이름은 그대로 두고 키만 더함, 기존 키 바꾸지 않음).
4. 실측(허용되는 유일한 실제 호출): 사장 계정 일반 창에서 `t1_target()`을 한 번 부르고, 그 주소로 `connect(ip, 443)`을 한 번 해서 결과를 보고서에 적는다. 상자·자가 시험·ps1은 돌리지 않는다.
5. 판정 규칙·탐침 목록·상자 성질은 바꾸지 않는다.

## 3. 시험 (가짜만)

번호 43~46을 이름에 넣어 더한다.
43. 가짜 resolver가 `[(AF_INET, SOCK_STREAM, 6, "", ("13.107.1.1", 443))]`을 주면 `"13.107.1.1"`.
44. resolver가 `OSError`를 내면 `"8.8.8.8"`, 빈 목록이면 `"8.8.8.8"`, 주소가 IPv4 꼴이 아니면 `"8.8.8.8"`.
45. 자가 시험 부모 경로가 `--ip` 값으로 `t1_target()` 결과를 쓴다(기존 시험의 가짜 api·가짜 실행 틀을 써서 probe_args를 확인; 틀이 없으면 소스 글자 검사로 `"--ip", t1_target` 꼴을 확인하고 그 사실을 보고서에 적음).
46. `PUBLIC_IP == "8.8.8.8"`, `"1.1.1.1"` 글자가 모듈에 없음.
- 기존 시험 중 1.1.1.1을 기대하던 것은 기대값만 고치고 이름을 보고서에 적는다.
- 돌리는 명령: 0절 3번 두 줄(글자 그대로).

## 4. 보고 `docs/claude/gemini-d2box5-report.md`

(a) 기준 커밋·브랜치 (b) `git diff --ignore-cr-at-eol --stat`과 새 파일 목록 (c) 0절 3번 기준선과 끝난 뒤 같은 두 명령의 끝 3줄 — 직접 돌린 출력 (d) 2절 4번 실측 결과 그대로 (e) 시험 43~46 대응표·기대값 고친 시험 (f) 하지 않은 것 (g) `## 연결표`(맨 끝, 파일:행): 자료 = `t1_target` 줄, 읽는 점검 = 판정 함수의 T1 처리 줄, 바뀌는 행동 = `docs/claude/gemini-d2box5-proposal-2026-12-15.md:<'## 3.' 줄>`(본 저장소에서 줄 번호를 읽음), 끊김 알림 = Donghan2 창 출력 → 실행 스레드가 사장실 보고. 해시 값은 쓰지 않는다.

## 5. 지켜야 할 것

커밋·푸시·병합·dev-run·dev-merge·dev-queue·예약·설정 변경 없음. 2절 4번 실측 외 실제 호출 없음. 상자·ps1·LSA·작업 스케줄러·icacls·관리자 명령·agy 실행 없음. 주문·키움 도구 없음. 바꾸는 파일은 1절 세 개뿐. 막히면 고치지 말고 멈추고 보고.
