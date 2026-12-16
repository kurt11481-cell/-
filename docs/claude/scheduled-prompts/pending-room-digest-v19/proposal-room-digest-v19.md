# 사장실 결과 모음 v1.8 → v1.9 변경 제안 (Gemini 전용 계정 상태 한 줄)

작성 2026-12-16 17시대 KST · 사장실 회사PC 스레드 '결과 모음에 Gemini 상태 한 줄 넣기' · 등급 A(예약 지시문) · 승인 문구 `예약 작업 변경 승인: 사장실 결과 모음` 또는 승인 카드

**부딪히는 결정:** ceo-view-1215(active-decisions.md 90행 — 결과 모음 v1.8, 현행판), sched-switch-1206b(240행 — 로더·본문 해시를 함께 고침), signal-reminder-1202(207행 — 코디네이터가 결과 모음의 어떤 줄을 사장실에 🔴/🟡로 옮기는지; 6절 선택지 A가 이 목록에 Gemini 줄을 더함). 근거 결정 gemini-masterplan-1216(255행, 채택은 길잡이 — 예약 변경은 따로 카드), gemini-d2-auto-1215(254행 '하지 않음' 목록과 부딪히지 않음: 이 줄은 읽기만 하고 큐·in·걸쇠·limits에 쓰지 않음).

## 1. 왜 (확인됨)
- 전용 계정 실행기(12/16 16:19:38 켬, 12/30 16:19:38까지)의 상태를 매일 읽는 곳이 없다 — 마스터플랜 8절 연결표 231행 '실행기 상태 heartbeat … **읽는 곳 없음** · 끊김', 14절 F2 'S0 맨 위 밀린 일'.
- 안전 검토가 켜기 때 사람 방아쇠를 없앤 대신 두기로 한 보완 장치다: gemini-d2-auto-xreview-2026-12-15.md 4절 '결과 모음(매일)이 어제 보낸 건수·거부 건수를 한 줄로 → 사후에 보이게', 설계 15-4 4번 '켜기와 같은 묶음'.

## 2. 바꾸는 것 (diff: room-digest-v1.8-to-v1.9.diff · room-digest-v1.8-s-to-v1.9-s.diff)
- 새 3)⑦: 예약 실행마다(요일 무관) device_bash 한 번(timeout_ms 60000)으로 sha256이 맞는 읽기 전용 스크립트 `room-digest/gemini_d2_line.py`를 실행하고(명령은 따로 한 줄, `R=`로 시작해 `fi`로 끝남), 출력 끝 줄이 `RESULT OK|YELLOW|RED`면 그 앞 한 줄을 글자 그대로 글에 옮긴다. 그 밖이면 "🟡 Gemini 전용 계정: 확인 불가(<사유>)" 한 줄, 기다림·다시 시도·대신 세기 없음. 기기 연결 실패로 '확인 불가' 글만 쓰는 날은 하지 않음.
- 4): 줄 순서에 '⑦ Gemini 줄은 3)의 줄들 끝, RESULT RED인 날은 🔴 줄 자리', 올리기 전 확인에 '⑦ 출력이 도구 기록에 없으면 지금 하거나 🟡 확인 안 함', 12줄 한도 밖 목록에 Gemini 줄.
- 저장소 줄·금지 줄: 실행 허용 스크립트에 이 1개(회사PC device_bash, 읽기만)를 더함.
- 7)⑦ by 글자 v1.8 → v1.9, 머리 줄 판 표시. 로더(v1.9-s)는 같은 고침 + 브리프 안 본문 해시 + '문맥 줄이기' 판 목록.
- 그대로: 1)~6)·7)의 나머지, 쓰기 허용 범위, 도구 목록(브리프에 device_bash 이미 있음).

