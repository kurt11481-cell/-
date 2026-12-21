# 지시 틀 — `cross_check` v1 (2026-12-21 KST)

- 쓰는 곳: 전용 계정 창구 큐 `docs/claude/_gemini-d2-queue/<id>.json`(규칙 `gemini-job-rules.md` 5절). 모델은 종류 표 고정(neon-high). id의 NN은 01~89.
- 12/30까지는 결정 `gemini-visibility-1221` 안에서만 쓴다(그날 끝낸 실제 일, 결과 보기 전에 정한 규칙으로 고름, 하루 최대 3건, 큐 쓰기와 검수는 다른 턴 — G7). 이 틀은 그 규칙·건수·사전 등록 반영 뜻을 바꾸지 않는다.
- 넣기 전 검사(넓은 규칙)는 `counter-v1.md`의 '넣기 전 검사' 줄과 같다. 붙이는 파일은 좁은 규칙(계좌번호 모양 숫자만)이며 캐시·공개 파일은 input-rules G1~G5로 먼저 잰다.
- `task` 글은 아래 그대로 쓰고 바꾸지 않는다(바꾸면 판 번호를 올린 새 틀).
- 입력: `prev_id` = 앞 Gemini 결과 id(SUCCESS만), `files` = 그 결과가 본 원문(같은 캐시·공개 파일).

## 큐 파일 꼴

```json
{"schema": "gemini-d2-queue-1",
 "id": "d2-<YYYYMMDD>-<NN>",
 "created_kst": "<YYYY-MM-DD HH:MM> KST",
 "kind": "cross_check",
 "prev_id": "<앞 결과 id>",
 "task": "<아래 task 글>",
 "files": [{"place": "cache", "name": "<앞 결과와 같은 캐시 .md 이름>"}],
 "source_note": "<공개 글 종류와 출처 — 보낼 글에 실제로 있는 것만(G3)>",
 "max_output_chars": 6000}
```

## task 글 (v1)

```
Check the previous result against the attached source text only. For each row or statement of the previous result that is wrong, unsupported or misquoted: give the row number or the exact statement, the label WRONG or UNSUPPORTED, and the exact source sentence that shows it (or "not in source"). Then list at most 5 important checkable facts in the source that the previous result missed, each with the exact source sentence. Do not add facts that are not in the attached text. If everything is correct and nothing important is missing, answer with exactly one line "NO_ISSUES". Otherwise answer in Korean as a numbered list.
```

## 검수할 때

- 반영 뜻(사전 등록 37행 그대로): 틀린 줄 지적 1개 이상이 원문으로 맞거나, '지적 없음'이 Claude 표본 확인(3곳)과 맞았다.
- 지적마다 인용된 원문 문장만 캐시에서 찾는다. `NO_ISSUES`면 앞 결과에서 3곳을 골라 원문과 맞춰 본다.
- 장부 덧붙이기·모델별 반영률·G7은 `counter-v1.md` 검수 줄과 같다.
