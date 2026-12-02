# 주간 팀장회의 v1.6.3 — 개발 실행 주간 집계 한 줄 (예약 작업 변경 제안, 2026-12-02 KST)

부딪히는 결정(active-decisions.md 검색어 '주간 팀장회의'·trig_01XvqwKG2gt7EKLEVMHGYR6Y): 없음으로 판단 — 이 변경은 board-ledger-1201(v1.6.2, 12/1 적용)·checkfix-1124·period-return-g10 위에 덧붙이고 그 내용을 바꾸지 않는다. 대시보드 쓰기 금지(dash-1025 B) 그대로. **색인 원문 대조는 확인 필요**(이 스레드에서 active-decisions.md 전체 검색은 하지 않았다).

근거: 사장 결정 카드 '1~3번 차례로 진행'(2026-12-02 09:08:39 KST) · 계획 tool-review/harness2-apply-plan-2026-12-02.md 3절.

## 1. 무엇이 바뀌나
- 연구개발 받은 결과 S-RND-2 요약 끝에 `이번 주 개발 실행 N건(한 번에 통과 n)` + 아래 들여 쓴 줄 1~2개(재시도 뒤 통과·멈춤·실패·중단·못 읽음 건수, 같은 시험이 2건 이상에서 새로 실패하면 그 시험 이름과 실행 id).
- 같은 시험 새 실패가 2건 이상이면 발견 F-RND-5(🟠, 연구개발) 1개. 🟠라 회사 상태 색과 알림의 새 발견 수에 들어감(과거 10주 중 1주: 11/1 주, ASCII 시험 — 참 양성). 이 회의는 ops-fixes.md를 읽지 않으므로 꼬리 문구는 '교훈 절 기록 여부는 Cowork·회사PC 스레드가 확인'.
- 이번 주 = 기간(일~토) 안에 docs/claude/dev-runs/<id>.md 수정 시각이 있는 실행(끝나거나 병합된 실행), 수정 시각 늦은 순 최대 40건(지금까지 한 주 최다 19건). 끝난 주와 병합한 주가 다르면 두 주에 한 번씩 셈(과거 병합 49건 중 1건), 일요일 00:00~회의 전 병합은 다음 주로 셈.
- '통과'는 status가 NEEDS_APPROVAL·READY_TO_MERGE일 때만, 모르는 status는 '기타 n'. 들여 쓴 줄에 '그중 병합 n'(merged_at).
- 최근 개발 실행(LATEST.json)이 이번 주에 병합됐는데 목록에 없으면 '확인 필요(목록 어긋남)' 줄 — 목록 실패를 빈 목록으로 넣은 경우를 잡음.
- 읽는 파일: 그 id마다 workspace/outputs/dev-runs/<id>/result.json·checks-1.json(없으면 7)의 '없는 경로 빼기'로 빠짐).
- 숫자는 python이 셈. LLM 문장 아님. 판정·정책·코어 입력과 무관.

## 2. 파일과 해시 (줄 끝 CR 지운 값 = 지시문 3) 방식)
| 파일 | 지금 | 바꿀 판 |
|---|---|---|
| 예약 지시문 trig_01XvqwKG2gt7EKLEVMHGYR6Y | ae89d237…dba0ec (v1.6.2, 27,305 B — 예약 응답 바이트와 일치 확인 12/2) | 93b6bedf…89f5b37 (v1.6.3) |
| docs/claude/scheduled-prompts/ceo-weekly/ceo.py | 3abd1497…98c9e948 | 1b368f14…20b9f0 |
| check.py | 2cee649e… | 그대로 |
- diff: 지시문 4곳(머리 줄 앞 판 설명·3) ceo.py 해시·4)㉱ dev-runs 목록 1문장·6) have 칸에 "dev_week"), ceo.py 4곳(DEVW 함수·plan 받을 경로·run 집계 블록·S-RND-2 줄과 F-RND-5 쉬운 말).
- 파일 위치: /mnt/project-files/harness2-1202/pending-harness2-1202/ → 회사PC docs/claude/scheduled-prompts/pending-harness2-1202/(카드 올리기 전에 두고 해시 대조).

## 3. 바뀌지 않는 것
일정(CRON_TZ=Asia/Seoul 47 9 * * 0) · 모델(claude-sonnet-5-5) · 폴더(코덱스저장소 1개) · 권한 모드(auto) · 커넥터 · 쓰기 범위(보고 파일·_pending 2개) · 알림 1건. 이름만 'v1.6.2' → 'v1.6.3'.

## 4. H1 시험 (playbooks/README.md 7절, 2026-12-02 09:4x KST, 클라우드 사본)
- 기대 차이를 먼저 적음: pending-harness2-1202/h1/expected.md.
- 입력: 실제 dev-runs 사본(evo-s1·postapply-d4·dst-label·bar-isolate·LATEST.json) + 없는 id 1개, 빈 관제판·빈 코어 폴더(다른 칸은 옛·새 판이 같은 입력).
- 결과(section.md 옛·새 diff, h1/section-A/B/C.diff):
  - A 5건 → S-RND-2 줄만 다르고 들여 쓴 줄 2개 추가, F-RND-5 1건 추가(ASCII 시험 2개, evo-s1/postapply-d4). 나머지 줄·발견·결정 칸 같음.
  - B 목록 실패(dev_week 없음) → '이번 주 개발 실행 확인 필요(목록 읽기 실패)', F-RND-5 없음.
  - C 0건 → '0건(한 번에 통과 0)', F-RND-5 없음.
  - plan: 새 판만 dev-runs 경로 4개 추가('../x' 같은 잘못된 id는 빠짐), 나머지 15개 같음.
  - finalize: 옛·새 판 validation 목록 같음.
