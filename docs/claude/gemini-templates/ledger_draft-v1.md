# 지시 틀 — `ledger_draft` v1 (2026-12-17 KST)

- 쓰는 곳: 전용 계정 창구 큐 `docs/claude/_gemini-d2-queue/<id>.json`(규칙 `gemini-job-rules.md` 5절). 넣기 전 점검 G1~G5는 `gemini-input-rules-2026-12-17.md` 2절.
- 모델: 종류 표 고정(hydrogen-medium). 지금 Hydrogen 넣기는 12/30 16:19:38 KST까지 멈춤(`HOLD-<kind>`) — 이 틀은 `ledger_draft`가 12/30 판정과 새 고정 카드(사장 결정)로 다시 켜질 때부터 쓴다.
- 넣기 전: 보낼 본문 3,000자 이상(G1), 남은 글 앞 600자를 보고 `source_note`를 씀(G3).
- 자리표시 `<…>`는 큐 파일을 쓰는 스레드가 채운다. `task` 글은 아래 그대로 쓰고 바꾸지 않는다(바꾸면 판 번호를 올린 새 틀).

## 큐 파일 꼴

```json
{"schema": "gemini-d2-queue-1",
 "id": "d2-<YYYYMMDD>-<NN>",
 "created_kst": "<YYYY-MM-DD HH:MM> KST",
 "kind": "ledger_draft",
 "task": "<아래 task 글>",
 "excerpt": "",
 "files": [{"place": "cache", "name": "<색인에 있는 캐시 .md 이름>"}],
 "source_note": "<공개 글 종류와 출처 — 보낼 글에 실제로 있는 것만(G3)>",
 "max_output_chars": 8000}
```

## task 글 (v1)

```
From the attached public text only, list candidate rows for a source ledger. One row per checkable claim. Do not make rows for the post title, posting date/time or author name. Columns: page (the "## p" number where the sentence is), type (fact / opinion / forecast), claim in Korean, number with unit (or "-"), source named in the text (company, institution or person; "-" if none), exact source sentence copied verbatim. Do not add facts that are not in the attached text. At most 25 rows, most checkable first. If the text has no checkable claim, answer with exactly one line "NO_CLAIMS". Otherwise answer in Korean as one Markdown table.
```

## 12/16 지시문과 바꾼 점

| 바꾼 점 | 왜(근거 id) |
|---|---|
| '눈대중' 문장 뺌 | 캐시의 눈대중 값은 모두 IMAGE_READ 안이라 보내지지 않음(02 캐시 원본) |
| 제목·날짜·작성자 행 금지 | 02·03은 결과 전부, 04는 첫 행이 메타데이터 |
| page 칸 더함 | 다시 읽기를 그 쪽으로 좁힘(04 다시 읽은 비율 100) |
| type에 forecast 분리 | 원장은 사실·의견·예측을 따로 다룸 |
| 하나도 없으면 `NO_CLAIMS` 한 줄 | 빈 표 대신 짧게 끝남. 사전 등록 30행 반영 뜻이 '후보 1건 이상'이라 1~2건이면 표로 받음 |
| 25행까지·출력 상한 8,000 | 칸 2개가 늘어 12/16 결과(4,400~4,600자)보다 길어짐. 상한 넘을 때 실행기 동작은 확인 필요 |

## 검수할 때

- `NO_CLAIMS` 결과는 G1·G3를 통과시킨 일감 쪽 실수다 → REJECT `LOW_VALUE`로 적고, 그 글을 다시 재서 기준 문서 1절 표에 한 줄 더한다.
- `reread_pct`가 30을 넘으면 REJECT `LOW_VALUE`(사전 등록 68행, 기준 문서 4절).
- 행의 원문 문장은 page 칸 쪽만 캐시 원문과 대조한다. 숫자는 공식 원문으로 다시 확인한 것만 원장 후보로 올린다(규칙 3절).
