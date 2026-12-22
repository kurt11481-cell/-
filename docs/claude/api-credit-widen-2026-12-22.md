# API 크레딧 넓혀 쓰기 — 개발 큐 상한·Builder·Fable 조언 API판 (제안, 2026-12-22)

- 상태: 제안, 사장 결정 전. tools/ 변경이라 구현은 K3 수동 경로(수정안 → 당일 카드 → 실행 스레드). 이 스레드에서는 구현하지 않는다.
- 부딪히는 결정(active-decisions.md 검색 2026-12-22 01시 KST): **devq-api-on-1125**(184행, 하지 않음: Builder API 전환) · **api-credit-expand-1125**(182행, 조언 API판 P1은 실행기 간격 단축과 함께만) · **token-usage-1118 B**(309행, 닫힘: API 검토자 큐 — 다시 여는 조건 '사장 요청'. 2026-12-22 01:10 KST 사장 메시지 "fable작업도 api를 활용하는 프로세스도 검토해봐"로 충족).
- 일 등급: A(보호 경로 tools/·비용 통로). 근거 위치는 각 줄 끝 괄호.

## 0. 결론
1. **적극 활용하지 못하고 있다.** 12월 지급분 $100 중 약 $32.7만 썼다(개발 큐 Judge $31.19 · 시범 $1.55). 12/14 이후 API 사용은 0이다(개발 큐가 12/14 groom-up2 뒤로 돌지 않음). 남은 약 $67은 2026-12-29 20:05 KST에 소멸 예정(기억 token-boost-1206, 12/6 Console 화면 — 지금 잔액·만료는 Console 확인 필요).
2. **이유:** 크레딧은 Claude API·Agent SDK·Managed Agents·Playground에만 쓰이고 Claude Code에는 안 쓰인다(공식 문서, 2026-12-22 읽음). 회사 일의 대부분(사장실 스레드, fable-advisor, 개발 큐 Builder의 `claude -p`)이 Claude Code라 구독 한도에서 나간다. 크레딧에 연결된 것은 개발 큐 Judge와 시범 2개(news·srccheck)뿐이다.
3. **Fable도 API로 쓸 수 있다.** 모델 `claude-fable-5-2`, 100만 토큰당 입력 $8·출력 $40, 캐시 읽기 $0.20, Batch $4/$20, 30일 데이터 보관 조건(ZDR 조직이면 400 거절 — 우리 조직 설정은 첫 호출로 확인). Agent SDK로 부르면 크레딧 대상이다. 다만 **스레드 안의 Fable(fable-advisor, Fable 검수 스레드)은 그대로는 못 옮긴다.** 급하지 않은 fable-advisor 호출만 따로 떼어 회사PC가 API로 돌리게 할 수 있다(안 F1).
4. **권장(조언 뒤 고침):** ⓪ 먼저 개발 큐 API 월 상한 상수만 $60 → $90(새 통로 없음, 탐침 불필요 — Judge만으로도 11월 38회 $52.84, 12월 1~14일 56회 $96.20이라 바쁜 달엔 상한이 먼저 막힘) → ① 개발 큐 Builder도 크레딧이 남아 있을 때 API로(가장 큰 덩어리 — 12월 Builder 64회, 정가 환산 $294.76이 전부 구독). 둘 다 "크레딧 먼저, 떨어지면 구독으로 자동 복귀"라 돈이 새로 나가지 않는다.
5. **Fable은 ① 뒤로 미루기를 권한다.** 떼어낼 수 있는 Fable 일은 fable-advisor 호출 일부뿐이고, 크레딧 몫도 월 약 $20(주 약 $5)이라 효과가 작다. 기다림을 늘리지 않으려면 11/25 결정대로 회사PC 실행기 간격을 2~3분으로 줄이는 일과 묶어야 한다(안 F1).
6. 효과 한계: 크레딧이 월 $100이라 구독에서 덜어낼 수 있는 양도 정가 환산 월 약 $100(주 약 $23)이 최대다. 이것이 주간 한도의 몇 %인지는 확인 필요(rate_limit_info에 퍼센트 없음 — 사장 `/usage`로만 확인).