- 시험에서 고친 것 1: 첫 판은 S-RND-2 요약이 260자에서 잘려 '판단 성적 채점' 칸이 떨어짐 → 자세한 건수는 들여 쓴 줄로 옮김.
- 기대와 다른 점: 같은 원인에서 시험 이름이 2개(test_python_core_is_ascii_only·test_v25_ui_07_core_python_ascii) 잡힘 — 한 원인이 두 시험에 걸린 것, 그대로 둠.
- Fable 점검 뒤 고친 판(통과 분류·40건·병합 수·목록 어긋남·꼬리 문구)으로 A~D 다시 돌림: D(병합된 최근 실행이 목록에 있음) → 어긋남 줄 없음. finalize validation 옛·새 같음.
- 실제 회사PC 자료 10주 읽기 전용 재현(조언 작업자, 9/27~11/29 주): 주당 0~19건, F-RND-5는 11/1 주 1번(참 양성).
- 한계: 실제 일요일 입력 전체로는 돌리지 않음, 시험 A에 '한 번에 통과'·STOP 가지가 0(10주 재현에서 확인). 소비자(다음 주 새로/계속 파싱·결과 모음)는 발견 줄·받음 줄 모양이 기존과 같아 첫 실행(12/6 09:47) 확인으로 대신.

## 5. 적용 순서 (승인 뒤, 같은 턴에 — 일요일 09:30~10:30에는 하지 않음)
0. (카드 전에 끝냄) pending-harness2-1202/ 사본·이 제안서·harness2-apply-plan을 회사PC docs/claude/ 아래에 두고 해시 대조.
1. pending-harness2-1202/ceo-v1.6.3.py를 ceo-weekly/ceo.py로 복사(줄 끝 CR 지운 해시 cad4a048 확인).
2. update_trigger: 지시문 = ceo-weekly-meeting-v1.6.3.txt 그대로, 이름만 v1.6.3. 응답 prompt 바이트 해시 03c09748 대조.
3. scheduled-prompts/ceo-weekly-meeting.txt(보관본)를 v1.6.3으로, README 표 행 이름 v1.6.3·sha256 93b6bedf…·변경 기록 1줄, active-decisions.md 1줄 — 같은 턴(빠지면 12/6 R1에 'v1.6.3 ≠ v1.6.2' 줄).
- 1만 되고 2가 실패하면 일요일 실행이 'ceo.py 해시 불일치'로 멈춤 → 바로 ceo-v1.6.2.py로 되돌림.

## 6. 되돌리기
ceo-weekly/ceo.py ← pending-harness2-1202/ceo-v1.6.2.py(3abd1497), 지시문 ← ceo-weekly-meeting-v1.6.2.txt(ae89d237), 이름 v1.6.2, 보관본·README 행도 v1.6.2로. 일요일 09:30~10:30에는 하지 않음.

## 7. 연결표 (analysis-linkage-map 1절 8번)
| ① 자료 | ② 읽는 점검 | ③ 바뀌는 행동 | ④ 결과 | ⑤ 끊김 알림 | ⑥ 상태 |
|---|---|---|---|---|---|
| dev-runs result.json·checks-1.json, docs/claude/dev-runs/*.md 수정 시각 | ceo.py run(이 변경) | 연구개발 팀장이 S-RND-2 확인 줄·F-RND-5 근거로 제안 → 교훈 절 기록·builder-rules 후보 | 주간 경영보고 2절 | 목록 실패 = '확인 필요' 문구, 받기 실패 = 못 읽음 n, 빈 목록 오입력 = '목록 어긋남' 줄(발견은 아님 — 12/6 첫 실행에서 dev-runs 수정 시각과 손으로 1회 대조) | 연결(첫 실행 12/6 확인) |

## 8. 재검토 기록
조언(Fable) 8건 — 결론 바뀜 0 · 정정 8 · 미반영 0. 코드에 반영한 것: 통과 분류·40건 상한·병합 수·목록 어긋남 줄·꼬리 문구(정규식 메서드 이름 겹침은 실제 사례 없어 그대로). 10주 재현 숫자는 작업자 셈(확인 필요) (작업자 232k 토큰, 7분 49초).

## 7. 적용 기록 (2026-12-02)

- 10:09 KST 사장 비서실 직접 지시(10:01)로 5절 1~3 적용: 1. ceo-weekly/ceo.py → v1.6.3(`tr -d '\r' | sha256sum` 1b368f14… — 5절의 cad4a048과 다르지만 3절 표·지시문 3) 해시와 같음) 2. trig_01XvqwKG2gt7EKLEVMHGYR6Y 지시문 = ceo-weekly-meeting-v1.6.3.txt(93b6bedf…), 응답 "prompt re-signed by 금동한"(updated_at 01:09:29Z). 예약 이름은 사장 지시대로 v1.6.2 그대로(5절 2와 다름) 3. 보관본·README 표 행(이름 v1.6.3·sha256 93b6bedf…)·변경 기록.
- 하지 않은 것: active-decisions.md 1줄 · 응답 prompt 바이트 해시 대조(응답이 파일로 저장되지 않아 눈 대조만).
- 확인 필요: 예약 이름 v1.6.3으로 바꿀지 · 첫 실행 2026-12-06(일) 09:47.
