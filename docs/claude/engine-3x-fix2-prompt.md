---
id: engine-3x-fix2-prompt
title: "지수 엔진 — 켜기 전에 고칠 네 가지(1부 만들기 · 2부 검사)"
date: 2026-12-24
status: "준비됨, 착수 승인 전. 착수는 사장 카드로 따로 받는다. 순서 = 하루 매수 주문표 1장(buy-joint-1223) 뒤, 시작 카드 앞. 병합·정책 적용·시작·주문 승인이 아니다"
class: "authority(K3) — 수동 경로. 개발 큐에 넣지 않음"
source: "docs/claude/engine-3x-judge-report-2.md 8절 참고 1·2·3·5(357a51ea…) · 변경안 2-2·2-3절 · 앞 지시문 engine-3x-builder-prompt.md, engine-3x-fix1-prompt.md"
review: "[등급 A] 조언(Opus) 8건 — 결론 바뀜 3 · 정정 5 · 미반영 0. 결론이 바뀐 셋: 장부에 옛 수량이 확정된 채 남는 분할일(counted_as_of) · 더 오래된 월말의 '아래'를 끌어오던 것(old) · 앞 칸을 둘로 나눔(previous와 prior)"
authority: "주문 권한 없음 · 수량 권한 값 변경 없음 · 키움 호출 없음 · 상태·일지·원장·예약 쓰기 없음"
---

## 왜 고치나

지수 엔진은 2026-12-24 11:02 KST에 **꺼진 채** 합쳐졌다(`2cdd545`). 다시 검사는 PASS였고, 막지 않는 참고 가운데 넷을 켜기 전에 고친다. 엔진이 꺼져 있는 지금은 회사 결과에 아무 영향이 없다.

| 참고 | 지금 | 고친 뒤 |
|---|---|---|
| 1 | 들고 있는 지수 상품이 분할되고 기록이나 증권사 수량이 며칠 늦으면, 총자산이 반이나 3분의 1로 보여 **없던 '끄는 선 멈춤'이 적힌다.** 분할을 적어도 안 풀린다. 장부에는 거래일마다 확정 줄이 생기므로 분할일에 옛 수량으로 확정된 줄이 남고, 그날 총자산은 틀린 채 굳는다. TQQQ면 없던 'TQQQ 모두 팔기'까지 나온다 | ㉠ 분할이 의심되는 날부터 그 상품을 든 날의 값이 섞이면 그날은 날짜 칸을 적지 않는다(QQQ든 TQQQ든). 안 들고 있는 상품의 의심은 진짜 멈춤을 막지 않는다. ㉡ 분할을 적었는데 장부 수량이 시행일 앞과 똑같으면 수량이 아직 안 온 것으로 보고 그날 총자산을 '못 잼'으로 둔다. ㉢ 지수 두 상품은 하루 45% 이상 움직이면 정수배가 아니어도 분할을 의심한다(TQQQ는 분할일에도 3% 넘게 움직이는 날이 흔하다) |
| 2 | 평균 날 수를 바꿔 확인한 날 종가 하나가 빠지면, 나와 있던 **TQQQ 팔기가 사라지고 상한 3.0이 돌아온다** | 새 평균으로 아직 못 잰 월말은 옛 평균으로 나온 판정을 본다. 마지막 판정이 '아래'면 팔기를 거두지 않는다. 새 평균으로 재지면 그 답을 쓴다. 안내 글 대신 코드로 막는다(사장이 날을 고를 필요가 없다) |
| 3 | decide가 쓰는 '바로 앞 칸'은 모양을 안 본다. 손으로 망가뜨린 칸 하나가 decide를 FAIL로 만들고 다음 날도 FAIL이다 | 할 일을 셈할 때는 모양이 맞는 가장 가까운 앞 칸을 쓴다. 실패한 날 옮기는 칸은 지금 그대로 바로 앞 칸이다(망가졌으면 '할 일을 직접 확인' 글) |
| 5 | '끄는 선을 못 잼'이 날마다 같은 글이다 | 며칠째인지, 어느 날 무엇이 빠졌는지 적는다 |

