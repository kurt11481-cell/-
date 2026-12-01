# 실적일 조회 길 고침 제안 — earn-feed-1201 (2026-12-01 KST)

부딪히는 결정: **예약 작업 변경 절차**(active-decisions.md 33행, B 종류 — 코어 입력을 만드는 작업: H1 시험 + 독립 검토 + 사장 직접 입력), **earn-na a**(기준표로 미공지 빼기 — 그대로 둠), **st-1014 B**(단서 검사 — 그대로 둠). 닫힌 질문을 다시 열지 않는다. 규칙·숫자·한도 변경 없음. 효과: 미공지 인정 근거에 회사 IR 피드를 더해 세 종목의 "실적일 미확인" 매수 막힘이 풀린다(코어 입력 값이 바뀜 → 지침 4절 ④ H1·독립 검토 대상). 검사 항목 수·등급은 그대로라 제약 완화(H2) 표시는 붙이지 않는다고 보지만, 한도에 닿지 않으므로 K3는 아님 — 독립 검토에서 다시 본다.

## 1. 무엇이 막히나 (근거)
- 연구 기록 2026-12-01 earnings에는 DELL·PWR 둘만 있다. PLTR·BE·LITE·PANW는 빠져 코어가 금지 구간으로 보고 매수만 막는다(지시문 integrated-check-daily.txt 65행 '그 밖 → 넣지 않는다').
- 통합 점검 메모: BE "IR 페이지 robots 거부", LITE·PLTR "IR 목록 JS 전용", PANW "회사 페이지 못 열음"(research-record.json integrated_check_run).
- 2026-12-01 11시대 KST WebFetch 실측:

| 종목 | IR 목록 HTML | IR 보도자료 JSON 피드 | 비고 |
|---|---|---|---|
| PLTR | 열림·목록 비어 있음(JS) | **열림**, 맨 위 11/05, 11/02 실적 보도 포함 | robots는 GPTBot만 막음 |
| LITE | (JS 전용 — 점검 기록) | **열림**, 맨 위 11/23, 11/02 실적 보도 포함 | robots Allow |
| BE | 열림·"Loading"뿐(JS) | **열림**, 맨 위 11/25, 10/22 실적(10/12 날짜 공지) 포함 | robots Allow — 'robots 거부'는 다른 주소였을 것(확인 필요) |
| PANW | 403 | 403 | 회사 본 사이트 보도 목록은 WebFetch에서 잘림 |

- 세 회사 모두 지난 분기 날짜를 보도자료로 공지했다: PLTR 10/12 "Announces Date of Third Quarter 2026 Earnings Release", LITE 10/05 "Announces Reporting Date for Fiscal First Quarter 2027", BE 10/12 "to Announce Third Quarter 2026 Financial Results on October 22"(본문 열림: "after market close"). 다음 분기 공지는 아직 없다 → 고치면 오늘 기준 셋 다 NOT_ANNOUNCED.
- 날짜 공지의 LinkToDetailPage는 상대 경로(/press-releases/… · /news-details/…)라 도메인을 앞에 붙인다.

## 2. 고치는 내용 (로더만, v3.12.22 → v3.12.23)
- ㉯ 셋째 항목 끝에 한 단락: PLTR·LITE·BE는 회사 IR 도메인의 보도자료 JSON 피드를 WebFetch 1회(항목을 요약 없이 나열). 맨 위 항목이 45일 안이고, 받은 항목 안에 분기 확정 실적 보도가 있으며 그 뒤 날짜 공지 제목이 없을 때만 NOT_ANNOUNCED. 날짜 공지 제목이 있으면 본문 1회 더 열어 VERIFIED. 그 밖(실적 보도가 목록 밖, 못 엶, 낡음, 형식 다름)은 지금처럼 빼기(fail-closed). 보고 끝에 "피드: 종목별 결과(맨 위 날짜)" 한 줄.
- 4단계 머리의 검색 한도에 "날짜 공지 본문 1회 더" 한 구절, 1행 판 표기.
- 바꾸지 않음: 규칙 파일(v3.12.22, 2ef53443…), build·finalize·fix1 구간(세 해시 MATCH 확인), 일정(화~토 06:40)·모델·폴더·권한 모드, PANW 처리.
- 지금 로더 `ec95cacb…`(44,207 B) → 새 로더 `9993fa3f37987ad3fceca33eaf34e306675dcb040fcaf2bcf1690dad0502a4a9`(46,907 B, 31,950자, CR 0, 줄 수 같음, build 41002709·finalize a6bcd6c6·fix1 8f64e6d3 그대로). 지시문 길이 한도에 걸리는지 확인 필요(v3.12.21은 30,186자로 들어감).
- 형식: NOT_ANNOUNCED·VERIFIED의 source_kind "COMPANY_PRESS_RELEASE"는 64행·build 허용 목록·스키마(auto-core-research-record.schema.json 25행 enum)와 맞음. 피드 주소는 build의 금지 도메인 정규식에 걸리지 않음.
- 초안: `docs/claude/scheduled-prompts/pending-earnfeed-1201/`(새 로더 · 지금 로더 보관본) · diff `loader-v3.12.22-to-v3.12.23.diff`.

