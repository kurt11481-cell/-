# 통합 점검 예약 사장실 이전 — 설계 1판 (2026-12-09 KST)

부딪히는 결정·규칙(첫 줄): ① 연구 기록(research-record.json)은 자동 코어의 유일한 LLM 입력(CLAUDE.md 67~70행) → 쓰는 주체를 바꾸면 코어 입력에 닿음 = K3(지침 4절 ④, active-decisions 82행 schedule-to-room-1124 조건) ② 자유 WebSearch(뉴스 8회·실적일·원장·단서)는 지침 3절 예약 전용 스레드 ① "적힌 웹 주소" 밖 — 사장 해석·결정 필요 ③ kiwoom_query 대상이 잔고에 따라 바뀜 — 지침 1절 예외 "적힌 명령·대상 그대로"와 해석 필요 ④ 통합점검 대시보드 runs 쓰기 → H1+독립 검토(4절 ④). 관제판 갱신은 아님(금지 저촉 없음).

상태: 설계만. 예약 변경 0, 사장 승인 요청 0. 승인 요청은 12/10 06:40 새 판 첫 실행 확인 뒤(코디네이터 순서 제약).
모델: 지침 7절은 설계 Fable·high, 이 스레드는 Opus 5.5로 시작(회사PC 스레드). ③ 검수는 새 Fable 스레드.

## 1. 대상
- 예약: '보유·관심 종목 통합 점검' trig_01YWzNq847nJfNgDUnnukBqP, 화~토 06:40 KST, Cowork(컴퓨터 연결).
- 기준 지시문(12/10 08:1x KST 확인): v3.12.25-L+R2 = sha256 a9789a01afeebf3d8709173c4a82845dd1758edfb586a092f13b49de1ce3336f(57,502 B, README 변경 기록 144행 12/9 11:34 교체). 12/10 실행: ic-core-values/2026-12-10/values.json 06:41, research-records/2026-12-10/research-record.json 06:52, 대시보드 runs/2026-12-10(runAt 06:48, '코어 계산값 없음' 줄 없음). 이 판을 이전 본문 기준판으로 한다. 아래는 12/9 기록: 12/9 11:13 v3.12.24(86715921…, 47,244 B)로 되돌려짐. v3.12.25(a9789a01…, 57,502 B)는 검수 F1·F2 고칠 점과 새 직접 입력 필요(메모 ic-corecalc-v3125-review-1209). 이전 본문은 첫 실행 확인된 판에서 만든다.
- 규칙 파일: docs/claude/integrated-check-prompt-v3.12.25-2026-12-09.txt(163,198 B) — 이전으로 바뀌지 않음.

## 2. 지시문이 하는 일 목록과 예약 전용 스레드 규칙(지침 3절) 대조
| 하는 일 | 근거(지시문 v3.12.25 행) | 3절 판단 |
|---|---|---|
| 키움 kiwoom_query read/account_read(잔고·종가, 실전계좌 profile) | 6·7행, 규칙 파일 6·8·158행 | 1절 예외 범위. 단 대상이 '잔고 보유 + 관심 members'로 매일 바뀜 → "적힌 대상" 해석 필요(③) |
| device_bash python(규칙 해시 확인·ICV·카드 낡음·finalize) | 1단계, 54·97·128~130행 | ② 적힌 명령 그대로 = 허용(본문 해시 대조가 전제) |
| 쓰기: workspace/outputs/research-records/<날짜>/ 두 파일 | 6·128~130행 | ③ 적힌 경로 = 허용. 그러나 코어 입력 → K3(①) |
| 쓰기: workspace/outputs/ic-core-values/<날짜>/values.json | 6·54행 | ③ 허용(코어가 읽는지 확인 필요 — grep상 코어 코드 참조 못 찾음) |
| 통합점검 대시보드 runs 쓰기 | 규칙 파일 174~175행, fix1 | ③ 허용, 4절 ④ H1+독립 검토 |
| WebSearch(뉴스 최대 8·실적일 종목당 1·원장 3 등), WebFetch(EDGAR·IR) | 규칙 파일 131~157·403~404행 | WebFetch 고정 주소는 허용. WebSearch 자유 검색은 '적힌 웹 주소' 밖(②) |
| PushNotification | 25·26·52·132행 | ③ 폰 알림 = 허용 |
| scn27h1-triggers.py stage 후 실행(FRED) | 101행 | ② 지시문에 sha256 없음 → 본문에 sha256 적어야 허용 |
| 커밋·예약 변경·정책/상태 파일 | 6행 금지 | 부딪힘 없음 |

