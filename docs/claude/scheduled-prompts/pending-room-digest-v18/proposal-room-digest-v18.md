# 사장실 결과 모음 v1.7 → v1.8 변경 제안 (대시보드 다시 뽑기 저장 경로)

작성 2026-12-15 12:2x KST · 사장실 회사PC 스레드 '대시보드 자동 갱신 실패 고치기' · 등급 A(예약 지시문)

**부딪히는 결정:** ceo-view-1209b(active-decisions.md 89행 — 결과 모음 v1.7, 7) 대시보드 매일 다시 뽑기, "첫 두 실행이 모두 쓰기에서 막히면 되돌림"). 이번 실패는 첫 두 실행이 아니라 12/14·12/15(12/10~12/12는 성공)이고, 되돌리지 않고 저장 경로만 고치는 안이다. 그 밖에 걸리는 결정: ceo-view-1209(88행, 같은 승인 문구), sched-switch-1206b(239행, 로더·본문 해시를 함께 고침).

## 1. 원인 (확인됨)
- 12/14·12/15 결과 모음 7)⑥에서 upload_asset이 /tmp/cv/… 파일을 거절(예약 스레드 글 12/14 11:03, 12/15 09:36 KST). 뽑기 자체는 정상(rows 302·304).
- 12/10·12/11·12/12 09:3x KST에는 같은 /tmp/cv 경로로 자동 갱신 성공(대시보드 datasets/ops history).
- 12/15 12:0x KST 직접 시험(가짜 slug, 쓰기 없음):
  - /tmp/cvtest/a.json → "only files this session is allowed to read can be attached … upload_asset was not called"
  - /mnt/project-files/… → "files are not attached straight from /mnt/project-files … copy it into <scratchpad>"
  - 세션 스크래치 폴더 → 클라이언트 검사 통과(가짜 slug라 서버 404)
  - 하위 작업자(sonnet·low)도 같은 스크래치 폴더 경로로 클라이언트 검사 통과(서버 404)
- 결론: 12/13 전후 업로드 도구 쪽 규칙이 바뀌어 스크래치 폴더 밖 파일을 받지 않는다(바뀐 시점의 공식 근거는 확인 필요). 지시문을 고치지 않으면 매일 실패한다.

## 2. 바꾸는 것 (diff: room-digest-v1.7-to-v1.8.diff · room-digest-v1.7-s-to-v1.8-s.diff)
- 7)⑤: 임시 폴더를 /tmp/cv → 세션 환경 안내의 'Scratchpad directory' 아래 cv/ (경로 글자 검사, 없으면 '⑤ 스크래치 폴더 없음'으로 멈춤)
- 7)⑥: path = ⑤ 끝 줄 out= 전체 경로, 거절 땐 오류문의 다른 경로 안내를 따르지 않고 멈춤
- 7)⑦: updated.by 글자 v1.7 → v1.8
- 금지 줄: 임시 파일 자리 /tmp/cv → 스크래치 폴더 아래 cv/
- 로더: 머리 줄, 브리프 안 본문 해시, 스크래치 폴더 한 문장, 로더 안 7)⑤·⑥·⑦·금지 줄(본문과 같은 글자)
- 쓰기 허용 범위·도구·관제판 쓰기 금지·지우기 범위는 그대로.

## 3. 해시 (CR 지운 UTF-8 기준)
| 파일 | 지금 | 바꿀 판 |
|---|---|---|
| 예약 지시문(로더) | room-digest-v1.7-s.txt d489a9722578014d4aae26e7efa0d905789f8e94c2cbc48d4dcaaa8ab4979e0b | room-digest-v1.8-s.txt a3ea14a465b88af6a84e8b341b46336895592b848f66c62c9689455f4d128dd5 (27,462 B) |
| 작업자 본문 room-digest.txt | v1.7 7f14c0cbf7c53487fe019295c08c45200497beb41bca0032505855b078f51740 | v1.8 25a8d3faa03b58c35b0be99d9a570266a87e1695926ebbb10a4445d0291654fb (24,135 B) |

