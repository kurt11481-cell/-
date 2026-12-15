# gemini-d2box5 Builder 보고 — 자가 시험 T1 접속 대상 고침 (수동 경로)

- 지시문: 본 저장소 `docs/claude/gemini-d2box5-builder-prompt.md`(커밋 전, 읽기만) · 수정안 `docs/claude/gemini-d2box5-proposal-2026-12-15.md`
- 작성: 2026-12-15 20:4x KST, Builder 세션(worktree). 커밋·푸시·병합 하지 않음.

## (a) 기준

- 기준 커밋: `2714b48abc94337de8a550a6bf65e1cc6915347d` (`codex/master-recovery-expansion`, 지시문 0절 1번 확인 — `2714b48`로 시작)
- 브랜치: `worktree-gemini-d2box5`, worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\gemini-d2box5`, `git rev-parse HEAD` = 위 값

## (b) 바뀐 것

`git diff --ignore-cr-at-eol --stat`:

```
 manage-us-stock-strategy/scripts/gemini_d2_box.py  | 28 +++++++++--
 .../tests/test_gemini_d2_box.py                    | 54 ++++++++++++++++++++++
 2 files changed, 79 insertions(+), 3 deletions(-)
```

새 파일: `docs/claude/gemini-d2box5-report.md`(이 보고) 하나.

모듈 고침 요지(`gemini_d2_box.py`):
1. `PUBLIC_IP = "8.8.8.8"`(이름 그대로, 풀이 실패 때 값).
2. 새 `_is_ipv4(text)`(점 네 칸·각 0~255)와 `t1_target(resolver=socket.getaddrinfo)` — `resolver(PUBLIC_NAME, 443, AF_INET, SOCK_STREAM)` 첫 결과의 주소, 예외·빈 결과·IPv4 꼴 아님 → `PUBLIC_IP`.
3. `selftest(..., target=None)` 인자 추가(기본 `t1_target`, 시험이 가짜를 넣는 자리). 부모가 탐침 전에 한 번 불러 `t1_ip`를 정하고(IPv4 꼴 아니면 `PUBLIC_IP`), 대조·상자 `probe_args`의 `--ip`에 같은 값을 넣는다. 결과 JSON에 `"t1_ip"` 키 추가(스키마 이름 `gemini-d2-boxtest-2` 그대로, 기존 키 그대로).
4. 판정 규칙·탐침 목록·상자 성질은 바꾸지 않음. 참고: `lan_address()`의 UDP connect(패킷 안 보냄, 경로 고르기만)도 `PUBLIC_IP`를 쓰므로 이제 `8.8.8.8:53`을 기준으로 LAN 주소를 고른다(동작 같음).

## (c) 시험 — 직접 돌린 출력 끝 3줄

기준선(고치기 전, 2714b48):

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
----------------------------------------------------------------------
Ran 64 tests in 3.692s
OK

python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*"
----------------------------------------------------------------------
Ran 2 tests in 0.823s
OK
```

고친 뒤:

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
----------------------------------------------------------------------
Ran 69 tests in 4.706s
OK

