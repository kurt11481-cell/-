# gemini-d2box5 독립 Judge 보고 (읽기 전용)

- 지시문: 본 저장소 `docs/claude/gemini-d2box5-judge-prompt.md`(커밋 전, 읽기만). 함께 읽음: `gemini-d2box5-builder-prompt.md`, `gemini-d2box5-proposal-2026-12-15.md`, `CLAUDE.md`.
- 대상: worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\gemini-d2box5`, 브랜치 `worktree-gemini-d2box5`, HEAD = `2714b48abc94337de8a550a6bf65e1cc6915347d`(기준과 같음).
- 작성: 2026-12-15 KST, Builder와 다른 세션. 이 파일 밖은 고치지 않음. 커밋·병합·상자·ps1·스케줄러·agy·키움 없음.

## 항목별 판정

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | 범위: 바뀐 파일 = 지시문 1절 세 개, HEAD = 기준, 두 ps1·`gemini_worker.py`·`authority-paths.txt` 변경 없음 | PASS | `git status --porcelain` = `gemini_d2_box.py`(M), `test_gemini_d2_box.py`(M), `docs/claude/gemini-d2box5-report.md`(??) 뿐, `__pycache__` 없음. `git diff --quiet 2714b48 -- tools/ .../gemini_worker.py .../scripts/*.ps1` → 변경 없음. HEAD = 기준 |
| 2a | `t1_target`: IPv4 꼴 검사, 예외·빈 결과·이상한 값 → `PUBLIC_IP` | PASS | `gemini_d2_box.py:826-829`(`_is_ipv4`: 점 네 칸·각 ≤255), `:832-840`(`resolver(PUBLIC_NAME, 443, AF_INET, SOCK_STREAM)` 첫 주소, `except Exception` → `PUBLIC_IP`, IPv4 꼴 아니면 `PUBLIC_IP`). 빈 목록은 `results[0]` IndexError → 예외 경로 |
| 2b | `PUBLIC_IP = "8.8.8.8"`, 이름 그대로 | PASS | `gemini_d2_box.py:477` |
| 2c | `--ip`가 대조·상자 모두 같은 값 | PASS | `:912-915` 한 번 정해 `probe_args`에 넣음 → 대조 `control(probe_args)`와 상자 `argv = [...] + probe_args`가 같은 목록 사용 |
| 2d | 결과 JSON에 `t1_ip`만 더함, 스키마 이름·기존 키 그대로 | PASS | diff상 기록에 `"t1_ip": t1_ip`(`:979`) 한 줄만 추가 |
| 2e | 판정 규칙·탐침 목록·상자 성질 줄 불변 | PASS | `git diff 2714b48 -- gemini_d2_box.py` 덩어리 4개뿐(상수, 새 함수 2개, selftest 인자·`t1_ip`·결과 키). `judge`(`:679`)·`expected_probes`·`PROBE_SCRIPT`·`run_boxed`·ctypes 층 변경 없음 |
| 3 | 보고서 (d) 실측, 그 외 실제 호출 흔적 없음 | PASS | 보고서 (d): `t1_target 104.76.80.143 resolved`, `connect_443 ok`(20:46:40 KST). 시험 틀이 `box.t1_target`을 가짜로 바꿔 시험 중 실제 이름 풀이 없음(`test_gemini_d2_box.py` `SelftestRunBase.setUp` 추가 줄). 다른 실행 흔적(결과 파일·상자 폴더) worktree에 없음 |
| 4 | 시험 두 명령 직접 실행 OK·건너뛰기 아님, 시험 43~46 있음 | PASS | 내가 직접 실행: `-p "test_gemini_d2_box*"` → `Ran 69 tests … OK`(skipped 표시 없음), `-p "test_language_contract*"` → `Ran 2 tests … OK`. `-v`로 T43·T44·T45(2개)·T46 모두 `ok` 확인 |
| 4b | 기대값 고친 기존 시험은 1.1.1.1→새 값 변화에 따른 것뿐 | PASS(아래 판정 1) | 기존 시험 수정은 T14 한 곳(`t1_ip` 추가 때문)과 `SelftestRunBase.setUp`(가짜 대상 주입, 기대값 변경 없음) |
| 5 | 보고서 (c) 직접 돌린 출력, `## 연결표` 파일:행 일치 | PASS | (c) 수치가 내 실행과 같음(69/2 OK). 연결표: `:832` = `def t1_target`, `:912` = `t1_ip = target()`, `:979` = `"t1_ip": t1_ip`, `:715` = `if control != "ok":`, `:679` = `def judge`, 수정안 `:16` = `## 3. 결과를 보고 하는 일` — 모두 실제 줄과 맞음 |

## Builder가 판정을 맡긴 두 가지

1. **T14 예외('결과 파일에 IP 없음' → `t1_ip` 하나만 예외)** — PASS. 고친 시험(`test_gemini_d2_box.py` T14)은 `data.pop("t1_ip")`가 가짜 값과 같은지 확인한 뒤, 나머지 기록을 다시 JSON으로 만들어 기존 검사 전부(경로 글자, `127.0.0.1`, `PUBLIC_IP`, 계정명, `agy.exe`, 임시 폴더, **IP 꼴 정규식 `\b\d{1,3}(\.\d{1,3}){3}\b`**)를 그대로 돈다. 따라서 결과에 남는 IP는 `t1_ip` 한 칸뿐이고 루프백·LAN 수신기 주소 등 내부 주소 검사는 약해지지 않았다. 남는 값은 부모가 방금 풀이한 공개 이름(`www.microsoft.com`)의 주소라 비밀이 아니다. 다만 아래 권고 R1(사설 주소가 들어올 가능성) 참고.
2. **`selftest(..., target=None)`** — PASS. 실제 실행 경로의 유일한 호출 `gemini_d2_box.py:1433` `selftest(args.out, args.agy, args.expect_user, deny_pairs)`는 `target`을 넘기지 않으므로 `:886` `target = target or t1_target`으로 항상 실제 `t1_target`. 넘긴 값이 IPv4 꼴이 아니어도 `:913-914`에서 `PUBLIC_IP`로 되돌림. 저장소 안 다른 호출 없음(grep).

## 권고 (FAIL 아님)

- R1. `t1_target`은 IPv4 꼴만 보고 사설·루프백·링크로컬 여부는 보지 않는다. 회사 DNS가 `www.microsoft.com`을 내부 프록시 등 사설 주소로 돌려주면 T1이 '외부' 대신 '내부' 접속을 재고, 결과 파일에 사설 주소가 남는다. 이 PC 실측(104.76.80.143, 공개 주소)에서는 해당 없음. 다음 손볼 때 `ipaddress.ip_address(x).is_global`이 아니면 `PUBLIC_IP`로 되돌리기를 권함.
- R2. `lan_address()`(`:815`)도 `PUBLIC_IP`를 쓰므로 LAN 주소 고르기 기준이 `8.8.8.8:53`으로 바뀜. UDP connect는 패킷을 보내지 않고 경로만 고르므로 동작 같음(Builder 보고 (b)4와 같은 판단).
- R3. 기본 `getaddrinfo`에는 시간 제한이 없다. DNS가 멈추면 자가 시험 부모가 그만큼 기다린다(무한은 아님, OS 제한). 자가 시험은 사람이 창에서 1회 돌리는 것이라 위험 낮음.

## 하지 않은 것

상자·자가 시험·ps1·스케줄러·관리자 명령·agy 실행, 실제 네트워크 호출, 커밋·병합·dev-run, 키움 도구·주문, 이 파일 밖 수정.

VERDICT: PASS
