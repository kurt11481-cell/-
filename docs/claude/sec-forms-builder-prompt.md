---
id: sec-forms-builder-prompt
title: "SEC 공시 수집기가 바뀐 서식 이름·정정본·합병 서식을 알아보게 하기 (sec-forms)"
date: 2026-12-27
status: "초안. 개발 큐에는 2027-01-01 뒤, 통합 점검 새 판(v3.12.28) 대조가 끝난 다음 올린다(공시 수가 바뀌면 대조가 헷갈림)"
class: "general(SEC 섀도 수집기의 서식 표와 버린 서식 세기만. 코어·정책·상태·주문·예약 작업 변경 없음)"
source: "docs/claude/code-review-2026-12-24.md 4-13. 2026-12-27 다시 확인: 2026-12-26 12:30 KST 실행의 raw/submissions 9종목, 2025-12-26 뒤 1년 — 새 이름 5% 지분 공시(SCHEDULE 13G/A 45 · SCHEDULE 13G 16 · SCHEDULE 13D/A 3)를 하나도 내보내지 않음"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드·관심 명단 쓰기 없음 · 예약 작업·Windows 작업 스케줄러 변경 없음"
---

## 목표
`sec_official_event_intake.py`는 규칙 파일 `form_event_types`에 글자가 똑같이 있는 서식만 내보내고 나머지는 말없이 버린다(501행 `normalize_submissions`, 542~544행). SEC가 5% 지분 공시의 이름을 `SC 13D/G`에서 `SCHEDULE 13D/G`로 바꾼 뒤 이 공시가 한 건도 나오지 않는다. ① 빠진 서식을 표에 더하고 ② 표에 없어 버린 서식과 건수를 실행 결과에 적어, 다음에 이름이 또 바뀌면 보이게 한다.
중요도 판정(route_materiality)·8-K 항목 표·접속 범위·조회 간격·출력 파일 이름은 바꾸지 않는다.

## 바꿀 파일 (이것만)
- manage-us-stock-strategy/assets/sec-official-event-intake-rules-v0.1.json — 서식 표
- manage-us-stock-strategy/schemas/sec-official-normalized-events.schema.json — 45행 event_type 목록에 두 낱말
- manage-us-stock-strategy/scripts/sec_official_event_intake.py — 버린 서식 세기
- manage-us-stock-strategy/tests/test_sec_official_event_intake.py — 시험
- docs/claude/sec-forms-report.md — 새 파일, 보고

## 먼저 읽을 것 (고치지 않는다)
- sec_official_event_intake.py 339~342행, 478~585행, 700~800행(표시 정렬·이유 문장), 1190~1225행(호출 자리), 1258~1290행(checks).
- sec_scheduled_shadow.py 128~145행(앞 실행과 견줄 수 있는 조건: watchlist·버전만 봄).
- llm_pilot_srccheck.py 89~90행(SEC_FORMS), 440~490행.
- docs/claude/integrated-check-prompt-v3.12.28-2026-12-26.txt 84~97행(이 피드를 읽는 곳, 하루 최대 20줄).
- tools/dev_pipeline/README.md 40~60행(권한 표지 줄 규칙).

## 사양
1. 규칙 파일 `form_event_types`와 `forms_of_interest`에 아래를 더한다. 있던 항목은 지우거나 바꾸지 않는다(옛 이름 `SC 13D` 등도 남긴다). 두 칸의 서식 집합은 같아야 한다.
   | 더할 서식 | event_type |
   |---|---|
   | `SCHEDULE 13D` · `SCHEDULE 13D/A` | BENEFICIAL_OWNERSHIP |
   | `SCHEDULE 13G` · `SCHEDULE 13G/A` | PASSIVE_OWNERSHIP (새 낱말) |
   | `8-K/A` | CURRENT_REPORT |
   | `6-K/A` | FOREIGN_CURRENT_REPORT |
   | `10-Q/A` · `10-K/A` · `20-F/A` | PERIODIC_FINANCIAL |
   | `S-3/A` · `F-3` · `F-3/A` · `F-3ASR` | SHELF_REGISTRATION |
   | `424B4` · `424B7` · `FWP` | OFFERING_PROSPECTUS |
   | `4/A` | INSIDER_OWNERSHIP |
   | `144/A` | PROPOSED_SECURITY_SALE |
   | `S-4` · `S-4/A` · `F-4` · `F-4/A` · `DEFM14A` | BUSINESS_COMBINATION (새 낱말) |
