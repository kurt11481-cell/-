---
id: groom-cn-judge-report
title: "groom-cn 독립 Judge 보고 (수동 경로, 읽기 전용)"
date: 2026-12-15
source: "본 저장소 docs/claude/groom-cn-judge-prompt.md, docs/claude/groom-cn-proposal-2026-12-15.md; 대상 Builder worktree .claude/worktrees/groom-cn (브랜치 worktree-groom-cn)"
---

Judge는 Builder와 다른 세션이다. 쓴 파일은 이 보고 하나(Judge 자기 worktree .claude/worktrees/groom-cn-judge, 기준 5601403)뿐이다.
행 번호는 Builder worktree 작업 트리 판(CRLF) 기준.

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | 변경 범위·HEAD | PASS | `git rev-parse HEAD` = 5601403e53b0729e65e7e70b3ec9423091c367c1. `git status --porcelain --untracked-files=all` = ` M manage-us-stock-strategy/scripts/gemini_room_up.py`, ` M manage-us-stock-strategy/tests/test_gemini_room_up.py`, `?? docs/claude/groom-cn-report.md` 3줄뿐(시험 전·후 두 번 같음). |
| 2 | 해시·줄 끝·numstat | PASS | python hashlib: up.py 48,368바이트 ba93a5c974ba60cf67de35338cb6218554e1a885e8ffdb5e402818fd627f6dc6(제안서 2절 CRLF 값), CRLF 1132·홀 LF 0·홀 CR 0. test 62,249바이트 f8d2cd3667e17673284c7a544b9ae12158ef2cfbc5cc554337b7daecd12063b9(CRLF 값), CRLF 1353·홀 LF 0·홀 CR 0 → 섞임 없음. `git diff --ignore-cr-at-eol --numstat` = up.py `32 2`, test `32 4`. blob: up 131ad7f→f69d30d, test bb8370e→8101a62(제안서 기대 blob 앞자리와 같음). 시험 뒤 해시 다시 찍어 같음. |
| 3a | 이름 출처 | PASS | gemini_room_up.py:221-228 `_api_computer_name`은 `ctypes.windll.kernel32.GetComputerNameExW(4, …)`만 부름(4 = ComputerNamePhysicalNetBIOS, 주석 225행). 231-240 `computer_name`은 `api()` 값만 씀. 파일 안 `COMPUTERNAME`·`computer_name` 쓰임은 221·231·245(문서 글)·268·270행뿐, os.environ 읽기 없음. |
| 3b | 이름 꼴·명령 글 분리 | PASS | 61행 `COMPUTER_NAME_RE = ^[A-Za-z0-9_-]{1,15}$`를 238행 `fullmatch`로 대조 → 따옴표·세미콜론·$·공백·줄바꿈(끝 줄바꿈 포함)·점·비ASCII 모두 거부. 값은 268-270행에서 env dict에만 들어가고, 자식 실행은 961·1022행 `functools.partial(run_ps, env=child_env(admin_dir))`로 환경으로만 넘어감. PS 틀·명령 인자는 diff에 없음(바뀌지 않음), 스크립트 안 `env:`·`ComputerName` 글 없음(grep). |
| 3c | fail closed·예외 차단 | PASS | 234-237행 `try: api() except Exception: return None`(ctypes import 실패·windll 없음·OSError 포함), API 0 반환 → 227행 None, 꼴 어긋남·비문자열 → 240행 None. None이면 269행에서 키를 넣지 않음 → Hyper-V 읽기가 기존처럼 실패(ABORT:PS_OUTPUT). child_env 밖으로 예외 안 샘. |
| 3d | 나머지 그대로 | PASS | diff 3덩이뿐: 상수 1줄, 두 함수 추가, child_env의 `return {`→`env = {`와 끝 4줄·문서 글. 17개 고정 키 값·PS 틀·점검 순서·바꾸기 단계·해시 대조 줄은 diff 밖. |
| 4 | 시험 읽기 | PASS | test_gemini_room_up.py:65 CHILD_ENV_KEYS에 COMPUTERNAME. 1026-1050 `test_child_env_is_a_fixed_table`: 부모 `COMPUTERNAME=ATTACKER`, computer_name→TESTPC 가짜, 1050 자식 값 TESTPC 확인. 1056-1073 `test_up_default_runner_uses_child_env`: 1073 자식 값 TESTPC. 새 3개: 1075-1079 이름 없음→키 없음(부모 ATTACKER 있어도), 1081-1089 꼴 검사(빈·16자·공백·줄바꿈·끝 줄바꿈·점·따옴표·None·숫자·예외), 1091-1097 실제 API가 부모 `COMPUTERNAME`·`_CLUSTER_NETWORK_NAME_`=ATTACKER에 끌려가지 않음. subprocess.run은 mock(1037·1066), 실제 PowerShell·Hyper-V 호출 없음. |
| 5 | 시험 실행 | PASS | Builder worktree, C:\Python315\python.exe. `-p "test_gemini_room*" -v`: Ran 183, OK; 새 3개 `ok`(test_computer_name_from_windows_api 건너뛰기 아님), 바뀐 2개 `ok`, SourceContractTests 포함 통과. `-p "test_dev_pipeline*"`: Ran 221, FAILED (failures=1) = test_repository_switch_is_off 1건뿐. 기준선 독립 확인: Judge worktree(5601403, 변경 없음)에서 test_dev_pipeline_api_route.py 단독 Ran 47, 같은 1건 실패 → 기준선 실패, 새 실패 0. 시험 뒤 1번 status 다시 봄 → 3파일뿐, 해시 그대로. |
| 6 | 새 위험 | PASS(권고 2) | 이름은 이 프로세스의 OS API에서만 오고 부모 환경·클러스터 변수에 덮이지 않음(시험 1091-1097로 실측). 컴퓨터 이름 바꾸기는 관리자 권한과 재부팅이 있어야 적용되므로, 다른 비관리자 사용자가 이름을 바꿔 원격 Hyper-V 호스트로 돌릴 길은 새로 생기지 않음(관리자는 이미 더 큰 권한이 있음). 권고: ① 실제 컴퓨터 이름이 한글 등 비ASCII이거나 15자 넘으면 꼴 검사로 키가 빠져 계속 PS_OUTPUT으로 멈춤(안전 쪽) — 병합 뒤 미리 보기에서 STATE가 여전히 PS_OUTPUT이면 이 경우부터 확인. ② SYSTEM 예약 작업 경로의 이름은 V5에서 확인(제안서 6절과 같음). |
| 7 | 무관성·커밋 | PASS | 바뀐 두 파일은 Gemini 작업방 띄우기 코드·시험뿐. 주문·키움·정책(alert_policy·workspace/policies)·상태·예약 파일 변경 없음(1번 status). HEAD = 기준 커밋, 커밋 없음. Judge도 커밋·푸시·병합·dev-run·dev-merge·dev-queue·설정 변경·키움 도구 없음. |

검토 완결: 원문 확인 7/7 · 내장 재검토 0회(판정만, 권고·변경 제안 없음) · 미해결 0 · 자료 시점 2026-12-15 08:05~08:20 KST · 바뀔 조건 병합 전 Builder worktree 해시나 status가 달라지면 이 판정은 무효.

VERDICT: PASS
