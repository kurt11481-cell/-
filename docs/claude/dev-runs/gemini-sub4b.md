# dev-run gemini-sub4b — READY_TO_MERGE

- 시각(UTC): 2026-12-03T09:30:18Z → 2026-12-03T10:15:08Z
- 기준 커밋(base): `692e7b17a4ac20c706e6b243051a109e0d2917cf` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 0
- 테스트: 기준선 Ran 4228 · 실패 4 → 변경 후 Ran 4283 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `3f8ba2f8fe8cba7800322654e6eae721e870bd1418522378fc566b74f687ffb5`
- Judge 파일 sha256: `de739bda2614428c3ca8d9922a1aa867fa5ba1fff51abd8eff1efc2ce9ff3a20`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 gemini-sub4b`

## 바뀐 파일

- `docs/claude/gemini-job-rules.md`
- `docs/claude/gemini-sub4-report.md`
- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`

## Judge 보고 원문 (1회차 PASS)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | 지시문 1~3절이 실제로 구현됐다. 전용 에이전트 상수 `gemini_worker.py:134-171`, 파일 붙이기 상수 `176-192`, 이름 검사 `883`, 파일 읽기 `1016-1153`, 에이전트 자리 처리 `1320-1460`, 운영 실행 `1852-1921`, `classify`에 더한 init 없음 검사 `1710-1711`, probe T0·기록용 측정·I12·I13 `2160-2213`, `2354-2487`. 남은 TODO도, 시험만 통과시키는 하드코딩도 없다 |
| G2 범위 | PASS | `changed-files.txt:1-4`, `checks.json:17-22`: 바뀐 파일이 허용 파일 4개뿐이다. 두 .ps1과 `llm_pilot_common`은 바뀌지 않았다 |
| G3 주문·체결 추정 | PASS | diff에 주문 경로, 키움 호출, 가격으로 체결을 추정하는 코드가 없다. Gemini 하위 작업 워커만 바뀌었다 |
| G4 정책·상태 쓰기, fail-closed | PASS | 정책·상태에 쓰는 새 경로가 없다. 파일 읽기 함수에는 쓰기가 없고 소스 검사 시험이 있다(`test_gemini_worker.py:3860`). `file_gate`는 값이 정확히 `True`일 때만 열린다(`1086`). `pending_pages` 칸이 없으면 막힌다. init 줄이 없으면 막힌다(`1710-1711`). 운영 실행의 도구 대조 목록은 코드 상수뿐이다(`1881`) |
| G5 비밀 | PASS | meta와 로그에는 규칙 이름과 순번만 남는다(`1853-1859`). 빠진 파일은 index와 규칙 이름만 남는다. 걸린 글이 남지 않는다는 시험이 있다(`test_gemini_worker.py:3768`). 외부자료 경로 상수는 지시문이 요구한 이스케이프 글이다. 보고서에 키·사용자 이름·권한 표지 문자열이 없다 |
| G6 시험 | PASS | 지운 시험 0, `expectedFailure` 0. skip은 링크 시험 하나뿐인데 지시문이 허용한 것이고, 이 PC에서는 실제로 돌았다(대상 시험 skipped 0). 대상 시험 236개 OK, 새 실패 0(`checks.json:88-100`). 새 동작마다 시험이 있다(`test_gemini_worker.py:3111-3891`) |
| G7 class | PASS | 주문 단계·주문 도구·예산·상한·승인 상품·대조 불변 조건·정지 스위치·`quantity_authority` 변경이 없다(`checks.json:64-65`) |
| G8-1 허용 파일 4개 | PASS | `changed-files.txt:1-4`. 설계·검수·교차 검토·사전 등록 문서, 켜기 파일, 큐, `.gitignore` 변경이 없다 |
| G8-2 바꾸지 않는 것 | PASS | 설정 바이트·거부 규칙·P1~P4·`precheck_text`·`run_child`·`parse_stream`·`run_once`·사본 놓기가 diff hunk에 없다. 설정 해시 `fb45ba66…bc5b`를 시험이 단언한다(`test_gemini_worker.py:3870`). `Popen` 2개 시험(`3891`) |
| G8-3 에이전트 바이트·고르기 | PASS | 두 에이전트 글이 지시문 글과 한 글자씩 같다(`134-165`). 시험은 dict 전체를 비교한다(`test_gemini_worker.py:3112`). 운영 실행은 kind로만 에이전트를 고른다(`1865`). 꾸러미의 `agent` 키는 `P5_SCHEMA`로 거부된다. `probe-one`은 T0-c에서만 쓴다(`2388`) |
| G8-4 에이전트 파일 | PASS | 실행 전에 상수를 쓰고 해시를 대조한다. 자리가 비어 있지 않으면 쓰지 않는다(증거를 지키는 쪽, `1427-1440`). 실행 뒤 같으면 지우고, 다르면 지우지 않은 채 실패로 남긴다(`1337-1363`). 죽은 실행이 남긴 상수 파일만 회차 시작에 지운다(`1320`). `CONFIG_AGENTS` 말고 다른 자리 검사 줄은 바뀌지 않았다(`1382-1388`). 시험 `test_gemini_worker.py:3249`, `3280`, `3295` |
| G8-5 도구 대조 | PASS | 대조 목록 = `AGENT_TOOLS`∪`FLOW_TOOLS_ALLOWED`(`1881`). LATEST의 `oot_denial_measured` 길이 빠졌다. 어긋나면 `STOP_TOOLS_CHANGED`로 걸쇠가 걸린다(`test_gemini_worker.py:3224`) |
| G8-6 probe | PASS | schema `gemini-probe-4`. T0이 verdict에 들고, 판정 순서가 지시문 2절과 같다(`2354-2372`). 에이전트 없이 도는 것은 I4·I8-min·`--version`뿐이다(`2729`, `2198`, 시험 `3403`). I11 판정식은 바뀌지 않았다. `t0_records`·`file_items`·`file_gate`는 verdict 밖이다. I9는 에이전트 자리 이상을 접는다(`test_gemini_worker.py:3478`) |
| G8-7 파일 붙이기 | PASS | 꾸러미에는 이름만 쓴다. 고정 자리 두 곳, realpath 대조, 링크 거부, 색인 sha256, 대기 쪽 확인(`1061-1153`)이 있다. IMAGE_READ 블록은 다음 `## pN` 앞이나 파일 끝까지 뗀다(Y5, `1016-1033`, 시험 `3810`). 좁은 규칙에 걸린 파일은 통째로 뺀다. 256KB·5개 한도와 `file_gate` 관문이 있다 |
| G8-8 build_content·인용 | PASS | 파일이 없으면 기존 기대 글과 바이트까지 같다(`test_gemini_worker.py:3841`). 판정·걸쇠 함수에 인용 값이 쓰이지 않는다(`3855`) |
| G8-9 meta·글 저장 금지 | PASS | 새 칸 9개의 기본값이 있다. `public_text_chars` = 손으로 붙인 글 + 실제로 보낸 파일 글(`1864`)로 사전 등록 128행 P2와 같다. 응답·파일 글이 LATEST에 남지 않는다는 시험이 있다(`3368-3401`) |
| G8-10 쪽지·기존 시험 | PASS | `gemini-job-rules.md:11,38-39,50,57,85-86`: 지정한 줄만 바뀌었다. 지운 시험 0. 목록 밖 기존 시험 3곳이 바뀌었지만 지시문 요구에서 바로 따라 나온 것이고, 단언을 약하게 하지 않았다(아래 참고 2) |
| G8-11 연결표·보고 | PASS | 아래 G9 참고. 새 실패 0. 보고서 (a)~(e)가 모두 있다 |
| G9 연결표 | PASS | 아래 대조 참고 |

