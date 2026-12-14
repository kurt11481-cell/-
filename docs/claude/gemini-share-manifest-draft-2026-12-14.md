# Gemini 공유용 사본 허용 명단 — 2층(일반 코드) 초안 (2026-12-14)

- 상태: **승인됨 — 사장 카드 2026-12-14 16:32:49 KST '29개 승인'(결정 색인 active-decisions.md `gemini-collab-1214` 덧붙임 16:32). 아직 아무것도 보내지 않았다.** 넣기(gemini_room_pack.py)는 아래 '## 명단' 표 행의 sha256을 설정 `manifest_table_sha256`과 대조하므로 표 행을 고치면 넣기가 멈춘다(고치려면 다시 승인). 근거 결정: active-decisions.md `gemini-collab-1214`(두 갈래) · 같은 행의 2026-12-14 12:39 KST 카드 '일반 코드·개발 문서부터'. 설계 gemini-collab-redesign-2026-12-14.md 8-3절, 안전 검토 gemini-workroom-xreview-2026-12-14.md 2절.
- 기준: 코덱스저장소 codex/master-recovery-expansion 45a69b9, 2026-12-14 12:4x KST 읽기 명령(sha256sum·grep)만.
- 고른 법: manage-us-stock-strategy/scripts 195개 중 ① 권한 경로(tools/dev_pipeline/authority-paths.txt) 아님 ② 이름이 포트폴리오·보유·키움·주문·전략·신호·점수 계열이 아님 ③ 기계 검사 통과(사장 실명 0, 드라이브 경로 0, 비밀·연락처 모양 0)인 것만. 애매하면 뺐다.
- 층: 모두 2층(읽기 + 고치기 후보). 넣는 문은 복사 직전에 해시를 대조하고 검사를 다시 돈다. 해시가 다르면 그 파일은 빠진다.

## 명단 (29개, 5,933줄)

