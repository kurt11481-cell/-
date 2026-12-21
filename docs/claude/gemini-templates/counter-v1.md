# 지시 틀 — `counter` v1 (2026-12-21 KST)

- 쓰는 곳: 전용 계정 창구 큐 `docs/claude/_gemini-d2-queue/<id>.json`(규칙 `gemini-job-rules.md` 5절). 모델은 종류 표 고정(neon-high), 파일 없음(글만).
- 열리는 때: **2026-12-23 14:42:30 KST 뒤.** 그 전에 넣으면 KIND_NOT_YET로 거부되고 그 id는 다시 못 쓴다.
- 12/30까지는 결정 `gemini-visibility-1221` 안에서만 쓴다(그날 끝낸 B급 이상 개발·운영 문서, 결과 보기 전에 정한 규칙으로 고름, 하루 최대 3건, 큐 쓰기와 검수는 다른 턴 — G7). 이 틀은 그 규칙·건수를 바꾸지 않는다.
- `excerpt`는 Claude가 문서에서 **결론·근거·바뀔 조건·되돌리기 줄만** 발췌한다(task 포함 UTF-8 24KB 안).
- 넣기 전 검사(넓은 규칙, `gemini-job-rules.md` 2절 표 — 걸리면 그 id는 버려짐): `##` 제목 표시, 실행 계정 이름, `E:\`·`C:\Users\`·저장소 경로 조각, `.env`·`token=`·`api_key`·키 모양, `cmsg_`·`user_01`·`chan_`·`session_`, 낱말 `fc_ord`·`portfolio_state`·`decision_journal`·`LATEST_DECISION`·`broker`·`reconcile`·주문표·평단·보유·예수금·현금·대조, 숫자 8자리 이상·하이픈 묶음 숫자 합 8 이상(날짜 제외). 발췌에서 이 낱말은 다른 말로 바꿔 쓴다(예: 대조 → 맞춰 봄, 보유 → 들고 있는 것). 마크다운 제목은 `##` 대신 굵은 글씨로. 일감 id `d2-YYYYMMDD-NN` 꼴이 숫자 검사에 걸리는지는 확인 필요 — 발췌에 넣지 않는다.
- 사장 이름·스레드 이름·계좌·금액·관심 명단도 넣지 않는다(5절 '공개해도 되는 것만').
- id의 NN은 01~89(90~99는 시험용 거부).
- 대상 밖: 권한·K3·예약 지시문·사전 등록 고정·투자 판단 문서(분배 2판·계획 F11).
- 자리표시 `<…>`는 큐 파일을 쓰는 스레드가 채운다. `task` 글은 아래 그대로 쓰고 바꾸지 않는다(바꾸면 판 번호를 올린 새 틀).

## 큐 파일 꼴

```json
{"schema": "gemini-d2-queue-1",
 "id": "d2-<YYYYMMDD>-<NN>",
 "created_kst": "<YYYY-MM-DD HH:MM> KST",
 "kind": "counter",
 "task": "<아래 task 글>",
 "excerpt": "<Claude 발췌: 결론 · 근거 · 바뀔 조건 · 되돌리기>",
 "max_output_chars": 6000}
```

## task 글 (v1)

```
You are a second reviewer from a different model family. The excerpt below is a design or operations proposal written by another AI for an automated internal system. Find the strongest problems only. Give at most 3 objections. For each: (1) the exact sentence of the excerpt you object to, copied verbatim, (2) the problem in one or two sentences (wrong fact, missing step, hidden assumption, safety gap, or simpler alternative), (3) what evidence would settle it. Use only the excerpt; do not invent facts about the system. If you find no real problem, answer with exactly one line "NO_OBJECTION". Otherwise answer in Korean as a numbered list.
```

## 검수할 때

- 반영 뜻(사전 등록 34행 그대로): **반론 3개 중 1개 이상이 문서에 반영됐다.** `NO_OBJECTION`이나 모두 틀린 반대는 REJECT `LOW_VALUE`.
- 인용 (1)은 발췌와 맞추고, 반대 내용은 해당 원문 줄만 확인해 그만큼을 `reread_pct`에 적는다(분모 정의는 input-rules 4절 — 확인 필요). 30을 넘으면 참고 줄(사전 등록 68행)대로 `LOW_VALUE` 반려.
- 반려가 쌓이면 Neon 모델 전체(cross_check·diff_review 포함)가 멈춘다(5건 이상·30% 초과). 그래도 반대가 나오게 지시문을 고치지 않는다(바꾸면 새 판 틀).
- 검수 장부 `gemini-d2-review-log.jsonl`에 덧붙이기만(5절). 반영률은 모델별로 적고 합산하지 않는다(input-rules 80~84행). 결과를 읽은 턴에는 큐를 쓰지 않는다(G7).