## 3. 사장실에서 그대로 못 도는 곳(본문을 고쳐야 함)
1. 도구 이름: 사장실에는 ArtifactData가 없고 db_get·db_query·db_write가 대신함(12/9 이 스레드에서 확인: 통합점검 대시보드 runs를 db_query로 읽힘). build·fix1의 out_dir·file_path·if_version 방식은 db_*의 as_file·data·ifVersion(정수)로 바꿔야 함 → 대시보드 쓰기 단계는 바이트 그대로 옮길 수 없음. H1에서 이 부분을 반드시 시험.
2. 0단계 ToolSearch select 목록: ArtifactData → db_query,db_write(,db_get).
3. 알림 문구 'Cowork에서 확인 필요' → '사장실에서 확인 필요'.
4. 문맥 크기: '매번 새 세션' 예약은 회사PC 도구가 없음(12/3 실측, 메모 sched-reread-1203) → 고정 스레드 1개를 써야 함. 통합 점검 1회는 Cowork에서 38.4만 한도로 끊긴 적이 있음(11/10). → 로더는 본문 전체를 하위 작업자 1명에게 맡기고(시나리오 점검 v2.2-s 선례), 스레드에는 결과 몇 줄만 남김. 하위 작업자가 키움·기기·db 도구를 부를 수 있는지는 확인 필요(12/07 시험은 기기 도구만 확인).
5. 그래도 실행 1회당 스레드가 수만 토큰씩 커짐(시나리오 점검 실측 +2.5만) → 25만 넘으면 갈아타기 카드가 주기적으로 필요(지침 7절 캐시 절약 ①).

## 4. 짜임(지침 4절 ⑧ '짧은 로더 + 저장소 본문')
- 로더(짧게, 2~3 KB): 비서 로더 v2 형식. 본문 sha256 대조 → 일치하면 하위 작업자에게 본문 실행 위임 → 결과 1~3줄을 스레드에 쓰기. 허용 도구 목록·하지 않는 일 목록(비서 로더와 같게, 단 키움 kiwoom_query read/account_read·db_write(통합점검 대시보드 runs만)·WebSearch 횟수 한도만 추가).
- 본문: docs/claude/scheduled-prompts/room/ic-room-body-v1.txt = 첫 실행 확인된 지시문 + 3절 1~3 치환 + scn27h1-triggers.py sha256 한 줄. 치환은 원문에 정확히 한 번 있는 문자열만(python assert, 비서 H1 방식).
- 그림자 본문: ic-shadow-body-v1.txt — 쓰기 대상을 workspace/outputs/room-shadow/ic/<날짜>/ 로만 바꿈(연구 기록·values.json 둘 다). 대시보드 쓰기·PushNotification 없음, 스레드 1줄([그림자] 머리). 키움 조회는 함(같은 조회를 시험해야 하므로).
- 그림자 시각: 06:40과 겹치지 않게 08:10 KST 권장(07:45 코어 decide 뒤, 키움 토큰 동시 사용 피함 — 동시 호출 문제 유무는 확인 필요). 같은 SESSION 기준이라 결과 비교 가능.

## 5. 순서(세 걸음 + K3)
```
  ① 설계 1판 (이 문서)
        │
        ▼
  12/10 06:40 새 판 첫 실행 확인 ── 실패면 기준판 다시 정하고 멈춤
        │
        ▼
  ② 구현: 로더·본문·그림자 본문 + diff + H1 시험 기록 (Opus·high)
        │
        ▼
  ③ 독립 검수 (새 Fable 스레드)  +  K3 판정 (새 Opus·xhigh 스레드, 연구 기록 쓰는 주체 이전)
        │
        ▼
  사장 카드 1장 (schedule-to-room-1124c: 그림자 만들기~옮기기~되돌리기까지 덮음)
        │
        ▼
  그림자 5 실행일 → 판정 파일 (새 Fable 스레드)
        │
        ▼
  통과 시: 사장실 예약 만들기 + room-migrated.json·README 등록 + 옛 예약 끄기(같은 때)
        │
        ▼
  다음 날 09:35 결과 모음 '이관 대조 OK' 확인
```

## 6. 그림자 통과 기준(초안 — ③에서 고정)
1. 5 실행일 모두 기기 연결·본문 해시 일치·끝까지 완료(비서 그림자는 11/27·28 기기 연결 실패로 불통과한 선례).
2. 그림자 research-record가 저장소 스키마 검사(finalize) 통과, earnings 상태(VERIFIED/NOT_ANNOUNCED)가 같은 날 옛 기록과 종목별로 같음. 다르면 원인이 WebSearch 결과 차이인지 적음.
3. 판정(트리거·점검 상태)이 옛 대시보드 runs와 같음, 차이는 한 줄씩 원인.
4. 07:45 이전 완료 시각(옮긴 뒤 06:40 시작 기준) — 그림자는 08:10이라 소요 시간으로 추정.
5. 스레드 문맥 증가량 기록(get_session) — 25만 도달 예상일.

## 7. 되돌리기
새 사장실 예약 끄기 + 옛 Cowork 예약 enabled=true(지시문 불변이라 재서명 불요 — 확인 필요) + room-migrated.json removed 칸 기록.