2. 두 새 낱말을 스키마 45행 목록 끝에 더한다. 규칙 파일 `high_candidate_event_types` 끝에는 `BUSINESS_COMBINATION`만 더하고 `PASSIVE_OWNERSHIP`은 넣지 않는다(그래서 MEDIUM). 까닭: 13G는 수동 보유 기관의 정기 신고라 분기 때 몰리고, 통합 점검은 HIGH를 먼저 보며 본문을 하루 3회까지만 연다(97행 ②). HIGH면 실적 8-K와 그 3회를 다툰다. route_materiality 코드는 고치지 않는다.
3. 일부러 넣지 않는 서식: `425`(합병 홍보물. 1년에 40건, MRVL·LITE에 몰려 하루 20줄을 채움), `3`, `DEFA14A`, `PRE 14A`, `ARS`, `S-8`, `SD`, `D`, `EFFECT`, `UPLOAD`, `CORRESP`, `SC TO-*`. 사양 4의 세기에는 나온다.
4. 새 함수 `count_unmapped_forms(payload, *, decision_as_of, lookback_days, rules) -> dict[str, int]`: 같은 조회 창 안에서 표에 없는 서식별 건수. 같은 접수번호는 한 번만 세고, 접수번호가 비었거나 날짜를 못 읽는 줄은 세지 않고, 서식 이름이 빈 줄은 `"(blank)"`로 센다. 오류를 내지 않는다(모양이 이상하면 빈 dict). `normalize_submissions`의 인자와 돌려주는 값(두 개)은 바꾸지 않는다.
5. 실행 함수는 종목마다 normalize가 끝난 뒤 이 함수를 불러 합치고, checks의 `FORM_NORMALIZATION` 줄 detail을 `only configured forms present in submissions are emitted; not emitted in window: {"425": 3, "S-8": 1}` 모양으로 쓴다(json.dumps, sort_keys=True. 없으면 `{}`). status는 PASS 그대로다. 버린 서식이 있다는 것은 이상이 아니다. company_source_status·overall_status는 이 값으로 바뀌지 않는다.
6. 새 화면·새 파일·새 manifest 칸은 만들지 않는다. 한국어 표시 이름은 더하지 않는다(없으면 기존 기본 글자가 나온다 — 816행).

