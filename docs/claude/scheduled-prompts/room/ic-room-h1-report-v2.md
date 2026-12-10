# 통합 점검 사장실 이전 H1 시험 기록 2판 (2026-12-10 KST, ic-to-room-1209 ② 구현 2판)

1판(ic-room-h1-report.md) 뒤 독립 검수(docs/claude/ic-to-room-review-2026-12-10.md)의 그림자 전 고칠 점 F1~F4·F7·F8과 F10(그림자 시각)을 반영했다. 1판 파일은 되돌리기용으로 둔다.

## 대상 (sha256 = CR 지운 UTF-8, docs/claude/scheduled-prompts/room/)
| 파일 | sha256 | 크기 |
|---|---|---|
| 기준 지시문 integrated-check-daily.txt v3.12.25-L+R2 | a9789a01afeebf3d8709173c4a82845dd1758edfb586a092f13b49de1ce3336f | 57,502 B |
| 옮길 본문 ic-room-body-v2.txt | 20ff738346b6cb693218267cfa75323949b6e08635828a4ef8d452b6a447f3dc | 64,212 B |
| 그림자 본문 ic-shadow-body-v2.txt | 60c2b873d039109b0a9866cfbe7110be6bdd8a2bf7a084e9d26ad0659b22321c | 65,372 B |
| 옮길 로더 ic-room-loader-v2.txt | c9c54e69bb1c17e194fafaab426141fe27fb34bba2c3b37175206a053c33161f | 4,792 B |
| 그림자 로더 ic-shadow-loader-v2.txt | c3dbc1ed1fc5481bce5ae3c87a8c54f7a48e6b9dbf596c074db31e96226dcf45 | 4,280 B |
diff: v3.12.25-to-ic-room-v2 · v3.12.25-to-ic-shadow-v2 · ic-room-v2-to-ic-shadow-v2 · ic-room-v1-to-ic-room-v2 · 로더 v1→v2 2개(.diff).

## 2판에서 바뀐 곳
- F1: ㉲를 목적별 한도로 다시 씀 — 3) 공식 사실 확인 보유·관심 종목마다 1회 · 2) 실적 일정 종목마다 1회 · 5) 뉴스 8회 · 원장 3회 · 6) 단서 must 종목마다 1회 · 6) 그 밖 후보 6건 · 4.㉯ 실적일 확인 종목마다 1회 · 실행당 합계 40회 — 4.㉯ 실적일 확인 몫(코어 입력)은 처음부터 떼어 두고, 다른 목적이 남은 몫에 닿으면 SKIPPED_BUDGET(보고·대시보드에만) 적고 계속. 목록 밖 목적은 검색 안 함. 스윙 관찰(규칙 401~407행)은 WebFetch만 써서 목록에 넣지 않음(규칙 파일 직접 확인).
- F2: 연구 기록 임시 경로를 날짜 폴더 /mnt/project-files/ic-room/<DAY>/ (그림자 room-shadow/ic/<DAY>/), mkdir를 (2) build 맨 앞으로 옮김(build는 폴더를 만들지 않음 — 날짜 폴더라 순서가 어긋나면 연구 기록 실패), <DAY> = 4단계 ㉮의 DAY(오늘 한국 날짜).
- F3: scn27h1 대체 경로(/tmp/scn.py)에도 sha256 197fb25c… 대조.
- F4: ㉳ 키움 대상 = 정규식 ^[A-Z]{1,5}$ + 출처(잔고 응답 보유·관심 members·규칙 파일 적힌 종목) 셋 중 하나, 아니면 '키움 대상 형식 오류'.
- F7: 두 로더의 하위 작업자 Bash·Read 허용 경로에 도구 결과 저장 폴더(/root/.claude/projects/…/tool-results).
- F8: 그림자 0단계 select에서 db_write·PushNotification 제거(max_results 10).
- 그림자 규칙 ④ 한 줄에 키움 시세 기준 시각·ICV 입력 상태 파일 수정 시각을 더함(09:05 실행과 06:40 진짜 실행의 입력 차이를 설명하려고).
- F10: 그림자 로더 시각 08:10 → 09:05 KST(08:30 코어 결정·08:50 코어 알림과 안 겹치게). 09:25 비서 제안·09:35 결과 모음과 키움을 같이 쓰는지는 확인 필요.

## 시험 결과
- 구간 해시: 두 본문 build 41002709… · fix1 8f64e6d3… MATCH, finalize 본문 a6bcd6c6… / 그림자 cf5bc733… MATCH(각 본문 4.의 대조 값과 같음).
- migrated_check.py v2(67b249d4…): 두 로더 × 7경우 — 정상 OK, 꺼짐·승인 밖 변경·로더에 본문 해시 없음·일정 다름·목록에 없음·본문 다름 RED(h1-migrated-check-v2.txt).
- 키움 profile 저장소 시험 규칙(test_scheduled_prompt_kiwoom_profile.py): 4개 파일 모두 통과.
- DBF python은 1판과 같은 코드(12/10 시험 그대로).

## 남은 확인
- F5(결과 모음에 loader_sha256)는 옛 예약 끄기 전 결과 모음 개정 제안으로 따로. 그 전엔 create_trigger 응답 derived_state.prompt 해시를 로더 해시와 대조.
- 예약이 깨운 턴의 하위 작업자 도구(kiwoom_query·db 도구)는 그림자 첫 실행에서 확인.

## 그림자 판정 때 맞출 것 (검수 문서 5절은 08:10 기준)
- P2 "06:40~08:10 사이 새 공지" → 06:40~09:05로, P5의 "08:10 전 수정 시각·08:10 전후 version" → 09:05로 읽는다.
- P3 "VALUES OK면 가격 트리거 100% 같음": 06:40 뒤 바뀐 입력(주간거래 시세·07:45 코어 뒤 상태 파일)으로 설명되는 차이는 [그림자] 줄의 두 시각으로 원인 한 줄을 적어 인정할지 판정 스레드가 정한다(확인 필요: 09:05 KST overseas quotes info가 주간거래 값을 주는지).

## 재검토 기록
- 조언(Opus·medium 형식 점검, 사용 한도 경고라 아껴 부름) 6건 — 결론 바뀜 0 · 정정 6(검수 기준 시각 08:10→09:05 메모, [그림자] 줄에 입력 시각, 4.㉯ 검색 몫 먼저 떼기, mkdir를 build 앞으로, ㉮ 뜻 고정, 스윙 관찰 검색 자리 확인 — 규칙 401~407행은 WebFetch만이라 ㉲ 그대로) · 미반영 0. 반영 뒤 해시·구간 해시·migrated_check·키움 profile 시험 다시 통과(작업자 149k 토큰, 4.5분).
