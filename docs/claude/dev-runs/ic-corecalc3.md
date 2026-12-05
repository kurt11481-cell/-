# dev-run ic-corecalc3 — READY_TO_MERGE

- 시각(UTC): 2026-12-05T07:45:08Z → 2026-12-05T08:46:54Z
- 기준 커밋(base): `3bcde88c46df0c2b1fb1b0f49c2fae6b5718a21c` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 0
- 테스트: 기준선 Ran 4527 · 실패 4 → 변경 후 Ran 4553 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `e3a948ef594383b0978759e58039d856cf4ea7857b4ea0c238aee7e3e9c50fb4`
- Judge 파일 sha256: `28c9e1ae8b7ff5ad8b8587a87462a0e899193ecb952b16feb6c70942d6ea2b98`
- 사유: 없음
- 다음: `.\tools\dev-merge.ps1 ic-corecalc3`

## 바뀐 파일

- `docs/claude/ic-corecalc-report.md`
- `manage-us-stock-strategy/scripts/ic_core_values.py`
- `manage-us-stock-strategy/tests/test_ic_core_values.py`

## Judge 보고 원문 (1회차 PASS)

## 판정 결과: 통과 (병합 가능)

새 파일 3개를 코어 원문과 하나씩 대조했습니다. 막는 항목은 없고, 권한 영역에도 닿지 않습니다(class_ok true). 시험은 대상 26건이 모두 통과했고, 전체 시험에서 기준선 대비 새 실패는 0건입니다.

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | values·apply 두 명령이 다 있습니다. compute가 코어 함수를 직접 부르고(ic_core_values.py:116,125,132,138,143-150), 빈 껍데기·하드코딩·TODO가 없습니다. 시험 26건 OK(checks.json:124-132). |
| G2 범위 | PASS | changed-files.txt:1-3은 새 파일 3개뿐이고 모두 allowed_paths 안입니다. checks.json:89은 수정 파일 0건입니다. |
| G3 주문·체결 추정 | PASS | 주문 도구나 키움 호출, 가격으로 체결을 추정하는 코드가 없습니다. buy_requirements는 4·5칸(c[3]·c[4])만 씁니다(ic_core_values.py:144-150). |
| G4 정책·상태 쓰기, fail-closed | PASS | 파일을 쓰는 곳은 apply의 --out 한 곳뿐입니다(:634). 자료가 없으면 FAIL 또는 unk로 냅니다: T1 결과(result.json)·브로커 스냅숏(:283-294), 달력(:198), 경보 정책(:306), 봉 없음은 UNK(test:220-234). |
| G5 비밀·계좌 식별자 | PASS | 스냅숏에서 종목 코드만 꺼냅니다(:290). 시험에 넣은 가짜 보유 수량 987654가 출력에 나오지 않는 것을 확인합니다(test:288-296). 예외 문구에는 예외 종류 이름만 씁니다(:383). |
| G6 시험 | PASS | skip이나 expectedFailure가 없고 기존 단언을 고치지 않았습니다. 지시문이 요구한 시험(F1~F5, CLI, 소스 계약)이 모두 있습니다(test:168-760). |
| G7 class | PASS | 주문 단계·예산·상한·승인 상품·대조 불변 조건·정지 스위치를 바꾸지 않았고, 권한 표지 글자도 diff에 없습니다. checks.json:96-97은 general입니다. |
| G8-1 새 파일 3개, 권한 표지 없음 | PASS | diff.patch:1,92,771. 권한 표지를 grep했을 때 0건입니다. |
| G8-2 코어 함수 호출 결과, 같은 인자 | PASS | evaluate_symbol 인자가 decide 쪽(auto_core_decide.py:1081-1085)과 같습니다(:116-121). rrec1 인자도 decide 쪽(auto_core_decide.py:1142-1154)과 같습니다(:132-140). 다른 곳은 두 군데이고 둘 다 지시문이 정한 것이며 보고 (d)1·(d)3에 적혀 있습니다: research_sessions에 평가 세션을 더한 것, buy_requirements 자리값(4칸은 m6, 5칸은 shock만 읽음, auto_core_tickets.py:276-288). |
| G8-3 F1~F5 | PASS | 아래에 정리했습니다. |
| G8-4 쓰기 한 곳, 같은 바이트 | PASS | 해시 검사와 JSON 읽기가 같은 바이트입니다(:602-606). values 명령은 파일을 쓰지 않습니다. 출력에 수량·금액이 없습니다(buy_cells는 c[3]·c[4]만). |
| G8-5 fail-closed | PASS | 충격 관문 unk이면 5칸도 unk입니다(test:209). 격리·분할 의심 종목은 UNK입니다. |
| G8-6 새 실패 0, 보고, 연결표 | PASS | checks.json:120 new_failures가 빈 목록입니다. 보고 (a)~(d)가 있습니다(report:7-76). 연결표 1행의 끊김 칸마다 메울 변경과 승인 경로가 있습니다. |
| G9 연결표 | PASS | 1행 ②③⑤는 '끊김 — …' 형식이고 trig_ id가 있습니다. 인용한 줄을 열어 확인했습니다: active-decisions.md:33-34(예약 작업 변경은 사장 직접 입력), 통합점검 지시문 v3.12.24:176(기록 전 검증), auto_core_decide.py:771(compare 호출), :783(스키마 검사). 2행은 swing_shadow_ledger.py:50,167과 swing-widen-proposal:66을 확인했습니다. |

