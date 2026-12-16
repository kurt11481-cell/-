# 결과 모음 v1.9 — Opus 독립 교차 검토 (2026-12-16 17:3x KST)

등급 A(예약 지시문) · 읽기만, 아무것도 바꾸지 않음 · 기준: CLAUDE.md, 프로젝트 지침 3·4절

## 판정: 조건부 통과 — F1은 카드 전에 반드시, F2는 권장(스크립트 판 올림)

## 해시 직접 재계산 (회사PC VM, 원본 바이트 = CR 지운 값)
- gemini_d2_line.py 9ff267f22ee7964e2dcbf32aa29444d893dee345a3660e48412a9fb423c56f2e ✓
- room-digest-v1.9.txt 9bab4deceae492a688da1f169aad4727065ba0d93b0a7d79aa423512f6372552 ✓ (로더 브리프 안 해시도 같음 1회)
- room-digest-v1.9-s.txt 8210c634cba70ed04b856b4dbf9c46cd358350bd40edf855b48d0b3c08765f51 ✓
- 지금 room-digest.txt = v1.8 25a8d3fa… ✓, pending-v18 로더 a3ea14a4… ✓
- 살아 있는 예약 2개(get_trigger): 브리프 해시 25a8d3fa…, cron `35 9 * * 1-6`·`5 10 * * 0` KST, 세션 session_01KuMGKi6jTkpXtmooBL9acK, model 빈 값, 폴더 없음 — 제안서 4절과 일치

## 고칠 점
| # | 무게 | 내용 | 근거 | 고침 |
|---|---|---|---|---|
| F1 | 높음 | 권한 근거 오기. 결과 모음은 지침 3절의 '기존 사장실 예약 7개'(결과 모음 2개 포함)라 3절의 '지시문 sha256이 맞는 저장소 스크립트 실행' 예외를 받지 않는다. 남는 규칙은 '셸류(device_bash)는 읽기 명령만, 실행 안 함'. 그래서 device_bash로 python 스크립트를 돌리는 것은 이 예약에 **새 권한**이다. 제안서 4절 "지침 3절이 이미 허용" 문장은 틀림. 또 ㉣ 대신 실행(스레드 직접) 때 그 스레드가 지침을 들어 거부하면 매일 '확인 불가'가 될 수 있다. | 지침 3절 '기존 사장실 예약 7개는 … 아래 예외를 받지 않는다' · docs/claude/schedule-to-room-proposal-2026-11-24.md 44행(7개 목록에 '결과 모음 2개') | 제안서 첫 줄 '부딪히는 결정'에 지침 3절을 넣고, 4절 권한 문장을 "이 예약 1개에 device_bash 읽기 전용 스크립트 1개 실행을 새로 허용(지침 3절 예외 1줄 추가 필요)"으로 고친다. 카드 선택지에 그 예외를 명시하고, 승인되면 지침 3절에 한 줄 예외를 더하는 안건을 같은 묶음으로 올린다. |
| F2 | 중간 | 걸쇠 🔴가 넣기 도구 로그(RUNNER_RESTING state=LATCHED, 30분 뒤)에만 기댄다. ① 실행기 gates()는 limits 사유를 걸쇠보다 먼저 돌려줘서 LIMITS_EXPIRED·LIMITS_MISSING 날에는 걸쇠가 🟡로 가려진다(12/30 뒤 마지막 날 걸쇠 등). ② 넣기 도구가 멈추면(사장 로그아웃 등, Interactive 작업) RESTING 줄이 안 남아 '멈춤 의심' 🟡뿐. ③ meta status TOOL_RAN·CRASHED와 meta.latched는 지금 '실패'로 🟡만. | runner 360~368행(limits 먼저·LATCHED 나중), 440행(CRASHED), 655~681행(latched·TOOL_RAN이 meta에 남음), feeder 77~95행 | 스크립트에 한 줄: 창 안(since 뒤) meta의 latched가 비어 있지 않거나 status가 TOOL_RAN·CRASHED면 🔴 '걸쇠(meta)'. 판 올리면 해시 3곳(스크립트·v1.9 본문 명령·로더) 다시. |
| F3 | 낮음 | HOLD_KIND(종류별 판정 5건 이상·반려 30% 넘음)는 스크립트가 직접 세지 않아, 큐가 비면 안 보인다(HOLD_MODEL·BACKLOG는 직접 셈). | feeder 210~221행 | meta.kind로 종류별도 같이 세기(F2와 같은 판에서). |
| F4 | 낮음 | 해시는 CR 지운 글자로 맞추고 실행은 원본 파일. Python은 외톨이 CR을 줄바꿈으로 읽으므로, 이론상 CR만 끼워 넣어 해시는 같고 실행은 다르게 만들 수 있다(저장소 쓰기 권한이 있어야 함). 1-1)은 CR 지운 사본을 실행해 이 틈이 없다. | 명령 줄, 1-1)① 비교 | 원본 바이트 sha256으로 비교하거나(파일을 LF로 넣으면 됨), CR 지운 사본을 VM $HOME에 쓰고 그 사본을 해시·실행. 급하지 않음. |
| F5 | 사실 정정 | 제안서 9절·H1 'VM 시계 KST'는 틀림 — VM `date`는 UTC(08:28 UTC = 17:28 KST). 스크립트는 KST를 명시해 영향 없음. | device_bash `date` 실측 | 문구만 고침. |
| F6 | 낮음(기존) | 로더 ㉣ '— v1.6-s로 되돌리기 필요'가 낡음(지금 되돌릴 곳은 직전 판). | v1.8-s·v1.9-s 로더 4행 | 이번 판에서 'v1.8-s'로 고치거나 그대로 두되 알고 둠. |
| F7 | 확인 필요 | --judge 2026-12-30 16:19:38 이 limits expires_kst와 같은지 — 저장소 밖(C:\gemini-d2-bin)이라 이 검토도 못 봄. | 제안서 9절 | 적용 스레드가 확인. |