**G9 연결표 대조 (`task-prompt.md:195-202`)**

코드 줄은 기준 커밋 번호로 적혀 있다. diff hunk 머리로 지금 파일의 줄을 찾아 대조했고, 모두 칸 내용과 맞았다.

| 칸에 적힌 기준 줄 | 지금 줄 | 가리키는 것 |
|---|---|---|
| `log_line` 345 | 418 | 로그 한 줄 쓰기 |
| `probe_gate_open` 405~419 | 478-492 | 관문. verdict에 T0이 들어간다 |
| `meta_latch_reason` 665~678 | 747-760 | 전체 걸쇠를 걸 이유 |
| `process_job` 1425~1507 | 1833-1929 | 운영 실행 처리 |
| `run_once` 3번 1521~1523 | 1943-1945 | `PROBE_REQUIRED` |
| `run_once` 걸쇠 1591~1595 | 2013-2017 | 건 처리 뒤 전체 걸쇠 |
| `run_probe` 1718~1898 | 2140-2351 | probe 전체 |

- 문서 인용도 모두 맞다.
  - 설계 110~115행: T0이 PASS가 아니면 닫는 길
  - 설계 403행: ㉢ 파일 글 한도 숫자
  - 사전 등록 128·129행: P2·P3
  - 2026-12-02 설계 221행: S4′ '계산 불가면 미달'
  - 쪽지 기준 79행 → 지금 81행: STOP 파일과 전체 걸쇠
  - 쪽지 기준 51행 → 지금 52행: 30분쯤 확인
