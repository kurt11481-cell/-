---
id: code-review-2026-12-06
type: review
status: current
as_of: 2026-12-07
summary: "3차 전체 코드 리뷰. 11/13 2차(e629c22) 뒤 바뀐 코드 커밋 42개(7936949 11/13 ~ 1fa3d9d 12/06)와 남은 열린 발견 재확인. 새 발견 3건(중 1·하 2) + 기존 M-2 악화 1건. 돈·주문 경로의 새 기능(policy-a 3배 상한, PANW·PLTR·CRWD 등록, 사장실 대조·일지 확인, recon-dayfill)에서는 결함을 찾지 못함."
consumers: "사장실(착수 결정 카드) · 개발 큐 지시문 작성 스레드 · 다음 코드 리뷰(5절 '읽지 않은 범위'부터)"
authority: "order_authority=false · quantity_authority=none · 읽기 전용 리뷰. 코드·정책·상태·예약 변경 없음. 고치는 법은 개발 큐 후보로만 적음"
source_decision: "사장 2026-12-07 00:14 KST 사장실 스레드 직접 입력 '전체 회사 시스템 코드 리뷰 진행'"
---

# 전체 코드 리뷰 3차 (2026-12-06~07)

- 저장소 코덱스저장소, 브랜치 codex/master-recovery-expansion, 읽은 시점 HEAD 32363e7(2026-12-07 00:15 KST 무렵).
- 비교 기준점 e629c22(2차 리뷰 HEAD). 코드 커밋 = docs/claude·workspace 밖을 바꾼 커밋 42개(병합 제외), 시험 제외 약 1만 행 + gemini_worker.py 5,831행.
- 계좌 금액·수량은 적지 않는다.

## 0. 결론

- **돈·주문 경로에 새 결함 없음.** policy-a(3배 합계 0.10 상한·채우기 기본 '카드 ADD만'), PANW·PLTR·CRWD 매수 상품 등록, 사장실 스레드의 대조·일지 확인 방식, 주간거래 체결 인정(recon-dayfill), 실행기 tzdata 점검을 원문으로 읽었다. 서로 맞고 실패하면 닫히는 쪽이다(2절).
- **새로 고칠 것 1건(중).** N-1: 자동 코어의 종목당 30분봉 수집 시간 제한(60분)이 예약 작업 제한(60분)과 같다. 한 종목이 키움 쪽에서 멈추면 코어가 FAIL 기록을 남기기 전에 Windows가 작업을 끊을 수 있고, 그날은 매도표·노출 판정이 이유도 안 남은 채 빠진다.
- **하 2건.** N-2 사장 대시보드 추출기가 "1,250,000원을"처럼 금액 뒤에 조사가 붙으면 가리지 못한다. N-3 주문 차단 훅 파일(.claude/hooks/)은 저장소 권한 규칙에 보호 줄이 없다(Claude Code 기본 모드가 따로 묻기는 함).
- **기존 M-2 악화.** LLM 기록 대조 검토자(iccheck)는 11/18 채점(6거래일, 맞음 14%)에서 멈춘 채 매일 돌고 있다. 사전 등록한 10거래일 판정('50% 미만이면 끔')이 3주째 안 났다. 11/19 뒤 비용 약 3.1달러(usage.jsonl 추정값).
- **이번 리뷰에서 바뀌는 것은 없다.** 고치는 법은 4절의 개발 큐 후보다.

## 1. 새 발견 (심각한 순서)

### N-1 (중) 종목당 수집 시간 제한이 예약 작업 제한과 같아, 한 종목이 멈추면 FAIL 기록 없이 끝날 수 있다
- 코드:
  - `auto_core.py` 218~228행 `collect_bars(..., timeout=3600)`(219행). 코어 반복(539~555행)은 기본값 3600초로 부른다(스윙 단계만 600초, 75·473행).
  - `collect_30m.ps1` 49행 `cmd /c kiwoomcli …`에는 자체 시간 제한이 없다(72행 전체 확인).
  - `register_auto_core_task.ps1` 25행 InvestmentV2-AutoCore(화~토 06:15) `LimitMinutes = 60`, 90행 `-ExecutionTimeLimit`.