### 줄 모양 (H1 시험 실제 자료 사본, 12/17 09:35로 가정)
`🟡 Gemini 전용 계정(어제 12/16): 보냄 5 · 거부 1(P3_NARROW) · 실패 0 · 토큰 37,962 · 미검수 3(가장 오래 12/16 16:50) — hydrogen 3건 이상이라 넣기 멈춤(검수 대기) · 검수 누계 2(반려 2) · 넣기 도구 …`
(이 🟡는 실제 상태다 — 지금 Hydrogen 미검수 3건이라 넣기 도구가 Hydrogen 일을 더 보내지 않는다(feeder 222~223행). 시험 사본은 17:10에서 끝나 '넣기 도구 멈춤 의심'이 붙음 — 실제 실행에선 계속 돌면 '돎'. 켜기 전 기록(QUEUE_STOP·LIMITS_MISSING)은 `--since 2026-12-16 16:19:38`로 뺌.)

### 스크립트가 세는 것 (모두 저장소 안, 읽기만, 이름·글은 내지 않음)
| 칸 | 자료 | 표시 |
|---|---|---|
| 보냄·거부 | workspace/outputs/gemini-d2/sent.jsonl 어제(KST 날짜) SENT·REJECTED, 거부 규칙 코드 | 파일 없음·5MB 넘음 = 🟡 |
| 실패·토큰 | jobs/d2-*/meta.json 중 ended_kst가 어제인 것: SUCCESS 아닌 status 코드 수, usage.total_tokens 합 | 실패 1건 이상 = 🟡 |
| 걸쇠 건 결과 | jobs meta의 latched 값이 있거나 status가 TOOL_RAN·CRASHED(켠 날 뒤 id) — 실행기 heartbeat는 limits 사유를 걸쇠보다 먼저 내서(runner gates()) LIMITS_EXPIRED 날엔 LATCHED가 가려지므로 meta를 직접 봄 | 1건 이상 = 🔴 |
| 결과 이상·안 옴 | meta는 있는데 끝난 시각을 못 읽음(META_INVALID 등) = '결과 이상' · sent.jsonl SENT인데 24시간 넘게 meta 없음(KIND_NOT_ENABLED로 in\에 남은 일감 포함 — runner 583행) = '결과 안 옴' (둘 다 켠 날 뒤 id만) | 1건 이상 = 🟡 |
| 미검수 | status SUCCESS인데 docs/claude/gemini-d2-review-log.jsonl에 id 없는 수와 가장 오래된 끝난 시각 | 48시간 이상 = 🟡(넣기 도구는 72시간 넘으면 반려로 셈) · 같은 모델 계열 3건 이상 = 🟡 '넣기 멈춤(검수 대기)'(feeder 222~223행, 큐가 비면 로그에 안 남음) |
| 검수 누계 | 검수 장부 판정 수·반려 수(72시간 넘은 미검수는 반려로 셈 — feeder holds()와 같음) | 모델 계열별·종류별 5건 이상·반려 30% 넘음 = 🟡 '넣기 멈춤'(HOLD_MODEL·HOLD_KIND — 큐가 비면 로그에 안 남음) |
| 넣기 도구 | logs/<어제>.log·<오늘>.log 마지막 줄 시각 | 30분 넘게 조용 = 🟡 '멈춤 의심', 기록 없음 = 🟡 |
| 기록 | 어제 00:00(켠 시각 전은 뺌)부터 지금까지 로그 코드와 마지막 시각(횟수 아님) | UNSAFE_LEAK = 🔴 · RUNNER_STALE·HOLD_MODEL·HOLD_KIND·FEEDER_EXCEPTION·REVIEW_LOG_INVALID·KINDS_INVALID = 🟡 · QUEUE_STOP·DAILY_CAP·BACKLOG_HOLD·HOLD_FILE·IN_EXISTS = 표시만 |
| 쉼 | RUNNER_RESTING state=… (30분 넘은 쉼만, 실행기가 일하면 시계가 지워짐 — feeder 77~95행) | LATCHED·LATCH_FILE_BAD = 🔴 — **큐 STOP을 걸면 실행기가 STOP_SEEN 걸쇠를 걸어(runner 360~368행) 30분 뒤부터 LATCHED 🔴가 뜨고, STOP을 치워도 새 limits 승인 전까지 매일 🔴**(같은 창에 QUEUE_STOP이 있으면 그 꼬리표를 붙임) · D2_APP_RUNNING·DAILY_CAP = 표시만 · 그 밖(LIMITS_MISSING·LIMITS_EXPIRED 등) = 🟡 |
| 큐 | docs/claude/_gemini-d2-queue/ 안 STOP·HOLD-* 이름 | 표시만 |
| 판정일 | 지시문 인자 `--judge 2026-12-30 16:19:38` | D-2부터 '판정 카드 준비', 지난 뒤 🟡 '켜기 기간 끝남' |

