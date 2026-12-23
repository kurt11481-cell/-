# 지시 틀 — 발상·큰 그림 `idea` v1 **초안** (gemini-ideas-1223, 2026-12-23 KST)

- 상태: **사장 카드 있음(2026-12-23 17:18:18 KST, '지금 3건, 개발·운영만'). 교차 검토 통과(설계 `gemini-ideas-2026-12-23.md` 10절). 설계 2절 규칙 안에서만 쓴다.** 한 번에 1건, 모두 3건, 마지막 넣기 2027-01-01 14:27:39 KST.
- 쓰는 곳: 전용 계정 창구 큐 `docs/claude/_gemini-d2-queue/<id>.json`(규칙 `gemini-job-rules.md` 5절). 발상 전용 종류는 아직 없어 큐의 `kind`는 `counter`(neon-high, 글만, 출력 8,000자까지)를 빌려 쓴다. 2번째 창 사전 등록의 `counter` 뜻(문서 반론)과 다르므로 **1회 예외 카드와 교차 검토 통과가 있을 때만**, 설계 2절의 건수·멈춤 안에서 쓴다.
- Gemini는 도구가 없다(인터넷·저장소·파일을 못 봄). `excerpt`에 적은 것만 안다.
- `excerpt`에 넣는 것: ① 풀 문제 한 줄 ② 목표 ③ 지킬 조건(안전 선 포함) ④ 지금 상태 ⑤ 이미 해 봤거나 닫힌 길과 이유 ⑥ 바라는 답의 크기. **Claude가 생각한 답은 적지 않는다**(따라가게 됨).
- 넣지 않는 것: 전략·카드·정책·시나리오·보유·주문·계좌 내용, 종목 이름·기호, 금액·목표 금액, 비중·노출·현금 비율, 관심 명단, 권한·안전 규칙·예약 지시문·사전 등록 글, Gemini 창구의 규칙·한도·판정, 사장 이름·스레드 이름. `gemini-job-rules.md` 5절의 비율·노출·종목 기호 허용은 발상에 쓰지 않는다. **이런 글은 기계가 막지 못한다** — 보내기 전마다 쪽지를 쓰지 않은 새 작업자 1명이 전문을 읽는다(설계 2절). 안전 선은 '주문 관련 자료와 계좌 식별 번호는 다루지 않음'처럼 풀어 쓴다 — '주문표'·'계좌번호'·저장소 경로·키 이름을 그대로 쓰면 거절되고 그 id는 다시 못 쓴다. 제목 표시 `##`와 긴 숫자도 걸린다 → 굵은 글씨, `YYYY-MM-DD`.
- task 글은 아래 그대로 쓴다(바꾸면 새 판).

## 큐 파일 꼴

```json
{"schema": "gemini-d2-queue-1",
 "id": "d2-<YYYYMMDD>-<NN>",
 "created_kst": "<YYYY-MM-DD HH:MM> KST",
 "kind": "counter",
 "task": "<아래 task 글 가 또는 나>",
 "excerpt": "<문제 쪽지>",
 "max_output_chars": 8000}
```

## task 글 (가) 아이디어 뽑기

```
You are the idea partner for the team described in the brief below. The brief states a problem, goals, hard limits, the current state and paths already closed. Propose 6 to 8 ideas that differ in approach, not variations of one idea; include at least one that removes or simplifies something and at least one that questions how the problem is framed. For each idea give: (1) a short name, (2) what changes, in two or three sentences, (3) why it could work here, pointing to a line of the brief, (4) the assumption that matters most and may be wrong, (5) the smallest test that would show it fails. Do not repeat a closed path unless you say what is new. Stay inside the hard limits. Use only the brief for facts about the team; mark anything you add from general knowledge as "general knowledge, not checked". Do not give investment advice. End with the two ideas you would try first and why. Answer in Korean as a numbered list, without heading marks.
```

## task 글 (나) 큰 그림 뼈대

```
You are drafting the big picture for the team described in the brief below. The brief states the goal, hard limits, the current state and paths already closed. First give 3 clearly different overall directions, two sentences each, with what each one gives up. Then pick one and sketch a plan: the end state in one paragraph, 3 to 6 stages in order (for each: purpose, what must be true before it starts, what shows it is finished, what would make you stop), the parts that depend on each other, and the 3 largest risks. Name what the brief does not tell you and would change the plan. Do not invent numbers or dates; write "to be set" where one is needed. Use only the brief for facts about the team; mark anything you add from general knowledge as "general knowledge, not checked". Do not give investment advice. Answer in Korean, without heading marks.
```

## 검수할 때

- 반영(ADOPT) 뜻: 아이디어나 단계 중 **1개 이상이 Claude 확인을 거쳐 사장 카드에 오르는 최종 설계 본문에 실렸다.** 후보 표에만 적은 것은 세지 않는다. 아니면 REJECT `LOW_VALUE`(닫힌 길 되풀이·조건 어김은 `OFF_TASK`).
- 검수 줄의 `kind`는 반드시 `counter`로 적는다. `idea`로 적으면 장부 전체가 무효(`REVIEW_LOG_INVALID`)가 되어 넣기가 모두 멈춘다.
- 검수는 끝난 뒤 72시간 안에 한다. 넘기면 뒤에 ADOPT를 적어도 반려로 본다(설계 2절).
- 장부 `recheck_source` 첫머리에 `idea-exception:`을 적고, 실린 문서와 자리를 적는다.
- `reread_pct`: 확인하려고 다시 연 쪽지 줄의 글자 ÷ 쪽지 전체 글자(정수 올림, 설계 2절). 30을 넘으면 `LOW_VALUE`.
- 결과 속 사실·숫자는 확인 전까지 가설이다. 결과를 읽은 턴에는 큐를 쓰지 않는다(G7).