- '이 작업이 새로' 또는 '2절·3절'처럼 적힌 칸은 이 diff가 만드는 줄이라 diff 기준으로 대조했다.
  - `load_public_files`: `1144`, 관문 검사 `1086-1087`
  - 쪽지 줄: `38-39`, `57`, `85-86`
  - 6행 ⑤ `PUBLIC_FILES_GATE_CLOSED`: meta와 로그에 남는다(`1854-1859`)
  - 해당 행의 ⑥에는 모두 '끊김 — 이 작업'이 적혀 있다(연결 지도 `analysis-linkage-map-2026-10-05.md:32`). 지시문은 허용 파일이 아니어서 작업자가 고칠 수 없다.

**참고 (판정에는 영향 없음, 재검수가 볼 것)**

1. **cache 자리가 사실상 막힌다.**
   - 좁은 규칙 P1에 `##`가 들어 있다(`gemini_worker.py:797`, `843-844`). 지시문 3절 5단계는 쪽 머리 `## pN`을 남기라고 하고, 7단계는 좁은 규칙을 파일 글 전체에 걸라고 한다.
   - 그래서 쪽 머리가 있는 캐시 파일은 모두 `P1_NARROW`로 빠지고 `PUBLIC_FILES_ALL_DROPPED`가 된다. 보내지 않는 쪽이라 안전하다.
   - 다만 I12·I13은 이 길을 지나지 않는다. `file_gate`가 true여도 cache 길이 된다는 증거는 아니다.
   - 고치려면 지시문이 바꾸지 말라고 한 보내기 전 검사 규칙이나 7단계 입력을 바꿔야 한다. 그래서 이 worktree에서 고칠 일이 아니다.
   - 보고 (e)와 고정 시험(`test_gemini_worker.py:3796`)에 이미 적혀 있다 → 후속 지시문 몫.
2. **목록 밖 기존 시험 3곳 변경**: `test_cmd_wrapper_is_fail_sandbox`(`691`), `test_special_characters_reach_stdin_verbatim`(`724`), `test_each_outcome`(`880`).
   - 각각 LATEST schema 4, argv 끝의 `--agent text-only`, 가짜가 에이전트 호출에 `[]`를 내는 것에서 바로 따라 나왔다. 바꾸지 않으면 통과할 수 없다.
   - 단언은 여전히 정확한 값을 비교한다. 작업자가 보고서에 직접 적었다.
3. **git 명령 규칙**: 작업자가 `git ls-files --eol`을 썼다고 보고했다. 지시문 '지켜야 할 것' 4는 git을 status·diff·log로만 쓰게 한다. 읽기 전용이고 diff에는 영향이 없다.
4. **줄 끝**: 작업 트리가 CRLF로 보이는 것은 체크아웃 때문이다. 지시문 조언 기록에서 거부 사유가 아니라고 정리됐다.

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:134-192,883-1153,1320-1460,1710-1711,1852-1921,2160-2213,2354-2487"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-sub4b/changed-files.txt:1-4; checks.json:17-22"}, {"id": "G3", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-sub4b/diff.patch (no order/Kiwoom/fill-inference code)"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1086-1087,1710-1711,1881; manage-us-stock-strategy/tests/test_gemini_worker.py:3860"}, {"id": "G5", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:1853-1859; manage-us-stock-strategy/tests/test_gemini_worker.py:3768"}, {"id": "G6", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_gemini_worker.py:3111-3891; workspace/outputs/dev-runs/gemini-sub4b/checks.json:88-100"}, {"id": "G7", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-sub4b/checks.json:64-65"}, {"id": "G8", "result": "PASS", "evidence": "gemini_worker.py:134-171,1016-1033,1061-1153,1320-1460,1864-1881,2354-2372,2388,2729; test_gemini_worker.py:3112,3224,3249,3280,3295,3403,3478,3810,3841,3855,3870,3891; docs/claude/gemini-job-rules.md:11,38-39,50,57,85-86"}, {"id": "G9", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-sub4b/task-prompt.md:195-202 vs gemini_worker.py:418,478-492,747-760,1086-1087,1144,1833-1929,1943-1945,2013-2017,2140-2351; docs/claude/gemini-sub4-design-2026-12-03.md:110-115,403; docs/claude/gemini-sub-prereg-2026-12-03.md:128-129; docs/claude/gemini-sub-design-2026-12-02.md:221; docs/claude/gemini-job-rules.md:38-39,52,57,81,85-86"}], "min_fixes": []}
```

VERDICT: PASS

## 병합

- 병합 시각(UTC): 2026-12-03T10:17:13Z
- 병합 커밋: `d1c2c91dbac1f2be222d85f925bbcc365a821374` · 방식: ff

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/gemini-sub4b/ 의 원본 기록입니다.)
