# metric-test — 지표 정의 등록부의 이름이 코드에 있는지 보는 시험 1개

부딪히는 결정: 없음. 근거: 결정 색인 video-ideas-1130 행('이름 대조 단위 시험은 개발 2개 이하일 때 개발 큐로(별도 카드)') → 사장 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX96d4THHwXbftfDM1uAUBypL '지금 만들기'(2026-12-22 19:19 KST, 사장이 직접 누름). 설계: docs/claude/video-ideas-1130-handoff.md 2-4절.

```dev-run
{"task_id": "metric-test", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 60, "builder_timeout_min": 40, "allowed_paths": ["manage-us-stock-strategy/tests/test_metric_definitions.py", "docs/claude/metric-definitions.md", "docs/claude/metric-test-report.md"], "target_tests": ["test_metric_definitions.py"], "commit_message": "test(metric-definitions): fail when a code name listed in the metric registry no longer exists in its script"}
```

## 목표 (한 줄)
docs/claude/metric-definitions.md '코드 원본(이름)' 칸에 적힌 파일·이름이 코드에서 사라지면 실패하는 시험 파일 1개를 만든다. 코드는 읽기만 하고 바꾸지 않는다.

## 확인된 사실 (2026-12-22)
- 등록부 표: 머리 줄 `| ID | 지표 | 코드 원본(이름) | 규칙 원본 | 주의 |`, 행 9개(MD-V6-HWM, MD-S7-HWM, MD-R5-REVIEW, MD-R5-NEAR, MD-EQ-V6, MD-EQ-S7, MD-CASH-BUY, MD-CASH-EQ, MD-CARD-STALE).
- 코드 칸의 이름과 파일은 백틱으로 싸여 있다. `.py`로 끝나는 것이 파일(모두 manage-us-stock-strategy/scripts/ 바로 아래), 나머지가 이름이다. `review_lines.hwm_usd`처럼 점이 있으면 점으로 나눈 조각마다 이름이다.
- MD-CARD-STALE만 '코드 없음'으로 시작한다.
- 아래 '바꿀 내용' 1의 방식으로 HEAD 코드를 세어 보니 나머지 8행의 이름이 모두 있었다. 이름은 함수 이름(`v6_account`), dict 키 글자(`V6_HWM_USD`, `hwm_usd`, `fc_ord_alowa`), 상태 글자(`REVIEW_OPEN`)로 나온다.

## 바꿀 내용
1. 새 파일 manage-us-stock-strategy/tests/test_metric_definitions.py. 표준 라이브러리만 쓰고, scripts의 모듈을 import하지 않는다(글을 읽어 `ast`로만 본다). 그 안의 도우미:
   - 등록부 글을 받아 표의 행(ID, 코드 칸)을 돌려주는 함수. 표 머리 줄이 없거나 행이 0개거나 ID가 겹치거나 칸 수가 5가 아니면 오류로 돌려준다(조용히 넘어가지 않는다). 이 표 오류는 둘째 함수의 문제 목록에도 그대로 들어간다(예외로 끝내지 않는다).
   - 등록부 글과 scripts 폴더 경로를 받아 문제 목록(글 목록, 문제가 없으면 빈 목록)을 돌려주는 함수. 행마다: 파일이 없으면 문제, 이름이 **그 행에 적힌 파일들** 어디에도 없으면 문제, 코드 칸에 파일이 하나도 없거나 이름이 하나도 없으면 문제. '코드 없음'으로 시작하는 칸은 건너뛰되 그 칸에 `.py` 백틱이 있으면 문제. 문제 글에는 ID와 이름을 넣는다.
   - 파일 안 이름 = AST의 함수·클래스 이름, Name, Attribute, 인자·키워드 이름, 그리고 **값 전체가 그 글자와 같은** 문자열 상수. 주석이나 docstring 문장 안에만 남은 이름은 있는 것으로 치지 않는다.
2. 시험(모두 새 파일 안):
   (a) 실제 등록부와 실제 scripts 폴더에서 문제 목록이 비어 있다. 실패 메시지에 문제 목록을 그대로 보인다.
   (b) 위 9개 ID가 등록부에 모두 있다(부분집합 단언 — 새 ID가 늘어도 통과).
   (c) 실제 등록부 글에서 코드 칸의 `v6_account`를 `v6_account_gone`으로 바꾼 글(메모리에서만)을 넣으면 MD-V6-HWM과 그 이름이 든 문제가 나온다. 파일 이름을 없는 파일로 바꾼 글도 마찬가지다.
   (d) 임시 폴더의 작은 가짜 스크립트로: 이름이 함수로 있으면 통과, 함수 이름을 바꾸고 옛 이름이 주석과 docstring 문장에만 남으면 문제, 다른 행 파일에만 있으면 문제.
   (e) 표 머리 줄 없음, 행 0개, ID 겹침, 칸 수 틀림, 코드 칸에 파일 없음, 이름 없음, '코드 없음' 칸에 `.py`가 각각 문제로 나온다.