| # | 파일 (manage-us-stock-strategy/scripts/) | sha256 | 줄 |
|---|---|---|---|
| 1 | llm_pilot_srccheck.py | afe652869e776424a15c6765e5a5b7aa966bab0df845af060ccc3e202db2c982 | 1029 |
| 2 | llm_pilot_iccheck.py | 3182541cb993c6f5ea9e19b6ba90fa7ad565cde97f2da2864fbb015f5b368d1f | 511 |
| 3 | llm_runner.py | 8f00394fbe61cd521bcc414d11733050536fb28c4ffb11f5281accfa4bee4eef | 357 |
| 4 | ceo_view_extract.py | 7f6ecdffe9fa77a6b27d40c83d0dc01ee8440563e84e05b8a07627c05c4df2de | 142 |
| 5 | event_calendar.py | b031decbc644a45cfb026829b88f8c885fb6315fb3c1ca2dea65364171bfb1d6 | 435 |
| 6 | session_calendar_artifact.py | 17a74527ac0d099e2607653c3712e8640c99051217397f8c0c6f2f933fb05e1a | 209 |
| 7 | materialize_session_calendar_artifact.py | 68d46c2e0b9a7e80b23426bafcbc9adc5a5139f4581fe1c1c71aafacb7971c4f | 544 |
| 8 | verify_market_session.py | 585157623c58db44ca409703b0575e2cae983e2c540399d447a47372bbf01e19 | 175 |
| 9 | regular_session_close_history.py | 73d71fad75f3be1f3578de6ddcc1fa8285158e4139a72d0252f59581730aed4a | 427 |
| 10 | validation_common.py | 76463eee065df597b1c284b1b8bf82c195cf8957ac73253a16d7fad174366830 | 211 |
| 11 | validate_schema_contracts.py | 89fb4b77aa67c5f47fe2ac00786961f53e76310212df54e2d76a30d0b8d69cf9 | 70 |
| 12 | validate_run_manifest.py | e42c737ca9cc32ef7b784861e671a8807934c99864379c330600d3589f3adc94 | 58 |
| 13 | build_run_manifest.py | 48dd45713661d107d4aad238178f8a5599ae7e9cd5b8ddaa67e22f5eb034d8ae | 150 |
| 14 | provider_preflight.py | 6bc273e5a25534cf05adcaed505e8b389d2eb08ef1b151d7e28419bf1c448563 | 70 |
| 15 | provider_resilience.py | bd123a3f1fc6da159f853cb1470bc418509f157831e9a61f3168481bd09ac62e | 41 |
| 16 | provider_limitation_audit.py | 792abbd2134390fd951a6ae6ca420aa14f6f8bf835be793a641e58634a0bc98c | 108 |
| 17 | corporate_actions.py | 874c6e91e6e2d5cca8c55362bc63990fa250fc9e3ae54e0114708d2f3dc44f5a | 198 |
| 18 | automation_delivery.py | ceb3255182e8542e158f69d040e0134d3044c5b70d6a7ed3de3d7e7c31a44aef | 158 |
| 19 | deployment_provenance.py | 4d59474606d38c2ad3a232ee4330f8501633614cdd10af0540be69f3a961a752 | 204 |
| 20 | run_deployment_provenance.py | b8b19234bc2867a67b2e69ec75504aa53f2e0dd163f68e721c9bbcf4d6fa9758 | 47 |
| 21 | validate_skill_deployment.py | 2e68d842f0781597ab6f8d8337199e704c0629edaaeaf70572c4ab7aae3af935 | 82 |
| 22 | validate_web_close_evidence.py | 3eb913df7f16f7689f8a7fc53a94c1ead2d83a1aaaddbe27aaf6f919c60d1e5c | 24 |
| 23 | validate_web_route_registry.py | 68a7b5c66308b4b2f1cf383defdfbc4c5ef7e156b4d59f4f863516e1de17250a | 31 |
| 24 | web_route_acceptance.py | 97af700e57cfdf10db48c4bef936b61c8a085840951b9f45e7e640ef4172f2d5 | 113 |
| 25 | validate_source_capabilities.py | 9781bb09a551a2526cd8b9dcf06b94e82248cfc001771d760b8814a75c14d5ce | 90 |
| 26 | test_only_runtime_preflight.py | fe7cb73bc565e6db4c1179ce92450ad252bae18b22c8367dadb0d9ebb5ee4c78 | 253 |
| 27 | build_event_snapshot.py | d75dcc81ab0b09887372f6324d26076afe039d00392c3b025244d8c1c27fbff5 | 70 |
| 28 | validate_event_snapshot.py | b25a5bb89ec18d3fa46487b4e58e67abe792227dfaccafb1082ceaa52b618df3 | 62 |
| 29 | point_in_time_guard.py | 415b4bf95e48b239a3b506f3062ebf678d40fa1dce595c67364c5f59ab65e6b9 | 64 |

## 사람 확인 뒤 넣을 후보 (기계 검사에 걸림 — 지금은 뺌)

| 파일 | 걸린 것 | 볼 것 |
|---|---|---|
| llm_pilot_common.py | 비밀 낱말 7줄 | 키 이름(환경 변수 이름)만인지, 값이 없는지 |
| llm_pilot_news.py · llm_pilot_pdfcmp.py | 드라이브 경로 1줄씩, 긴 숫자 | 경로를 자리표시로 바꿀 수 있는지 |
| sec_official_event_intake.py · sec_scheduled_shadow.py | 연락처·접속 정보 모양 2줄씩 | 수집기의 접속 정보 줄(안전 검토 2-2) |
| web_close_evidence.py · test_only_scheduler_control_plane.py | 비밀 낱말 1~2줄 | 낱말만인지 |

## 아직 고르지 않은 것

- 시험 파일(tests/test_<이름>*.py): 위 명단 중 14개에 짝 시험이 있다. 시험 자료에 실제 계좌·체결을 본뜬 값이 있는지 한 장씩 본 뒤 더한다(안전 검토 2-1).
- 3층(개발·운영 문서): docs/claude 문서 176개에 사장 실명이 있어 실명 자리표시 처리 방식이 정해진 뒤 한 장씩 고른다.
- gemini_worker.py는 넣지 않는다(글 창구의 안전장치 코드).
- 4층 이상(전략 규칙·권한 경로): 시범 3건 통과 뒤 카드.

## 결론을 바꿀 조건

- 사람 확인에서 값(키·연락처)이 실제로 들어 있으면 그 파일은 영구 제외한다.
- 명단 파일이 병합으로 바뀌면 해시가 달라져 저절로 빠진다 → 명단을 다시 뽑아 승인받는다.
