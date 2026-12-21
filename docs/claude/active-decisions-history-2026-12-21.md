---
id: active-decisions-history-2026-12-21
type: history
status: history
summary: "2026-12-21 주간 정리에서 줄이거나 고친 결정 색인 행의 원래 줄(바이트 그대로). 판단 근거가 아니라 경위 — 현행은 active-decisions.md"
---

# 결정 색인 보관본 (2026-12-21 주간 정리)

- 줄이기 전 active-decisions.md: 213928 B · sha256 90bcfd75d048ebaa0cbd7796443aba0a69659d252d976a9fb5c729db8d43a38f
- 줄인 뒤 active-decisions.md: 212629 B · sha256 b685a879b1c7c231f57cac0526bda083640ce443c03e99afb04b55f9db6ca10e
- 기준: decision-split-design-2026-12-10.md 4-2(M1·M2·M3) · 색인 쓰는 법 5·8·10
- 행 번호는 줄이기 전 파일 기준.

## 1. 꼬리표 붙이고 줄인 행 (M1c · M2 검사: CLAUDE.md·scheduled-prompts 현행 본문·README·docs/claude/*.json·tools 에서 id 0건)

### 69행

| **stalled-1101: 정리안 전부 적용** · 2026-11-01 17:21 | 비서 '멈춤 의심' 11건 관제판 정리(닫기 2, ic-rules-bundle 묶음, 조건 고침 7) | 관제판 기록만. **하지 않음**: 코드·정책·예약 작업·권한·주문 변경. ic-rules-bundle 착수는 사장 'ic-rules-bundle 진행', 개정은 H1·독립 검토·`예약 작업 변경 승인` | 개발 관제판 tasks, 비서 제안 멈춤 의심 | stalled-tasks-cleanup-2026-11-01.md |

### 129행

| **s7-hold-gap: 착수 승인(a+b)** · 2026-10-30 10:47 | 코어 HOLD(G1_S7_FAIL_CLOSED) 영구 원인 둘 수정 착수: (a) 상태 기록 사이 공백 세션에서 판 종목 종가 누락이면 EQUITY_GAP 대신 평가 건너뜀 (b) 이미 판 종목의 완료 고점 검토 기록은 미짝으로 세지 않음. 개발 큐 authority(Builder Opus → Judge Opus) | 병합은 사장 PowerShell -ApproveAuthority 별도. **하지 않음**: 종가 보충만 하기, 정책 숫자·현금 보류 구간·종가 누락 메우기 변경, 새 결과 키. 매도 대금 확인 대기는 다음 대조(10/31 06:15 KST 이후, 확인 필요)로 풀림 | S7 노출 검토, 코어 HOLD | s7-hold-gap-2026-10-30.md · s7-hold-gap-builder-prompt.md |

### 228행

| **cal-2027-start-1214: 2027 달력(K3) 오늘 밤 착수** · 2026-12-14 12:37:36 KST (결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX92WQYyXuqDoKtG6YuqdxYSs 선택지 A, 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH) | Nasdaq 2027 공식 공지 확인(12/14) 뒤 cal-2027 수동 경로 착수 승인. 23:30 문서 커밋 뒤 이 스레드가 worktree Builder → 별도 Judge | 당일 1회(날짜 넘기면 다시 카드). **하지 않음**: 병합·운영 manifest 활성화(각각 사장 터미널 한 줄) · 원문 확인 생략. **결과(12/15 고침)**: Judge PASS → 병합 a6e6c29(12/15 09:09) → 활성화 12/15 10:06 KST 운영 manifest c5ee680d→d765a184(달력 9ae0810f, 2026~2027, 신원 그대로) → 커밋 cfe3bea | cal-2027 · 1/1 자동 코어 · 관제판 cal-2027 | cal-2027-builder-prompt.md 7절 · cal-2027-sources-20261214.md |

## 2. 첫 칸 메시지 id·카드 질문 글만 뺀 행 (쓰는 법 5)

### 211행

