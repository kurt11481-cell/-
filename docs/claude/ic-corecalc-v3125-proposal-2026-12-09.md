---
id: ic-corecalc-v3125
title: "통합 점검 예약 새 판 v3.12.25 — 코어 계산값 + 기록 전 검증 5 (예약 작업 변경 제안)"
date: "2026-12-09"
status: "사장 직접 입력 승인 2026-12-09 10:59:59 KST · 비서실 교체 대기 · ③ 검수 조건부 통과(F1·F2 반영)"
authority: "표시·기록 전용 · 주문·정책·상태·한도·관문 변경 없음"
source: "사장 결정 ic-corecalc-1205 안 B(2026-12-05 10:31:28 KST 카드) · ic-r5c4-1209 안 1(2026-12-09 10:22:29 KST 카드)"
---

**제약 완화(H2) 표기 — 부딪히는 결정: 예약 작업 변경 절차(active-decisions.md 34행)**: VALUES OK인 날은 통합 점검이 키움 일봉으로 따로 계산하던 가격 트리거·R-REC1·매수 요건 ④⑤ 판정을 쓰지 않고 코어 자료+코어 계산값을 쓴다(독립 판정 경로 1개 감소). 키움 조회 자체는 그대로 하고, 도우미가 실패한 날은 v3.12.24 손계산 경로로 돌아간다. 검사 항목 수·기준값·알림 조건은 줄지 않는다(푸시 1종 추가, 기록 전 검증 1개 추가).
그 밖에 걸리는 결정: ic-corecalc-1205(233행) · ic-r5c4-1209(251행) · ic-c5c8-1204(232행, 지금 판) · sc-1022 S4(33행, 직접 입력).

## 1. 결론
- 새 판 초안을 `docs/claude/scheduled-prompts/pending-ic-corecalc-1205/`에 만들었다. 로더 v3.12.25-L+R2, 규칙 v3.12.25. H1 추가 시험 2가지 모두 기대대로다.
- 승인은 사장 직접 입력 한 줄이다: `예약 작업 변경 승인: 보유·관심 종목 통합 점검`. ③ 검수(Opus 5.5로 돎)는 조건부 통과였고 로더 F1·F2를 고쳐 새 해시로 다시 냈다. 예약 자체는 승인 뒤에만 바꾼다.
- 사장 결정(안 B 카드)과 다른 점 1가지(검수 R2): 도우미가 실패한 날 설계는 '중단'이었으나 새 판은 '옛 손계산으로 계속'이다. 중단하면 그날 대시보드·연구 기록이 비고 코어 매수가 막힌다.

## 2. 해시 (지금 → 새)
| 파일 | 지금 | 새 |
|---|---|---|
| 로더(예약 지시문) | 86715921577052e1c9eb7004a6baf3fb9976a45bd7f2dd3376d9c98b03b38796 (47,244 B, 32,182자) | a9789a01afeebf3d8709173c4a82845dd1758edfb586a092f13b49de1ce3336f (57,502 B, 39,419자, LF, 끝 줄바꿈 없음) |
| 규칙 파일(LF) | v3.12.24 8e31020e71e6e25f14da291f288de1b594184cd57ffba1d3c644a235982079ee | docs/claude/integrated-check-prompt-v3.12.25-2026-12-09.txt cfc22b6739dadd16e77ce66f3e18febd19165b45c953f0fee01fe83d0576b030 (438줄) |
| 도우미 ic_core_values.py(aeb2620) | — | 원 바이트 fbe68e4f…c4ef98(CRLF) · 로더는 LF 정규화 22100e4b3745e7d9201597100c97a3c56c3557595e6baf706d899f3e9aece7dc로 대조 |
| build·finalize·fix1 구간 | 410027…·a6bcd6c6…·8f64e6d3… | 같음(MATCH 확인) |
- diff: 같은 폴더 `loader-v3.12.24-to-v3.12.25.diff`, `rule-v3.12.24-to-v3.12.25.diff`.

