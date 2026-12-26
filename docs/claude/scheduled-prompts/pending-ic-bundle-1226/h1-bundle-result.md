PASS B1a 1~450행 가운데 바뀐 행 = 미리 적은 11행
PASS B1b 335·336~399·400~407·408~450행 글자까지 같음
PASS B1c 파이썬 조각은 2-2)만 다름
PASS B1d 로더의 ②-1 줄 구간 = 실제 줄 — [451, 460]
PASS B2a 엔진 조각만 더한 판에서 구절을 떼면 2~450행이 v3.12.27과 글자까지 같음
PASS B2b 머리말은 앞에 붙기만 함
PASS B2c 단락 첫 문장이 칸 없음·null이면 건너뜀
PASS B2d 엔진 조각은 build·finalize·fix1을 바꾸지 않음
PASS B2e full의 ②-1 = 엔진만 더한 판의 ②-1
PASS B3a 2-2) 조각 = 앞서 시험한 block-2-2-new.py와 글자까지 같음 — 7b57038a
PASS B3b 밤사이 접수: 옛 0건 → 새 1건
PASS B3c 다음 날에는 다시 안 뜸
PASS B4 한 줄 새로 연 것 (옛 → 새) — ('12-24T06:44', '12-24T06:44')
PASS B4 한 줄 저장본 (옛 → 새) — ('12-22T23:40', '12-22T23:40')
PASS B4 앞 저장본·뒤 none (옛 → 새) — ('12-24T06:46', '12-22T23:40')
PASS B4 앞 none·뒤 저장본 (옛 → 새) — ('12-22T23:40', '12-22T23:40')
PASS B4 두 줄 다 none (옛 → 새) — ('12-24T06:46', '12-24T06:46')
PASS B4 앞 못 엶(빈 메모)·뒤 none (옛 → 새) — ('12-24T06:46', '12-24T06:46')
PASS B4 앞 모르는 메모·뒤 none (옛 → 새) — ('12-24T06:46', None)
PASS B4 어제 저장본 줄·오늘 none (옛 → 새) — ('12-24T06:44', '12-24T06:44')
PASS B4 어제 줄만 (옛 → 새) — (None, None)
PASS B4 앞 공지·뒤 미공지 (옛 → 새) — (None, None)
PASS B5a 기준표는 NET 2줄만 더해짐 — ['2026-02-10', '2026-05-07', '2026-08-06', '2026-11-05']
PASS B5b 옛 기준표 2026-12-30: 주소만 바꿔서는 막힘 — ed ['NET:anchor-missing'] early_dropped ['feed-unreadable IndexError']
PASS B5b 옛 기준표 2027-01-15: 주소만 바꿔서는 막힘 — ed ['NET:anchor-missing'] early_dropped ['feed-unreadable IndexError']
PASS B5c 새 기준표 2026-12-30: 통과 — RR OK earnings 1 facts 0 anchor_dropped [] early_dropped ['feed-unreadable IndexError']
PASS B5c 새 기준표 2027-01-16: 통과 — RR OK earnings 1 facts 0 anchor_dropped [] early_dropped ['feed-unreadable IndexError']
PASS B5c 새 기준표 2027-01-19: 예상일 창이라 막힘 — chor_dropped ['NET:anchor-window 2027-02-09'] early_dropped ['feed-unreadable IndexError']
PASS B5c 새 기준표 2027-02-05: 예상일 창이라 막힘 — chor_dropped ['NET:anchor-window 2027-02-09'] early_dropped ['feed-unreadable IndexError']
PASS B5d 다른 종목 결과는 기준표를 바꿔도 같음 — 12
PASS B5e NET 피드 실물: 30건 안에 지난 실적이 보이고 뒤에 날짜 공지 없음, 맨 위 45일 안 — [8, 23]
PASS B5f 로더의 NET 주소·건수
PASS B6a Q1 문장은 끝에만 덧붙음(⑬이 보는 앞부분 그대로)
PASS B6b Q2~Q4는 글자까지 같음
PASS B6c ⑬ 비교 글은 그대로
PASS B8a TQQQ 고점 −32%인 날 ②-1 ㉡대로 적으면 검증 5 통과 — OK 검증5 0 건 [] 건너뜀 ['TQQQ 종가·고점 없음', 'TQQQ R5 항목 없음'] WARN peakReviews 없는 보유 []
PASS B8b 초안 문구 그대로(고점·종가도 적음)였으면 검증 5가 되돌렸을 것 → 문구를 고친 까닭 — FAIL 검증5 2 건 ['TQQQ peakReviews state none → near(② 멈춤 없음)', 'TQQQ triggers R5 state none → hit(종가 68 / 고점 100)'] 건너뜀 []
PASS B8c 엔진 문구 뒤에 R5 멈춤을 이어 적으면 hit은 통과, none·near는 hit으로 고침
PASS B7a 로더 60,000바이트 아래 — 57311
PASS B7b 규칙 해시 적힘·옛 파일 이름 없음
INFO 로더 바뀐 행(build 앞): [1, 4, 14, 20, 34, 42, 97, 99, 108, 109] 줄 수 291 291
PASS B7c finalize·fix1 구간은 글자까지 같음
합계 41 / 41 PASS
sha256 rules a10d4ed3188b103c loader ababae707c66049f anchors fd60cc9afbedf1c4