못 넣는 것(저장소 밖 C:\gemini-share\out\_runner — 예약 전용 스레드는 저장소 밖을 못 읽음, 지침 3절): 걸쇠 이름 원본, 하루 구독 사용량(usage.json), 앱 때문에 쉰 횟수. 걸쇠는 30분 넘게 쉬면 'LATCHED'로, heartbeat 끊김은 RUNNER_STALE로 간접으로 보인다.

## 3. 해시 (CR 지운 UTF-8 기준, 끝 줄바꿈 1개)
| 파일 | 지금 | 바꿀 판 |
|---|---|---|
| 예약 지시문(로더) | pending-room-digest-v18/room-digest-v1.8-s.txt a3ea14a465b88af6a84e8b341b46336895592b848f66c62c9689455f4d128dd5 (27,462 B) | room-digest-v1.9-s.txt 76f4afd3acdaf318504707d10318815d5faaac570b3cca8d064799d9f74ca57f (30,471 B) |
| 작업자 본문 room-digest.txt | v1.8 25a8d3faa03b58c35b0be99d9a570266a87e1695926ebbb10a4445d0291654fb (24,135 B) | v1.9 a239ae24b011e5a248b94169eaaf1c8ce8ba9cb64931222be56cd1add28ee335 (27,066 B) |
| 새 스크립트 room-digest/gemini_d2_line.py | 없음 | cfb5ce94f98ce867b03a3abc460cf938c3b8b2292b595d4e3344034406963012 (원본 바이트 그대로 — 명령도 CR을 지우지 않고 대조, CRLF로 바뀌면 HASH_MISMATCH) |

## 4. 그대로인 것
대상 예약 2개 trig_01DakfxnSdXaZHyx3dZriQpE(월~토 09:35, `CRON_TZ=Asia/Seoul 35 9 * * 1-6`)·trig_0134esEM427fZYuUo8QwMtFu(일 10:05, `CRON_TZ=Asia/Seoul 5 10 * * 0`). 일정·깨우는 스레드(예약: 사장실 알림·결과 모음, session_01KuMGKi6jTkpXtmooBL9acK)·모델 칸(빈 값)·폴더(없음 — 스레드 기기 연결로 읽음)·권한 모드 모두 불변. 이름만 'v1.8-s' → 'v1.9-s'. room-migrated.json 대상 아님 — 다음 실행 1-1)에 'INFO 바뀐 예약(이관 밖)' 줄만 뜸.
**권한 — 새 권한이다(Opus 교차 검토 F1로 고침).** 결과 모음은 지침 3절의 '기존 사장실 예약 7개'(schedule-to-room-proposal-2026-11-24.md 2-2절)라 예약 전용 스레드의 'sha가 맞는 저장소 스크립트 실행' 예외를 받지 않는다. 그래서 지금은 '셸류(device_bash)는 읽기 명령만, 실행 안 함'이 그대로 적용되고, 회사PC VM에서 스크립트를 돌리는 것은 새 권한이다. 이 제안은 지침 3절에 예외 한 줄(guideline-3-paste.md)을 같은 묶음으로 올린다 — 지침은 사장만 고칠 수 있으므로 카드 승인 뒤 사장이 붙여 넣고, 붙여 넣은 것을 확인한 뒤에만 예약을 바꾼다. 범위: 이 스크립트 1개, sha 고정, 읽기만(파일·폴더 쓰기 없음, 네트워크 없음, 저장소 밖 안 읽음). 쓰기·키움·주문·코어 입력·정책 파일과 무관(지침 4절 ③ 해당 없음). 클라우드에서 돌리는 길(1-1)처럼 파일을 받아 돌림)은 jobs meta가 켜기 기간에 최대 280개(하루 20 × 14일)라 받기 50개 한도로 실행마다 여러 번 받아야 해서 뺐다.