## 3. 바뀐 곳
로더
- 1행 판 표시, 4·14·20·34·54·56행 규칙 경로·해시.
- 6행 절대 금지 예외 ③: `workspace/outputs/ic-core-values/<오늘>/values.json` 한 개(ICV python으로만). RESUME 5번에도 같은 예외.
- 24행 기록 전 검증 1~5. 34행 RESUME 3(검증 5 408~438행, ⑥ 다시 읽기). 49행 진행 목록에 코어 계산값·코어 값 덮기.
- 새 53~92행 '⑥ 코어 계산값':
```
RULES MATCH → RESUME 저장
  ↓
㉠ VM: 도우미 해시 대조(LF 22100e4b…) → values 실행(90초 한도) → values.json 1개 쓰기
  ↓
㉡ 클라우드로 올리기 → 도우미·values 해시 다시 대조
  ↓
㉢ 잠정 OK → 2) closes.json basis = values evaluation_session이면 VALUES OK
  ↓                                   (실패면 ㉣ 옛 손계산 + 보고·needs 한 줄,
3) 트리거·R-REC1·매수 요건 ④⑤ = values      코어 자료 문제가 아니면 푸시 1줄)
  ↓
㉤ run-doc.json 첫 저장 직후 apply로 덮기 → DIFF로 바뀐 칸 확인 → 보고·딸린 칸 맞춤
  ↓
기록 전 검증 1~5 (다시 저장할 때마다 다시 덮기)
  ↓
run-doc-write.json(core 붙인 사본) 만들기 전 apply 한 번 더
  (바뀌면 딸린 칸 맞춤·검증 4·5 다시·needs "마지막 재덮기로 바뀜 n건")
  ↓
set → 4단계 연구 기록
```
규칙 파일 (1~407행 줄 번호 그대로, 6줄에 덧붙임 + 끝에 31줄)
- 102행 R-REC1: 사건·RG2~4·DS1·열림 = values shock, EV3ⓑ·RG1은 더 막는 쪽만.
- 103행 트리거: state_lines 값 그대로, 기록 사상(review→hit, pending→near), e10·e20·e50·rsi도 values. values에 없는 C7±·공식 사실·NOCARD·R5 등은 지금대로. 종목 unk면 '확인 필요(코어 자료 사유)'.
- 134행 매수 요건 ④⑤ = values buy_cells(⑤는 더 막는 쪽만).
- 176·279행: 덮기 순서와 검증 5 연결.
- 408~438행 기록 전 검증 5(R5): peakReviews state가 (추가) 행 ② 칸 멈춤 여부와 맞는지. hit인데 ② 칸이 다른 사유로 막혀 R5 글이 없으면 건너뜀. peakReviews 없는 보유 종목은 WARN.

## 4. 설계 문서와 다른 곳 (이유)
| 설계(ic-corecalc 제안서) | 초안 | 이유 |
|---|---|---|
| 도우미 실패 → '통합 점검 중단' 푸시(4-2절 1·6절) | 옛 손계산으로 진행 + 보고·needs 한 줄, 코어 자료 문제가 아니면 푸시 | 중단하면 연구 기록이 없어 그날 코어 매수가 막힘. v3.12.24 경로는 이미 승인된 길 |
| 판정용 일봉·30분봉 조회 뺌(4-2절 5) | 그대로 둠 | 옛 경로 복귀·검증 1 closes.json·dailyVsRegular에 필요. 줄이기는 다음 판 후보 |
| 새 파일 산출 없음(6절 ①) | values.json 1개/일 | 클라우드 apply로 넘기려면 연결 폴더 파일이어야 올릴 수 있음(VM /tmp는 못 올림) |
| unk → '점검 불완전' 표시(6절 둘째 줄) | 점검 상태에 넣지 않고, 보유 종목 unk면 보고 맨 위·needs 한 줄 | 점검 상태 ㉠~㉥ 정의를 바꾸지 않기 위해 |

## 5. H1 (기대 차이를 먼저 적음 → 결과)
| 시험 | 기대 | 결과 |
|---|---|---|
| (a) 검증 5를 11-19~12-09 기록된 run 문서 15일에 | 11-21·12-09 SOXL만 FAIL, 고친 값이 그날 코어 값 | 11-21 SOXL none→near, 12-09 SOXL hit→near만 FAIL. 두 날 코어 compare R5:SOXL = near(B7 R5_DIFFERENCE 0.5120·0.5010) → 고치면 B1. 나머지 13일 OK, 건너뜀 0, WARN 0 |
| (b) values --as-of 2026-12-08(코어 HOLD 날) | unk·사유로 닫힘 | 종목별 unk가 아니라 실행 전체가 `{"status":"FAIL","reasons":["T1_NOT_OK"]}`, exit 2, 1초 → 로더 ㉣ 옛 손계산(코어 자료 문제라 푸시 없음) |
| ICV python(출력 폴더만 /tmp로 바꿔 VM에서) | ICV OK, 30초 안 | ICV OK, 20.8초, session 2026-12-08, 종목 unk 0 |
| apply + DIFF(12-09 run 문서) | APPLIED, B1→B7 0 | APPLIED changed 17 same 24 added 1 kept 11 missing 0 · DIFF 2('BE:C4- None→hit', 'PLTR:C5+ wait→near') · 틀린 sha → APPLY_REFUSED exit 3 |
| build·finalize·fix1 구간 해시 | MATCH | 셋 다 MATCH |
- 시험은 모두 읽기 전용(VM /tmp·클라우드 임시 폴더만 씀). 앞선 H1-2·H1-3 기록은 docs/claude/ic-corecalc-1205-h1-2026-12-06.md, 12-09 H1-4는 ic-r5c4-1209 제안서 2절.

