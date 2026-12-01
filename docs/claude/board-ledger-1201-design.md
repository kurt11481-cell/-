# 개발 관제판 장부 어긋남 — 원인과 고침 설계 (board-ledger-1201, 2026-12-01 KST)

상태: 방향 결정됨(2026-12-01 08:54 KST 사장 카드 '둘 다 진행' = 4절 ①+②). 시험·검토 결과는 7절. 예약 작업 교체는 '예약 작업 변경' 승인 버튼 뒤.
근거: docs/claude/ceo-weekly-report.md 11/29 절 '### 7. 관제판 점검 원문'(RESULT 27건), scheduled-prompts/ceo-weekly/check.py(R1 59~90행 대응 · R2 91~99행 대응, dev-board-weekly-review.txt 같은 코드), 관제판 db schedules 24건·tasks 293건(2026-12-01 08:5x KST 읽음), list_triggers(같은 시각).
부딪히는 결정(지침 3절 검색): checkfix-1124 '하지 않음: 관제판 schedules에 updatedAt 더 채우기' — 이번 정리는 updatedAt 칸을 손으로 채우지 않았다(서버 문서 시각만 바뀜). dev-board-1027·지침 5절(관제판 = 기다리는 일 장부, 결정 원본 아님)은 그대로 따른다.

## 1. 결론
27건은 대부분 '고장'이 아니라 **같은 사실을 손으로 베껴 둔 두 번째 장부를 아무도 갱신하지 않는 구조**에서 나온다.

```
예약 작업 바꿈(승인 경로)
   ↓ 지침 4절 ⑥: README 표 + 보관본만 갱신하라고 적혀 있음
README 표 = 최신
   ↓ 관제판 schedules 갱신 단계는 어떤 절차에도 없음
관제판 schedules = 11/09 값에 멈춤
   ↓ 주간 점검 R1이 '예약 ↔ 관제판 schedules'를 비교
매주 같은 R1 줄이 쌓임(15건)
```

## 2. 원인 (근거 있는 것만)
### R1 15건 — 관제판 schedules가 세 번째 사본
- 예약 작업의 사실은 이미 세 곳에 있다: ① 실제 예약(list_triggers) ② scheduled-prompts/README.md 표(지침 4절 ⑥이 매 변경마다 갱신을 요구) ③ room-migrated.json(이관 예약, 결과 모음 1-1이 매일 대조). 관제판 schedules는 ④번째 손 사본이고, 지침·dev-dashboard-protocol.md 어디에도 '예약을 바꾸면 schedules도 고친다'는 단계가 없다.
- 증거: 11/09 11:42 이후 바뀐 예약 5개(외부 정보 수집 v0.3·결과 모음 v1.4·비서 v1.3·관심 명단 v3.6·통합 점검 v3.12.21)가 모두 R1에 걸렸고, 예외로 맞았던 sch-boardreview는 그 예약을 고친 스레드가 따로 기억해서 고친 경우뿐(active-decisions.md 105행 '관제판 sch-boardreview 이름 … R1 대조용').
- 재발 실증: 결과 모음은 11/30 11:43 KST에 v1.5로 또 바뀌었는데, 관제판에는 v1.2로 남아 있었다(이번 정리 전).
- 판 번호를 '이름 글자'로 비교하는 것도 손 갱신을 강제한다(check.py sver: 이름의 v숫자 vs 지시문 앞 200자 v숫자).
- 새 예약 2개(그림자 비서 11/28·주문 할 일 알림 v2)는 만들 때 관제판에 등록하는 단계가 없어 '관제판에 없는 예약'으로 걸렸다. 일회성 '개장 전 이벤트'는 11/13로 끝났는데 문서가 남아 '목록에 없음'으로 걸렸다.

