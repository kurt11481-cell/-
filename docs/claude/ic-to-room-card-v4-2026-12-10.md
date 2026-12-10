# 통합 점검 그림자 예약 지시문 교체 승인 안 (3판 → 4판, 2026-12-10 KST)

부딪히는 결정: schedule-to-room-1124·1124c(작업 하나당 승인 1건, H1·독립 검수·K3 뒤), ic-to-room-1210b(그림자 만들기 카드 12:19:35 — 이 카드는 그 그림자의 지시문 교체 1건), swing-mu-1209(진짜 예약 v3.12.26, 12:01 교체).

## 왜
진짜 통합 점검이 12:01 KST에 v3.12.26(76f66996…)으로 바뀌었다. 그림자 3판은 v3.12.25(a9789a01…) 기반이라 스윙 관찰 구간(대상 6→13종목, CIK 표, 판정 문장 1개)이 달라 통과 판정 날로 셀 수 없다.

## 바꿀 것 (예약 trig_01BE8XFE9ffVFjo5RrV1BCQg 지시문 1개만)
| 칸 | 지금 | 바꾼 뒤 |
|---|---|---|
| 지시문(로더) | ic-shadow-loader-v3.txt dc8012b1f89d8f06d6570a88fbd958c99285968fffca716e6f31ac5309bdb579 | ic-shadow-loader-v4.txt 0fabd1e67899c265855974fc999940af8e9500ba2fa76745fd0115dd9ecf8012 |
| 로더가 대조하는 본문 | ic-shadow-body-v3.txt b53caa260fb1e585db9ec649cfc2184cbec3aef6818d384d0961e351817fd34f | ic-shadow-body-v4.txt cfdc1782e6518ce6e724eca2ad273de8842a4ab03c37539f7896e498dd320f2f |
| 일정 | CRON_TZ=Asia/Seoul 5 9 * * 2-6 | 불변 |
| 모델 | 빈 값(스레드 Opus 5.5, 하위 작업자 opus·high) | 불변 |
| 폴더 | 코덱스저장소만 | 불변 |
| 권한 모드 | auto | 불변 |
| 켜짐(enabled) | 켜짐 | 불변 |
| 깨우는 스레드 | '예약: 통합 점검 그림자' session_01KuMGKg4HKjeat9HxcySMe9 | 불변 |
| 쓰는 곳 | workspace/outputs/room-shadow/ic/ 만 | 불변 |

diff(docs/claude/scheduled-prompts/room/): 로더 ic-shadow-loader-v3-to-ic-shadow-loader-v4.diff(본문 경로·본문 해시 2곳·머리 'v4 로더'), 본문 ic-shadow-v3-to-ic-shadow-v4.diff(머리 1줄·v3.12.26 머리 조각·규칙 파일 경로 6곳·규칙 해시 1곳·자기 경로 2곳·단락 판 표시 2곳), 기준판 대비 v3.12.26-to-ic-shadow-v4.diff.
실제 행동 변화 = 규칙 파일 v3.12.26 401~403·405행 스윙 관찰뿐(1행 머리말 말고 다른 줄 없음)(진짜 예약과 같음). build·finalize·fix1 구간·ICV·판정·F11~F14·사장실 예약 범위·WebSearch/WebFetch 한도 그대로.

## 시험 (ic-room-h1-report-v4.md)
기준판 차이 3가지뿐 assert 통과 · (기준판→본문) 차이 구조 v3와 같음(머리 1줄만 늘어남) · 구간 해시 MATCH · migrated_check 7경우 기대대로 · 키움 profile 규칙 통과.