## 6. 그대로인 것
| 항목 | 값 |
|---|---|
| 예약 | trig_01YWzNq847nJfNgDUnnukBqP, 이름 그대로 |
| 일정 | 화~토 06:40 KST |
| 모델 | claude-sonnet-5-5 |
| 폴더 | 2개 그대로 |
| 권한 모드 | 자동 승인 그대로(올리지 않음) |
| 알림 | 규칙 332행 그대로 + 로더 ㉣ 푸시 1종 추가 |

## 7. 적용 순서 (승인 뒤)
1. 사장이 사장실 회사PC 스레드에 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검`.
2. 규칙 파일·pending 폴더 커밋 확인(_pending/ic-corecalc-v3125-1209.txt) — 규칙 파일이 저장소에 없으면 새 로더가 MISMATCH.
3. 보관본 교체 직전 `swing_shadow_ledger.py --new-lines` 실행(장부가 보관본 sha를 찍음, 50·167행).
4. 비서실 대화에 한 줄: "trig_01YWzNq847nJfNgDUnnukBqP 지시문을 docs/claude/scheduled-prompts/pending-ic-corecalc-1205/integrated-check-daily.txt로 교체, 이름·일정·모델·폴더 그대로. 교체 뒤 보관본 docs/claude/scheduled-prompts/integrated-check-daily.txt도 같은 파일로 바꿈" → PC 앱 승인 창.
5. 교체 뒤 get_trigger로 읽은 **저장된 지시문**의 바이트 sha256 = a9789a01… 대조(응답 본문 아님 — 길이 한도로 잘렸는지 잡는 유일한 곳, 검수 R1). 다르면 바로 되돌림. 그 뒤 README 표 한 줄, active-decisions.
6. 첫 실행 확인: 1단계 RULES MATCH cfc22b67 · ICV OK 줄과 VALUES OK · APPLIED 줄 · 검증 5 OK 줄 · 07:45 compare 도우미 범위 가격 항목 B7 0 · 대화 자동 요약 발생 여부(progress.md·요약 흔적, 검수 R3). R5는 드물어 첫날 기준에서 빼고 10실행일 관찰.

## 8. 되돌리기
- 비서실에 "지시문을 pending-ic-corecalc-1205/integrated-check-daily-v3.12.24.txt(86715921…)로 교체, 이름·일정·모델·폴더 그대로" 한 줄 + 보관본도 되돌림. 규칙 v3.12.24·도우미는 지우지 않으므로 그대로 돈다.

## 9. 남은 확인 필요
- 로더 39,419자가 예약 지시문 길이 한도 안인지(지금까지 최대 32,182자) — 확인 필요. 거절되면 옛 판이 남고(안전), 잘리면 7절 5번 대조가 잡는다. 막히면 ⑥의 ICV·DIFF python을 규칙 파일 끝으로 옮긴다.
- workspace/outputs/ic-core-values/가 .gitignore에 없어 추적 안 된 파일이 날마다 쌓인다. 문서 자동 커밋·개발 큐 본 저장소 검사는 막히지 않음(조언 확인). 백업 경고가 반응하는지는 확인 필요.
- 첫날 06:40 실제 입력으로 VALUES OK·시간이 나오는지는 첫 실행에서만 확인된다.

검토 완결: 원문 확인 — 지금 로더 전문 · 규칙 v3.12.24 1·50~61·97~134·155~180·195·243·279~335·400~407행 · ic_core_values.py 1~60·470~689행 · auto_core_compare.py 250~275행 · 11-19~12-09 연구 기록 integrated_check_run · 11-21·12-09 compare.json · 설계·r5c4 제안서·H1 기록 전문. 조언(Fable) 8건 — 결론 바뀜 1(VALUES OK를 closes.json basis 대조 뒤로) · 정정 7 중 반영 6 · 부분 반영 1(radar pct를 values로 바꾸기는 margins 칸 확인 필요라 뺌) (작업자 235k 토큰·7분 10초). 바뀔 조건: ③ 검수에서 구조 결함이 나오거나 첫 실행 전에 도우미가 다시 병합돼 해시가 바뀌면 이 초안을 다시 만든다.


## 검수 반영 (2026-12-09 10:5x KST)
- 검수 docs/claude/ic-corecalc-v3125-review-2026-12-09.md 조건부 통과. F1(이어가기: icv.txt에 확정 줄이 없으면 basis 대조는 다시) · F2(마지막 재덮기를 run-doc-write.json 만들기 전으로, 바뀌면 검증 4·5 다시와 needs 한 줄) → 로더만 고침. R1·R2·R3 → 이 문서 1·7절. 규칙 파일·도우미는 그대로. 로더 새 sha256 a9789a01…, build·finalize·fix1 MATCH.

## 승인 기록 (2026-12-09)
- 10:59:59 KST 사장이 사장실 회사PC 스레드 '통합 점검 예약 새 판 초안'에 직접 입력: `예약 작업 변경 승인: 보유·관심 종목 통합 점검`(메시지 cmsg_0137MRzn9nuDvvQmVxm6WeX9WUacuFZw3FDqmH7UzPzb1x, 계정 user_01KuMGKfZu1SBYxtMmg4vAiH). 바로 앞 제안 = 이 문서(로더 a9789a01…, 규칙 cfc22b67…). 같은 날·1회·작업 하나.
- 정한 것: 7절 순서대로 교체. 정하지 않은 것: 그 밖의 예약·코드·정책 변경.
- 색인: active-decisions.md ic-corecalc-v3125 행.

## 적용 시도 기록 (2026-12-09 비서실)
- 11:0x KST `swing_shadow_ledger.py --new-lines` 실행 — 새 줄 없음(exit 0, 장부 4줄 그대로).
- 비서실 대화에 get_trigger 도구가 없어 사장 선택 '교체 진행'(AskUserQuestion)으로 진행. 11:07:53 KST(updated_at 02:07:53Z) 지시문을 v3.12.25로 교체 — 응답 "prompt re-signed by 금동한".
- 저장본 눈 대조에서 fix1 구간 한 곳이 다름: `(코어와 같음, 매수만 막음)` → `(코어와 같음, 매수 막음)`(비서 옮겨 적기 오류). 저장 sha256 ≠ a9789a01, fix1 구간 해시도 MISMATCH가 될 상태.
- 7절 5번대로 바로 되돌림: 11:13:35 KST(updated_at 02:13:35Z) pending-ic-corecalc-1205/integrated-check-daily-v3.12.24.txt 내용으로 교체 — 보낼 본문을 먼저 클라우드 파일로 써서 sha256 86715921… 일치 확인 뒤 같은 본문 전송, 응답 re-signed, 응답 본문 fix1 끝 문구 '매수만 막음' 눈 확인. 저장본 바이트 해시는 확인 필요(get_trigger 없음).
- 보관본 scheduled-prompts/integrated-check-daily.txt는 바꾸지 않음(86715921… 그대로). 12/10 06:40 실행은 v3.12.24.
- 11:27 KST 사장 재지시(파일 바이트 그대로·보내기 전 a9789a01 확인) → 사장 선택 '해시 맞춘 초안으로 진행'. 11:34 KST(updated_at 02:34:10Z) v3.12.25 교체 — 클라우드 초안 sha256 a9789a01…·원본 글자 일치 확인 뒤 같은 본문 전송, 응답 re-signed, 응답 본문 fix1 끝 '매수만 막음' 눈 확인. 보관본 scheduled-prompts/integrated-check-daily.txt = a9789a01…. 남은 것: 7절 5번 저장본 바이트 대조(get_trigger, 사장실 회사PC 스레드) — 확인 필요.
- 저장본 대조(11:3x KST, 사장실 회사PC 스레드 get_trigger): updated_at 2026-12-09T02:34:10Z, prompt 39,419자·57,502 B, sha256 a9789a01afeebf3d8709173c4a82845dd1758edfb586a092f13b49de1ce3336f — 파일과 바이트 일치. 이름·일정(화~토 06:40)·모델 Sonnet 5.5·폴더 2개·auto 그대로. 11:13 되돌림 저장본도 86715921…로 바이트 일치였다. 재시도 승인 = 사장 직접 입력 11:26:55 KST(10:59:59 승인은 11:07 시도에 씀).