- 그래서: 한 종목이 키움 쪽에서 응답 없이 멈추면, 앞 종목 수집 시간 때문에 Windows 작업 제한(60분)이 Python 제한(60분)보다 먼저 걸린다. Python의 시간 초과 처리(→ 566행 FAIL 기록)가 돌 틈이 없어 **result.json·LATEST.json이 그날 아예 없을 수 있다**(auto_core.py 주석 "the scheduled run must always leave a FAIL record"가 지켜지지 않는 경로). 작업 종료 때 자식 Python까지 끝나는지는 **확인 필요**.
- 영향: 그날 07:45 decide가 T1 없음으로 HOLD → 보유 종목 매도표·노출 E·줄이기 판정 없음(2차 H-1과 같은 결과). 다만 원인이 이름 있는 FAIL로 남지 않아 알아차리기 더 어렵다.
- 실제 사례: 찾지 못함(auto-core 결과의 시간 초과 흔적을 전수 확인하지 않음 — **확인 필요**).
- 함께 적어 둘 설계 선택(결함 아님): 관심 전용 종목의 시간 초과·브리지 예외·종가 기록 파일 손상(199행 `json.loads`)은 격리하지 않고 run 전체 FAIL로 둔다. bar-isolate 지시문(`bar-isolate-builder-prompt.md` 33·115행)이 일부러 그렇게 정했고 `test_auto_core_bar_isolate.py` 145~155행이 지킨다. 시간 제한을 고치면서 이 선택을 다시 볼지는 사장 결정 몫(4절 #1).
- 바뀔 조건: Task Scheduler가 자식 Python을 남겨 두고 그 Python이 결국 FAIL 기록을 쓴다면 '기록 없음'은 '늦은 FAIL'로 줄어든다.

### N-2 (하, 개인정보) 사장 대시보드 추출기가 '금액+원+조사'를 가리지 못함
- 코드: `ceo_view_extract.py` 21~48행. MONEY 두 번째 식은 '원' 뒤에 한글이 오면 맞지 않고(`(?![가-힣])`), BIGNUM은 뒤에 '원'이 오는 숫자를 일부러 건너뛴다. 둘 다 빠져나간다.
- 확인: 같은 정규식을 클라우드에 옮겨 시험 — "출금 1,250,000원을 확인"이 그대로 남음. "300만원이"·"$5,400"·"잔액은 5,400"은 가려짐.
- 영향: 관제판 작업 글에 그런 문장이 있으면 사장 전용 대시보드(비공개)에 금액이 나온다. 회사 규칙 '문서에 금액 안 씀'의 마지막 그물이 뚫린 것. 지금 대시보드 자료에 실제로 새어 나간 금액이 있는지는 **확인 필요**.
- 고칠 때 주의: `test_ceo_view_extract.py` 37~42·278~285행이 정규식을 시범 명세(`ceo-view-builder-prompt.md` 95행)에 고정해 두었으므로 명세와 시험을 함께 바꿔야 한다.

### N-3 (하, 안전 장치 보호) 주문 차단 훅 파일이 저장소 권한 규칙으로는 보호되지 않음
- `.claude/settings.json` deny는 settings.json·settings.local.json 편집만 막는다. `.claude/hooks/**`(PreToolUse 주문 차단 `kiwoom_order_block.py`)는 deny·ask 어디에도 없고, 훅 스스로도 파일 쓰기 도구는 보지 않는다. authority-paths.txt에도 없다(devpipe.py 133행은 파이프라인 Builder만 막음).
- 다만 Claude Code는 `.claude/` 폴더 쓰기를 기본·acceptEdits 모드에서 따로 묻는다(공식 문서 permission-modes 'Protected paths'). 묻지 않고 지나가는 것은 bypassPermissions, '이 세션 전체 허용'을 고른 뒤, auto 모드 판정이 허용한 경우다.
- 키움 주문 도구 자체는 deny 목록(kiwoom_order_submit·preview·kiwoom_commands)이 따로 막으므로 한 겹이 남는다. 11/01 P-3(파일을 쓴 뒤 실행하는 경로)과 다른 구멍이다.

### M-2 악화 (중으로 올림) iccheck 판정이 3주째 안 남
- `docs/claude/llm-iccheck-score.md` 마지막 커밋 d8fd070(11/18): 6거래일, 맞음 14%, "이대로면 '끈다(<50%)' 쪽".
- 그 뒤 runner 기록: 11/19~12/05 OK 14회(채점 없음), NO_RECORD 4회, TOO_LARGE 1회(12/02). 일정 원본 `docs/claude/llm-pilots-schedule.json` iccheck.enabled true(edb80cd 11/26). 채점 기록 78행상 남은 날은 11/19~11/24였으니 판정은 11/24 무렵부터 밀렸다. 11/19 뒤 문서에서 판정 기록을 찾지 못함.
- 기본 처리 규칙(CLAUDE.md Default disposition)상 기준 미달이면 정한 쪽으로 닫아야 하는데 닫는 사람이 없다. 돈은 작지만 '결론 없는 반복'이다.

## 2. 읽고 결함을 찾지 못한 것 (돈·주문·안전)

| 범위 | 커밋 | 본 것 |
|---|---|---|
| policy-a 3배 합계 상한·채우기 기본 | 26d5a79 | portfolio_exposure.py add_supplement_instrument·leveraged_cap_config·projected_increase_reasons, decide 1104~1120(매수 목표는 S7 제안 평가를 거쳐 상한이 걸림), alert_policy.json 키 |
| 매수 상품 등록 PLTR·CRWD·PANW | 3815698·2a7bd9d | auto_core_tickets.py APPROVED_BUY ↔ alert_policy card_stock_core ↔ nominal_multipliers 셋이 맞음 |
| QQQ 주차용 ETF | 7936949 | PARKING_ETFS는 카드 없음 알림만 빼고 매수 길 밖(decide alert_candidates) |
| 관심 종목 격리 | b8f0104·129eb9e | isolatable_symbols(보유·기준지수·노출 검토 종목 제외, 읽기 실패면 격리 끔), decide t1_isolated 검증 |
| 스윙 종가 수집 | af40710 | 결과·LATEST 쓴 뒤에만, OK·HOLD 날만, 실패는 swing-bars.json에만 |
| 사장실 대조·일지 확인 | 693719b | validation_common: 코드는 넷째 칸(원문)에서만 찾음, 카드 탭은 대조 불가. 메시지가 진짜인지는 형식만 봄(설계상 한계, K3 때 받아들임) |
| 주간거래 체결 인정 | 7eb9b2b | auto_core_reconcile parse_fills 창 D-1 20:00~D 20:00 ET, DAY_SESSION 표시 |
| 실행기 tzdata 점검 | 92c8546 | run_auto_core.ps1 사전 점검, 실패 시 exit 4 |
| 개발 큐 Judge API 길 | aa4b547 | dev-run.ps1 키를 자식 하나에만, devpipe pick-route(HEAD 설정만, 월 60달러, SDK 없으면 구독) |
| Gemini 워커 | 5acd0d5~1fa3d9d | **꺼져 있음**: 스위치 파일이 HEAD에 없음, 큐 폴더 없음. 입력 검사(precheck_text·공개 파일)만 읽음 |

## 3. 앞선 열린 발견 재확인

| id | 지금 | 근거 |
|---|---|---|
| M-2 | 열림·악화 | 1절 |
| L-1 commit-docs 글자 비교 | 열림 | commit-docs.ps1 마지막 변경 06e559c(11/04) |
| L-2 수집 10일 제한 관측일 기준 | 열림 | collect.py 1209행 `fired[0]`(관측일) 기준 그대로(sha256 d24aab48…, 11/28 수정본) |
| L-3 비교기 묶음 id | 열림 | auto_core_compare.py 마지막 변경 da5d85e(10/13) |
| C-3 거래소 모르면 NASDAQ | 열림 | auto_core_decide.py 669행 |
| P-2 safety-ci | 열림 | safety-ci.yml 마지막 변경 08/13 |
| P-3·P-4 | 열림(K3 안건) | .claude/hooks 변경 없음(9c32545 10/25) |
| C-4·R-1·R-2 | 이번에 다시 보지 않음 | — |

## 4. 개발 큐 후보 (착수는 사장 결정 뒤)

| # | 고칠 것 | 경로·변경 등급 | 바뀌지 않는 것 |
|---|---|---|---|
| 1 | N-1: 코어 반복의 종목당 수집 제한을 작업 제한 안에서 FAIL 기록을 남길 만큼 짧게(숫자는 지시문에서 지금 수집 소요 시간 근거와 함께). 시간 초과는 이름 있는 FAIL(BAR_COLLECTION_TIMEOUT:<종목>)로 남김. 선택 사항: 관심 전용 종목의 시간 초과는 격리(bar-isolate의 설계 선택을 바꾸는 것이라 따로 묻음). 시험: 시간 초과 → FAIL 기록 남음, 보유 종목 시간 초과 FAIL 유지 | 개발 큐. auto_core.py는 권한 경로라 `-ApproveAuthority` 병합(선례 bar-isolate) | 매수 문턱·한도·권한·주문 방식·실행 시각 |
| 2 | N-2: MONEY 식의 '원 뒤 한글 금지'를 조사 허용으로 바꾸거나 BIGNUM 제외 목록에서 '원' 삭제. 시범 명세(ceo-view-builder-prompt.md 95행)와 고정 시험도 함께. 시험 문장 10개 이상 | 개발 큐 일반 | 대시보드 칸·디자인 |
| 3 | N-3: settings.json deny에 `Edit(/.claude/hooks/**)` 1줄. 급하지 않음(.claude 쓰기는 기본 모드에서 이미 물음) — 다른 settings 변경 때 묶음 | 설정 변경 — Claude Code는 못 고침. Cowork(사장 승인) 또는 사장 직접 | 다른 권한 |
| 4 | M-2: iccheck 판정 마무리(사전 등록대로 끔/연장 중 하나 기록) | 코드 아님. LLM 시범 담당 스레드 + 예약 변경 승인 경로(llm-pilots-schedule) | 다른 시범 |
| — | L-1·L-3·P-2: 2차 때처럼 기록만 | — | — |

## 5. 읽은 범위 · 읽지 않은 범위
- 읽음: auto_core.py·auto_core_decide.py·auto_core_tickets.py·portfolio_exposure.py·alert_policy.json·reconcile_broker_state.py·apply_user_confirmed_broker_snapshot.py·portfolio_review_journal.py·validation_common.py·auto_core_reconcile.py·run_auto_core.ps1·event_calendar.py 변경 전부, register_auto_core_task.ps1 제한 줄, .claude/settings.json 전체, dev-run.ps1·devpipe.py 변경(주석 뺀 줄), sdk_agent.py 머리, gemini_worker.py 머리·입력 검사, ic_core_values.py 머리, ceo_view_extract.py 가리기 부분, sec_scheduled_shadow.py 변경. 실제 산출: llm/runner 11/18~12/07, usage.jsonl.
- 읽지 않음(다음 몫): gemini_worker.py 나머지(약 5,500행 — 켜기 전 독립 보안 리뷰 1회 권장), llm_pilot_news·srccheck·pdfcmp 본문, sec_official_event_intake.py 본문, worktree_base_warn.py, devpipe.py 그 밖, 시험 파일, 예측 모형 fm1~fm3, strategy1101·s44 리플레이, llm_pilot_common.py, 통합 점검 지시문 본문.

## 6. 재검토 기록
- 독립 재검토 1회(일반 하위 에이전트, 읽기 전용, 회사PC 원문 대조). 반영 6건:
  - N-1 행 번호 정정(218~228), 일정 '매일' → 화~토, collect_30m.ps1 자체 제한 없음 확인 추가.
  - N-1 '시간 초과를 격리하지 않음'은 bar-isolate의 의도된 선택(지시문 33·115행, 시험 145~155행)으로 정정 → 결함은 '제한이 같아 FAIL 기록이 안 남을 수 있음'으로 좁힘. 종가 기록 파일 손상 경로(199행) 추가.
  - N-2 고칠 때 시범 명세·고정 시험도 바꿔야 함을 추가.
  - N-3 '묻지 않고 고칠 수 있음' → 틀림. Claude Code가 `.claude/` 쓰기를 기본 모드에서 따로 묻는다. 묻지 않는 모드만 남는 구멍으로 좁히고 급하지 않음으로 낮춤.
  - M-2 일정 원본 파일·판정 밀린 시점(11/24) 추가, NO_RECORD 횟수 정정(5 → 4).
  - 3절 L-1·L-3·P-2 마지막 변경 커밋 일치 확인.
- 재검토 뒤 바뀐 결론: N-1 범위(좁힘), N-3 정도(더 낮춤). 바뀐 부분은 이 스레드가 원문(auto_core.py 219·549·566행, register_auto_core_task.ps1 25·90행)으로 다시 확인함.
- 지시문 조언(2026-12-07, core-timeout·ceo-mask 두 지시문): 조언(Fable) 8건 — 결론 바뀜 1 · 정정 7 · 미반영 0 (158,844 tokens, 264s). 결론 바뀜 = ceo-mask 고치는 방법을 '원+조사'에서 '모든 단위(만원·억원·억·원·달러·USD·KRW)+조사'로 넓힘("50만원을"·"3억을"이 지금 안 가려짐을 이 스레드가 같은 식으로 확인). 정정 = core-timeout 연결표 2행 삭제, 시험 6 'bars 키 없음', 지운 실패 재시도, mtime 2초 여유, 행 번호(562~565·86행), proc.kill() 대비, 금지 글자 추가.
- N-3 지시문 조언(2026-12-07, hooksguard-1207 Builder·Judge): 조언(Fable) 8건 — 결론 바뀜 2 · 정정 6 · 미반영 0 (125,229 tokens, 128s). 결론 바뀜 = 순서를 'N-3 먼저'에서 '두 dev-run 병합 뒤'로 문서 통일, 시작 조건에 '병합 대기 dev-run 없음'. 정정 = worktree 남은 위험 1줄, 라이브 deny 읽는 시험 3개 추가 실행, BLOCKED 파일, Judge 해시 줄 형식, 설계 경로에서 리뷰 문서 뺀 이유, id 이름 바꿈(hookdeny → hooksguard, Gemini 결정과 혼동 방지).
- ceo-mask 다시 돌림(2026-12-07 11:0x KST): 10:48 BLOCKED — Judge 1차가 보고 미완(시험·diff stat 미실행, sha256 없음)으로 FAIL, 2차에서 Builder가 sha256만 못 잼(해시 명령 자동 거부). 코드는 Judge G1에서 맞음. 새 id ceo-mask2 지시문은 sha256 요구를 빼고 '시험·diff stat 직접 실행해 출력 그대로'를 미리 적음. 조언 생략(기계적 교체 2줄 — 옛 판과 diff 대조함).

검토 완결: 원문 확인 14/16 · 내장 재검토 1회(반영 6건) · 미해결 2(N-1 작업 종료 때 자식 Python 처리, N-2 실제 새어 나간 금액 — 확인 필요) · 자료 시점 2026-12-07 00:40 KST · 바뀔 조건 각 발견의 '바뀔 조건' 줄

## 7. 사장 결정 기록
- 2026-12-07 00:30:30 KST, 사장 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX954TPZG1g3WRMxew26BJ7rY("코드 리뷰에서 나온 고칠 것을 어디까지 착수할까요?"), 고른 항목 'N-1 + N-2 착수'(option A), 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH(프로젝트 소유자), 사장실 회사PC 스레드 '회사 시스템 전체 코드 리뷰'.
- 2026-12-07 00:32:02 KST 같은 스레드 사장 직접 입력(cmsg_0137MRzn9nuDvvQmVxm6WeX9BLeqYCMjcMofabJhd6VGUB) "N-3, M-2 악화도 해결해라" → N-3·M-2도 이 스레드가 맡음.
- 범위: 4절 #1 core-timeout(개발 큐, 권한 경로 → 병합은 사장 `-ApproveAuthority` PowerShell 한 줄), #2 ceo-mask(개발 큐 일반 → 병합은 사장 PowerShell 한 줄, 승인 장소 표 3행), #3 N-3(.claude 설정 — 처음엔 사장 한 줄 입력으로 잡았으나, 라이브 settings를 고정하는 시험 3개(test_dev_pipeline.py 1883행·test_kiwoom_order_block_hook.py 344행·test_room_pc_link_settings.py 108행)가 깨져 선례 수동 경로로 바꿈 — 지시문 docs/claude/hooksguard-1207-builder-prompt.md·judge-prompt.md, 방식은 사장 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9YF86u2UaUncE5H39DfYWY9 답 대기), #4 M-2(iccheck 판정 — 별도 카드).
- 순서(2026-12-07 01:00 KST 정정): 진행 중인 gemini-hk2b2b2 병합 뒤 → core-timeout 큐 → 병합 → ceo-mask 큐 → 병합 → N-3 수동 경로(hooksguard-1207, 병합 대기 dev-run이 없을 때 Builder 시작). docs/claude 밖 커밋이 run 사이에 끼면 devpipe merge_mode가 STOP_BASE_MOVED를 낸다(devpipe.py 2311~2316행).
- 이 카드는 병합 승인이 아니다. 병합은 각자 사장 PowerShell 한 줄.
- 2026-12-07 07:32:02 KST, 사장 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9QYTrdKxPdvVSyHruqnHYJ2("LLM 기록 대조 검토자(iccheck) 시범을 사전 등록 기준대로 끌까요?"), 고른 항목 'A 끄기', 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH → M-2 닫음: llm-iccheck-score.md 5절 판정, llm-pilots-schedule.json iccheck enabled false(12/7 23:30 문서 커밋 뒤 12/8부터 안 돎).
- 2026-12-07 07:32:08 KST, 사장 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9YF86u2UaUncE5H39DfYWY9("훅 보호 한 줄(N-3)을 선례 수동 경로로 지금 고칠까요?"), 고른 항목 'A 수동 경로로 고치기', 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH → N-3은 hooksguard-1207 수동 경로(Builder `claude --worktree hooksguard-1207` → 읽기 전용 Judge → 병합 사장 PowerShell). 시작은 core-timeout·ceo-mask가 끝나 병합 대기 dev-run이 없을 때.
- 결과(2026-12-07): N-1 core-timeout 병합 43d3d1a(09:36 KST, Judge 1차 G9 FAIL → 2차 PASS, 새 시험 21) → 12/8 06:15 자동 코어부터 적용. N-2 ceo-mask BLOCKED(보고 sha256 해시 명령 자동 거부) → ceo-mask2 병합 7cfa65d(12:3x KST, Judge 1회 PASS). Library 추출기 사본 교체(sha256 7f6ecdff…, 앞 판 ceo_view_extract.pre-ceo-mask2-0e81c0f2.py 보관), ceo-view-refresh.md 21행 고침 — 이 스레드가 바꿈(연결표 2행 끊김 닫힘). N-3 hooksguard-1207 병합 d66ac0b(13:28 KST, Builder·Judge 사장 세션, Judge PASS). 되돌리기: `git -C 'E:\사업\##금동한\코덱스저장소' revert --no-edit d66ac0be5c9e6b8f85c4fafc4ba431c8e8c714de`. M-2 iccheck 끔(aa11b04).
- N-3 남은 위험(Builder·Judge 보고서): 막는 것은 Claude 내장 파일 쓰기 도구뿐 — Bash가 실행한 스크립트, MCP 쓰기 도구(Desktop Commander write_file 등), worktree 세션의 절대 경로 쓰기는 막지 않는다. 실제 동작은 재지 못함(Judge의 묻지 않는 모드 자식 세션을 auto 모드 분류기가 거부) — 공식 문서 근거만, 확인 필요. 매칭이 안 되더라도 권한이 넓어지지는 않는다.
- Judge가 본 기존 실패: test_auto_core_decide 카드 등록부(trim_target_weight)·test_repository_switch_is_off — 기준선부터 있던 것, 이번 변경과 무관(원인 확인 필요).
- 관제판: api-pilots-1106 next ③을 'iccheck 판정 끝 — 12/7 끔'으로 고침(v13). 세 개발 작업은 관제판에 없던 일이라 넣지 않음. 회사 운영 대시보드는 코디네이터의 다음 첫 답 전 다시 뽑기에서 반영.
- Gemini 스레드에 '세 건 끝, 다음 코드 실행 올려도 됨'을 알림(13:3x KST).
