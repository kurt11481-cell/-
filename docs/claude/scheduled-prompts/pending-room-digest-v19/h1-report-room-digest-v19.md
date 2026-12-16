# H1 시험 — 결과 모음 v1.9 3)⑦ (gemini_d2_line.py 3판 cfb5ce94…)

2026-12-16 17시대 KST, 사장실 회사PC 스레드 클라우드 셸(python3). 회사PC 자료는 device_stage_files 사본(12/16 17:10 KST 시점)만 썼다. 1판(dd0b3278…)은 Fable 조언 8건으로 2판(9ff267f2…), Opus 교차 검토 F2·F3·F4로 3판이 되었고, 아래는 3판으로 다시 돌린 결과다. 공통 인자 `--judge "2026-12-30 16:19:38" --since "2026-12-16 16:19:38"`(따로 적은 것 빼고).

| # | 자료 | 기대 | 결과 |
|---|---|---|---|
| T1 | 실제 사본, now 12/17 09:35 | 어제 12/16: 보냄 5·거부 1(P3_NARROW)·토큰 37,962·미검수 3 → hydrogen 넣기 멈춤 🟡·검수 누계 2(반려 2), 켜기 전 QUEUE_STOP·LIMITS_MISSING 빠짐 | 일치(토큰 손 합 4,448+4,338+5,744+10,913+12,519) · 사본이 17:10에서 끝나 '멈춤 의심'은 사본 탓 |
| T1b | 같은 날, --since 없음 | 켜기 전 기록이 '(마지막 12/16 14:25·14:35)'로 보임 | 일치 |
| T4 | now 12/28 | D-2 판정 카드 준비 · 72시간 넘은 미검수 3건이 반려로 세져 '검수 누계 5(반려 5) — 반려 30% 넘어 넣기 멈춤' | 일치(feeder holds()와 같은 셈) |
| T5 | now 12/31 | '켜기 기간 끝남' 🟡 | 일치 |
| T7·T8 | 없는 폴더·잘못된 판정·since 날짜 | RESULT ERROR ARGS, exit 2 | 일치 |
| S1 | 꾸민 자료: 실패 1·이상한 거부 규칙 글자·깨진 json·CRLF 로그·HOLD 파일·STALE·HOLD_MODEL·옛 미검수·meta 없는 SENT(12/19) | 🟡, '?' 처리, 시험 id(v3-ledger) 제외, '결과 안 옴 1' | 일치 |
| S2 | + UNSAFE_LEAK | 🔴 RED | 일치 |
| S3 | + RESTING LATCHED | 🔴 RED | 일치 |
| S4 | STOP·앱 쉼 + 실패 1 | STOP·앱은 표시만, 실패로 🟡 | 일치 |
| S5 | 깨끗한 날 + 미래 시각 줄 | 🟢 OK(1판) / sent 6MB면 '보냄 기록 없음' 🟡 | 일치 |
| S6 | 로그가 링크 | 링크 안 읽음 | 일치 |
| S6b | QUEUE_STOP + LATCHED + DAILY_CAP 쉼 + 켜기 전 UNSAFE_LEAK + META_INVALID + meta 없는 새 폴더 | 🔴, 'STOP 뒤 걸쇠' 꼬리표, DAILY_CAP 표시만, 켜기 전 LEAK 무시, '결과 이상 1', 새 폴더는 세지 않음 | 일치 |
| S7 | DAILY_CAP 쉼만 | 🟢 OK | 일치 |
| S8 | meta latched TOOL_RAN·CHECK_FAILED(12/19) + CRASHED(12/15, 켜기 전) | 🔴 '걸쇠 건 결과 2', 켜기 전 것은 뺌 | 일치 |
| S9 | neon 10건 판정, ledger_draft 5건 중 반려 2(40%), 계열은 20% | 🟡 'ledger_draft 반려 30% 넘어 넣기 멈춤'(HOLD_KIND) | 일치 |
| C1~C4 | 지시문 3)⑦ 명령 줄을 v1.9 파일에서 그대로 뽑아(로더와 같은 글자 확인) 가짜 HOME에서 실행: 파일 없음 / 정상 / CRLF 사본 / 변조 | NO_FILE / 한 줄+RESULT / HASH_MISMATCH(원본 바이트 대조) / HASH_MISMATCH | 일치 · `bash -n` 문법 통과 |

회사PC VM(조언 작업자 확인): 마운트 `$HOME/mnt/코덱스저장소`, python3 3.10.12·sha256sum·tr·cut 있음, 시계 UTC(스크립트는 KST를 직접 계산), 명령의 '파일 없음' 가지 RESULT NO_FILE.
못 한 것: 스크립트 본체를 VM에서 실행(이 스레드는 셸 읽기만 — 지침 3절) · 예약 스레드에서 device_bash 확인 창 여부(그 스레드 권한 모드 auto는 확인).