## 3. H1 시험 (옛·새 판 비교, 외부 쓰기·알림 없음)
- 입력: 12/1 연구 기록 + 오늘 피드 실측. 옛 판 = PLTR·BE·LITE 없음(매수 막힘). 새 판 = 셋 NOT_ANNOUNCED.
- finalize 기준표 검사를 같은 계산으로 다시 돌림(읽기만): 12/1·12/2·12/9·12/10 모두 PLTR·BE·LITE **유지**. PANW는 기준표 창(11/18 발표 ±21일) 때문에 12/9 기록까지 빠지고 **12/10 기록부터** 창을 벗어남(앞 정리의 '12/9'는 하루 차이 — 12/10이 맞음).
- 돈·주문 영향: 관문(R-REC1)이 닫혀 있는 동안 주문표 변화 없음. 그래서 교체는 관문이 닫혀 있는 지금이 안전하다(07:45 코어가 첫 실행 결과를 바로 읽기 때문).
- 신선도 한계: 피드에 새 보도자료가 없으면 PLTR은 12/21 기록부터 다시 빠진다(맨 위 11/05 + 45일, 매수만 막힘). LITE는 1/7, BE는 1/9. 45일 안의 묵은 사본은 이 조건으로 못 거르며, 그 구간은 finalize 창(예상일 ±21일)과 단서 검사가 막는다. 관문이 열리면 세 종목의 '실적일 미확인' 막힘이 풀린다(다른 매수 조건은 그대로).

## 4. 연결표 (자료 → 읽는 점검 → 바뀌는 행동 → 끊김 알림)
| 칸 | 내용 | 상태 |
|---|---|---|
| 자료 | 회사 IR 보도자료 JSON 피드(3개 도메인) | 연결 |
| 읽는 점검 | 통합 점검 4단계 ㉯ → build → finalize 기준표 검사 → research-record.json earnings | 연결 |
| 바뀌는 행동 | 07:45 코어 earnings_blackout이 세 종목을 금지 구간으로 보지 않음 → 관문·근거 충족 때 주문표 후보 | 연결 |
| 끊김 알림 | 피드 결과는 보고 끝 "피드:" 줄(종목별 결과·맨 위 날짜)로 보임. 실패 = 종목 빠짐(매수만 막힘). 폰 알림 없음. 주의: 대시보드 매수 요건 ①은 규칙 파일 133행(WebSearch 단계)이 정하므로 피드 성공 뒤에도 '막힘'으로 남을 수 있음(코어 판정이 맞다) | **끊김**: 이틀 연속 빠짐 폰 알림 없음. 메울 길: 12/2~12/4 "피드:" 줄 관찰 후 필요하면 다음 판 |

## 5. 남는 일
- PANW: 회사 IR이 403이라 12/10 뒤에도 미공지 근거를 못 얻음 → 계속 막힘. 길 후보(이번 판 밖): ⓐ 기준표에 이미 있는 SEC 8-K 2.02 발표일을 finalize의 '그 분기 발표 있음'으로 인정(finalize 코드 변경 = H1·독립 검토 필요) ⓑ 회사 본 사이트 보도 목록을 다른 형식으로 읽기(실측 필요). PANW 상품 승인은 12/2 코어부터.
- NTSK: 승인 없음(11/28 결정) — 대상 아님.
- 공식 일정 대조(CRWD 11/23 교훈): SEC efts 8-K 2.02 대조는 이번 판에 넣지 않음.

## 6. 승인과 적용 순서
1. 지시문 길이 한도 확인(31,950자).
2. 독립 검토 1회(새 스레드, Opus) — 최종 해시 9993fa3f 기준 이 제안·diff·H1.
3. 사장 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검` (카드 탭 아님, 이 판 v3.12.23·9993fa3f).
4. 비서실이 trig_01YWzNq847nJfNgDUnnukBqP 지시문을 pending-earnfeed-1201/integrated-check-daily.txt로 교체(이름·일정·모델·폴더 그대로) → PC 승인 창 사장이 누름 → 등록된 지시문을 되읽어 해시·CR 0 확인 → README 표·변경 기록.
5. 다음 06:40 실행의 1단계 MATCH, 연구 기록 PLTR·BE·LITE NOT_ANNOUNCED, 보고 "피드:" 줄 확인.

되돌리는 법: 같은 예약 지시문을 pending-earnfeed-1201/integrated-check-daily-v3.12.22.txt(ec95cacb…)로 다시 교체(같은 승인 절차).
결론을 바꿀 조건: 피드 주소가 403·빈 목록으로 바뀌면(그때는 빠짐 = 매수만 막힘). 회사가 날짜를 보도자료 없이 이벤트 일정·8-K에만 올리면 피드는 거짓 미공지를 낸다 — 세 회사 모두 지난 분기에 보도자료로 공지했고, 그 경우도 finalize 창(예상일 ±21일)과 단서 검사가 막는다.

재검토 기록: 조언(Fable) 1번 8건 — 결론 바뀜 0 · 정정 7(10개 창 밖 공지·이벤트 공지 서술·끊김 칸·45일 한계·승인 순서·K3 표기·상대 경로) · 미반영 1(source_kind를 COMPANY_IR로 바꾸기 — 스키마 25행 enum 확인으로 불필요) (144k 토큰, 7분 47초).

## 7. 적용 기록 (2026-12-01)

- 12:44 KST 사장 직접 입력(11:36) 뒤 비서실이 trig_01YWzNq847nJfNgDUnnukBqP 지시문 교체 — 응답 "prompt re-signed by 금동한"(updated_at 03:44:01Z). 이름·일정·모델·폴더 그대로.
- 6절 4: 보관본 scheduled-prompts/integrated-check-daily.txt = 9993fa3f…(build·finalize·fix1 MATCH), README 표·변경 기록 갱신. 등록 지시문 바이트 해시 되읽기는 못 함(응답 본문 눈 대조만).
- 확인 필요: 6절 2 독립 검토(Opus) 기록을 이 비서실에서 못 찾음 — 사장 직접 입력으로 적용 · 12/02 06:40 첫 실행(6절 5).