사고파는 규칙은 바뀌지 않는다. 승인된 글(변경안 2-2절 '끄는 조건은 자료 이상도 막지 않는다', 2-3절 '멈춤은 사장이 풀기 전에는 풀리지 않는다', 고침 1 지시문 '수량이 틀렸을 수 있는 날의 값은 처음부터 적지 않는다')에 코드를 맞춘다. 배수 3배, 끄는 선 40%, 관문 빼기, MOC는 그대로다.

고침 넷과 따로, 엔진 파일을 '승인해야 병합되는 파일' 목록에 넣는다(2026-12-24 13시 KST 더함, 막는 쪽으로만 바뀜). 착수 카드와 병합 카드에 이 한 줄을 적는다. 작은 덧붙임이라 조언은 다시 받지 않았고, 목록을 읽는 코드와 시험을 원문에서 확인했다.

새로 정한 자료 점검 값이 둘 있다. 지수 두 상품의 분할 의심에서 정수배 조건을 뺀 것(45% 이상이면 의심)과, 수량이 늦다고 보는 기간 14일이다. 착수 카드에 이 둘을 적는다.

```
노출 검토(06:15, 07:45)
   분할 의심 + 그날부터 들고 있던 상품 → 오늘은 날짜 칸을 안 적음(loose)
   분할 뒤 안 바뀐 장부 수량 → 그날 총자산은 못 잼(why = SPLIT)
   총자산을 못 잰 까닭(why) → 며칠째(stop_unmeasured) · 까닭(stop_why)
        ↓ 검토 파일의 engine.replay
decide(07:45)
   모양이 맞는 앞 칸(prior) → 할 일 한 줄 → 폰
        ↓ loose면 날짜 칸 다섯은 비움
오늘 decision.json → 내일의 앞 결과(records: 옛 평균의 판정도 읽음)
```

# 1부. 만들기(Builder)

## 시작 확인 (하나라도 다르면 시작하지 않고 보고)

1. 착수 카드가 오늘(KST) 눌렸고 시작 글에 그 메시지 id가 있다.
2. 새 worktree. 기준은 작업 브랜치 `codex/master-recovery-expansion`의 그때 HEAD이고 `2cdd545fb91f4573a70bb8b4c1589974644ae3c0`를 품고 있다. buy-joint-1223이 병합됐거나, 사장이 순서를 바꾼 카드가 있다.
3. 아래 파일의 git blob이 병합 때와 같다(`git rev-parse HEAD:<경로>`). 다르면 멈춘다. `auto_core_decide.py`만은 앞 작업이 바꿨을 수 있다. 그때는 `_engine_carry`, `_no_new_session` 안 `growth_engine`을 다루는 줄, `decide` 안 `carry["engine"]` 줄이 `2cdd545`와 같은지 본다.

   | 파일(`manage-us-stock-strategy/` 아래) | blob |
   |---|---|
   | `scripts/growth_engine.py` | `5f1869fce0ebb4d1830b7f49de9084a11850ba3c` |
   | `scripts/growth_engine_inputs.py` | `6f84c9d5d97417e4ade5e22350b22ff3f534969f` |
   | `scripts/auto_core_decide.py` | `3a696823916112ec130681209f747abc9fdade82` |
   | `scripts/portfolio_exposure.py`(고치지 않음, 부르는 자리 확인용) | `e526b6ac2906e73c68697b3252b985062f2d8c4a` |
   | `schemas/portfolio-exposure-review.schema.json` | `f2e31e40a60c457d3ca1cb06a77182e288d042dd` |