## 1. 현황 (회사PC 원문, 2026-12-22 01시 KST 읽음, HEAD 3048497)
| 곳 | 12월 사용 | 길 | 근거 |
|---|---|---|---|
| 개발 큐 Judge | 25회 $31.19(12/7~12/14, 1회 평균 $1.25) | API(Agent SDK) | workspace/outputs/dev-runs/_api-spend.jsonl actual 합 · log.txt ROUTE `api reason=ok` |
| 개발 큐 Judge(12/1~12/6) | 31회 $65.01 정가 환산 | 구독(키 없던 때 `no_key`) | dev-runs/*/judge-*.json total_cost_usd |
| 개발 큐 Builder | 64회 $294.76 정가 환산(중앙값 $3.70, 최대 $52.26, $12 넘은 것 3회) | **구독(`claude -p`)** | dev-runs/*/builder-*.json · devpipe.py pick_route `builder_stage1` |
| 시범 news(Haiku) | 20회 $0.35 | API | workspace/outputs/llm/usage.jsonl |
| 시범 srccheck(Sonnet) | 9회 $0.18 | API | 같은 파일 |
| 시범 iccheck | 4회 $1.01 → 12/07 끔 | API | 같은 파일 · active-decisions 249행 |
| 사장실 스레드·fable-advisor·Fable 검수 | 계산 안 함(fable-advisor 1회 정가 $1.30~1.75, 11/24 실측) | 구독(Claude Code) | 기억 token-usage-1118 |
- 월 상한: devpipe.py 120행 `DEVQ_API_MONTHLY_CAP_USD = 60`(KST 달력 달), 121행 바닥 $3, 122행 Judge 1회 $8. 켜기 파일 docs/claude/devq-api-route.json(HEAD) `judge_enabled: true`.
- 크레딧이 떨어지면 API 요청은 멈추고 구독으로 청구되지 않는다(공식 문서 'When credits run out'). devpipe는 401·403·429와 'credit'·'limit' 거절에서 그 달을 닫고 구독으로 돌아간다(123~124행).

## 2. 넓히는 안

### 안 S0 — 개발 큐 API 월 상한 $60 → $90 (먼저)
- devpipe.py 120행 상수 하나. tools/라 K3 수동 경로지만 새 키 경로·탐침이 없다. 개발 큐가 12/14 뒤 쉬고 있어 **돌릴 작업이 없으면 이번 달 남은 돈은 그대로 소멸한다.**

### 안 B1 — 개발 큐 Builder를 크레딧 안에서 API로
- 바꾸는 곳(tools/, K3): devpipe.py `pick_route`가 role builder에도 api를 고를 수 있게, sdk_agent.py에 builder 역할 추가(dev-run.ps1 357~358행 Builder 명령과 같은 모델·노력·`acceptEdits`·`--permission-prompts none`·턴 수·setting-sources), 켜기 파일에 `builder_enabled`(HEAD본만 읽음, 금액 없음).
- 고르는 규칙: 이번 달 남은 돈 ≥ Builder 1회 상한 + 바닥 $3일 때만 API. Judge가 먼저 쓴다(이미 연결된 길). 처음에는 dev-run 블록 max_turns가 작은 작업과 fix pass부터 API로 고른다.
- **예산으로 멈춘 Builder 처리(빠져 있던 것):** 지금 dev-run.ps1은 Builder가 끝나면 시간 초과만 보고 바로 check로 가고(540~541·566~572행), devpipe는 `error_max_budget_usd`를 다시 돌리지 않는다(1565행). 그대로 두면 예산에서 멈춘 반쪽 작업이 check·fix pass로 넘어간다. 수정안에 '예산 멈춤' 상태를 따로 두고, 같은 worktree를 구독으로 이어 돌리는 법(fix pass처럼 `--worktree` 없이)을 함께 만든다(11/25 devq-api-proposal 3절 2단계 조건과 같음). 12월 기준 $12를 넘은 3회는 이게 없으면 크레딧을 쓰고도 구독에서 처음부터 다시 돌아 손해다.
- 1회 상한: 임시 $12, 탐침과 첫 5회 실측 뒤 확정. API 키로 돌면 캐시가 기본 5분이라(구독 본 대화는 1시간) 시험 실행으로 오래 쉬는 턴에서 캐시가 끊겨 정가 환산보다 비쌀 수 있다 → 1시간 캐시 변수(ENABLE_PROMPT_CACHING_1H) 쓸지 수정안에서 정한다(차이 크기 확인 필요).
- 월 상한: S0의 $90(Judge+Builder 공용, 코드 상수).
- **키 새는 것 막기(Judge 때 Builder를 뺀 이유, 기억 devq-api-1125):** Builder는 셸을 쓰므로 CLI 환경의 `ANTHROPIC_API_KEY`가 Builder 셸로 넘어갈 수 있다. 막는 것 4겹: ① 시험 환경(test_env)은 이미 키 이름 3개를 뺌(devpipe.py 127행) ② CLI env에 `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1` — 셸·훅·MCP 하위 프로세스에서 자격 증명을 지움(공식 문서 code.claude.com/docs/en/env-vars, 2026-12-22 읽음) ③ 켜기 전 탐침 1건: Windows에서 Builder의 Bash·PowerShell 도구·unittest 자식 프로세스 환경을 **각각** 기록해 키 이름 셋 '없음' 확인(scrub 문서는 Bash·훅·stdio MCP만 적고 PowerShell 도구·Windows는 언급 없음 — Builder 도구에 PowerShell이 있음, dev-run.ps1 39행). PowerShell 쪽에서 보이면 API Builder 도구에서 PowerShell을 뺀다 ④ Builder 결과·로그와 worktree 변경분(Judge·병합 전)에 `sk-ant` 패턴이 보이면 그 run을 멈추고 그 달 Builder API를 닫고, 사장이 전용 키를 폐기·재발급한다.
- 한계(숨기지 않음): 4겹은 물려받은 환경만 막는다. Builder가 직접 쓴 시험 코드로 같은 Windows 계정의 사용자 변수 저장소를 읽는 길은 지금 구독 Builder에도 열려 있는 남은 한계다(devq-api-proposal 44행). 방어선은 전용 키·자동 충전 꺼짐.
- 주기 차이: 상한은 KST 달력 달, 크레딧은 결제 주기(지난 만료 12/02·12/29 → 29일 무렵, 확인 필요). 29~31일에 전달 상한 잔여와 새 달 상한이 한 결제 주기에 겹치면 크레딧이 일찍 떨어질 수 있고, 그러면 시범 news·srccheck도 주기 끝까지 멈춘다(돈은 안 나감). 수정안에서 상한을 결제 주기 시작일 기준으로 세는 것을 함께 정한다.

