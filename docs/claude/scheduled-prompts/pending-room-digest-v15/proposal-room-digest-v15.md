# 결과 모음 v1.5 수정안 (2026-11-30 KST, 지침 4절 ② 양식)

## 왜
- 11/29 09:35 실행: list_triggers만 부르고 room-migrated.json을 받지 않은 채 "이관 대상 0개"로 씀(실제 1개 등록).
- 11/30 09:35 실행: 1-1) 이관 대조를 통째로 건너뜀(도구 기록 = ReadNotifications·device_bash 1회·post_message뿐).
- v1.4는 건너뛰어도 글에 아무 표시가 없어 사장실에서 알 수 없음.

## 무엇이 바뀜 (1·6·29·30행, diff = room-digest-v1.4-to-v1.5.diff)
1. 1-1)을 1) 바로 뒤에 반드시 하고, 짐작으로 줄이지 않는다.
2. 글 머리 아래에 "이관 대조: RESULT <OK|EMPTY|RED|불가> · 대상 N개 · 목록 <json 해시 8자리>" 줄을 매일 쓴다. 값은 이번 실행의 도구 출력에서만 옮긴다.
3. 올리기 전 도구 기록 점검(json 받기·RESULT 줄·sha256 출력). 없으면 지금 하거나 "🔴 이관 예약 대조 안 함".
4. V·N·H 정의를 스크립트 출력 규약(마지막 RESULT 줄, 종료 0·1·3)에 맞춤. EMPTY와 N이 어긋나면 불가.
5. 줄 순서·카드 탭 실행·기기 연결 실패 날 예외를 한곳에 정리.
다른 절(2·3·5·6·금지·한계)은 그대로. 쓰는 곳·도구 범위는 넓어지지 않음.

## 해시
| 판 | sha256 | 크기 |
|---|---|---|
| v1.4 (현행) | bb09da26efd1bed8689f76c6e9f877dfe7fbfaf0cf400eaa20b43a6dd092bc08 | 13,509 B |
| v1.5 (안) | 1cad77623d698924c49777e99f00232d6aaaece3e9d4055630127e7d385f2be2 | 15,897 B |

## 승인 시 할 일
1. PC R\docs\claude\scheduled-prompts\room-digest-v1.4.txt 로 옛판 보관, room-digest.txt = v1.5.
2. 두 예약 update_trigger(지시문만): trig_01GrAs6UCfspeTBK3mMncyrd(월~토 09:35), trig_01XChapmUEKxAcjKF9AFiERJ(일 10:05). 거절되면 ask_owner 경로.
3. get_trigger로 두 지시문 sha256 = 1cad7762… 확인, README 변경 기록 1줄, _pending 커밋 지시.
4. 다음 실행(12/1 09:35) 글에 '이관 대조:' 줄이 실제 값으로 있는지 이 스레드가 확인.

## 되돌리기
두 예약 지시문을 v1.4 본문(bb09da26…, PC room-digest-v1.4.txt)으로 update_trigger, room-digest.txt를 v1.4로 복원.

## 점검 기록
조언(Fable medium) 8건 — 결론 바뀜 4 · 정정 4 · 미반영 0 (107k 토큰, 97초). 범위 밖 권고(다른 쪽에서도 확인): 비서 그림자 판정(12/4)은 설계 3판 3절 ⑦대로 판정자가 대조 스크립트를 직접 1회 돌리므로 그대로 둠.