4. 본 저장소 작업본의 아래 파일이 있고 sha256(LF 기준)이 같다. 폴더는 `E:\사업\##금동한\코덱스저장소\docs\claude\`이다. 이 글의 sha256은 시작 글의 값과 맞춘다.

   | 파일 | sha256 |
   |---|---|
   | `engine-3x\growth_engine.py`(6판) | `459265837bf5d5a6d41bb0758195f44151fd4de49f8190c3b2ad33de5eefa472` |
   | `engine-3x\test_growth_engine.py`(6판의 시험) | `95b7501be2cd24b7d46d99d739d39bf9e3ae3d8a0269cc53f403d74684c51ea1` |
   | `engine-3x-fix2\v6-to-v7.diff` | `5d7eb049a7da97ffc74cf7a446e17fa8e3c2ed7285cb75edd6521ec9c5a64239` |
   | `engine-3x-fix2\inputs_fix.py` | `6a6a2bc8d06d9b5cdbe0a14899eae3a6de9ebfca9d37b288c6dab4aeea1603ee` |
   | `engine-3x-fix2\test_inputs_fix.py` | `5edd8dc759979e836c135af93f42fc45043dfda131eff98332d126832da7bfae` |

   7판 만들기: 자기 임시 폴더에 6판 두 파일을 LF로 베끼고 그 폴더에서 `git init` 뒤 `git apply --unidiff-zero <diff의 절대 경로>`. 나온 두 파일이 `1d31c7cbd02874b63117d74f480b29ff394032d3354c368bc4fa5a824ca585ad`(growth_engine.py), `cd8fa84325ef9c66f76c167270a71c4079d741b1e64490ce42f38c65340e1b2f`(test_growth_engine.py)이어야 한다. 이 폴더에 `inputs_fix.py`와 그 시험, `engine-3x\growth-engine-qqq-closes-2026.json`도 베껴 `python test_growth_engine.py`(130개)와 `python test_inputs_fix.py`(37개)를 한 번 돌린다. 본 저장소의 `docs/claude/engine-3x/`는 고치지 않는다.
5. `stock-strategy-system/growth_engine_start.json`이 없다. 있으면 멈춘다(켜진 뒤에는 이 지시문을 쓰지 않는다).
6. 만들기 지시문 `engine-3x-builder-prompt.md`의 '지킬 것'과 금지가 그대로 적용된다. 정책 파일 두 개, 회복 관문 문서, t2rc 두 파일, `.gitignore`, `auto-core-decision.schema.json`은 고치지 않는다.

## 바꿀 파일 (이 밖이 필요하면 멈춘다)

| 파일 | 할 일 |
|---|---|
| `scripts/growth_engine.py` | 6판 → 7판에서 바뀐 곳(`v6-to-v7.diff`)을 그대로 옮긴다: `NO_RECORDS`·`records_of`의 `old`, `KEPT`, `WHY`, `why_unmeasured`, `replay`의 `dark`·`stop_unmeasured`(며칠째 숫자, 0 = 쟀음)·`stop_why`, `standing`의 `known` 두 갈래와 `loose`(참/거짓 하나), `todo`의 못 잰 글과 날짜 칸 다섯. 회사 코드의 이름은 그대로 둬도 된다 |
| `scripts/growth_engine_inputs.py` | `inputs_fix.py`를 옮긴다. ① `split_suspects`: 이웃한 두 종가가 `auto_core_bars.SPLIT_MOVE_MINIMUM`(45%) 이상 움직이면 의심(정수배 조건 없음). `auto_core_bars.py`는 고치지 않고, 다른 종목의 점검도 그대로다. ② `counted_as_of`와 `LATE_DAYS = 14`를 새로 둔다. ③ `build_days`: 장부의 들고 있는 종목마다 `counted_as_of`를 구한다. 하나라도 시행일 앞으로 돌아가면 그날 `equity`는 `revalued`에 값이 있어도 None이다. `_split_quantity`에는 `snapshot["as_of"]` 대신 이 날짜를 준다. ④ `build_days`: `why`를 넣는다. 총자산이 있으면 None. 없으면 `skipped_sessions`에 있는 날은 `"HOLD"`, 수량이 안 온 날은 `"SPLIT:<시행일>"`, 그 밖에는 `(lines.get("reasons") or [])`에서 `LINE_EVALUATION_ON_HOLD`를 뺀 첫 글(없으면 None). ⑤ `_well_formed`: 비율은 `type(ratio) in (int, float) and 0 <= ratio < 1000000`(NaN·무한대·아주 큰 정수가 모두 걸러짐, `math.isfinite`는 뺌) |
| `scripts/auto_core_decide.py` | ① `_engine_cell_ok(decision, cell)`: 그 칸을 넣었을 때와 뺐을 때 `validate_instance(…, DECISION_SCHEMA)`의 오류가 같고 **그리고** `growth_engine_inputs._well_formed(cell)`이 참이면 참, 예외면 거짓(400자리 정수는 스키마를 통과하므로 둘 다 본다). 앞 날 칸을 볼 때 `decision`은 그 날의 기록이다. ② `carry["engine"]`: `previous`는 지금 그대로(30일 안 가장 가까운 칸). `prior`를 더한다: 같은 30일에서 가까운 것부터 보아 `_engine_cell_ok`인 첫 칸, 없으면 None. ③ `engine_cell(…, previous=…)`를 부르는 한 곳만 `prior`를 준다. ④ `_engine_carry`는 그대로 `previous`를 쓴다(망가졌으면 지금의 마지막 글). 스키마 견줌만 `_engine_cell_ok`로 바꿔 두 번 쓰지 않는다. ⑤ `_no_new_session`: `source`의 엔진 칸이 `_engine_cell_ok`가 아니면 `hold_over`를 부르지 않고 칸 없이 그 마지막 글을 낸다. 엔진 칸이 하나도 없는 날에는 `_engine_cell_ok`를 부르지 않는다(꺼짐 = 지금) |
| `schemas/portfolio-exposure-review.schema.json` | `engine.replay`에 `loose`(참/거짓), `stop_unmeasured`(0 이상 정수), `stop_why`(글 또는 null)를 더하고 `required`에 넣는다. 까닭: `todo`가 이 셋을 읽는다 |
| `tests/test_growth_engine.py` · `tests/test_growth_engine_decide.py` | 아래 시험을 있는 파일에 더한다. 있는 시험의 기대값은 고치지 않는다(분할 의심 날 날짜 칸 다섯이 모두 null이기를 바라는 시험도 그대로 통과해야 한다) |
| `docs/claude/engine-3x-report.md`(저장소 맨 위) | 끝에 '고침 2' 절 |
| `tools/dev_pipeline/authority-paths.txt`(저장소 맨 위) | 끝에 덧붙이기만: 빈 줄 1 + 주석 `# Index engine (engine-3x-fix2)` + `manage-us-stock-strategy/scripts/growth_engine*.py` + `manage-us-stock-strategy/tests/test_growth_engine*.py`. 있는 줄과 줄바꿈(CRLF)은 그대로. 까닭: 이 목록에 없어 엔진 파일만 바꾸는 개발 큐 작업이 '일반'으로 갈리고 사장 승인 없이 병합될 수 있다(`devpipe.py` `authority_reasons`, code-review-2026-12-24.md 4-5). 엔진 밖의 파일은 여기서 더하지 않는다 |

