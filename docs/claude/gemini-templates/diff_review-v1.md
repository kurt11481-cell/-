# 지시 틀 — `diff_review` v1 (2026-12-21 KST)

- 쓰는 곳: 전용 계정 창구 큐 `docs/claude/_gemini-d2-queue/<id>.json`(규칙 `gemini-job-rules.md` 5절). 모델은 종류 표 고정(neon-high). id의 NN은 01~89.
- 고르는 법·넣기 전 점검은 `gemini-model-effort-2026-12-21.md` 5절(코디네이터 일감 고르기 규칙 1판 — 그날 Judge가 끝났고 병합 전인 변경만, 붙일 파일 sha = 승인 명단 표 값, 큐 쓰기와 검수는 다른 턴 G7)을 따른다. 하루 3건 상한은 결정 `gemini-expand-1221`로 없어졌다. 이 틀은 그 규칙·사전 등록 반영 뜻을 바꾸지 않는다. (2026-12-21 고침 — 옛 줄 '12/30까지·하루 최대 3건')
- 넣기 전 검사(넓은 규칙)는 `counter-v1.md`의 '넣기 전 검사' 줄과 같다. 붙이는 파일은 좁은 규칙(계좌번호 모양 숫자만)이며 캐시·공개 파일은 input-rules G1~G5로 먼저 잰다.
- `task` 글은 아래 그대로 쓰고 바꾸지 않는다(바꾸면 판 번호를 올린 새 틀).
- 입력: `files` = 승인 명단 표에 sha가 있는 저장소 `scripts/*.py` 사본(`place: manifest`, 이름만), `excerpt` = Claude가 발췌한 diff(바뀐 줄 앞뒤 몇 줄). 권한 경로·보호 경로·예약 지시문 diff는 넣지 않는다(대상 밖).
- `source_note`는 files가 있으면 필수다(`gemini_d2_common.py` 442~443행, 비면 P5_SOURCE_NOTE로 거절되고 id가 버려짐 — 2026-12-21 d2-20261221-02). 큐 파일 꼴의 한 문장을 그대로 쓴다. task 글은 바뀌지 않아 판 번호를 올리지 않음(2026-12-21 고침, 고침 전 sha256 d5d5ed79…259db4).

## 큐 파일 꼴

```json
{"schema": "gemini-d2-queue-1",
 "id": "d2-<YYYYMMDD>-<NN>",
 "created_kst": "<YYYY-MM-DD HH:MM> KST",
 "kind": "diff_review",
 "task": "<아래 task 글>",
 "excerpt": "<Claude 발췌 diff>",
 "files": [{"place": "manifest", "name": "<승인 명단의 scripts/ 파일 이름>"}],
 "source_note": "Internal Python script from the approved share list, unchanged copy (sha matched)",
 "max_output_chars": 6000}
```

## task 글 (v1)

```
You are a second code reviewer from a different model family. The excerpt is a unified diff for the attached Python file. Find real defects only: wrong logic, unhandled error or empty input, off-by-one, wrong time zone or date handling, broken behaviour for existing callers, missing test for a changed branch. Give at most 5 findings, most serious first. For each: the diff line you mean (copied verbatim), the problem in one or two sentences, and a concrete input that would fail. Do not comment on style or naming. If you find no real defect, answer with exactly one line "NO_DEFECT". Otherwise answer in Korean as a numbered list.
```

## 검수할 때

- 반영 뜻(사전 등록 38행 그대로): 지적 1개 이상이 Builder 지시문·코드 검토에 반영됐다.
- 지적의 diff 줄만 다시 본다(파일 전체를 다시 읽지 않는다). Judge·개발 큐 절차를 대신하지 않는다 — 반영은 Builder 지시문이나 Judge 확인 항목에 한 줄 더하는 것.
- 장부 덧붙이기·모델별 반영률·G7은 `counter-v1.md` 검수 줄과 같다.