## 5. 적용 순서 (승인 뒤, 한 턴에)
0. 사장이 지침 3절에 guideline-3-paste.md 한 줄을 붙여 넣었는지 확인(프로젝트 지침 글자). 안 들어갔으면 예약을 바꾸지 않는다.
1. 스크립트를 docs/claude/scheduled-prompts/room-digest/gemini_d2_line.py에 쓰고 PC에서 해시 재확인(먼저 — 없으면 v1.9 첫 실행이 '확인 불가 NO_FILE' 🟡로 끝날 뿐 나머지 글은 나감)
2. 예약 전용 스레드에서 두 예약 지시문을 v1.9-s로 update_trigger(다른 스레드 예약이면 확인 창) → 저장 본문 해시 대조
3. 같은 턴에 room-digest.txt를 v1.9로 바꾸고 PC에서 해시 재확인(어긋나면 작업자가 '지시문 파일 불일치'로 멈추고 스레드가 대신 하므로 글은 나감)
4. v1.8 본문·로더는 pending-room-digest-v18/에 이미 있음. v1.9-s 로더·v1.9 본문·diff 2개·제안서·스크립트 사본은 pending-room-digest-v19/(이미 넣어 둠). README 29행의 경로·sha를 pending-room-digest-v19/room-digest-v1.9-s.txt로 바꾸고(관제판 주간 점검 R1이 이 표를 장부로 읽음) 변경 기록, active-decisions 한 줄, 관제판 tasks/gemini-masterplan-1216 S0 '밀린 일' 갱신
5. 다음 09:35(일요일이면 10:05) 첫 실행에서 'Gemini 전용 계정(어제 …)' 줄과 대시보드 updated.by '…v1.9' 확인

## 6. 사장 카드 선택지
- **A 승인 + 코디네이터 옮김(권장)**: 지침 3절 예외 한 줄(사장이 붙여 넣기) + v1.9 적용. 그리고 signal-reminder-1202 목록에 'Gemini 줄이 🔴이면 사장실 🔴(폰 알림), 🟡이면 🟡 한 줄, 결과 모음 글에 Gemini 줄이 없으면 🟡 한 줄'을 더한다. 주의: 큐 STOP을 일부러 건 기간에는 걸쇠 때문에 매일 🔴가 뜬다(새 limits 승인 전까지)(코디네이터 규칙 1줄, 되돌림 = 그 줄 삭제).
- B 승인(지침 한 줄 + v1.9만): 줄은 결과 모음 글에만 있고, 코디네이터는 지금처럼 '결과 모음 한 줄 요약'만.
- C 보류: 지금대로(연결표 끊김 그대로).
- **답: A '적용 + 사장실로 옮기기'**(2026-12-16 17:37:47 KST 사장 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX94W62zmDPqQ2QbXs7TLS7pZ). 적용은 5절 0번(지침 붙여 넣기 확인) 뒤.

## 7. 되돌리는 법
같은 승인 1줄 뒤 두 예약 지시문을 pending-room-digest-v18/room-digest-v1.8-s.txt(a3ea14a4…)로, room-digest.txt를 v1.8(25a8d3fa… — pending-room-digest-v18/room-digest-v1.8.txt)로 함께 교체. 스크립트 파일은 남겨도 아무도 실행하지 않는다. 판정일(12/30) 뒤 limits를 다시 켜면 `--judge`·`--since` 날짜 두 곳만 바꾸는 같은 절차의 작은 변경이 필요하다(안 바꾸면 매일 🟡 '켜기 기간 끝남'으로 알려 줌).

