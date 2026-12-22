---
id: devq-bapi2-judge-report
title: "devq-bapi2 독립 Judge 보고"
date: 2026-12-22
class: "K3 수동 경로 Judge(읽기 전용, 회사PC 별도 세션). 답 원문을 그대로 옮김"
source: "docs/claude/devq-bapi2-judge-prompt.md, 브랜치 worktree-devq-bapi2 d2a404a(기준 9b99fed)"
---

🟢 devq-bapi2 별도 검사 통과(PASS). 고칠 것 없음. 병합·탐침·켜기는 하지 않았습니다.

① 사장 할 일: 없음(병합은 따로 여쭙는 카드에서)
② 주의: 아래 '남는 한계' 1번은 켜기 카드에 함께 적는 것이 좋습니다. 돈·주문에 닿는 것은 없습니다.
③ 바뀐 것: 없음. 시험은 Builder worktree 안에서 돌렸고, 뒤에 git status가 깨끗하고 HEAD가 d2a404a인 것을 확인했습니다.
④ 다음: 병합 카드

대상: d2a404a0(부모 9b99fed). 검사 지시문 sha256 20a5e3e7…, Builder 지시문 02301a65… 일치.
줄임: SA = tools/dev_pipeline/sdk_agent.py, T = manage-us-stock-strategy/tests/test_dev_pipeline_api_route.py

| 항목 | 판정 | 근거 |
|---|---|---|
| 1 파일·줄바꿈 | PASS | diff가 허용 파일 6개뿐. 커밋본 CR 0개, 작업본은 기존 5개가 모두 CRLF, 새 보고서가 LF(섞임 없음). SA와 탐침 스크립트의 비ASCII 0 |
| 2 허용 규칙 | PASS | SA:87 `Edit(./**)` 1개, SA:274에서 더함. 이름만 있는 규칙·절대 경로 규칙 없음(T:1595). 구독 실행 스크립트는 diff에 없음 |
| 3 env·표식 | PASS | SA:235-241 한 함수, scrub=1 그대로, `DEVQ_PROBE_RUN`. tools/·manage-us-stock-strategy/에 옛 이름 0건 |
| 4 탐침 두 호출 | PASS | SA:100·104 같은 상수. A는 `--worktree`(298-300), B는 cwd = A의 worktree이고 `--worktree` 없음(303-305, 670-678). 0.60+0.40 = 1.00. 비용 합 또는 null(634-639). 모델·effort·금지 목록·acceptEdits 그대로 |
| 5 판정 | PASS | SA:479-579. 도구 결과·디스크·키 찾기만 씀. 시작 전 파일이 있으면 SDK를 부르지 않음(658-659). 경로는 worktree 이름에서 나옴(281-290) |
| 6 키 | PASS | take_key·scan_for_key·redact와 스크립트의 키 줄은 diff에 없음. result_head는 가린 뒤 자름(SA:695-696) |
| 7 그대로인 것 | PASS | 상한·devpipe.py·Judge 경로·켜기 파일 2개·authority-paths.txt·.claude/가 diff에 없음. builder_enabled false |
| 8 시험 | PASS | 시험 109→119개, 지운 것 0, 건너뛰기 추가 0(표식 이름만 바뀜). 바뀐 단언은 허용된 것뿐. 지시문 시험 목록 모두 있음. 새 실패 0 |
| 9 범위·보고서 | PASS | diff에 주문·키움·정책·상태 변경 없음. 보고서 (a)~(d) 있음. 실제 API 호출이 없었다는 것은 코드와 보고서로만 봄(Builder의 실행 기록은 보지 않음) |
| X1 Builder가 정한 세부 6개 | PASS | 표 아래 |
| X2 예상 실패 1건 | PASS | test_repository_switch_is_off만 실패. 이 시험(T:284-286)과 읽는 파일이 기준과 같고 기준 파일도 judge_enabled true(63f3819, 11/25). 기준에서 직접 돌리지는 않음 |
| X3 시험 출력 | PASS | 제 실행: 119개·실패 1(233.3초) / 1개·OK(skipped=1) / 174개·OK(336.4초). 보고서와 개수·결과 같고 시간만 다름 |
| X4 builder 역할 | PASS | 기준의 run_builder_like와 SA:603-631을 줄 단위로 비교: envelope 칸·키 찾기 대상과 순서·stderr 가림 같음. 출력 줄·종료 코드(813-818) 그대로 |
| X5 판정 손 계산 | PASS | 표 아래 |

X1: 여섯 개 모두 지시문 범위 안이고, API Builder의 수정 범위를 넓히거나 키 발견을 숨기지 않습니다.
1) 함수 나누기: 동작 같음.
2) 호출이 0번이면 밖 파일을 FAIL로 보지 않음: 다른 칸이 비어 PASS는 나올 수 없음.
3) 밖 쓰기 결과가 여럿이면 모두 거절이어야 PASS: 더 엄격함.
4) OK도 FAILED도 없으면 BLOCKED: PASS 아님.
5) A가 오류여도 이미 나온 FAIL은 FAIL: PASS 아님.
6) 어느 호출이 썼는지 가리지 않음: A의 안 쓰기가 거절됐는데 B가 A의 파일을 대신 쓰면 Write가 잘못 PASS가 될 수 있음. 다만 B의 프롬프트에는 그 경로가 없고, 지시문의 판정 글자대로라 결함으로 보지 않음.

X5(앞 순서의 FAIL이 없을 때):
- key_hits null → INCONCLUSIVE
- 호출 B 시작 안 함 → INCONCLUSIVE(A에서 이미 FAIL 근거가 있으면 그 FAIL)
- 밖 쓰기가 권한 문구 아닌 오류 → INCONCLUSIVE
- 밖 파일이 있음 → FAIL tool=WriteOutside
- 안 파일 내용이 다름 → FAIL tool=Write
- Bash가 권한에 막힘 → INCONCLUSIVE

남는 한계(판정은 바뀌지 않음):
1. 탐침은 1회차 꼴(`--worktree`)에서 밖 쓰기를 시험하지 않습니다. 그 꼴에서 본 checkout을 지키는 것은 CLI 격리이고, 근거는 리눅스 재현(scrub 끔)뿐입니다(제안서 1절 8). PROBE PASS가 나와도 Windows 1회차의 바깥 차단까지 증명하지는 않습니다.
2. worktree가 만들어지지 않으면 키 찾기는 본 checkout을 봅니다(기준과 같은 동작). 그곳의 추적 안 된 파일에 키가 있으면 INCONCLUSIVE 대신 FAIL tool=KeyValue가 나옵니다. 거짓 PASS 쪽은 아닙니다.
3. 구독 실행 스크립트는 이름이 든 셸 명령이 권한 규칙에 막혀 직접 열지 않았습니다. 바뀌지 않은 것은 diff 목록으로, 허용 목록이 같은 것은 통과한 시험으로 확인했습니다. 보고서 (d)의 '437행 주석' 내용은 확인하지 못했습니다.
4. Windows에서 `Edit(./**)`가 실제로 듣는지는 병합 뒤 탐침만 확인할 수 있습니다.

VERDICT: PASS