## K3 조건 (ic-to-room-k3-verdict-2026-12-10.md, 조건부 통과 그대로)
권한·한도·코어 입력 경로 변화 없음(그림자는 room-shadow만). K1 모델 Opus·high 그대로. K3 판정과 독립 검수는 3판 대상이다. 4판은 3판 대비 경로·해시·머리·판 표시만 달라(ic-shadow-v3-to-ic-shadow-v4.diff) 다시 받지 않고, 오늘 Fable 형식 점검(medium)으로 갈음한다. K6 커밋 뒤 해시 다시 대조는 교체 직전에 회사PC 파일로 4개 해시 재계산. 검수 5절 2판 통과 기준(P1~P9) 그대로, 통과 날은 4판 첫 실행부터 센다.

## 하는 법 (승인 뒤, 같은 날 KST 1회)
1. 회사PC에서 로더 0fabd1e6…·본문 cfdc1782…·규칙 파일 eb6a49f6…·swing-watch.json 7a7531d1… 4개 해시(CR 지운 값)를 다시 계산한다(12/10 12:5x KST 1차 확인 일치).
2. update_trigger(trig_01BE8XFE9ffVFjo5RrV1BCQg)로 지시문만 바꾼다 — CR을 지운 파일 글자 그대로(손으로 옮겨 적지 않음), 보내기 전 클라우드 사본 sha256 0fabd1e6… 확인.
3. 응답 derived_state.prompt 해시 = 0fabd1e6… 확인, get_trigger로 일정·모델·폴더·enabled 불변 확인.
4. README 표·변경 기록 갱신, active-decisions 한 줄.

## 위험
- 4판과 진짜 v3.12.26 모두 아직 실행된 적이 없고, 12/11이 예약 턴 도구 확인과 첫 판정을 겸한다. 도구·모델 확인이 실패하면 그날은 판정 날로 세지 않는다.
- 실행 시각 차이(진짜 06:40, 그림자 09:05): 그 사이 접수된 8-K는 그림자만 잡는다. 스윙 관찰 줄·-earn-sw 건수 차이는 불일치로 세지 않고, 다음 날 진짜 기록에 같은 fact_id가 생기는지로 본다.
- WebFetch 허용 주소 문장(본문 ㉲ ②~④ '피드·검색 결과가 준 주소일 때만')이 규칙 403~404행의 조립 주소(Archives 색인·EX-99.1)를 막는 것으로 읽힐 수 있다(3판부터 같은 문장). 첫 실행에서 '확인 필요(허용 밖 주소)'·건너뜀이 나오면 다음 판에 한 문장을 더한다.
- WebFetch 실행당 40회 상한은 그림자에만 있다. SKIPPED_BUDGET와 스윙 관찰 건너뜀이 함께 나온 날은 스윙 줄 차이를 불일치로 세지 않는다.

## 되돌리기
update_trigger로 지시문을 ic-shadow-loader-v3.txt(dc8012b1…) 바이트 그대로 되돌림. 또는 그림자 예약 끄기(enabled=false). 진짜 기록·대시보드·코어는 건드리지 않으므로 그 밖에 되돌릴 것 없음. 되돌리면 3판은 스윙 관찰이 '건너뜀(목록 바뀜)'이라 판정 날 세기를 멈추고, README 표의 로더 해시도 dc8012b1…로 함께 되돌린다.

## 12/11 09:05 첫 실행
오늘 바꾸면 12/11 09:05 첫 실행이 4판으로 돈다. 로더가 부르는 도구(device_stage_files·Agent 하위 작업자·기기 도구·kiwoom_query·db 읽기)는 3판과 4판이 같으므로 예약 턴 도구 확인은 4판 실행으로도 똑같이 되고, 그날이 통과 판정 첫날도 된다. 3판으로 두면 그날 스윙 관찰은 '건너뜀(목록 바뀜)'이 나와 판정 날로 못 세고, 교체 승인은 12/11에 다시 받아야 한다(지침 4절 ① 같은 날 1회).

조언(Fable, medium 형식 점검) 8건 — 결론 바뀜 0 · 정정 8 반영(본문은 해시 때문에 그대로, 카드·H1 기록만).
