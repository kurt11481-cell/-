PASS T2 로더 1단계 규칙 해시 — RULES 173361 bytes sha256(LF 정규화) a10d4ed3188b103c8948000697
PASS T2b build·finalize·fix1 구간 해시 3 MATCH
PASS T2c RESUME 줄 구간이 검증 5와 맞음
PASS T2d 옛 규칙 파일 이름이 남지 않음
PASS T3 2026-12-11 재생: 낡은 사본만 STALE, 나머지 통과, 스키마 통과 — 그날 통과였던 낡은 확인 ['PANW']
PASS T4 2026-12-11 ① 칸: 코어가 막는데 통과로 남는 칸 0 — FIX1 ['PANW']
PASS T3 2026-12-17 재생: 낡은 사본만 STALE, 나머지 통과, 스키마 통과 — 그날 통과였던 낡은 확인 ['BE', 'DELL', 'LITE', 'PLTR']
PASS T4 2026-12-17 ① 칸: 코어가 막는데 통과로 남는 칸 0 — FIX1 ['BE', 'LITE', 'PANW', 'DELL', 'PLTR']
PASS T3 2026-12-18 재생: 낡은 사본만 STALE, 나머지 통과, 스키마 통과 — 그날 통과였던 낡은 확인 ['DELL', 'PWR']
PASS T4 2026-12-18 ① 칸: 코어가 막는데 통과로 남는 칸 0 — FIX1 ['DELL', 'PWR']
PASS T3 2026-12-19 재생: 낡은 사본만 STALE, 나머지 통과, 스키마 통과 — 그날 통과였던 낡은 확인 ['DELL', 'PWR']
PASS T4 2026-12-19 ① 칸: 코어가 막는데 통과로 남는 칸 0 — FIX1 ['DELL', 'PWR']
PASS T3 2026-12-22 재생: 낡은 사본만 STALE, 나머지 통과, 스키마 통과 — 그날 통과였던 낡은 확인 []
PASS T4 2026-12-22 ① 칸: 코어가 막는데 통과로 남는 칸 0 — FIX1 ['PANW', 'DELL', 'PLTR', 'NET']
PASS T3 2026-12-23 재생: 낡은 사본만 STALE, 나머지 통과, 스키마 통과 — 그날 통과였던 낡은 확인 ['BE', 'DELL', 'LITE', 'PWR']
PASS T4 2026-12-23 ① 칸: 코어가 막는데 통과로 남는 칸 0 — FIX1 ['BE', 'LITE', 'DELL', 'PWR', 'NET']
PASS T4b 12/22 실제 기록 그대로: 옛 fix1은 놓치고 새 fix1은 PANW·DELL·PLTR·NET 고침
PASS T5 build 연 기록 없음(재료만 있음) — None
PASS T5 build 다른 주소로 연 기록 — None
PASS T5 build 못 엶 줄 — None
PASS T5 build 공지가 보인 줄 — None
PASS T5 build 어제 줄 — None
PASS T5 build 오프셋 없는 시각 — None
PASS T5 build 빈 메모 — None
PASS T5 build 모르는 메모 — None
PASS T5 build 사본인데 시각 없음 — None
PASS T5 build 날짜 오류 — None
PASS T5 build 시간대 없음 — None
PASS T5 build 새로 연 줄은 연 시각 — 2026-12-23T06:44:00+09:00
PASS T5 build 마감 뒤 사본 — 2026-12-23T06:30:00+09:00
PASS T5 build 두 메모면 이른 쪽 — 2026-12-21T19:00:00+09:00
PASS T5 MVLL은 MRVL 줄을 씀
PASS T6 LITE 11/02 조기 발표(실제 피드): 11/05 이월을 뺌, DELL은 남음 — RR OK earnings 1 facts 0 anchor_dropped [] early_dropped ['LITE:8-K 2.02 2026-11-02']
PASS T6 발표 당일 8-K는 남김 — RR OK earnings 1 facts 0 anchor_dropped [] early_dropped []
PASS T6 90일 뒤 다음 분기 날짜는 남김 — RR OK earnings 1 facts 0 anchor_dropped [] early_dropped []
PASS T6 45일은 뺌 — RR OK earnings 0 facts 0 anchor_dropped [] early_dropped ['DELL:8-K 2.02 2026-11-24']
PASS T6 2.02 없는 8-K는 남김 — RR OK earnings 1 facts 0 anchor_dropped [] early_dropped []
PASS T6 다른 종목 8-K는 남김 — RR OK earnings 1 facts 0 anchor_dropped [] early_dropped []
PASS T6 피드 없음이면 지금처럼 이월 — RR OK earnings 1 facts 0 anchor_dropped [] early_dropped ['feed-unreadable IndexError']
PASS T6 MVLL은 MRVL 공시로 봄 — 0 anchor_dropped [] early_dropped ['MRVL:8-K 2.02 2026-11-23', 'MVLL:8-K 2.02 2026-11-23']
한계 확인: CRWD는 그때 피드 명단 밖이라 finalize 검사로는 안 걸림(목록 다시 열기가 맡음) — 남음
PASS T6d 11/03에 빼면 11/04 미공지도 막힘(과거 날짜로 적으면 열렸을 것 → 새 지시문은 과거 날짜 쓰기 금지) — ('EARNINGS_DATE_UNVERIFIED', 'EARNINGS_NOT_ANNOUNCED_CHECKED')
PASS T6e 피드가 48시간보다 낡으면 feed-old 표시 — nings 1 facts 0 anchor_dropped [] early_dropped ['feed-old']
PASS T5c 날짜 주소 못 엶 뒤 원래 주소 — True
PASS T5c 공지 줄 뒤 미공지 줄 — False
PASS T5c 이월인데 다른 날짜 공지 — False
PASS T5c 이월인데 결과 발표됨 — False
PASS T5c 이월, 같은 날짜 공지 — True
PASS T5c 이월, 못 엶 — True
PASS T5d 연 기록 없는 이월은 남기고 드러냄 — opy False dropped [] copies {} stale [] carry_noline ['PWR']
PASS T5e 깨진 연 기록 파일이어도 기록은 만들어지고 미공지만 빠짐
PASS T7 2026-12-10 R5: 틀린 칸만 잡고, 고치면 OK — {'BE': 'none', 'LITE': 'hit', 'SOXL': 'hit'}
PASS T7 2026-12-11 R5: 틀린 칸만 잡고, 고치면 OK — {'BE': 'none', 'LITE': 'hit', 'SOXL': 'hit'}
PASS T7 2026-12-12 R5: 틀린 칸만 잡고, 고치면 OK — {'BE': 'none', 'LITE': 'hit', 'SOXL': 'hit'}
PASS T7 2026-12-15 R5: 틀린 칸만 잡고, 고치면 OK — {'BE': 'none', 'LITE': 'hit', 'SOXL': 'hit'}
PASS T7 2026-12-16 R5: 틀린 칸만 잡고, 고치면 OK — {'BE': 'none', 'LITE': 'hit', 'SOXL': 'hit'}
PASS T7 2026-12-17 R5: 틀린 칸만 잡고, 고치면 OK — {'BE': 'none', 'LITE': 'hit', 'SOXL': 'hit'}
PASS T7 2026-12-18 R5: 틀린 칸만 잡고, 고치면 OK — {'BE': 'none', 'LITE': 'none', 'SOXL': 'hit'}
PASS T7 2026-12-19 R5: 틀린 칸만 잡고, 고치면 OK — {'BE': 'none', 'LITE': 'none', 'SOXL': 'hit'}
PASS T7 2026-12-22 R5: 틀린 칸만 잡고, 고치면 OK — {'BE': 'none', 'LITE': 'none', 'SOXL': 'hit'}
PASS T7 2026-12-23 R5: 틀린 칸만 잡고, 고치면 OK — {'BE': 'none', 'LITE': 'hit', 'SOXL': 'hit'}
INFO 새 칸대로였으면 12/11~12/23 알림 ②가 나갔을 R5 변화: ['12-23 LITE none→hit']
합계 60 / 60 PASS
sha256 loader ababae707c66049fe847db3691b0d7bbc6007e4a43cb917f6db2e22aea48d0f0 rules a10d4ed3188b103c89480006978af121fdd678c82251ebd5608ee209a37967e8