### R2 12건 — 규칙이 '갱신 규칙'과 반대로 짜여 있음
- R2 = 작업이 가리키는 문서의 수정 시각 > 작업 updatedAt + 30분. 그런데 갱신 규칙(dev-dashboard-protocol.md 3절, CLAUDE.md 155행)은 '상태가 바뀔 때만 관제판 갱신'이다. 상태 변화 없이 문서만 고쳐도(공유 문서·다른 작업 때문) R2가 뜬다 → 끄려면 의미 없는 '건드리기'가 필요.
- 문서 공유: 안 끝난 작업 중 같은 문서를 2~3개 작업이 가리킴(future-tools-roadmap 3, next-sandisk-discovery-design 3, watch-card-CRWD 2 등). watch-card-CRWD 한 번 수정에 R2 2건(sec-feed-crwd-pltr·ic-earn-carry-fix).
- tasks의 updatedAt은 서버 시각이 아니라 손으로 쓰는 칸이다. 예: swing-1119는 11/26 21:15에 내용을 더했는데 updatedAt은 11/20 08:20 그대로 — 쓰는 쪽이 칸을 빠뜨리면 R2가 뜬다.
- 12건 중 진짜 '일은 했는데 장부를 안 고친' 신호인지는 문서마다 사람이 봐야 해 확인 필요. duet-idx는 11/30 11:53에 이미 닫혀 다음 점검에서 빠진다.

### 함께 본 것
- 관제판은 사장이 보지 않는다(2026-12-01 사장 지시). 읽는 것은 비서 제안(tasks, status별 query)·주간 팀장회의(R1·R2·R4~R6)·코디네이터 작업 목록 답뿐. schedules를 읽는 곳은 주간 R1 하나.

## 3. 오늘 바로 맞춘 것(장부 값만, 되돌리기 가능)
2026-12-01 KST, ArtifactData batch 1회(8건, 원자 적용). 바꾸기 전 24건 사본 = /mnt/project-files/board-ledger-1201/backup/.
- 판 표기·기록 맞춤: sch-info-collect v0.2→v0.3 · sch-room-digest v1.2→v1.5 · sch-secretary v1.2→v1.3 · sch-watchrot v3.4→v3.6 · sch-check v3.12.13→v3.12.21 (lastStatus에 교체 시각·출처 1줄).
- 새로 등록: sch-order-todo(trig_01NCkc5W…) · sch-secretary-shadow(trig_01Gi5iVs…).
- 지움: sch-preevents(일회성 3건 모두 끝남 — 일정표 점검은 sch-event-calendar가 따로 있음).
- 기대 효과: 다음 일요일(12/6 09:47) 점검의 R1 15건 → 0건(그 사이 예약이 또 바뀌면 다시 생김 — 그것이 4절의 이유).
- R2 12건은 손대지 않았다: updatedAt만 건드려 끄면 신호를 숨기는 것이라, 4-②로 규칙을 고친 뒤 남는 것만 본다.

## 4. 재발 방지 설계 (승인 필요)
검토 순서 NO_CHANGE → REMOVE/SIMPLIFY → REUSE → REPLACE → ADD.

① R1: 관제판 schedules를 없애고(REMOVE) 이미 갱신되는 장부를 쓴다(REUSE)
- 주간 R1의 비교 대상을 '관제판 schedules' → **scheduled-prompts/README.md 표의 trigger id·이름**(지침 4절 ⑥이 매 변경 때 갱신을 이미 강제)로 바꾼다. 비교: 켜진 반복 예약이 표에 없음 / 표의 id가 목록에 없음 / 지시문 앞부분 v숫자 ≠ 표 이름 v숫자.
- 그 뒤 관제판 schedules 컬렉션은 지운다(백업은 3절 폴더). 장부가 하나 줄어 '갱신 단계 빠뜨림'이 구조적으로 사라진다.
- 더 단단한 대안(선택): README 표 대신 기계용 파일 scheduled-prompts/schedules.json(id·이름·판·본문 sha256)을 두고 결과 모음 1-1의 migrated_check.py를 모든 반복 예약으로 넓힌다 → 매일 대조, 주간 R1은 삭제. 다만 README와 두 벌이 되므로 'README 표를 이 파일에서 생성'까지 해야 의미가 있다 — 1안보다 일이 큼.

