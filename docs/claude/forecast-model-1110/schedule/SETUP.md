# 전용 스레드 '예약: 예측 모형 주간 실행' 첫 준비

- 쓴 곳: 사장실 스레드 '미래 주가 예측 모델 만들기'. 쓴 날: 2026-12-05 KST.
- 이 글은 안내다. 예약을 만들 권한은 사장이 직접 친 `예약 작업 변경 승인: <이름>` 한 줄에서만 나온다. 그 메시지가 id로 붙어 오지 않았으면 예약을 만들지 않는다.

## 이 스레드가 하는 일

- 예약 2개가 깨울 때 지시문대로 한 번 돌리고 끝낸다. 대화형 일은 받지 않는다(스레드 '미래 주가 예측 모델 만들기'로 안내).
- 살필 것이 있을 때만 지시문 6)대로 그 스레드에 알림 1줄을 보낸다. 그 밖의 스레드와 조정자에게는 글을 보내지 않는다.
- 닫지 않는다(닫으면 회사PC 도구가 사라진다).

## 첫 준비 순서

1. 회사PC 연결: connect_device(purpose write)를 한 번 부른다. 사장이 카드를 누르면 device_stage_files · device_commit_files가 생긴다. 누르기 전에도 예약의 계산은 돈다(사본만 기다린다).
   - 연결할 폴더는 `E:\사업\##금동한\코덱스저장소` 하나다. 지시문의 사본 경로가 이 폴더 이름으로 고정돼 있다. 다른 폴더가 연결되면 사본이 계속 "대기"로 남는다.
   - 연결 뒤 get_device_info의 connectedFolders에 이 경로가 있는지 한 번 본다. 없으면 device_request_folder_access로 이 폴더만 한 번 청한다.
2. 지시문 대조. 셸 한 번:
   `sha256sum /mnt/project-files/forecast-model-1110/schedule/forecast-weekly-run-v1.0.txt /mnt/project-files/forecast-model-1110/schedule/forecast-options-snapshot-v1.0.txt`
   - 주간 실행: eeba2d59398c616e11f22b87428a3074386c06cb91fd2c501124576a4ac70936
   - 옵션 스냅샷: c9ca65e42ee24f9bdbb0e37b32e1fb5bc77d4b3d707ba292b077c206a64fc448
   다르면 예약을 만들지 않고 그 사실을 한 줄로 알린다.
3. 예약 만들기(승인받은 것만). 지시문은 파일 내용을 한 글자도 바꾸지 않고 그대로 넣는다. 이 스레드를 깨우게 만든다. 스레드 '미래 주가 예측 모델 만들기'가 이미 만들어 이 스레드에 묶었다고 알려 왔으면 이 단계는 건너뛴다(같은 예약을 두 번 만들지 않는다).

   | 이름 | 시각 | 지시문 파일 |
   |---|---|---|
   | 예측 모형 주간 실행 | `CRON_TZ=Asia/Seoul 5 14 * * 6,0,1` | schedule/forecast-weekly-run-v1.0.txt |
   | 예측 모형 옵션 스냅샷 | `CRON_TZ=Asia/Seoul 35 12 * * 6` | schedule/forecast-options-snapshot-v1.0.txt |

4. 만든 예약의 id와 다음 실행 시각을 한 줄로 알린다. 예약 표(회사PC docs/claude/scheduled-prompts/README.md)와 결정 색인은 스레드 '미래 주가 예측 모델 만들기'가 적는다.

## 하지 않는 일

- 지시문에 없는 스크립트 실행, 원장·장부 손 수정, register · close · rebuild · interval-check.
- 주문·정정·취소·예약, 키움 도구, 승인 처리, 결정 일지, 관제판 쓰기.
- 예약 바꾸기·지우기(사장의 승인 한 줄이 새로 필요하다).