| **plain-view-1202: 회사 판단을 사장 말로 번역하는 한 장 화면 '회사 시야'(B안) — 그림 위주 4판 모양으로 굳힘** · 2026-12-02 13:11:16 (cmsg_0137MRzn9nuDvvQmVxm6WeX9ELZhQe3K3qj6L8jxz96d5x) | 새 화면 1장(별도 주소, 그림 위주 4판 — 사장님 차례·지금 판단·관문 길·사는 조건·가진 것·다가오는 7일·회사 가동) + 회사 공용 말 사전 1개. 자동 판단 기록·통합 점검 기록을 옮기기만 함. 미리보기 https://claude.ai/artifact/DXNK5FnTdhy6LAeMH3DbTL | **하지 않음**: 새 판정·숫자·점수·주문·수량·가격, 권유 말, AI 재요약, 종목 순위, 화면에 금액·수량, 통합 점검·자동 판단 지시문·코드 변경·새 예약(1단계). 기존 화면은 그대로, **줄이기는 실제 화면을 2주 써 본 뒤 판정 때 따로 결정**(통합점검·현황판 합치기 안 함·운영 대시보드 4주 시험 그대로). 실시간 자료·예약 변경은 지침 4절대로 따로 승인 | 사장 화면, 통합점검, 자동 판단 알림 | reality-view-design-2026-12-02.md 11절 |

### 226행

| **breadth-h13-1208: 시장 폭 H1-3 — 0.3% 이내 차이 허용해 통과** · 2026-12-08 14:03:55 (cmsg_0137MRzn9nuDvvQmVxm6WeX9KkheWEGjMCMZxp3zJi8G6N) | 06:20 KST 시장 폭 값을 마감 확정치로 본다(미국 12/07 세션 비교: 비율 같음, 종목 수 최대 11개 차이) | **하지 않음**: 지금 도구·지시문 고치기(h13 '통과' 표시는 다음 판, 도구 변경 승인 따로) · 판정 자료로 쓰기(표시 전용 그대로) | 외부 정보 수집 시장 폭 줄 · 관제판 breadth-v08-1128 | Library info-monitoring/proposal-v08-2026-11-28.md 맨 끝 H1-3 결과 줄 |

### 227행

| **cal-2027-wait-1214: 2027 달력 — 지시문 준비해 두고 Nasdaq 공지 12/28까지 대기** · 2026-12-14 11:02:57 KST (결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9XX6sGnbeiswXDp5W5GRWJP 선택지 A, 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH) | 기한 12/15를 12/28로 미룸. 그동안 cal-2027 개발 지시문을 미리 쓰고 Nasdaq 2027 공식 공지가 나오면 바로 착수(권한 경로·Judge는 그대로). 12/28까지 공지 없으면 기본 처분 = 1/1부터 fail-closed 알림 | **하지 않음**: NYSE·Cboe만으로 달력 만들기(스키마 NASDAQ·VERIFIED 요건 완화) · 착수 승인 생략 | cal-2027 · 1/1 자동 코어 · 관제판 cal-2027 | cal-2027-holidays-source-2026-11-03.md 끝 '12/14 결정' 줄 |

### 229행

| **s7-calgap-1217: 새 매수 멈춤(2027 달력 교체 부작용) — 근본 고침 지시문 준비** · 2026-12-17 09:45:24 KST (결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9NTRL63VSxDe3hgbcFDow3P 선택지 0, 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH) | 12/16부터 코어 HOLD G1_S7_FAIL_CLOSED 원인 = 판 종목 MVLL·NBIS(·NTSK) 종가 기록이 옛 달력 해시(2421eeb7)에 묶임. 읽는 쪽이 해시만 다르면 저장 페이지로 다시 만들어 같을 때만 쓰는 수동 경로(K3) 지시문 준비 | 범위 = 지시문까지. **착수 승인 2026-12-17 09:55:13 KST**(카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9T4SgsPo1jgg3k5seEK28ar '오늘 착수', 같은 계정, 당일 1회) → 이 스레드가 Builder·별도 Judge. **하지 않음**: 병합(사장 터미널) · 종가 기록 파일 손으로 다시 쓰기 · 빠진 종가 채우기(D5 그대로) | S7 새 매수·추가 멈춤 · 관제판 s7-calgap-1217 · score_decision_journal 판 종목 채점 | s7-calendar-gap-2026-12-17.md 6절 · s7-calgap-builder-prompt.md |

### 232행