3. docs/claude/metric-definitions.md는 '## 한계' 아래 한 줄만 바꾼다. 새 글: `- 코드 원본 칸의 이름이 코드에서 사라지면 시험 test_metric_definitions.py가 실패한다. 이름은 그대로인데 뜻·값이 바뀐 것, 규칙 원본·주의 칸은 보지 않는다(handoff 2-4 연결표 ⑤).` 표와 머리말은 그대로 둔다.

## 시험
- `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_metric_definitions.py"` 글자 그대로. 전체 시험은 돌리지 않는다(파이프라인이 한다).
- 임시 폴더는 `tempfile.TemporaryDirectory`로 만들고 저장소 안에는 아무것도 쓰지 않는다.

## 지켜야 할 것
- 바꾸는 파일은 allowed_paths 3개뿐. 파일 지우기·옮기기·이름 바꾸기 없음. scripts/의 코드는 바꾸지 않는다.
- (a)가 실패하면 코드나 등록부 표를 고쳐 맞추지 말고 BLOCKED.md로 이유를 적고 멈춘다.
- 지시와 관계없는 줄은 공백 하나도 바꾸지 않는다. metric-definitions.md는 작업 폴더에 있는 줄바꿈(CRLF일 수 있음)을 그대로 두고 그 한 줄만 고친다. 새 시험은 등록부가 CRLF든 LF든 같은 결과를 내야 한다. 새 시험 파일과 보고는 LF.
- 시험은 코드의 줄 번호·순서·들여쓰기·상수 값을 단언하지 않는다(이름의 있고 없음만).
- 보고·주석에 권한 표지 이름을 글자 그대로 쓰지 않는다('권한 표지 줄 변경 없음'처럼 풀어 쓴다). 해시 값은 적지 않는다.
- 대상 시험 결과와 `git diff --stat`은 직접 돌린 출력 그대로 붙인다. '예상'·'미실행' 문장 금지.

## 보고 docs/claude/metric-test-report.md
1. 시험 (a)~(e)의 함수 이름과 한 줄 설명.
2. 등록부의 이름 하나를 일부러 바꿨을 때((c)) 나온 문제 글 원문. 실패 메시지는 시험 실행 출력에서 옮긴다. 출력에 안 보이면 시험이 단언하는 글자를 파일:줄로 적는다.
3. 대상 시험의 'Ran … / OK' 줄, `git diff --stat` 출력(새 파일은 `git status --short` 출력).
4. 못 잡는 것: 뜻·값만 바뀐 경우, 등록부에 없는 지표, 이름이 같은 파일의 다른 곳에 남은 경우.

## 연결표
| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 시험 test_metric_definitions.py의 통과·실패 | 개발 큐가 일반 변경마다 전체 시험으로 돌림(tools/dev_pipeline/README.md:9·92) | 개발 큐 판정: 새 실패 = 실패 id − 기준선(tools/dev_pipeline/devpipe.py:688~707) | 이름을 없앤 개발 작업이 READY가 되지 않고 재시도·FAIL로 감 → 작업한 쪽이 등록부 줄을 함께 고침(docs/claude/metric-definitions.md:18) | 문서 커밋·수동 경로로 깨지면 다음 개발 실행의 기준선 경고 BASELINE_FAILURES_ROSE(tools/dev_pipeline/devpipe.py:681~682) | 연결 |
| 등록부의 뜻·값이 낡음 | 끊김(이름 대조로는 못 봄 · 메울 변경과 승인 경로는 ③과 같음) | 끊김(메울 변경: 통합점검 규칙 파일 V6 줄에 정의 ID, docs/claude/video-ideas-1130-handoff.md 2-3절 · 승인 경로: 다음 규칙 교체 때 예약 작업 변경 승인) | 없음 | 끊김(③과 같은 변경 · 같은 승인 경로) | 끊김 — 이 작업 범위 밖, 이미 정한 순서대로 |

## Judge 확인 항목
1. 바뀐 파일이 allowed_paths 3개뿐이고, metric-definitions.md는 '한계' 아래 한 줄만 바뀌었다. scripts/ 코드는 그대로다.
2. 이름을 그 행의 파일들에서만 찾고, 주석·docstring 문장에만 남은 이름을 있는 것으로 치지 않는다. 시험 (d)가 이를 단언한다.
3. 표를 못 읽는 경우(머리 줄 없음·행 0개·ID 겹침·칸 수 틀림)가 통과로 새지 않는다. 시험 (e)가 이를 단언한다.
4. (a)가 실제 등록부와 실제 scripts 폴더를 쓰고, 문제 목록이 비지 않으면 실패한다.
5. (c)가 이름 하나를 바꾸면 문제가 나옴을 단언하고, 보고 2에 그 글 또는 그 글을 단언하는 파일:줄이 있다.
6. 새 시험이 저장소 안에 쓰지 않고, scripts 모듈을 import하지 않는다.
7. 보고의 시험·git 출력이 실제 출력이고 '예상'·'미실행' 문장이 없다.
8. 연결표 ②③⑤의 원문 행 대조.

## 검토 기록
[등급 C] 조언(Opus) 8건 — 결론 바뀜 4 · 정정 3 · 미반영 1(카드 문구보다 바뀌는 파일이 많다는 안내는 지시문이 아니라 사장 보고에 적음). 작업자 179k 토큰 · 158초. Neon 반론 없음(작은 일반 변경).