② R2: 시각 비교를 '그 작업을 언급한 커밋'으로 바꾼다(REPLACE)
- 새 R2 = 작업 updatedAt 뒤의 git 커밋 중 커밋 메시지나 _pending 목록 이름에 **그 작업 id**가 들어간 것이 있는데 작업이 그대로임. 공유 문서·다른 작업 때문의 수정은 걸리지 않는다.
- '문서를 찾지 못함'은 그대로 둔다(진짜 끊김 신호).
- tasks 쓰기 때 updatedAt 손 칸을 빠뜨리는 문제: 점검이 손 칸 대신 서버 문서 시각(checkfix-1124가 schedules에 쓴 방식)을 읽게 하면 사라진다.

③ 기계용 장부로 정리(사장 1번 요청 — 아이디어)
- 사람용 화면 최소화: HTML은 '읽기용 한 장 + db가 원본' 안내로 줄인다(디자인 규칙 문서는 표시 전용이라 영향 없음). 비서·주간 회의는 이미 db만 읽는다.
- 칸 정리(schema): tasks 필수 칸 = id·status·resume{type,date,after}·doc·next. 비서 '멈춤 의심' 규칙(secretary-stall-rule 메모)과 R4가 쓰는 칸만 남기고, 쓰기 전 검사표를 dev-dashboard-protocol.md에 1절로.
- 끝난 일 238건(전체 293의 81%)은 log로 옮기거나 남겨도 읽는 쪽이 status로 거르므로 급하지 않음 — NO_CHANGE 권장.

## 5. 승인 경로·연결표
- ①·② 모두 주간 팀장회의 지시문에 check.py sha256이 박혀 있어 **예약 작업 변경 경로**다(checkfix-1124와 같은 길): H1 옛·새 판 비교(11/29 입력 사본으로 R1 15→0·R2 12→?를 미리 적고 확인) → 독립 검토 → 사장 승인 버튼 → 교체 → README·보관본 갱신.
- 관제판 schedules 삭제는 ①의 새 R1이 한 번 돈 뒤(12/13 일요일 이후).

| 자료 | 읽는 점검 | 바뀌는 행동 | 끊김 알림 | 상태 |
|---|---|---|---|---|
| list_triggers + README 표 | 주간 R1(새) | README·보관본을 고치는 예약 변경 세션이 함께 고침 | 주간 보고 S-OPS-4 줄 | 설계(승인 전) |
| git log + tasks | 주간 R2(새) | 해당 작업 상태 갱신(대화형 세션) | 주간 보고 S-OPS-4 줄 | 설계(승인 전) |
| 관제판 schedules | (없앰) | — | — | 의도적 없음 후보 — 사장 결정 필요 |

## 6. 결론을 바꿀 조건
12/6 점검에서 R1이 0건이 아니고 그 사이 예약 변경도 없었다면, 원인을 다시 본다(README 외 다른 경로의 변경이 있다는 뜻).

