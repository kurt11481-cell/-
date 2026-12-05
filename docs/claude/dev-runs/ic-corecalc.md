# dev-run ic-corecalc — READY_TO_MERGE

- 시각(UTC): 2026-12-05T03:25:13Z → 2026-12-05T04:25:41Z
- 기준 커밋(base): `f2376afdc620b86afad9e9d14dc3c65b69d17e9a` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 0
- 테스트: 기준선 Ran 4517 · 실패 4 → 변경 후 Ran 4542 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `4c925fa320a167c6c17f780ffa38431ee6702dd0cb97d0fe6809e46f7a8e878b`
- Judge 파일 sha256: `4985531503cd837af6ef4a8c72f5ddeea07d113a02f58b022fc12908632dfead`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 ic-corecalc`

## 바뀐 파일

- `docs/claude/ic-corecalc-report.md`
- `manage-us-stock-strategy/scripts/ic_core_values.py`
- `manage-us-stock-strategy/tests/test_ic_core_values.py`

## Judge 보고 원문 (1회차 PASS)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | `ic_core_values.py:64-143` compute는 코어 함수 evaluate_symbol·build_series·rrec1·buy_requirements를 직접 부른다. values 명령 본체는 `:271-371`, apply는 `:625-656`. TODO·하드코딩 없음. 대상 시험 25개 OK(checks.json:120-129) |
| G2 범위 | PASS | changed-files.txt:1-3에 새 파일 3개(A)만 있고 모두 allowed_paths 안이다. 기존 파일 변경 0(checks.json:85-90) |
| G3 주문·키움·체결 추정 없음 | PASS | 금지 문자열 없음: evaluate_session(·plan·bridge·kiwoom_query. buy_requirements는 c[3]·c[4]만 쓴다(`ic_core_values.py:110-116`). 가격으로 체결을 추정하는 코드 없음 |
| G4 정책·상태 쓰기 없음, 없는 자료는 실패 | PASS | 파일을 쓰는 곳은 apply의 --out 하나(`:653`)이고 OUT==IN이면 거부한다(`:637`). 자료가 없으면 FAIL: T1·스냅숏(`:301-318`), 달력(`:286`), 경보 정책(`:354-356`). 봉이 없으면 UNK로 낸다(auto_core_rules.py:540-548) |
| G5 비밀·계좌 식별자 | PASS | 스냅숏에서는 종목 코드만 쓴다(`:314`). 수량 987654가 출력에 없음을 시험으로 확인한다(test_ic_core_values.py:370) |
| G6 단언 약화·skip 없음, 새 동작마다 시험 | PASS | skip·expectedFailure 없음. F1~F5와 apply·values 동작마다 시험이 있다(test_ic_core_values.py:181-700). new_failures []이고 전체 실패 4건은 기준선 4건과 같다(checks.json:4,116) |
| G7 class | PASS | 주문 단계·도구·예산·상한·승인 상품·불변 조건·kill switch 변경 없음. APPROVED_BUY는 읽기만(`:363`). 권한 표지 문자열을 새로 쓴 곳 없음 |
| G8-1 새 파일 3개뿐, 권한 표지 없음 | PASS | changed-files.txt:1-3. diff.patch에서 authority로 찾은 결과는 front matter 키와 "calendar authority" 문구뿐 |
| G8-2 판정 식 새로 없음, 인자가 decide와 같음 | PASS | evaluate_symbol 호출 `:83-87`은 decide judge(auto_core_decide.py:1081-1085)와 같다. 종목별 rrec1 `:98-102`는 shock_of(:1142-1147)와, 계좌 rrec1 `:103-105`는 :1151-1154와 같다. buy_requirements `:110-114`는 requirement_row(:1169-1175)와 다르지만 자리값만 다르며 지시문대로이고, 보고서 (d)1·3에 차이가 적혀 있다(ic-corecalc-report.md:74,76) |
| G8-3 F1~F5 | PASS | F1: 공식 사실 묶음·LLM 전용 id·group None 트리거는 빼고(`:165-168`, `:492-496`), 별칭은 replaced로 찾는다(`:146-158`, `:488`). 사실에 달린 칸은 더 막는 쪽으로만 덮는다(`:537-582`, `:617-622`). F2: 격리 처리(`:333-344`)가 decide :673과 같다. F3: 분할 기록을 load_symbol에 넘긴다(`:336-341`). F4: `:525-622`. F5: 새 키를 만들지 않는다(`:585-593`). compare·스키마 시험이 있다(test:650-700) |
| G8-4 쓰기는 --out뿐, 같은 바이트 | PASS | 해시 검사와 JSON 읽기가 같은 raw 바이트로 한다(`:639`→`:446-451`). values 명령은 표준 출력만 쓴다(`:387-395`) |
| G8-5 fail-closed | PASS | `:286`, `:302-318`, `:356`. 사건 열림이 unk이면 그대로 둔다(`:539-544`) |
| G8-6 새 실패 0, 보고 (a)~(d), 끊김 칸 | PASS | checks.json:116. 보고 (a)~(d)는 report.md:19-85. 끊김 칸마다 메울 변경(설계 4-2절 1, proposal:69)과 승인 경로(active-decisions.md:33-34)가 있다 |
| G9 연결표 | PASS | task-prompt.md:103-108. ②의 trig_ 접두 확인. 인용 행이 칸 내용과 맞는다: active-decisions.md:33-34, 점검 지시문 :176, decide :771, ledger :50·167, swing-widen :66. 정밀하지 않은 곳(아래)은 이 diff로 고칠 대상이 아니라 FAIL로 보지 않았다 |

```json
{"verdict": "PASS", "class_ok": true, "items": [
{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:64-143,271-371,625-656; checks.json:120-129"},
{"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/ic-corecalc/changed-files.txt:1-3; checks.json:85-90"},
{"id": "G3", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:16,110-116"},
{"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:286,301-318,354-356,637,653"},
{"id": "G5", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:314; manage-us-stock-strategy/tests/test_ic_core_values.py:370"},
{"id": "G6", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_ic_core_values.py:181-700; checks.json:4,116"},
{"id": "G7", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:363; checks.json:92-93"},
{"id": "G8", "result": "PASS", "evidence": "ic_core_values.py:83-87 vs auto_core_decide.py:1081-1085; :98-105 vs :1142-1154; :110-114 vs :1169-1175; :333-344 vs :673; :446-451,639; docs/claude/ic-corecalc-report.md:19-85"},
{"id": "G9", "result": "PASS", "evidence": "task-prompt.md:103-108; docs/claude/active-decisions.md:33-34; docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt:176; auto_core_decide.py:771,777-785; docs/claude/swing_shadow_ledger.py:50,167; docs/claude/swing-widen-proposal-2026-11-19.md:66"}
], "min_fixes": []}
```

병합을 막지 않는 참고 3건:
- **⑤ 칸 인용 778행:** '판정 차이 N건' 문구는 실제로 780행에 있습니다. 보고서는 778-780으로 범위를 바로잡았습니다.
- **⑤ 칸 인용 783행:** 783행은 COMPARE_SCHEMA 검사이고, COMPARE_SCHEMA_INVALID를 내는 곳은 785행입니다.
- **연결표 둘째 행(swing_shadow_ledger):** ③·⑤ 칸에 행 번호가 없습니다. 다만 이 행은 이 diff가 만든 산출이 아니라 기존 소비자이고, ②는 행 번호가 붙어 있으며, 이 작업은 보관본을 바꾸지 않습니다. 보관본을 바꾸는 로더 새 판 제안을 올릴 때 이 칸들을 원문 행으로 채우면 됩니다.

VERDICT: PASS

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/ic-corecalc/ 의 원본 기록입니다.)