## 볼 것 ① 🔴/🟡 분류 ↔ 코드
- 맞음: 로그 형식(log_line `…+09:00 CODE detail`, ascii_token은 공백→_)과 LOG_RE, sent.jsonl kst·meta ended_kst 형식(`%Y-%m-%d %H:%M:%S KST`), 미검수 3건 BACKLOG(feeder 222행)·72시간 반려 셈·5건 30%(feeder 189~229행, common 106~109행), REST_OK 6개 상태(feeder 32행)는 RESTING 로그가 안 남는 것과 일치, KIND_NOT_ENABLED는 meta 없이 in\에 남음(runner 586행) → '결과 안 옴'으로 잡힘, UNSAFE_LEAK → in\STOP → STOP_SEEN 걸쇠(runner 362행) → LATCHED 🔴, 큐 STOP → 같은 걸쇠 🔴 경고 문구도 맞음.
- 빈틈: F2·F3. LOCKED·ERROR·SANDBOX_FAILED·EXPECT_* 상태가 30분 넘으면 🟡 — 적절.
- 실제 자료(12/16 17:28 KST): sent 6줄(01 REJECTED, 02~06 SENT), meta 5개 모두 SUCCESS·hydrogen·latched 없음, 오늘 로그 끝 QUEUE_EMPTY 17:25 — 제안서 줄 모양과 맞음.

## 볼 것 ② 3)⑦ 문안(Sonnet·low 무인)
- 명령은 한 줄 그대로, 한 번, 60초, 다시 시도·대신 세기 금지, 출력 끝 줄 3종만 옮김 — 단순하고 안전. 스크립트는 파일을 읽기만 함(쓰기·삭제 없음, python -I, 표준 라이브러리만, 이름·글 안 냄). argparse 오류는 stdout이 비어 '확인 불가'로 감 — 괜찮음.
- 남는 위험은 F1(권한 근거)과, 첫 실행에서 device_bash 확인 창 여부(H1도 미확인 — 실패해도 🟡 한 줄로 끝남).

## 볼 것 ③ 불변·되돌리기·연결표
- 불변: 위 get_trigger로 확인(일정·세션·모델·폴더). 권한 모드는 트리거 값에 없음 — 제안서의 get_session 확인을 따름.
- 되돌리기: v1.8 로더·본문이 pending-room-digest-v18/에 있고 해시 맞음 — 충분. 스크립트는 남겨도 무해.
- 연결표: 네 칸 채워짐, 남는 끊김(저장소 밖 사용량·걸쇠 원본)과 메울 길(F3 요약 파일) 적힘. 빠짐 없음. 단 F1을 고치면 '바뀌는 행동' 칸 앞에 '권한 예외 승인'이 붙는다.