### 안 F1 — Fable 조언 API판 (B1 켠 뒤, 실행기 간격 단축과 묶어서만)
```
스레드: 지금 fable-advisor를 부르는 때 중 급하지 않은 것
   ↓  파일 도구로 요청 파일 1개(대상 문서 경로·질문)
회사PC 실행기(간격 10분 → 2~3분으로 줄임)
   ↓  Agent SDK · claude-fable-5-2 · effort high · 도구 Read·Grep·Glob만 · 1건 상한 $4
   ↓  결과 파일 + usage.jsonl 1행
스레드: 결과 반영("Fable 조언(API)" 표시) — 정한 시각까지 없으면 요청에 '취소'를 남기고 지금 방식(구독)으로 한 번
```
- 범위: **지금 부르는 fable-advisor 호출을 대신하는 것만.** 새 검토 단계를 더하면 한도를 덜기는커녕 일이 늘어난다. 급한 매도·줄이기 후속 답, 안전·권한 검토, 투자 판단 근거, 사전 등록 고정은 넣지 않는다.
- 조건: 11/25 결정(api-credit-expand-1125 '하지 않음')대로 실행기 간격 단축과 함께만 올린다. 늘어나는 기다림 약 3~8분(추정).
- 효과: 크레딧 몫 월 약 $20(fable-advisor 1회 정가 $1.30~1.75 → 월 12~15번분, 주 약 $5). 지난달 fable-advisor 호출 수는 확인 필요 — 착수 전에 센다.
- 읽기 제한: 실행기가 HEAD에서 허용 폴더(docs/claude·코드 폴더)만 꺼낸 worktree를 작업 폴더로 준다(.env·workspace/state·일지·원장이 아예 없음). 보유·수량이 든 문서는 넣지 않는다(Fable 30일 보관).
- 새 통로: 스레드가 쓴 요청 파일이 회사PC의 유료 호출을 일으킨다 → K3 검토 대상. 같은 요청 재처리 금지, '취소'·만료 시각이 있는 요청은 건너뜀(크레딧·구독 이중 지불 방지).
- 품질: 첫 2주 5건은 구독판과 나란히 돌려 '결론 바뀜' 수를 견준다.

### 크레딧 나누기(월 $100)
| 칸 | 상한 |
|---|---|
| 개발 큐 Judge+Builder | $90 |
| 시범 news·srccheck | $5 |
| 여유 | $5 |
- F1을 켜면 그 몫(약 $20)은 켤 때 실측으로 개발 큐에서 뗀다. 칸을 미리 고정하면 쓰지 않는 칸에 돈이 묶인다.
- 안전장치는 지금 그대로: 구매 크레딧·자동 충전 없음(12/6 Console, 켜기 카드에서 다시 확인) → 상한을 넘어도 구독·카드로 청구되지 않음.

