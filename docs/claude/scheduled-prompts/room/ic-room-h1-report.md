# 통합 점검 사장실 이전 H1 시험 기록 1판 (2026-12-10 KST, ic-to-room-1209 ② 구현)

## 대상 (sha256 = CR 지운 UTF-8)
| 파일 (docs/claude/scheduled-prompts/room/) | sha256 | 크기 |
|---|---|---|
| 기준 지시문 integrated-check-daily.txt v3.12.25-L+R2 | a9789a01afeebf3d8709173c4a82845dd1758edfb586a092f13b49de1ce3336f | 57,502 B |
| 옮길 본문 ic-room-body-v1.txt | cb0f7e5ed1db45783fe8505a87449b24877ad3d7e34820232f1644d65d9660e2 | 62,909 B |
| 그림자 본문 ic-shadow-body-v1.txt | 0b17f02f7348cd6d08769fa1c3de051e2e2ff0d4470230a4c3a0fb5e0f9dbb0a | 64,040 B |
| 옮길 로더 ic-room-loader-v1.txt | 1ab6363fb8dd69dd705ec6fcc76105b882a1d5c9d9501479bc5342b91dc81fa5 | 4,658 B |
| 그림자 로더 ic-shadow-loader-v1.txt | 961656d8bd58b69682430fc4ec45011638acfc53ad3e7be6aa7917e34891a062 | 4,146 B |
diff: v3.12.25-to-ic-room-v1.diff · v3.12.25-to-ic-shadow-v1.diff · ic-room-v1-to-shadow-v1.diff. 만든 스크립트는 원문에 정확히 n번 있는 문자열만 바꿈(python assert). 규칙 파일(v3.12.25, 163,198 B)은 그대로.

## 바뀐 곳 (옮길 본문)
1. 머리 줄 1개 추가, 제목에 '사장실 판'.
2. '사장실 도구 대응' 단락(㉮~㉳ + DBF python): ArtifactData → db_query(list도 정렬한 db_query로)·db_get(as_file)·db_write(runs/<오늘> 1개 set·update만), as_file 결과를 규칙 파일이 읽는 <out_dir>/runs/<날짜>.json 모양으로 바꾸는 DBF, 쓰기 뒤 옮겨 적기 확인(㉱), WebSearch 한도(지침 v2.25 3절 ①), 키움 읽기 명령 7개 목록(규칙 파일에 실제로 적힌 명령).
3. 0단계 ToolSearch select: ArtifactData → db 도구 3개, max_results 12.
4. 지시문 보관본 경로 2곳 → room/ic-room-body-v1.txt(RESUME 2·4번 — build·finalize·fix1 구간 해시는 그대로 MATCH 확인).
5. 알림 문구 'Cowork' 5곳 → '사장실'.
6. 4단계 (6) update 문구 → db_write update.
8. 연구 기록 올리기 임시 경로 /mnt/user-data/outputs/ → /mnt/project-files/ic-room/(사장실 스레드의 device_commit_files는 /mnt/project-files 아래만 받음), 쓰고 10초 기다린 뒤 올림(finalize가 sha256으로 대조).
9. WebFetch 주소 범위(적힌 주소·피드/검색이 준 공식 출처만).
10. 두 로더의 kiwoom_query 줄에 options profile 실전계좌·mode real 명시(저장소 시험 test_scheduled_prompt_kiwoom_profile.py가 scheduled-prompts 아래 .txt를 모두 검사).
7. 3단계 scn27h1-triggers.py에 sha256 197fb25c… 대조(지침 3절 ② '적힌 sha256과 맞는 저장소 스크립트').

## 그림자 본문 더 바뀐 곳
- 그림자 규칙 단락(우선): 쓰기 = workspace/outputs/room-shadow/ic/ 만, 대시보드 쓰기·① 칸 맞춤·PushNotification 없음, 끝에 '[그림자] 통합 점검 MM/DD: …' 한 줄 필수.
- 쓰기 경로 5곳(ICV O=, values.json 올리기, mkdir, commit devicePath, finalize D=) → room-shadow/ic/. finalize 구간 해시 a6bcd6c6… → cf5bc733…(4.의 대조 목록도 같이 바꿈). 지난 연구 기록 읽기(PRIOR·finalize glob)는 진짜 기록 그대로.

## 시험 결과
- 구간 해시: 두 본문 모두 build·finalize·fix1 MATCH(본문 안 4. python과 같은 방식으로 계산).
- DBF: 12/10 runs 문서 db_get as_file 결과 → 'DBF 1', runs/2026-12-10.json {id,version,updatedAt,data} 생성. /etc/passwd 경로 → 'DBF BADPATH'.
- migrated_check.py v2: 두 로더 각각 6경우(정상 OK, 꺼짐·승인 밖 변경·로더에 본문 해시 없음·일정 다름·목록에 없음·본문 다름 → RED) 모두 기대대로(h1-migrated-check.txt).
- 하위 작업자 도구: 대화형 스레드에서 8개 받음(12/10). 예약이 깨운 턴은 그림자 첫 실행에서 확인.

## 남은 확인(③·K3에서)
- db_write로 30KB 문서를 옮겨 적을 때의 정확도 — ㉱로 잡지만 실제 성공률은 그림자에서 못 봄(그림자는 쓰지 않음). 옮긴 뒤 첫 주 결과 모음에서 '대시보드 기록 불일치' 줄을 본다.
- 하위 작업자 1명이 통합 점검 전체를 문맥 안에서 끝내는지(Cowork 11/10 38.4만 중단 선례). RESUME 장치는 그대로 들어 있음.
- 06:40 시작 → 07:45 코어 decide 전 연구 기록 완료(Cowork 12/10: 06:52 완료). 그림자 소요 시간으로 추정.

## 재검토 기록
- 조언(Opus·medium 형식 점검, 사용 한도 경고라 아껴 부름) 7건 — 결론 바뀜 2(하위 작업자 도구 목록에 ToolSearch·Bash·Read 빠짐 / device_commit_files stagedPath가 /mnt/user-data/outputs라 사장실에서 거부될 것) · 정정 5(list를 정렬 db_query로, db_write 범위 runs/<오늘> 1개 set·update, 하위 작업자 '본문 해시 불일치' 처리, WebFetch 주소 범위, 실패 푸시 두 번 막기) · 미반영 0. 모두 1판에 반영 뒤 해시·H1 다시 계산(작업자 132k 토큰, 4.4분).
- ③ 독립 검수는 새 Fable 스레드, K3 판정은 새 Opus·xhigh 스레드에서(지침 7절·schedule-to-room-proposal 7절).
