# cal-2027 Judge 판정 (독립·읽기 전용, Opus · xhigh)

- 판정 시각: 2026-12-15 01:10~01:17 KST, 회사PC Remote Control 별도 세션(파일 수정 없음, 대상 시험만 실행)
- 대상: worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\cal-2027`, 브랜치 worktree-cal-2027, HEAD 5601403e53b0729e65e7e70b3ec9423091c367c1 위 미커밋 새 파일 7개(추적 파일 변경 0)
- 사장실 스레드가 Judge 답을 그대로 요약해 옮김(원문은 스레드 기록)

## J0 판정 대상 (작업 폴더 바이트 sha256)
- docs/claude/cal-2027-builder-report.md 1358e16e1bcc47fe29af19c39a754bff9fec7b42729407c03d0e394d11e9cfd1
- manage-us-stock-strategy/scripts/renew_integrated_session_calendar.py a107759fdd74e59326fd26c6b887b85e0f3e9bafec34ad5733437f0562f2e221
- manage-us-stock-strategy/tests/fixtures/k3/integrated_identity_session_activation.cal2027-before.json c5ee680d47dc04228dc6cb94603650df78dcc02d6bb4a454dcf685d021404e3a
- manage-us-stock-strategy/tests/test_cal_2027_renewal.py 6ecc6bbf5053a15909ef1adee6115975859cd341a65afebd67566a5eb3cc73f5
- workspace/calendar-authority/artifacts/9ae0810f4f7cac7be4afbd93fe69d3a77474cb1f721252e32b75122547c3f0c2/us-equities-core-session-v2.calendar.json (sha = 폴더 이름)
- workspace/calendar-authority/reviewed-inputs/us-equities-core-session-2026-2027-as-of-20261213.reviewed.json 876efb2df1407c47bef104a669a6f6c52226a9431826987868afca44739b5158
- workspace/calendar-authority/source-bundles/641b9a92ea9d212d195e847d5b97459d03b780d45aafaa587bbf3112c52be35e/us-equities-core-session-v2.sources.json (sha = 폴더 이름)

## 판정
| J | 결과 | 요지 |
|---|---|---|
| J0 | PASS | 위 7개, 무시 파일(outputs/activation, __pycache__)은 대상 아님. previous-manifest.json 없음 = 실제 교체 안 함 |
| J1 | PASS | 12/15 01:10 KST 내장 브라우저로 NYSE·Nasdaq·Cboe 직접 확인, 2027 날짜 서로 같음 |
| J2 | PASS | 패킷에서 메모리 재생성 → artifact·bundle 바이트 일치, 2026 세션 251·휴장 10이 2421eeb7과 같음 |
| J3 | PASS | 2027 세션 251·휴장 10·조기 폐장 11/26 13:00(-05:00), 서머타임 표기 맞음, Cboe 13:00은 NYSE·Nasdaq에서 옮김(보고 125행) |
| J4 | PASS | build_combined_activation_manifest 메모리 실행 → 신원 8키 운영과 같음 |
| J5 | PASS | policies·state 무변경, 운영 manifest c5ee680d |
| J6 | PASS | 기존 라이브러리만, 신원 인자 없음, 시각·expected sha·cohort·coverage·2026 비교·백업 'xb' 배타 생성 확인(스크립트 24-36, 60-72, 80-88, 91-100, 118-168, 184-261행), ASCII, CRLF |
| J7 | PASS | 매일 경로 모두 now로 로드(auto_core 333·578, decide 435·535·551, reconcile 750, ic_core_values 200·371, event_calendar 337·406, score_decision_journal 709·817) |
| J8 | PASS | 대상 시험 7파일 OK(새 20개 포함), 전체 실패 집합 기준선 76 = 끝 76 |
| J9 | PASS | 권한 표지 변화 없음 |

반드시 고칠 것: 없음.

## 참고 (막지 않음)
1. source bundle은 .gitattributes에 -text가 없어 체크아웃 때 CRLF로 바뀌면 원시 sha가 폴더 이름과 달라짐(기존 2bc12127도 같음). 해시로 다시 읽는 실행 코드는 없음. 고치려면 보호 경로 .gitattributes 별도 작업.
2. 픽스처 cal2027-before.json은 CRLF 형태 — autocrlf가 꺼진 체크아웃에서는 T4~T9 실패 가능(이 PC는 문제없음).
3. --stage-output은 필수 인자(기본값 없음) → 지시문 4절 줄의 workspace/outputs/activation/cal-2027/manifest.json을 그대로 쓴다.
4. main()이 AuthorityArtifactIOError를 따로 잡지 않아 traceback으로 끝날 수 있음(멈추는 쪽). 적용 줄이 비정상 종료하면 운영 manifest sha부터 확인.
5. R5 보충: run_manual_portfolio_analysis.py:967·2147(수동). scheduled_input_gate.py:115 등은 옛 session_calendar_activation.json 경로라 이번 변경과 무관.
6. 커밋 뒤 git status 깨끗한지, artifact·bundle blob sha256이 폴더 이름과 같은지 확인. __pycache__·outputs는 넣지 않음.

판정을 바꿀 조건: 커밋된 트리의 artifact·bundle 바이트가 위 해시와 다르거나 커밋에 7개 밖 파일이 들어가면 다시 판정.

VERDICT: PASS