python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*"
----------------------------------------------------------------------
Ran 2 tests in 0.021s
OK
```

(첫 실행에서 시험 46이 실패: 내가 새 함수 설명에 옛 주소 글자를 적어 둔 탓. 설명 글을 고친 뒤 위 결과.)

## (d) 2절 4번 실측 (사장 계정 일반 창, 1회)

`t1_target()` 한 번 + 그 주소로 TCP 443 `connect` 한 번(제한 5초). 출력 그대로:

```
time_kst 2026-12-15 20:46:40
t1_target 104.76.80.143 resolved
connect_443 ok
```

→ 이 망에서 www.microsoft.com 풀이 주소의 443이 열린다. 상자 밖 대조 T1이 ok가 될 조건이 맞다. 상자·자가 시험·ps1은 돌리지 않았다.

## (e) 시험 43~46 대응표

| 번호 | 시험 | 확인하는 것 |
|---|---|---|
| 43 | `T43T1TargetResolved.test_first_ipv4_from_resolver` | 가짜 resolver `[(AF_INET, SOCK_STREAM, 6, "", ("13.107.1.1", 443))]` → `"13.107.1.1"`, 호출 인자 `(PUBLIC_NAME, 443, AF_INET, SOCK_STREAM)` |
| 44 | `T44T1TargetFallback.test_error_empty_or_not_ipv4_gives_fallback` | `OSError` → `"8.8.8.8"`, 빈 목록 → `"8.8.8.8"`, IPv6·999.1.1.1·이름·빈 글자·None → `"8.8.8.8"` |
| 45 | `T45SelftestUsesT1Target.test_control_and_box_use_the_resolved_ip`, `.test_given_target_and_bad_target` | 기존 가짜 대조·가짜 실행 틀(`SelftestRunBase`)로 대조 `probe_args`와 상자 argv의 `--ip`가 `t1_target()` 값이고 결과 `t1_ip`가 같음. 주어진 target이 IPv4 꼴이 아니면 `8.8.8.8` (틀이 있어 소스 글자 검사는 쓰지 않음) |
| 46 | `T46FallbackConstant.test_public_ip_and_no_old_address` | `PUBLIC_IP == "8.8.8.8"`, 옛 주소 글자가 모듈에 없음 |

기대값을 고친 기존 시험:
- `T14ResultHasNoPaths.test_no_path_ip_or_account` — 원래 '결과에 IP 꼴 글자가 하나도 없음'을 본다. 지시문이 결과에 `t1_ip`를 더하라고 해서 그대로 두면 깨진다. 고침: `t1_ip`를 꺼내 가짜 값(`13.107.1.1`)과 같은지 확인한 뒤, 나머지 기록에 대해 기존 검사(경로·루프백·계정명·IP 꼴 없음) 그대로. **Judge 확인 요청:** 결과 파일에 공개 주소 하나(T1 대상)가 남는 것이 '결과에 경로·IP 없음' 원칙의 예외로 맞는지.
- 시험 틀 `SelftestRunBase.setUp` — 시험 중 진짜 이름 풀이를 막으려고 `box.t1_target`을 가짜(`13.107.1.1`)로 바꾸고 끝나면 되돌림. 이 틀을 쓰는 모든 자가 시험(T10·T14·T15·T18·T21·T23 등)에 적용. 기대값 변경 없음.

## (f) 하지 않은 것

커밋·푸시·병합·dev-run·dev-merge·dev-queue·예약·설정 변경. 상자 실행·자가 시험·ps1·LSA·작업 스케줄러·icacls·관리자 명령·agy 실행. 키움 도구·주문. 정책·상태·일지·원장·카드 쓰기. `gemini_worker.py` 수정. 1절 세 파일 밖 수정. 2절 4번 외 실제 네트워크 호출.

## 연결표

| 칸 | 내용 | 원문(파일:행) | 상태 |
|---|---|---|---|
| 자료 | `t1_target` 풀이 → 결과 `t1_ip` | `manage-us-stock-strategy/scripts/gemini_d2_box.py:832`(함수), `:912`(부모가 한 번 정함), `:979`(결과 키) | 연결 |
| 읽는 점검 | 판정 함수의 T1 처리(대조 ok 아니면 UNPROVEN, 상자 막힘이면 proven) | `manage-us-stock-strategy/scripts/gemini_d2_box.py:715`(`if control != "ok"` → unproven), 판정 함수 `:679` | 연결 |
| 바뀌는 행동 | BOX_PASS + 경계 HOLDS → 본 자동화 조각 착수 / 그 밖 → 켜기 멈춤 | `docs/claude/gemini-d2box5-proposal-2026-12-15.md:16`('## 3.') | 연결 |
| 끊김 알림 | Donghan2 창 출력 → 실행 스레드가 사장실 보고 | `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1`(출력 줄) | 연결(1회, 사람 보고) |
