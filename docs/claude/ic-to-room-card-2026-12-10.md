# 통합 점검 사장실 이전 — 그림자 예약 만들기 승인 안 2판 (2026-12-10 KST, 본문·로더 3판)

1판 카드(2판 본문)는 독립 검수 7절 F11~F14로 거뒀다.

부딪히는 결정: schedule-to-room-1124·1124c(작업 하나당 승인 1건, H1·독립 검수·K3 뒤), ic-to-room-1210(지침 v2.25 3절 ① WebSearch 한도). 이 카드는 **그림자 예약 1개 만들기**만이다. 옛 Cowork 예약(trig_01YWzNq847nJfNgDUnnukBqP)은 그대로 돈다. 실제 옮기기(새 예약 켜기 + 옛 예약 끄기)는 그림자 통과 뒤 따로 카드 1장.

## 바꿀 것
| 칸 | 옛값 (Cowork 통합 점검) | 그림자 새값 |
|---|---|---|
| 일정 | 화~토 06:40 KST | 화~토 09:05 KST(CRON_TZ=Asia/Seoul 5 9 * * 2-6) — 08:30 코어 결정·08:50 코어 알림과 안 겹치게 |
| 모델 | Sonnet 5.5 | Opus 5.5 · high(K3 조건 K1) |
| 스레드 | Cowork | 새 예약 전용 스레드 '예약: 통합 점검 그림자'(코디네이터가 Opus·high로 엶) |
| 폴더 | 코덱스저장소 + chatgpt_종목분석결과(지시문에서 쓰는 곳 0건) | 코덱스저장소만(추가 없음) |
| 권한 모드 | auto | auto(높아지지 않음) |
| 지시문 | integrated-check-daily.txt v3.12.25-L+R2 a9789a01… | 로더 ic-shadow-loader-v3.txt dc8012b1f89d8f06d6570a88fbd958c99285968fffca716e6f31ac5309bdb579 → 본문 ic-shadow-body-v3.txt b53caa260fb1e585db9ec649cfc2184cbec3aef6818d384d0961e351817fd34f |
| 쓰는 곳 | 대시보드 runs·연구 기록·코어 계산값·푸시 | workspace/outputs/room-shadow/ic/ 만. 대시보드 쓰기·푸시·코어 입력 없음 |

diff: docs/claude/scheduled-prompts/room/v3.12.25-to-ic-shadow-v3.diff, ic-room-v3-to-ic-shadow-v3.diff. 시험: ic-room-h1-report-v3.md(구간 해시 MATCH, DBF, migrated_check 정상 OK·이상 6경우 RED, 키움 profile 규칙, db_write 32KB 옮겨 적기 같음·약 2분).

판정 로직은 기준판과 같다. 새로 생긴 것은 검색 한도 1건(공식 사실 확인 종목당 1회)과 실행당 합계 상한(WebSearch·WebFetch 각 40회)이다.

## 사장 해석 1건 (검수 F12)
지침 3절 ①은 '적힌 웹 주소'만 열게 한다. 3판 본문은 공시 피드·검색 결과가 준 주소 중 ② sec.gov ③ 점검 대상 회사 공식 도메인(IR·뉴스룸) ④ businesswire·prnewswire·globenewswire의 그 회사 보도자료만 열고, 이 목록을 '적힌 웹 주소'로 본다. 이 해석을 받지 않으면 실적일·공시 본문 확인이 '확인 필요'로 남는 날이 늘어 점검 상태가 '불완전'이 되기 쉽다.

## K3 조건 (docs/claude/ic-to-room-k3-verdict-2026-12-10.md, 조건부 통과)
- K1 모델 Opus·high 이상 — 이 안에서 지킴.
- K2 옮길 때 옛 예약 끄기와 새 예약 켜기는 같은 턴 — 옮기기 카드 때.
- K3 그림자가 진짜보다 매수를 더 허용하는 쪽으로 다르면 불통과, 걸린 시간 80분 이하 — 그림자 판정 기준(검수 문서 5절 2판 P1~P9: 08:00까지 끝남, 알림 비교 포함).
- K4 /mnt/project-files/ic-room/ 은 옮길 본문만 씀 — 그림자는 room-shadow/ic/<DAY>/.
- K5 출처는 로더 스레드 글 — 로더 3)·4).
- K6 커밋 뒤 해시 다시 대조 — 회사PC에서 3판 4개 파일 해시 다시 계산해 같음(12/10 12:2x KST).

## 되돌리기
그림자 예약 끄기(enabled=false) 1번. 저장소 진짜 기록·대시보드·코어에는 쓰지 않으므로 그 밖에 되돌릴 것 없음.

## 만든 뒤 확인
create_trigger 응답 derived_state.prompt 해시 = dc8012b1…(검수 F5, 결과 모음에 loader_sha256 넣기 전까지 이 방식). README 표·변경 기록 갱신, room-migrated.json은 옮기기 때.