decision.json의 엔진 칸 모양은 바뀌지 않는다. 바뀌는 것은 `line` 글과, 날짜 칸이 null이 되는 조건뿐이다.

## 시험 (새로)

시제품에서 7판에 더한 시험과 `test_inputs_fix.py`의 모양을 옮기고, 실제 `decide()`와 실제 폰 알림 스크립트(read.py)를 도는 틀에 아래를 더한다.

1. **실제 장부 모양**으로 한다: 거래일마다 확정 줄이 하나 있고, 분할일(과 그 뒤 0~2거래일)의 줄은 옛 수량이다. QQQ 2:1과 TQQQ 3:1 둘 다, 그날 상품이 0%·+8%·−8% 움직인 경우까지. 분할을 적기 전: `halted_on`·`ratio_on`이 null이고 줄에 '분할 의심'이 있다. 적은 뒤: 없던 멈춤·TQQQ 팔기·`BOOST_UNPLANNED`가 어느 날에도 없고, 수량이 올 때까지 '끄는 선을 못 잼(<시행일> 분할 뒤 잔고 대조가 아직 없음)', 온 날부터 정상이다. 사장의 `REARM_NEW_BASE` 없이 풀린다. 분할한 날 일부를 팔아 수량이 우연히 같으면 14일 뒤부터 다시 잰다.
2. TQQQ 보유 중 끄는 선에 닿은 날 QQQ 분할 의심이 함께 있으면 `halted_on`이 적힌다. 거꾸로 QQQ만 든 날 TQQQ 분할 의심도 막지 않는다.
3. 정책의 `sma_sessions`를 바꾸고 `RULES_OK`를 적은 날 QQQ 종가 하나가 빠짐, TQQQ 팔기가 나와 있음: 06:15 노출 검토에 상한 3.0이 없고 폰 첫 줄이 TQQQ 팔기, 며칠째가 이어짐. 종가가 돌아와 새 평균이 '위'면 거두고 그 말을 한다. 판 다음 날에는 'QQQ 사기'가 이어진다. 11월 '아래'·12월 '위'에서 멈춘 뒤 `REARM_NEW_BASE`와 평균 바꿈을 같은 날 하고 종가가 빠져도 TQQQ 팔기가 나오지 않는다.
4. 바로 앞 칸의 `sell_all`이 null, `due_day`가 글자, `names`가 빔, `stop_ratio`가 400자리 정수, 모르는 칸이 하나 더 있음: decide가 FAIL하지 않고 그 앞의 멀쩡한 칸으로 잇는다. 같은 날이 kill switch나 T1 FAIL이면 '할 일을 직접 확인'이 나온다. 휴장 다음 날에 앞 칸이 그렇게 깨졌으면 지금은 FAIL이고, 고친 뒤에는 OK이며 같은 글이 나온다. 다음 날도 멀쩡하다.
5. 앞 칸을 무작위로 깨뜨리기 300번 이상: 엔진 때문에 FAIL이 되는 날 0, TQQQ 사기나 상한 3.0이 멀쩡할 때보다 더 나오는 날 0.
6. TQQQ 종가가 하루 빠진 채 4거래일: 폰 줄에 `끄는 선을 못 잼, 4거래일째(<날짜> 3배 상품 종가가 빠짐)`. 다른 종목의 종가가 빠졌으면 그 이름이 줄에 없다. 입출금 확인을 기다리는 날의 글도 본다.
7. 꺼짐: 엔진 칸도 시작 기록도 TQQQ도 없으면 `_engine_cell_ok`가 한 번도 불리지 않는다. 있는 OffTests 그대로 통과.
8. 자료가 온전하고 분할 의심과 설정 변경이 없으면 decision.json의 **`growth_engine` 칸**이 `2cdd545`의 코드와 글자까지 같다(못 잰 날의 `line`만 다름). 검토 파일에 새 칸이 생겨 `review_id`가 바뀌므로 decision.json 전체를 견주지 않는다. 시제품의 두 판을 견준 방법: 날마다 이어 돌리기 1,400번 × 14일, 씨앗 4개.

