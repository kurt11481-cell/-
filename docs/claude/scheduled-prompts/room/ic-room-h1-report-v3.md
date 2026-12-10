# 통합 점검 사장실 이전 H1 시험 기록 3판 (2026-12-10 KST, ic-to-room-1209)

2판(ic-room-h1-report-v2.md) 위에 독립 검수 7절(Fable 재검수) F11~F14와 정정을 반영했다. 만든 법 = 2판 파일에 ic-v3-patch.py.txt(원문에 정확히 n번 있는 문자열만 바꿈) 적용. 1·2판 파일은 되돌리기용으로 둔다.

## 대상 (sha256 = CR 지운 UTF-8, docs/claude/scheduled-prompts/room/)
| 파일 | sha256 | 크기 |
|---|---|---|
| 옮길 본문 ic-room-body-v3.txt | 1802a9e327928c09bffd45b27575426d467d0a0b283d68031d5b69f1c243a975 | 68,094 B |
| 그림자 본문 ic-shadow-body-v3.txt | b53caa260fb1e585db9ec649cfc2184cbec3aef6818d384d0961e351817fd34f | 68,992 B |
| 옮길 로더 ic-room-loader-v3.txt | 871ef65db631abbd7b3c668d9f9485f121c2c1be5961ab3ade86c12d8035f6b7 | 4,964 B |
| 그림자 로더 ic-shadow-loader-v3.txt | dc8012b1f89d8f06d6570a88fbd958c99285968fffca716e6f31ac5309bdb579 | 4,452 B |
diff: v3.12.25→ic-room-v3·ic-shadow-v3, ic-room-v2→v3, ic-shadow-v2→v3, ic-room-v3→ic-shadow-v3, 로더 v2→v3 2개.

## 3판에서 바뀐 곳
- F11: RESUME 저장(①)에서 `rm -rf /tmp/ic /tmp/rr && mkdir -p /tmp/ic` — 고정 스레드는 /tmp가 남아 icv.txt·cardstale.txt·swing.txt를 어제 것으로 쓰는 것을 막음. 자동 요약 뒤 이어가기는 ①을 다시 안 하므로 지우지 않음.
- F12: WebFetch '적힌 웹 주소' 목록 — ① 규칙 파일·본문에 글자 그대로 적힌 주소 ② sec.gov·www.sec.gov·efts.sec.gov ③ 점검 대상 회사 공식 도메인(IR·뉴스룸) ④ businesswire·prnewswire·globenewswire의 그 회사 보도자료. ②~④는 피드·검색 결과가 준 주소일 때만. 실행당 합계 40회, 4.㉯ 몫 먼저 떼기. ③④를 '적힌 웹 주소'로 볼지는 사장 해석(카드).
- F13: 로더의 '쓰는 도구'·'하지 않는다' 목록을 본문 '사장실 예약 범위' 단락으로 그대로 옮김(하위 작업자는 프로젝트 지침을 받지 않음). 로더 3) 하위 작업자 model "opus"·effort "high", 답 첫 줄 '모델: …'. F7(로더 경로 목록)은 이것으로 대신함.
- F14: 본문 ㉰ — db_write가 실패하거나 ㉱까지 10분을 넘기면 '대시보드 기록 실패(<사유>)' 적고 스윙 관찰 → 4단계 연구 기록으로 넘어감.
- 정정: 키움 종목 코드 정규식을 저장소 build와 같은 ^[A-Z][A-Z0-9.]{0,11}$로 · DBF가 data 없는 문서(tooLarge)면 'DBF NODATA'로 실패 처리.
- 카드에 적을 정정: 판정 로직은 기준판과 같고, 검색 한도 1건(3) 공식 사실 확인 종목당 1회)이 새로 생김.

## 시험 결과
- 구간 해시: 두 본문 build·finalize·fix1 모두 본문 4.의 대조 값과 MATCH(본문 build 41002709…·finalize a6bcd6c6…, 그림자 finalize cf5bc733…, fix1 8f64e6d3…).
- DBF(3판 코드): 정상 문서 'DBF 1' · data null(tooLarge) 'DBF NODATA' · /etc/passwd 'DBF BADPATH'.
- migrated_check.py v2: 두 로더 × 7경우 — 정상 OK, 이상 6경우 RED(h1-migrated-check-v3.txt).
- 키움 profile 규칙(test_scheduled_prompt_kiwoom_profile.py와 같은 정규식): 4개 파일 통과.
- F14 db_write 시험(2026-12-10 12:1x KST, 이 대화형 스레드의 하위 작업자 Opus 5.5·high, 통합점검 대시보드의 시험 경로 h1test/ic-to-room-1209 — runs 아님, 시험 뒤 지움): 12/10 runs 문서 data 32,249 B를 db_write set으로 옮겨 적기 → version 1, db_get as_file 뒤 비교 **같음**(한 글자도 다르지 않음, 한국어·이모지 포함). db_write 한 번 약 110초, set→비교 119초, 전체 127초. 지움 성공.
  - 실전 추정: set 1회 + (조건 맞을 때) fix1 update 1회 + ㉱ 확인 = 약 3~5분. P8(06:40 + 그림자 시간 + db_write 시간 ≤ 08:00)에 db_write 몫 5분을 더해 센다.
  - 한계: 예약이 깨운 하위 작업자로는 아직 못 함(예약을 만들어야 가능). 그림자는 db_write를 하지 않으므로 옮긴 뒤 첫 5실행의 '대시보드 기록 불일치' 0건으로 확인(검수 5절).
  - 발견: DBF는 id가 날짜가 아니면 건너뜀('DBF 0') — 시험 경로라 생긴 일이고 runs(날짜 id)에는 해당 없음.

## 남은 확인
- F5(결과 모음에 loader_sha256)는 옛 예약 끄기 전 결과 모음 개정 제안으로 따로. 그 전엔 create_trigger 응답 derived_state.prompt 해시를 로더 해시와 대조.
- 예약이 깨운 턴의 하위 작업자 도구·모델(답 첫 줄)은 그림자 첫 실행에서 확인.
- 검수 5절 P9의 옛 실행 알림을 읽을 곳은 확인 필요.