**G8-3 F1~F5 근거**
- **F1:** 제외 판정(:61-63)이 state_lines(:78)와 apply(:409-416, 443-445)에 걸립니다. 사실에 달린 칸은 더 막는 쪽으로만 덮고(:460-541, 579-587), 카드가 대신한 공통 별칭은 replaced로 찾습니다(:156-163, 407-408).
- **F2:** 격리 종목 모양이 decide와 같습니다(:325-326 = decide:673).
- **F3:** load_symbol이 load_corporate_actions 결과를 받습니다(:319-323, test:419-443).
- **F4:** apply가 충격 관문·계좌 RREC·매수 요건 4·5칸을 덮습니다(:471-587).
- **F5:** 새 키를 만들지 않고(:544-551, test:756-759), compare 결과가 전부 B1이고 COMPARE_SCHEMA 오류가 0인지 보는 시험이 있습니다(test:709-760).

**병합은 막지 않지만 알아 둘 점 2가지**
- **인용 줄 2줄 차이:** 1행 ⑤ 칸의 `auto_core_decide.py:778`은 '판정 대조 5일 — 완료 판정 필요' 문구 줄입니다. 칸이 말하는 '판정 차이 n건' 문구는 같은 if/elif 안의 780행입니다. 이 표는 기준 커밋의 지시문에 있어 Builder가 이 worktree에서 고칠 수 없습니다. 보고서도 같은 번호를 옮겨 적었으니 Cowork가 나중에 문서만 고치면 됩니다.
- **2행 ③⑤ 칸에 원문 위치가 없음:** 2행 ③⑤는 인용 없는 설명 문장입니다. 2행은 이 작업이 만드는 산출이 아니라 기존 장부에 미칠 영향을 적은 행이고, 이 diff는 그 보관본을 바꾸지 않아서 막는 항목으로 보지 않았습니다.

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:93-186,232-352,590-640"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/ic-corecalc3/changed-files.txt:1-3; checks.json:89-94"}, {"id": "G3", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:144-150 (buy_requirements c[3],c[4] only); no order or Kiwoom calls in diff.patch"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:634 (only write, --out); :283-306 fail-closed FAIL"}, {"id": "G5", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/ic_core_values.py:290; manage-us-stock-strategy/tests/test_ic_core_values.py:288-296"}, {"id": "G6", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_ic_core_values.py:168-760; checks.json:120-132 (26 ran, no skip)"}, {"id": "G7", "result": "PASS", "evidence": "checks.json:96-97; no authority-marker text in diff.patch"}, {"id": "G8-1", "result": "PASS", "evidence": "diff.patch:1,92,771 (3 new files)"}, {"id": "G8-2", "result": "PASS", "evidence": "ic_core_values.py:116-121 = auto_core_decide.py:1081-1085; :132-140 = auto_core_decide.py:1142-1154; :144-148 placeholders as spec; report (d)1,(d)3"}, {"id": "G8-3", "result": "PASS", "evidence": "ic_core_values.py:61-63,156-163,325-326,319-323,460-587; test_ic_core_values.py:577-760"}, {"id": "G8-4", "result": "PASS", "evidence": "ic_core_values.py:600-614 (one read, same bytes), :634 (only write)"}, {"id": "G8-5", "result": "PASS", "evidence": "test_ic_core_values.py:209,220-234,389-417"}, {"id": "G8-6", "result": "PASS", "evidence": "checks.json:120; docs/claude/ic-corecalc-report.md:7-85"}, {"id": "G9", "result": "PASS", "evidence": "task-prompt.md:106-111; docs/claude/active-decisions.md:33-34; docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt:176; auto_core_decide.py:771,783; docs/claude/swing_shadow_ledger.py:50,167; docs/claude/swing-widen-proposal-2026-11-19.md:66 (non-blocking note: :778 is the streak-complete line, the judgment-difference text is :780 in the same branch)"}], "min_fixes": []}
```

VERDICT: PASS

## 병합

- 병합 시각(UTC): 2026-12-05T09:21:32Z
- 병합 커밋: `28b16c6a97a186ed772bba5f7049fe521537f187` · 방식: ff

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/ic-corecalc3/ 의 원본 기록입니다.)