| **ic-c5c8-1204: 통합 점검 규칙 v3.12.24 — 판정 차이 반복 3유형 막기(C5 선 1세션째 고정·SOXL C8± 5세션·RG3/DS1)** · 2026-12-04 10:03:43 사장 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검`(cmsg_0137MRzn9nuDvvQmVxm6WeX9Hc7swKE17vQzbb2mKYybGt) → 10:09 비서실 교체 | 11/19~12/04 B7 설명 30건 중 반복 원인 3개(LLM이 C5 선을 매일 바꿔 읽음·SOXL C8 5세션 조건 누락·R-REC1 DS1 누락) — 규칙 문장으로 코어와 같게 읽게 함(임시 1단계) | 규칙 파일 102·109·112·118행 한 단락씩만. 로더는 경로·해시·판 표시만, build·finalize·fix1·writer 그대로. 일정·모델·폴더·권한 불변. 코어 decide 입력·주문 영향 없음(integrated_check_run은 compare에만). 되돌림 = pending-ic-c5c8-1204/integrated-check-daily-v3.12.23.txt(9993fa3f…) + 보관본 | 통합 점검 예약 trig_01YWzNq847nJfNgDUnnukBqP | ic-c5c8-1204-proposal-2026-12-04.md 적용 기록 · scheduled-prompts/README.md 132·133행 |

### 240행

| **sec-feed-1205: SEC 공시 수집 대상 = 관심 명단·보유를 실행 때마다 자동으로 따라가기** · 2026-12-06 08:26 사장 결정 카드 '공시 수집 대상을 앞으로 어떻게 관심 명단에 맞출까요?' → '자동으로 따라가기'(cmsg_0137MRzn9nuDvvQmVxm6WeX9VwGeCVFu5XCgHpoQRoGRpk) | SEC 섀도 수집기 대상 = MRVL·NBIS ∪ watchlist-registry members ∪ 보유(MVLL·SOXL·TQQQ·DRAM·QQQ 제외), 통합 점검 v3.12.24 80~83행 대조식과 같은 집합. 개발 큐 sec-feed-sync(docs/claude/sec-feed-sync-builder-prompt.md, 커밋 8ce0679), ic-corecalc5 병합 뒤 등록 | **하지 않음**: 통합 점검 지시문·Windows 작업·run_sec_scheduled_shadow.ps1 변경, 판정 규칙·접속 범위 변경. **바뀔 조건**: SEC에 없는 종목이 대상에 들어와 피드가 매일 PARTIAL이면 exclude_holdings 수정(개발 큐) | SEC 공시 수집(assets/sec-official-event-intake-rules-v0.1.json·sec_official_event_intake.py) | sec-feed-sync-builder-prompt.md·관제판 tasks/sec-feed-crwd-pltr |

### 245행

| **gemini-w2-hold-1206: 공시 색인(W2·E3)을 Gemini에 넘기는 일 — 보류, 외부 영상·긴 글·PDF 요약부터** · 2026-12-07 00:07:46 사장 결정 카드(cmsg_0137MRzn9nuDvvQmVxm6WeX95pkoE6B6FcCagGjfaD6gYS) | 쪽지 문구·사전 등록 보충 3 초안은 두고 고정·적용하지 않는다(계기: 종이 시험에서 NTSK v2 카드가 발표문 약 50%를 원문에서 다시 읽음·공시 3개 중 2개가 좁은 규칙 P3로 빠짐). 분배 2판 6절 순서에서 E3를 빼고 E1(외부 영상·긴 글·외부 PDF 요약)부터 | **하지 않음**: 쪽지 문구 적용·사전 등록 고정, 좁은 규칙 예외 워커 변경(10-Q 넓히기), gemini-alloc-1206 행 나머지 변경 없음 · 바뀔 조건: W1 실측 절감이 나오거나 발표문만으로 쓰는 카드가 늘면 다시 잼(초안 8-3절) | Gemini 분배 W2 · 관제판 gemini-sub-1202 | gemini-disclosure-index-draft-2026-12-06.md 8절 |

### 247행

| **iccheck-off-1207: LLM 기록 대조 검토자(iccheck) 시범 끄기 — 사전 등록 기준 '< 50%면 끈다'** · 2026-12-07 07:32:02 사장 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9QYTrdKxPdvVSyHruqnHYJ2 'A 끄기' | 남은 4거래일이 모두 맞아도 17/35 = 48.6%라 판정이 정해짐. llm-pilots-schedule.json iccheck enabled false → 12/7 23:30 문서 커밋 뒤 12/8부터 안 돎 | **하지 않음**: 다른 시범(news·pdfcmp·srccheck) 변경, 코드·지시문 변경. 다시 켜려면 입력을 고친 새 시범으로 따로 제안 | LLM 시범 실행기 일정(InvestmentV2-LLMPilots) iccheck 칸 | llm-iccheck-score.md 5절 |

### 248행

| **token-floor-1207: CLAUDE.md 노력 변경 문구는 다음 CLAUDE.md 개정 때 함께** · 2026-12-07 20:37:00 사장 결정 카드 'CLAUDE.md 노력 변경 문구 고치기를 언제 할까요?' → '다음 CLAUDE.md 개정 때 함께'(cmsg_0137MRzn9nuDvvQmVxm6WeX99iREqroA9BANFgG9xSVnVw) | CLAUDE.md 146~148행에 Fable 5.1+·Haiku 5.5 노력 변경 캐시 유지와 자동 대체 모델=전환 문안(token-floor-claudemd-2026-12-07.md 4절)을 다음 CLAUDE.md 개정 지시문에 넣는다. 넣기 직전 공식 문서 재확인 | **하지 않음: 개발 큐 등록(CLAUDE.md는 보호 경로)**. 바뀜: 2026-12-07 20:38:22 KST 사장 입력 "gemini 개발이 끝나면 개발큐에 올려도 되는가? 가능하다면 그때 개정해줘" → 진행 중인 개발 큐 작업이 끝난 뒤 수동 경로(Builder→별도 Judge, 병합은 사장)로 따로 고침. 지시문 token-floor-1207-builder-prompt.md·judge-prompt.md | 운영 | token-floor-claudemd-2026-12-07.md 4절 |

### 249행

| **orca-no-1208: Orca 도입 안 함 — 지금 Gemini 작업자(agy CLI + 거부 훅 + 낮은 무결성) 개발 유지** · 2026-12-08 10:07 사장 직접 입력 "지금 개발중인 방식 유지한다"(cmsg_0137MRzn9nuDvvQmVxm6WeX9DscK25xmDkCZhovPpQ4UvS) | 비교 결과 지금 방식이 'Gemini를 좁은 상자 안에서만 일하게 하는 장치'라 회사에 맞음, 'Antigravity 앱을 안 열고 Claude에서 맡기기'는 이미 지금 구조(agy CLI). 12/2 gemini-collab-review 24·36행 'Orca 도입 안 함'과 같은 결론 | **하지 않음**: Orca 설치·연결, 워커·규칙 변경 · 바뀔 조건: Orca가 우리 Low 실행기 같은 사용자 래퍼로 agy를 띄우는 것을 공식 지원하고 그 래퍼에서 상태 훅이 거부 훅을 덮지 않음이 확인될 때(비교 문서 4절) | Gemini 작업자(관제판 gemini-sub-1202) | /mnt/project-files/orca-review-1208/orca-vs-gemini-worker-2026-12-08.md 1·4·6절(저장소 사본 없음) |

### 272행

| **net-card-v2-1216: NET 관심 카드 v2 수락(8-K 12/14 $7.9B CPU 인프라 계약 반영, 판단 WATCH 그대로)** · 2026-12-16 16:28 사장 결정 카드 'NET 관심 카드 v2(12/16 계약 공시 반영)를 현행으로 삼을까요?' → 'v2 수락'(cmsg_0137MRzn9nuDvvQmVxm6WeX9TvrBeEck9vetg2J3ZFSais) | 계기 통합 점검 12/16 NE2 → card-review-auto. docs/claude/watch-card-NET-2026-12-16.md 현행(v1 superseded). card-evidence-registry NET: 카드·절 해시·SE1~SE3 as_of 2026-12-16·출처 줄 v2로. watchlist-registry NET card·cardStatus v2. 새 위험 ⑨~⑱·NE3 (가)강/(나)약 문구 | 매수 승인·상품 승인(K3) 아님. 매수 요건·kill ①~③·점수·M6 판정 변경 없음. NE3 추가분은 카드 재작성까지, 관심 철회는 kill ①~③ 때만 |
