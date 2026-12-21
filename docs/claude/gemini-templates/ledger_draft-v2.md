# 지시 틀 — `ledger_draft` v2 (2026-12-21 KST)

- v1(`ledger_draft-v1.md`, sha256 4954620158f36a7abc811131f75d2a905bddef57ab7e386ae5457327e4b6667d)에서 **task 글의 한 구절만** 바꿨다. v1에서 그대로 따르는 것은 '큐 파일 꼴·12/16 지시문과 바꾼 점·검수할 때' 절뿐이다. v1 머리의 '12/30까지 멈춤' 줄은 2번째 창에 적용하지 않고, task 글은 이 v2 파일의 것을 한 글자도 바꾸지 않고 쓴다. 넣기 전 점검은 사전 등록 `gemini-d2-prereg-2026-12-21.md` 3절(G1~G6).
- 바꾼 이유: v1 task 글의 `"## p"`에 들어 있는 `##`이 넓은 규칙 P1(개인정보 낱말, `gemini_worker.py` 2986~2991행 `p1_tokens`가 `##`을 넣음, d2 쪽은 `gemini_d2_common.py` 540~542행에서 task+excerpt를 같은 검사에 넘김)에 걸린다. 그대로 넣으면 `REJECTED_PRECHECK`(P1_WIDE)로 id가 버려진다. v1은 12/17에 쓰였고 한 번도 넣어진 적이 없어(12/16 일감 02~06은 v1 이전 지시문) 이 결함이 드러나지 않았다. 2026-12-21 첫 일감을 넣기 전 낱말 대조로 찾음.
- 섞임 없음: 2번째 창의 `ledger_draft`는 첫 건부터 전부 v2로 넣는다. v1로 넣은 일감은 0건이라 버려지는 id·결과가 없다(sent.jsonl에 2026-12-21 줄 없음, 14:30 확인).
- 쓰는 곳: 2번째 창(사전 등록 `gemini-d2-prereg-2026-12-21.md` 3절). 이 틀을 쓰려면 그 사전 등록의 '틀 v1을 한 글자도 바꾸지 않음' 줄을 넘는 사장 카드가 필요하다.

## task 글 (v2)

```
From the attached public text only, list candidate rows for a source ledger. One row per checkable claim. Do not make rows for the post title, posting date/time or author name. Columns: page (the number of the "p" page heading where the sentence is, for example 3 for the heading p3), type (fact / opinion / forecast), claim in Korean, number with unit (or "-"), source named in the text (company, institution or person; "-" if none), exact source sentence copied verbatim. Do not add facts that are not in the attached text. At most 25 rows, most checkable first. If the text has no checkable claim, answer with exactly one line "NO_CLAIMS". Otherwise answer in Korean as one Markdown table.
```

## v1과 다른 곳 (이것 하나)

| v1 | v2 |
|---|---|
| `page (the "## p" number where the sentence is)` | `page (the number of the "p" page heading where the sentence is, for example 3 for the heading p3)` |