## 8. 연결표(지침 8절)
| 자료 | 읽는 점검 | 바뀌는 행동 | 끊김 알림 | 상태 |
|---|---|---|---|---|
| 사장실 판 research-record.json | 07:45 코어 decide(CLAUDE.md 67~70행) | 주문표 매수 허용/막힘 | 없거나 틀리면 매수 막힘 + 08:50 코어 알림, 통합 점검 PushNotification | 연결(지금과 같음) |
| 사장실 판 대시보드 runs | 사장·결과 모음 | 표시 | 기록 실패 줄 | 연결 |
| 로더 해시·본문 해시 | 09:35 결과 모음 이관 대조(migrated_check.py) | 🔴 첫 줄 | 결과 모음 글 | 연결(등록 뒤) |
| 그림자 결과 | 판정 파일(새 Fable 스레드) | 옮기기 여부 | 판정 없음 = 옮기지 않음 | 설계 |

## 9. 남은 확인(확인 필요)
- 사장실 예약 스레드의 하위 작업자가 kiwoom_query·db_write를 부를 수 있는지. → 12/10 08:2x KST 이 대화형 스레드의 하위 작업자는 ToolSearch로 kiwoom_query·db_write·db_get·device_bash·device_commit_files·PushNotification·WebSearch·WebFetch 8개 모두 받음(부르지는 않음). 예약이 깨운 턴에서도 같은지는 그림자 첫 실행에서 확인.
- 키움 같은 토큰을 06:40 옛 예약과 08:10 그림자가 하루 두 번 쓰는 데 문제 없는지.
- ic-core-values/values.json을 코어나 다른 예약이 읽는지.
- 옛 Cowork 예약을 다시 켤 때 PC 재서명이 필요한지.
- 지침 3절 '적힌 웹 주소'에 횟수 한도가 적힌 WebSearch가 들어가는지(사장 결정 안건) — 안 들어가면 지침 3절 한 줄 개정이 이전의 선행 조건.

결론을 바꿀 조건: 하위 작업자가 키움·db 도구를 못 부르면 문맥 문제로 이전 안을 접고 '통합 점검 교체를 모아서'(schedule-to-room-proposal 1절 ㉡)로 돌아간다.

## 10. 사장 결정 (2026-12-10)
- 08:38:26 KST 결정 카드 '허용 — 지침 3절 한 줄 개정': 예약 전용 스레드가 지시문에 목적·횟수 한도가 적힌 WebSearch를 할 수 있게 지침 3절 ①을 고친다. 문구 = ic-to-room-guideline-v2.24-paste-2026-12-10.md. 효력은 사장이 지침에 붙여 넣은 때부터. active-decisions A절 ic-to-room-1210.
- 남은 해석 2건(키움 대상이 매일 바뀜, 대시보드 쓰기)은 본문에 명령·대상 규칙을 그대로 적는 것으로 처리하고 ③ 독립 검수에서 본다.

## 11. 구현 메모 (2026-12-10 08:5x KST 확인)
- 규칙 파일은 해시로 고정돼 있어 고치지 않는다. 사장실 본문에 '사장실 도구 대응' 단락 1개를 두고(2단계 보충처럼 "조회 방식이 규칙 파일과 다르면 이 단락이 이긴다"), ArtifactData를 db_*로 바꿔 읽게 한다.
- ArtifactData를 쓰는 곳: 지시문 9행(ToolSearch)·131행(fix1 update), 규칙 파일 54행(0) 직전 기록 query, out_dir)·174행(대시보드 set·get, if_version)·176~409행 검증 python 5개(DIR = out_dir, 파일 <DIR>/runs/<날짜>.json 읽음).
- 어댑터 필요: db_query·db_get as_file 결과는 '알림 머리 + 한 줄 JSON(id·data·version·updatedAt)' 파일이라, 검증 python이 읽는 <DIR>/runs/<날짜>.json 모양으로 바꾸는 작은 python을 본문에 적는다. Cowork ArtifactData의 get 파일 모양(data 감쌈 여부)은 확인 필요 — build는 'data' 감쌈을 풀어 읽으므로 감싼 모양으로 맞춘다.
- 쓰기: set → db_write op set(ifVersion = 읽은 version, 없으면 생략), fix1 update → db_write op update(data = buyreq-fix.json 내용).

## 12. 옛 Cowork 예약 설정 (2026-12-10 11:3x KST get_trigger, 읽기만)
- trig_01YWzNq847nJfNgDUnnukBqP '보유·관심 종목 통합 점검 (장마감 후)': CRON_TZ=Asia/Seoul 40 6 * * 2-6, model claude-sonnet-5-5, permission_mode auto, 폴더 2개(코덱스저장소, E:\사업\##금동한\chatgpt_종목분석결과), 저장 지시문 머리 v3.12.25-L+R2(updated_at 2026-12-09T02:34:10Z), 마지막 실행 2026-12-09T21:40Z SUCCEEDED.
- 옮길 때 맞출 것: 사장실 예약 스레드 모델은 Opus·high — K3 판정 조건 K1(ic-to-room-k3-verdict-2026-12-10.md)과 지침 7절 '판단이 들어가는 점검'. 옛값 Sonnet 5.5 → 새값 Opus·high로 카드에 함께 적는다, 권한 모드는 auto보다 높이지 않음. 두 번째 폴더(chatgpt_종목분석결과)는 지시문·규칙 파일 v3.12.25에서 쓰는 곳 없음(grep 0건) — 사장실 스레드에는 붙이지 않는다(연결 폴더 추가 상시 금지).