돌릴 것: `test_growth_engine*.py` · `test_portfolio_exposure*.py` · `test_run_portfolio_exposure_review*.py` · `test_auto_core*` · `test_t2rc*` · `validate_schema_contracts.py` · 권한 목록을 읽는 `test_dev_pipeline.py`·`test_gemini_room_io.py`·`test_gemini_d2_box.py`. 실패하면 실패한 것만 다시 돌린다. 시작 전에 기준 코드에서 같은 묶음을 한 번 돌려 **실패 이름 목록**을 보고에 적는다. 07:35~08:45 KST와 06:00~06:40 KST에는 돌리지 않는다.

## 보고

`docs/claude/engine-3x-report.md` 끝에 '고침 2(날짜)': 바뀐 줄 표와 sha256(LF 기준) · 시험 수와 새 실패 · 시제품 7판과 달라진 곳과 까닭 · 스스로 정한 곳. 마지막 줄 `BUILDER_STATUS: DONE` 또는 `BLOCKED`. 커밋은 1개, 전체 해시를 마지막 답에 적는다.

# 2부. 검사(Judge, 만든 세션과 다른 세션, 읽기 전용)

`docs/claude/engine-3x-judge-prompt.md`의 규칙과 금지가 그대로 적용된다. 쓰는 파일은 본 저장소 `docs/claude/engine-3x-judge-report-3.md` 하나다. 체크아웃을 바꾸지 않는다. worktree 없이 본 저장소 폴더에서 열렸으면 Builder worktree에서 시험만 돌린다.