## 지켜야 할 것
1. 허용 파일 밖은 만들지도 고치지도 않는다.
2. 권한 표지 이름 글자를 새 줄에 쓰지 않고, 그 낱말이 든 기존 줄은 지우거나 고치지 않는다(들여쓰기·줄바꿈 포함).
3. 스크립트를 실제 저장소 자료나 SEC에 대고 돌리지 않는다(시험은 임시 폴더·가짜 전송). 키움·네트워크·pip 없음. git은 status·diff·log만. `python -c` 쓰지 않음.
4. 고치는 파일의 줄바꿈(CRLF인 파일은 CRLF)과 .py의 ASCII를 유지한다. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 시험
- 저장소 규칙 파일: 두 칸의 서식 집합이 같다 · 사양 1의 짝이 모두 있다 · 옛 17개가 그대로다 · `425`가 없다 · 표의 event_type이 모두 스키마 목록에 있다.
- 새 이름: `SCHEDULE 13D`는 BENEFICIAL_OWNERSHIP·HIGH(보유는 ASSET_REVIEW_REQUIRED, 관심은 WATCH), `SCHEDULE 13G/A`는 PASSIVE_OWNERSHIP·MEDIUM(둘 다 WATCH)으로 나온다.
- 정정본: 항목 2.02인 `8-K/A`는 HIGH, 항목 9.01만인 `8-K/A`는 보유에서 LOW(8-K와 같음).
- 합병: `DEFM14A`가 BUSINESS_COMBINATION·HIGH로 나오고, 결과가 스키마 검사를 통과하고, 대시보드(HTML·MD)가 오류 없이 만들어진다.
- 세기: 창 안 `425` 3건·`S-8` 1건·창 밖 `425` 1건·접수번호가 같은 `425` 1건 → `{"425": 3, "S-8": 1}`. 모양이 깨진 payload → `{}`.
- 실행 전체(가짜 전송): FORM_NORMALIZATION 줄이 PASS이고 detail에 위 건수가 있고, 버린 서식이 있어도 overall_status가 PASS다.
- 기존 시험은 단언을 빼지 않고 모두 통과한다.
- Builder 시험 명령(이 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_sec_*.py"`. 전체 시험은 돌리지 않는다. 대상 시험 실패 0.

## 보고 docs/claude/sec-forms-report.md
- (a) 바꾼 자리와 행 · (b) 시험 이름과 결과 마지막 3줄 · `git diff --stat`
- (c) 병합 뒤 할 일: 다음 수집 실행(월~금 22:00·화~토 12:30 KST)의 validation-report FORM_NORMALIZATION 줄과 다음 06:40 통합 점검의 공시 줄 수(20줄 안)를 사장실 스레드가 한 번 본다. 예약 지시문·Windows 작업은 바뀌지 않는다.
- (d) 확인 필요: 병합 뒤 첫 실행은 조회 창(14일) 안의 지난 공시가 앞 실행과 견주어 '새 공시'로 한꺼번에 나온다. 통합 점검은 접수 시각으로 새 공시를 가리므로 영향이 없다(v3.12.28 88행). 5% 지분 공시는 분기 신고 때 몰린다. 출처 점검 시범(llm_pilot_srccheck.py 89행)은 8-K/A·10-Q/A·10-K/A를 이미 받게 되어 있어 대상이 1년에 몇 건 늘어난다.
- 수량·금액·계좌 식별자를 적지 않는다. 표지 문자열 대신 '권한 표지 4종 줄 변경 없음'.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| normalized-events.json의 새 서식 공시 | Windows 작업 GuardedPortfolio-SEC-Shadow-v0.1, 월~금 22:00·화~토 12:30 KST | 통합 점검 2-2) — integrated-check-prompt-v3.12.28-2026-12-26.txt 84~97행 | 5% 지분·정정 실적·합병 공시를 웹 검색 없이 보고 (g)와 본문 확인 대상에 올림. 선: 피드는 '공시가 있다'까지만, 판정은 본문(97행 ②) | 연구 기록 filings.status(같은 지시문 97행 ③) | 연결 |
| 같은 파일의 8-K/A·10-Q/A·10-K/A | 같음 | llm_pilot_srccheck.py 89·440~490행 | 출처 점검 시범 대상 | 그 시범의 skipped 목록 | 연결 |
| validation-report.json FORM_NORMALIZATION의 버린 서식 건수 | 같음 | 코드 리뷰 절차 — docs/claude/code-review-2026-12-27.md 1절(리뷰 때 한 번 읽음) | 모르는 이름이 늘면 서식 표를 고침. 매일 알림은 만들지 않음(건수만으로 할 일이 없음) | 다음 코드 리뷰 | 연결(리뷰 때만) |

## Judge 확인 항목
1. diff가 허용 파일뿐이고 권한 표지 이름이 든 추가·삭제·변경 줄이 없다.
2. 규칙 파일이 사양 1·2와 같고 있던 항목이 그대로다. `425`가 없다. `PASSIVE_OWNERSHIP`이 `high_candidate_event_types`에 없다.
3. route_materiality·접속 범위·조회 간격·normalize_submissions의 인자와 돌려주는 값이 그대로다.
4. 버린 서식 세기가 상태 값(PASS·PARTIAL)을 바꾸지 않는다.
5. 시험이 위 목록대로 있고 기존 시험이 약해지지 않았다. 대상 시험 실패 0. 보고서 (a)~(d)와 연결표가 있다.

```dev-run
{"task_id": "sec-forms", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 80, "builder_timeout_min": 45, "allowed_paths": ["manage-us-stock-strategy/assets/sec-official-event-intake-rules-v0.1.json", "manage-us-stock-strategy/schemas/sec-official-normalized-events.schema.json", "manage-us-stock-strategy/scripts/sec_official_event_intake.py", "manage-us-stock-strategy/tests/test_sec_official_event_intake.py", "docs/claude/sec-forms-report.md"], "target_tests": ["test_sec_*.py"], "commit_message": "feat(sec-forms): SEC intake maps renamed SCHEDULE 13D/G, amendments and merger forms; reports unmapped form counts"}
```

조언 기록: code-review-2026-12-27-6.md 6절(이 문서에서 고친 것 2: 13G를 보통 중요도로, 빈 접수번호는 세지 않음).