## 4. 그대로인 것
대상 예약 2개 trig_01DakfxnSdXaZHyx3dZriQpE(월~토 09:35, `CRON_TZ=Asia/Seoul 35 9 * * 1-6`)·trig_0134esEM427fZYuUo8QwMtFu(일 10:05). 일정·깨우는 스레드(예약: 사장실 알림·결과 모음)·모델 칸(빈 값)·폴더(없음)·권한 모드 모두 불변. 이름만 'v1.7-s' → 'v1.8-s'. room-migrated.json 대상 아님(대상은 비서 제안 1개) — 다음 실행 1-1)에 'INFO 바뀐 예약(이관 밖)' 줄만 뜸.

## 5. 적용 순서 (승인 뒤, 한 턴에)
1. 두 예약 지시문을 v1.8-s로 update_trigger(다른 스레드 예약이라 확인 창) → 저장 본문 해시 대조
2. 같은 턴에 room-digest.txt를 v1.8로 바꾸고 PC에서 해시 재확인(순서가 어긋나면 작업자가 '지시문 파일 불일치'로 멈추고 스레드가 대신 하므로 결과 모음 글은 나감)
3. 옛 v1.7 본문·로더를 pending-room-digest-v18/에 보관, README 29행·변경 기록, active-decisions 한 줄, ceo-view-refresh.md 0절의 'v1.7' 글자 고침
4. 12/16 09:35 첫 실행에서 대시보드 updated.by = '예약: 사장실 결과 모음 v1.8' 확인

## 6. 되돌리는 법
같은 승인 1줄 뒤 두 예약 지시문을 pending-room-digest-v17/room-digest-v1.7-s.txt(d489a972…)로, room-digest.txt를 v1.7(7f14c0cb… — pending-room-digest-v17/room-digest-v1.7.txt)로 함께 교체. 되돌리면 7)만 다시 매일 🟡, 손 갱신(ceo-view-refresh.md 0절).

## 7. 연결표 (자료 → 읽는 점검 → 바뀌는 행동 → 끊김 알림)
| 칸 | 내용 | 상태 |
|---|---|---|
| 자료 | 관제판 tasks·meta/board (db_list·db_get as_file) | 연결 |
| 읽는 점검 | jsonl_to_dir.py·ceo_view_extract.py(sha 고정) → 스크래치 폴더 cv/ | 연결(이번에 고침) |
| 바뀌는 행동 | upload_asset → 대시보드 datasets/ops source·updated·history → 사장 화면 | 연결(12/14부터 끊김 → 이번에 고침) |
| 끊김 알림 | 멈춘 단계마다 예약 스레드 🟡 1줄 + 다음 날 ㉮ 대시보드 줄 26시간 🟡 + 화면 24시간 '확인 필요' | 연결 |

## 8. 남는 위험
- 예약 스레드 환경 안내에 Scratchpad 줄이 없으면 '⑤ 스크래치 폴더 없음'으로 멈춤(🟡 1줄, 손 갱신) — 이 스레드와 하위 작업자에는 있음, 예약 스레드는 확인 필요.
- 업로드 도구 규칙이 또 바뀌면 같은 🟡가 뜸.

## 재검토 기록
[등급 A] 조언(Fable) 8건 — 결론 바뀜 1(승인 전 하위 작업자 시험 1건 추가 → 통과) · 정정 6(S 오독·/tmp 문구 충돌·S 정하는 순서와 글자 검사·로더 머리 줄 설명·금지 줄 풀어 쓰기·되돌리기와 기록 자리 6절·5절) · 미반영 1(㉣ 'v1.6-s로 되돌리기 필요' 문구는 이번 범위 밖) (작업자 약 15만 토큰·3.4분)