## 7. 결정 뒤 진행 (2026-12-01 KST)
- 결정: 사장 카드 '둘 다 진행'(2026-12-01 08:54 KST) — ① R1 비교 대상을 README 표(+room-migrated.json)로, 관제판 schedules는 새 R1 한 번 돈 뒤 삭제 ② R2를 커밋 기반으로. 시험 → 독립 검토 → 예약 작업 변경 승인 버튼.
- R2 자료를 git log 대신 **문서 자동 커밋 기록**(workspace/outputs/docs-commit/<날짜>.log의 'PLAN <목록>: "<커밋 메시지>"' 줄)으로 바꿈. 이유: 주간 지시문은 device_bash를 쓰지 않고 파일 올리기만 해서 git log를 못 읽는다. 한글은 ??로 깨지지만 작업 id(영문)는 남는다.
- 23:30 자동 커밋이 그날 일을 묶으므로 비교는 '커밋 날(KST) > 작업 갱신 날'로 한다(같은 날 일은 걸지 않음).
- README 표 자체도 빠짐이 있었다: 반복 예약 4건(주문 할 일 알림 v2·결과 모음 v1.5 두 예약·사장실 알림 아침·개장 전)을 표에 더함(예약 자체는 안 바꿈). 형식 표본 '개장 전 이벤트 10/14 CPI, 1회' 행과 '(이전판' 행은 장부 밖으로 읽는다.
- 새 판 파일: scheduled-prompts/pending-boardledger-1201/ — check-v1.2.py, ceo-weekly-meeting-v1.6.2.txt, 두 diff(해시는 8절 — 독립 검토 뒤 고친 값).
- H1(11/29 입력 사본 + 12/1 예약 목록 일부 13개): 옛 판 60건 → 새 판 R1은 '목록에 없음' 7건(가져오지 않은 예약 때문 — 시험 범위 한계), README에 없는 예약 0건, R2 0건. 가짜 커밋 줄 1개로 swing-1119가 R2에 걸리는 것 확인. README 없음 → 'R1 미점검', 커밋 기록 없음 → 'R2 커밋 대조 미점검', room-migrated.json 깨짐 → 'R1 일부 미점검' 줄 확인.
- 부딪히는 결정: checkfix-1124('하지 않음: 관제판 schedules에 updatedAt 더 채우기')는 schedules를 없애는 방향이라 어긋나지 않는다. ceo.py는 바꾸지 않는다(줄 형식 같음).

### 7-1. 독립 검토(Fable · high, 2026-12-01) 반영
조언(Fable) 8건 — 결론 바뀜 3 · 정정 5 · 미반영 0 (작업자 약 199k 토큰 · 8.8분).
- ① R2가 실패한 커밋(PLAN 뒤 OK 없음 — 같은 목록이 여러 날 실패)도 셌다 → **같은 목록 파일의 'OK <목록> ->' 줄이 뒤따른 PLAN만** 커밋으로 센다.
- ② 커밋 기록 폴더가 비었거나 없거나 성공 커밋이 0건이어도 조용히 R2 0건 → 이 경우 'R2 커밋 대조 미점검'을 낸다. 지시문 ㉴: 나눠 받다 한 번만 실패해도 commitlog_dir 칸을 뺀다.
- ③ 지시문 3)이 데이터 파일(README·room-migrated)을 스크립트와 한 호출로 받아, 데이터 하나가 없으면 회의 전체가 '불완전(스크립트 받기)'로 끝날 수 있었다 → 3-1)로 따로 받고 실패해도 계속. readme_path·migrated_path 칸은 늘 넣어 check.py가 읽기 실패를 '미점검' 줄로 낸다.
- ⑥ ceo.py는 줄 첫 낱말로 '새로/계속'을 가른다 → R1 줄을 'R1 <trig id> …'로 시작하게 바꿈. R2 줄의 커밋 발췌는 목록 파일 이름만.
- ⑦ 'swing-1119-review.txt'처럼 id 뒤에 '-'가 붙은 목록 이름을 못 셌다 → 뒤 경계를 풀고, 더 긴 다른 작업 id(예 k-2)는 빼고 센다.
- ⑧ README 행 거르기를 '1회' 대신 '형식 표본' 글자로.
- ④ (ceo.py 그대로) 문서 목록 읽기가 실패한 주에는 ceo.py가 R2 줄 전체를 건수·'새로' 셈에서 뺀다 — 커밋 기반 R2도 그 주에는 7절 원문에만 나온다. ceo.py는 바꾸지 않는다(해시 고정 범위를 넓히지 않기 위해).
- ⑤ 검사 범위가 줄어드는 부분(아래 8절 '제약 완화')을 제안 첫 줄에 적는다.
- 고친 뒤 다시 시험: 성공 커밋 줄 1개 → swing-1119 R2 1건, 실패 PLAN 줄 → 0건, 빈 폴더·없는 폴더 → 'R2 커밋 대조 미점검', room-migrated 없음 → 'R1 일부 미점검' + 그림자 비서 R1 1줄, 실제 11/29 기록 → R2 0건.
- 확인 필요로 남김: 이 프로젝트 밖 반복 예약 6개(통합 점검·월요일 개장 전·SAVE·Next 샌디스크·미국주식 현황판·주간 팀장회의)는 시험에서 목록을 다 받지 못해 판 번호 비교를 미리 못 했다 — 12/6 첫 실행이 확인하고, 그 결과가 깨끗하기 전에는 관제판 schedules를 지우지 않는다.