## 8. 연결표 (자료 → 읽는 점검 → 바뀌는 행동 → 끊김 알림)
| 칸 | 내용 | 상태 |
|---|---|---|
| 자료 | 넣기 도구가 쓰는 sent.jsonl·로그·jobs meta, 검수 장부 review-log, 큐 STOP·HOLD | 연결 |
| 읽는 점검 | 결과 모음 3)⑦ → gemini_d2_line.py(sha 고정) → 한 줄 | 연결(이번에 메움 — 마스터플랜 231행 끊김) |
| 바뀌는 행동 | 사장실 결과 모음 글 → 코디네이터가 🔴·🟡 줄을 사장실에(선택지 A) → 멈춤·검수·다시 켜기는 Gemini 스레드와 카드 | A면 연결 · B면 '글에만'(코디네이터 옮김 끊김) |
| 끊김 알림 | 스크립트 못 돌면 '🟡 확인 불가' 줄 · 작업자가 ⑦을 건너뛰면 올리기 전 확인이 '🟡 확인 안 함' · 결과 모음 자체가 안 돌면 다음 날 1) 시작 기록과 아침 비서 · (A면) 글에 Gemini 줄이 아예 없으면 코디네이터가 🟡 | 연결 |
| 남는 끊김 | 하루 구독 사용량·걸쇠 원본(저장소 밖) | 끊김 — 메울 길 = 마스터플랜 14절 F3 '요약 파일'(넣기 도구가 저장소에 요약을 남기는 권한 경로 조각, S1 따로 착수 카드). 이 제안에는 넣지 않음 |

## 9. H1 시험 (h1-report-room-digest-v19.md)
2판 스크립트로 실제 자료 사본 7건 + 꾸민 자료 9건 + 지시문 명령을 v1.9 파일에서 글자 그대로 뽑은 4건(파일 없음·정상·CRLF 사본·변조) + bash 문법 검사 — 모두 기대대로. 토큰 합 37,962는 meta 5개 손 합과 일치. 회사PC VM: 마운트 `$HOME/mnt/코덱스저장소`, python3 3.10.12·sha256sum·tr·cut 있음, 시계는 UTC(Opus 검토 F5 정정 — 스크립트는 KST를 직접 계산)(조언 작업자가 명령의 '파일 없음' 가지를 VM에서 돌려 RESULT NO_FILE 확인). 예약 스레드 '예약: 사장실 알림·결과 모음'은 권한 모드 auto(이 스레드와 같음), 연결 폴더 E:\사업\##금동한\코덱스저장소(get_session 12/16). 남는 미확인: 스크립트 본체를 VM에서 실제로 돌린 적 없음(이 스레드는 셸 읽기만) · 예약 실행에서 device_bash가 확인 창 없이 도는지 — 첫 실행이 시험이며, 실패해도 '🟡 확인 불가' 한 줄로 끝나고 나머지 글은 그대로 나간다. 12/30 판정일이 limits expires_kst와 같은지(저장소 밖) 확인 필요 — 출처는 vtest 메모 '켜짐 16:19:38~12/30 16:19:38'.

## 재검토 기록
[등급 A] 조언(Fable·high) 8건 — 결론 바뀜 5(큐 STOP→LATCHED 🔴 · 미검수 3건 넣기 멈춤·검수 누계 · DAILY_CAP 헛경보 · 창을 '어제 00:00~지금'+켠 시각 뒤로, 횟수 대신 마지막 시각 · 결과 이상·안 옴) · 정정 3(명령 끝 ' .' 문법 오류 위험 → 명령 따로 한 줄 · ⑦ 건너뜀 확인과 🔴 자리 · 적용 순서 README 경로·시험 한계) · 미반영 0. 원문 확인: runner 214~221·360~382·583행, feeder 32·77~95·186~232행. 작업자가 VM에서 명령의 파일 없음 가지 1회 실행(읽기 결과만). (작업자 약 19만 토큰·7.3분)
Opus 교차 검토(새 스레드, /mnt/project-files/room-digest-v19/opus-xreview-2026-12-16.md) 조건부 통과 7건 — 결론 바뀜 1(F1 새 권한 → 지침 3절 예외 한 줄을 같은 묶음, 적용 순서 0번) · 정정 5(F2 meta latched·TOOL_RAN·CRASHED를 🔴로 · F3 HOLD_KIND 직접 셈 · F4 해시를 원본 바이트로 · F5 VM 시계는 UTC(스크립트는 KST를 직접 계산해 영향 없음) · F6 로더 ㉣ 'v1.6-s' 낡은 문구 → '직전 판') · 확인 필요 1(F7 판정일 = limits expires_kst). 해시 3곳 다시 맞춤, H1 재시험.