## 3. 연결표 (지침 8절)
| 칸 | S0·B1 개발 큐 | F1 Fable 조언 API판 |
|---|---|---|
| 자료 | 개발 큐 _queue(연결) | 요청 파일(끊김 — ② 구현 지시문에서 형식 정함) |
| 읽는 점검 | pick_route(연결, role 넓히기 필요) | 실행기 조언 칸(끊김 — 개발 큐 작업 + K3 + 켜기 카드 + 간격 단축) |
| 바뀌는 행동 | Builder가 크레딧으로 돎(끊김 — 켜기 카드) | fable-advisor 스킬 '부르는 법'에 "급하지 않으면 API판 먼저" 한 줄(끊김 — 스킬 저장·지침 개정 카드) |
| 끊김 알림 | 그 달 닫힘 파일·ROUTE 줄 → 구독 자동 복귀(연결) · 사장에게 보이는 줄 없음(끊김 — 결과 모음에 'API 크레딧 이번 달 $X/$100' 한 줄은 예약 변경 절차로 따로) | 정한 시각 무결과·상한 도달·거부 경로 → '취소' 남기고 구독판으로 넘어가며 한 줄(끊김 — 스킬 개정에 포함) |

## 4. 순서
1. 방향 선택(이 문서 카드).
2. S0 + B1: ② 구현 Opus · high 스레드 — 수정안·Builder 지시문(S0 상수, B1 경로, 예산 멈춤 상태, 탐침 작업) → 당일 K3 카드 → 실행 스레드(Builder → 별도 Judge → 사장 PowerShell 병합) → S0는 병합으로 바로, B1은 탐침 1건 통과 뒤 켜기 카드. 서두르지 않는다.
3. F1: B1 2주 실측 뒤, 실행기 간격 단축과 묶어 따로 카드.
- 이번 달 남은 약 $67: 개발 큐가 12/14 뒤 쉬고 있어 돌릴 작업이 없으면 대부분 소멸한다. 코드 없이 쓸 길은 없다(시범 iccheck는 사전 등록 기준 미달로 꺼져 다시 켤 대상 아님).

## 5. 바뀔 조건
- 탐침에서 키가 Builder 셸에 보이면 B1을 멈추고 F1만 한다.
- B1 첫 5회 1회 값이 구독 정가 환산보다 뚜렷이 비싸면(캐시 끊김) 1회 상한·고르는 작업을 다시 본다.
- F1 1건이 $4를 자주 넘거나, 구독판보다 결론을 자주 놓치거나, 기다림이 일을 막으면 상한·범위를 다시 본다.
- Anthropic이 Claude Code를 크레딧 대상에 넣으면 이 안 대신 설정만 바꾸는 안으로 다시 본다.

## 6. 하지 않음
- 사장실 스레드 전체, 급한 조언, 안전 검토, 투자 판단 근거를 API로 옮기기.
- 구매 크레딧·자동 충전 켜기(돈이 새로 나감).
- 클라우드 환경에 API 키 넣기(키가 회사PC 밖으로 나감).

검토 기록: [등급 A] 조언(Fable) 8건 — 결론 바뀜 4(S0 먼저·예산 멈춤 처리·F1 범위와 간격 단축 조건·나누기 숫자) · 정정 4(탐침 범위 PowerShell, 4겹 한계와 키 폐기, F1 읽기 제한·취소, API 캐시 5분) · 미반영 0 (작업자 152,460 토큰, 약 5분 48초).

출처: platform.claude.com/docs/en/about-claude/api-credits-for-subscribers(2026-12-22 읽음) · code.claude.com/docs/en/env-vars `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB`(2026-12-22 읽음) · claude-api 스킬 모델표(2026-11-03 캐시)·models.md 78행(Fable 5.2 Batch $4/$20) · tools/dev_pipeline/devpipe.py 110~127·1511~1534행 · tools/dev_pipeline/sdk_agent.py 1~48·134~150행 · tools/dev-run.ps1 349~358·411~413행 · active-decisions.md 182·184·249·309행 · docs/claude/api-credit-expand-design-2026-11-25.md.

## 7. 사장 결정 (2026-12-22 01:31:48 KST, 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9RxH2jvhVZWWmHwtCQYaPZS 선택지 B "Fable 조언 API판도 함께", 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH)
- 고른 것: S0(개발 큐 API 월 상한 올림) + B1(Builder API) + F1(Fable 조언 API판, 실행기 간격 2~3분 단축과 묶음)을 함께 설계한다. K3 두 건(① S0·B1 ② F1·간격 단축).
- 다음: ② 구현 Opus · high 스레드가 수정안·Builder 지시문을 만들고 → 당일 K3 카드 → 실행 스레드(Builder → 별도 Judge → 사장 PowerShell 병합) → 탐침 → 켜기 카드. 두 건은 개발 큐 순서 규칙(devq-order-1208)대로 하나씩 병합한다.
- 이 결정이 아닌 것: 구현·병합·켜기 승인(각자 카드), 상한 숫자 확정(수정안 카드에서), 구매 크레딧·자동 충전.
- 4절 순서 중 'F1은 B1 2주 실측 뒤'는 이 결정으로 '함께 설계'로 바뀐다. 켜기 순서(B1 탐침 통과 → F1 켜기)는 수정안에서 정한다.