## 8. 변경 제안 — 주간 팀장회의 v1.6.1 → v1.6.2 (예약 작업 변경, 승인 필요)
**제약 완화 포함**(scheduled-prompts/README.md 5행 규칙): 없어지는 검사 = 관제판 schedules 수정 시각 대조, 일회성 예약 대조(형식 표본 행 제외), 문서 수정 시각 비교(R2). 새 R2는 커밋 메시지·_pending 목록 이름에 작업 id를 적은 일만 잡는다(검토자 셈: 표본 미완료 55건 중 15건만 id가 커밋 기록에 나옴). 판 번호를 안 올린 지시문 수정과 판 번호 없는 행은 R1이 비교하지 않는다(옛 판도 같음). 부딪히는 결정: checkfix-1124 '하지 않음: schedules에 updatedAt 더 채우기'와 어긋나지 않음(schedules를 없애는 방향).
- 지시문: 6caaea5e81b9f4da0fa9263901cad05fc130be7bfe51558a6fa8bd74252c0466 → ae89d237571682480dbe281739e7bf07438e8b219c61c6320fefcd0ec2dba0ec (diff: pending-boardledger-1201/ceo-weekly-meeting-v1.6.1-to-v1.6.2.diff)
- check.py: 07f075487a85a8994d25955d962592ca167b86dd8c72ed541e52b439e7b57d62 → 2cee649e798519cf26306db249db8178b8d646c0ec17a5160288c6e356ebdac9 (diff: check-v1.1-to-v1.2.diff). ceo.py 3abd1497… 그대로.
- 일정(일 09:47 KST)·모델(기본)·폴더(없음)·권한 모드 불변. 이름만 'v1.6.2'로.
- 적용 순서: ① check-v1.2.py → ceo-weekly/check.py 복사(해시 확인) ② update_trigger 지시문 교체(get_trigger 본문 바이트 해시 확인) ③ README 표 주간 팀장회의 행 v1.6.2·해시 갱신 + 변경 기록 ④ 보관본 ceo-weekly-meeting.txt 갱신.
- 되돌리기: check.py ← pending-checkfix-1124/check-v1.1.py, 지시문 ← pending-checkfix-1124/ceo-weekly-meeting-v1.6.1.txt(6caaea5e…).
- 관제판 schedules 삭제: 새 R1이 깨끗하게 한 번 돈 뒤(12/6 또는 12/13) 따로 한다(백업 있음).

## 9. 적용 기록 (2026-12-01)

- 09:29 KST 사장 비서실 직접 지시로 8절 적용 순서 ①~④: ① check-v1.2.py → ceo-weekly/check.py(`tr -d '\r' | sha256sum` 2cee649e… 일치, 파싱 확인) ② trig_01XvqwKG2gt7EKLEVMHGYR6Y 지시문 = pending-boardledger-1201/ceo-weekly-meeting-v1.6.2.txt(ae89d237…), 이름 '주간 팀장회의 v1.6.2 (일 09:47)', 응답 "prompt re-signed by 금동한"(updated_at 00:29:12Z) ③ README 표 주간 팀장회의 행 v1.6.2·해시 + 변경 기록 ④ 보관본 ceo-weekly-meeting.txt(ae89d237…).
- 확인 필요: 응답 본문 바이트 해시 대조(응답이 파일로 저장되지 않아 눈 대조만) · 별도 승인 버튼 기록은 이 비서실에서 못 봄(비서실 직접 지시를 승인으로 봄) · 첫 실행 2026-12-06(일) 09:47 · 관제판 schedules 삭제는 새 R1 한 번 돈 뒤(7절 결정, 이번에 하지 않음).