1. 커밋 부모와 바뀐 파일이 1부 표 안에만 있다. 정책 값·회복 관문 문서·t2rc 두 파일·decision 스키마가 그대로다. `authority-paths.txt`는 앞부분이 바이트까지 그대로이고 끝에 엔진 두 줄만 늘었으며, 두 줄이 엔진 파일 넷 이상(코드 2, 시험)에 실제로 맞는지 `glob_to_regex`로 본다.
2. 참고 1·2·3·5를 **스스로 만든 입력으로** 실제 decide와 read.py로 다시 돌린다. 앞 보고 3·4·8절의 표에 있던 줄을 모두 넣는다.
3. 반대쪽 틀림을 찾는다. ㉠ 적어야 할 진짜 멈춤·도달이 안 적히는 길(분할 의심이 오래 남은 동안, QQQ에서 TQQQ로 옮긴 뒤, 기준 날이 의심 날인 때, `counted_as_of`가 진짜 수량을 옛 수량으로 잘못 보는 때). 분할이 아닌 진짜 45% 하락에서 멈춤과 팔기가 나오는지. ㉡ 옛 평균의 판정 때문에 거둬야 할 팔기가 안 거둬지는 길(REARM 뒤, 월말이 새로 온 뒤, 평균을 두 번 바꾼 뒤). ㉢ 앞 칸을 건너뛰어 며칠째가 틀리거나 나와 있던 팔기가 말없이 사라지는 길.
4. 새로 사기나 상한 3.0이 앞 코드보다 더 나오는 날이 있는지 무작위로 견준다. 하나라도 있으면 까닭을 적고, 참고 1의 의도(QQQ를 든 날의 틀린 멈춤을 안 적음)가 아니면 FAIL.
5. 꺼짐 = 지금: 최근 3일과 주문표가 나온 날 3일 이상을 기준 커밋과 새 커밋으로 돌려 같은지. 앞 칸 확인이 안 불리는지.
6. 금액·수량·다른 종목 이름이 새 글이나 검토 파일의 새 칸(`stop_why`)을 거쳐 폰으로 나가지 않는지.
7. 고칠 일은 아니지만 보고에 적을 것: QQQ 주문표가 '확인 대기'인 날 read.py 43행이 'TQQQ'가 든 엔진 줄을 지우는지(글자 'QQQ'가 'TQQQ' 안에 있음). 엔진이 켜진 동안 그런 주문표가 나올 수 있는 길이 있는지.
8. 전체 시험을 한 번 돌려 실패 이름을 Builder가 적은 기준 목록과 하나씩 맞춘다.

마지막 줄 `VERDICT: PASS` 또는 `VERDICT: FAIL`. PASS면 병합할 커밋의 전체 해시, 바뀐 파일 목록, 병합 카드에 적을 '함께 바뀌는 문서·정책'(이번에는 없음이어야 한다)을 적는다.

# 남는 한계 (고치지 않고 적어 둠)

- 분할일에 옛 수량으로 총자산이 작게 재지는 일은 S7 검토선(노출 검토의 고점 대비 하락)에도 모든 종목에 있다. 이번 범위 밖이다. 따로 올린다.
- 키움이 분할 뒤 새 수량을 며칠 만에 넣는지는 **확인 필요**. 국내 기사 하나는 분할 처리에 보통 2거래일이 걸린다고 적었다(news.bizwatch.co.kr/article/market/2025/12/12/0015). 14일은 이것보다 넉넉하게 잡은 값이고 사장 결정이 아니다.
- TQQQ가 분할 없이 하루 45% 넘게 떨어지면 분할 의심이 평균 날 수(200거래일) 동안 남아 그동안 날짜 칸을 적지 않는다. 멈춤과 팔기는 날마다 다시 계산되어 그대로 나오고, 줄에 '팔기 전에 보유 수량부터 확인'이 붙는다.
- QQQ 주문표가 '확인 대기'인 날 폰 알림 스크립트가 엔진 줄을 지울 수 있다(2부 7번). 예약 스크립트라 고치려면 승인이 따로 필요하다. 고친 초안(코어 알림 v2.6, link-redesign-2026-12-24.md 안 ②)이 있고 12/26~12/29에 승인 카드가 올라간다. 들어간 뒤면 2부 7번은 새 판에서 엔진 줄이 남는지만 본다.
