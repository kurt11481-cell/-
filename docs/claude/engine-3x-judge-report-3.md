---
id: engine-3x-judge-report-3
title: "지수 엔진 켜기 전 고침 2 — 따로 하는 검사 보고"
date: 2026-12-28
target: "worktree engine-3x-fix2 · 커밋 a56aed8b826d5bac09147d6a96dc120fb52eaa88 · 부모 b366c01b51d714f4bf7654052d9cff353fef1158"
yardstick: "engine-3x-fix2-prompt.md 1부(기준)·2부(검사 1~8), engine-3x-judge-prompt.md"
authority: "읽기 전용. 병합·켜기·주문 승인이 아니다. 고친 파일 없음(이 보고 하나만 씀)"
---

## 0. 결론

**FAIL.** 고침 네 가지는 지시문대로 움직이고 꺼진 동안의 결과는 옛 코드와 바이트까지 같다. 다만 **진짜 멈춤인데 이미 알린 'TQQQ 팔기'가 사라지거나 늦어지고 상한 3.0이 돌아오는 길이 두 개 새로 생겼다.** 둘 다 앞 코드에서는 팔기가 그대로 나온다. 2부 4번은 그런 날이 하나라도 있고 까닭이 '참고 1의 의도'가 아니면 FAIL이라고 정했다.

- 둘 다 엔진이 켜진 뒤의 일이다. 꺼진 채 합쳐도 회사 결과는 바뀌지 않는다.
- 둘 다 두세 가지가 겹쳐야 나온다. 이것을 '아는 한계'로 받아들일지는 사장 결정이고 검사자가 정하지 않는다.
- 나머지 항목에는 막을 것이 없다.

| 항목 | 결과 |
|---|---|
| 1 커밋·파일·보호 목록 | PASS |
| 2 참고 1·2·3·5와 앞 보고 3·4·8절 표 | PASS |
| 3 반대쪽 틀림 | **FAIL**(㉠에서 둘) |
| 4 앞 코드보다 상한 3.0·사기가 더 나오는 날 | **FAIL** |
| 5 꺼짐 = 지금 | PASS |
| 6 금액·수량·종목 이름 | PASS |
| 7 QQQ 주문표가 확인 대기인 날 | 보고만: 엔진 줄은 남는다 |
| 8 전체 시험 | PASS(새 실패 0) |

## 1. 반드시 고칠 것

### 1-1. 진짜 45% 넘는 급락 뒤, 이미 알린 팔기가 거둬지고 상한 3.0이 돌아온다

넣은 것: 분할 없음. 11/18에 TQQQ가 하루 −47%(QQQ −15.7%)라 끄는 선에 닿음. TQQQ를 아직 들고 있고 월말 판정은 '위'. 다음 날부터 11/18의 TQQQ 종가가 빠짐.

| 평가일 | 앞 코드(b366c01) | 새 코드(a56aed8) |
|---|---|---|
| 11/18 | 멈춤, TQQQ 팔기 1일째, 멈춘 날 적힘 | 멈춤, TQQQ 팔기 1일째, **멈춘 날 안 적힘** |
| 11/19(종가 빠짐) | 멈춤, 팔기 2일째, 상한 없음 | **'앞서 알린 TQQQ 팔기를 거둠, 오늘 자료로는 들고 감', 상한 3.0** |
| 11/20(종가 빠짐) | 팔기 3일째 | **팔기 없음, 상한 3.0** |
| 11/23(종가 돌아옴) | 팔기 4일째 | 팔기 **1일째**로 다시 시작 |

- 무작위 견줌(3절 4번)에서도 3일이 나왔다. 씨앗 3107의 11/23·11/24, 씨앗 5113의 12/11. 뒤의 것은 급락한 날(12/03)이 아니라 **일주일 뒤(12/10) 끄는 선에 닿은** 경우이고, 빠진 종가도 급락 앞의 날(12/01)이다. 곧 급락한 날부터 의심이 남는 동안의 진짜 멈춤은 모두 이 길에 놓인다.
- 까닭: `growth_engine_inputs.py` 140~147행은 45%만 보고 의심한다. `growth_engine.py` 336~338행이 `loose`를 켜고 480~481행이 날짜 칸 다섯을 비운다. 그래서 멈춘 날의 종가가 빠지면 되살릴 기록이 없다. 앞 코드는 −47%가 정수배가 아니라 의심하지 않고 멈춘 날을 적었다. −50%처럼 정수배에 맞는 급락에서는 앞 코드도 같은 약점이 있고, −44%에서는 두 코드가 같다.
- 왜 받아들인 한계로 보지 않았나: 지시문 '남는 한계'는 "멈춤과 팔기는 날마다 다시 계산되어 **그대로 나오고**"라고 적었다(122행). 종가가 하나 빠지면 이 말이 맞지 않는다. 변경안 100행 '끄는 조건은 자료 이상이 막지 않는다'와도 어긋난다. 첫 검사에서 반드시 고칠 것으로 잡은 '알린 팔기가 종가 하나 때문에 사라짐'과 같은 모양이다.
- 덧붙여, 의심이 남는 최대 200거래일 동안 '상태 모름'이 다시 켜기도 막는다. 팔고 나서 **새 시작 기록**을 써도 그대로다(11/20부터 다음 해 1/29까지 확인). 앞 코드는 막지 않았다. 덜 사는 쪽이지만 '남는 한계'에 적혀 있지 않다.
- 고치는 길(제안): 3배 상품의 하루 움직임이 1배 상품의 그날 움직임 × 3으로 거의 설명되면 분할로 의심하지 않는다. 진짜 분할일에는 1배 상품이 그만큼 움직이지 않는다. 이렇게 하면 200거래일 막힘도 함께 없어진다. 분할 시험 54가지와 이 절의 표를 시험에 넣는다.

### 1-2. 새 수량이 이미 온 뒤 일부를 팔아 옛 수량과 같아지면, 진짜 멈춤이 최대 14일 늦는다

넣은 것: TQQQ 2:1 분할(11/16)을 기록했고 새 수량도 그날 옴. 11/18에 절반을 팖(대금은 현금). 11/23에 끄는 선에 닿음.

| 평가일 | 앞 코드 | 새 코드 |
|---|---|---|
| 11/18~11/20 | 날마다 끄는 선을 잼 | '끄는 선을 못 잼(2026-11-16 분할 뒤 잔고 대조가 아직 없음)' — 사실이 아님 |
| 11/23 | **멈춤, TQQQ 팔기 1일째** | **팔기 없음, 상한 3.0** |
| 11/24, 11/27 | 팔기 2·3일째 | 팔기 없음, 상한 3.0 |
| 11/30 | 팔기 4일째(멈춤) | 월말 '아래'라 팔기 1일째 |
| 12/01 | 팔기 5일째 | 멈춤을 이제야 적음 |

- 까닭: `counted_as_of`(`growth_engine_inputs.py` 289~304행)는 그날 수량이 분할 앞과 같은지만 본다. 그 사이에 새 수량이 왔는지는 보지 않는다. 함수 설명(293행)은 '수량이 처음 바뀌면 스스로 끝난다'인데 코드는 그렇지 않다. 2:1 분할 뒤 절반을 팔면 수량이 정확히 같아지므로 억지로 만든 경우만은 아니다.
- 2부 3번 ㉠이 이름을 들어 찾으라고 한 길이다. 1부 시험 1의 '분할한 날 일부를 팔아 우연히 같으면 14일 뒤부터'는 새 수량이 한 번도 안 보인 경우이고 그대로 두면 된다(11/12 분할, 11/27부터 다시 잼을 확인).
- 고치는 길(제안): 분할 시행일 뒤 확정 줄 가운데 다른 수량이 하나라도 있었으면 '늦음'으로 보지 않는다.

## 2. 막지 않는 참고

1. **망가진 앞 칸과 빠진 월말 종가가 겹치면 팔기가 말없이 사라진다.** 팔기가 처음 나온 칸 하나를 망가뜨리고 다음 날 월말 종가를 빼면 새 코드는 '월말 판정 없음'만 말하고 상한 3.0이다(`sell_all` null, `names` 빔, `stop_ratio` 400자리). 앞 코드의 decide는 `sell_all` null이면 FAIL과 '할 일을 직접 확인'이었다. 파일을 지운 경우는 두 코드가 같고(앞 보고 참고 4), 노출 검토의 상한은 앞 코드도 3.0이었다. 4번 글자로는 이것도 걸리지만, 까닭이 승인된 참고 3 그대로라 이것 하나였다면 FAIL로 하지 않았다. 칸을 건너뛴 날에는 '앞 결과를 못 읽음, 할 일을 직접 확인'을 줄에 붙이기를 권한다.
2. **평균 날 수를 바꾼 날 종가가 빠지면 없던 팔기가 나올 수 있다.** 월말 판정이 줄곧 '위'인데도 새 평균으로 잴 수 있는 마지막 월말이 더 오래된 '아래'면 'TQQQ 모두 팔기 뒤 QQQ 사기'가 나왔다가(12/02·12/03) 종가가 돌아오면 거둬진다(12/04). 앞 코드도 똑같다. 파는 쪽이고 폰에 보인다. 다음 고침에 함께 넣기를 권하고, 그 전에는 평균 바꿈 확인을 종가가 온전한 날에만 한다.
3. **종가가 빠진 날을 사이에 두고 이틀 움직임이 합쳐 45%를 넘으면 잠깐 분할로 의심한다**(이틀 모두 약 −30%). 종가가 돌아오면 풀린다. 앞 코드도 정수배에 맞으면 같았다.
4. **모르는 까닭 글이 생기면** `why_unmeasured`(growth_engine.py 88행)는 가운데 글자가 10자일 때 그대로 적는다. 지금 나오는 까닭은 모두 그 자리가 날짜라(portfolio_exposure.py 805~826행) 새지 않는다. 날짜 모양인지 확인하면 더 안전하다.
5. 앞 보고 참고 6의 끊김 세 줄은 이번 범위 밖이라 보지 않았다.

## 3. 1부·2부 항목별

**1. 커밋.** 부모 위에 커밋 1개, worktree 깨끗함. 바뀐 파일 8개는 모두 1부 표 안이다(+679/−48). `alert_policy.json`, `auto_core.json`, 고정 종가 파일, 회복 관문 문서, t2rc 두 파일, `auto-core-decision.schema.json`, `.gitignore`, `portfolio_exposure.py`, `auto_core_bars.py`의 blob이 그대로다. `authority-paths.txt`는 앞부분이 바이트까지 같고 끝에 4줄(CRLF)만 늘었다. 두 무늬가 엔진 파일 6개(코드 2, 시험 4)에 맞는다. 지시 문서 5개와 시제품 5개의 해시가 모두 맞다.

**2. 참고 1·2·3·5.** 실제 decide와 read.py를 내 자료(실제 미국 달력, 만든 가격)로 새 코드와 앞 코드에서 나란히 돌렸다.

| 참고 | 돌린 것 | 새 코드 | 앞 코드 |
|---|---|---|---|
| 1 | TQQQ 2:1·3:1, QQQ 2:1 × 수량 늦음 0·1·3 × 그날 움직임 3가지 × 기록 시점 2가지 = 54가지 | 없던 멈춤·팔기·'할 일에 없던 3배' 0 | 틀린 칸 180 |
| 1 | 우연히 같은 수량 | 14일 뒤 다시 잼 | — |
| 1 | 다른 상품이 의심인 날의 진짜 멈춤(양쪽) | 적힘 | 한쪽 안 적힘 |
| 2 | 평균 바꿈 6가지(판 다음 날, 새 월말, 두 번 바꿈, 시작 기록 없음, 새 평균만 '아래') | 팔기 이어지고 재지면 거둠 | 팔기 사라지고 3.0 |
| 3 | 망가진 칸 17가지 × 다음 날·그다음 날·kill·T1 실패·휴장 다음 날 | FAIL 0. kill·T1 실패 날은 '직접 확인'(모양이 읽히는 3가지는 팔기가 이어짐) | 여러 가지에서 이틀 연속 FAIL |
| 5 | TQQQ 종가 4거래일 빠짐, 다른 종목 빠짐, 입출금 대기 | 며칠째·까닭 나옴, 다른 종목 이름 없음 | 날마다 같은 글 |

앞 보고 3·4·8절 표의 나머지 줄: REARM인데 멈춘 날 종가 빠짐 · 정지 뒤 같은 날 새 시작 · 월말 종가 고침(위↔아래) · 상품 바꿈(TQQQ→QLD) · 확인 전 평균 바꿈 · 시작 기록 없음 · 시작 기록 깨짐 · 앞 결과 모두 깨짐/지움 · 미래 날짜 폴더 · QQQ 종가 빠진 월말 '위' · 휴장 다음 날. 모두 앞 보고와 같은 답이고 새 코드와 앞 코드가 같다. 막힌 날 10가지와 온전한 날 1가지도 '위'·'아래' 모두 앞 코드와 글자까지 같다(사기는 온전한 날에만).

**3. 반대쪽 틀림.** ㉠ 1절의 둘. 자료가 온전하면 진짜 −47%에서 멈춤과 팔기가 날마다 나온다. 켠 날이 의심 날이면 기록 뒤 정상이다. ㉡ 거둬야 할 팔기가 남는 길은 못 찾았다. ㉢ 며칠째가 하루 적어지는 것은 확인. 말없이 사라지는 길은 2절 1번 하나.

**4. 무작위 견줌.** 새 코드와 앞 코드를 같은 씨앗으로 2,857일 돌렸다(종가 빠짐, 분할, 진짜 급락, 평균 바꿈, 망가진 칸, T1 실패를 섞음). 스키마 오류 0, 새 코드 FAIL 0(앞 코드 111). 새 코드만 3배를 여는 날은 164일이다.

| 까닭 | 날 |
|---|---|
| 자료가 온전한 판도 3배를 엶(앞 코드의 틀린 멈춤이나 FAIL이 없어짐) | 159 |
| 앞 코드는 분할로 틀린 멈춤이 남아 있었고 월말 종가가 빠짐 | 2 |
| **진짜 멈춤이 사라짐(1-1)** | **3** |

온전한 판까지 함께 돌린 2,469일 가운데 TQQQ **사기**가 온전한 판보다 더 나온 날은 0, 앞 칸을 망가뜨린 날(모두 129일) 가운데 상한 3.0이 더 나온 날도 0이다.

**5. 꺼짐.** 저장된 실제 자료의 사본으로 compare 모드를 두 코드에서 돌렸다. 12/23·12/24·12/25와 주문표가 나온 11/04·05·07·12·13·14·17·18, 모두 11일의 decision과 노출 검토가 바이트까지 같다. 12/26(휴장 다음 날)도 같다. 엔진 칸 없음, `_engine_cell_ok` 호출 0회. 11월 날들은 그날 저장된 노출 검토를 넣어 주문표가 1건씩 나오게 했다. 조회는 가짜 응답이고 키움은 부르지 않았다.

**6. 새는 글.** 새 코드의 폰 줄 2,091개에 두 지수 상품 말고 다른 종목 이름, 금액, 수량이 없다. `stop_why`에는 다른 종목 이름이 들어갈 수 있으나 검토 파일에만 남고, 폰 글은 '종가나 현금이 빠짐'이다. `stop_why`를 읽는 곳은 `todo` 한 곳뿐이다.

**7.** 지금 read.py(v2.6)는 확인 대기 종목이 있어도 엔진 줄을 지우지 않고 '확인 대기' 말만 덧붙인다. 'TQQQ' 안의 'QQQ'에도 걸리지 않는다. 엔진이 3배를 들고 있거나 켜기 할 일이 있으면 QQQ 주문표가 막히고, '대기' 상태에서만 나올 수 있다.

**8. 전체 시험.** 한 번 돌렸다(23:19~23:34 KST). 5,534개, 건너뜀 5, 실패 76. 실패한 것만 두 코드의 사본에서 다시 돌려 이름이 모두 같음을 확인했다. 75개는 worktree에 없는 파일이나 환경 때문이고, 1개는 만든 쪽 기준 목록의 `test_real_registry_is_schema_valid_and_every_hash_matches`(SOXL)다. 엔진·노출·t2rc·개발 큐 시험의 실패는 0. `validate_schema_contracts.py` PASS.

## 4. 따로 부탁받은 A~F

**A. 시험 3의 마지막 줄 — 막지 않는 참고(있던 규칙).**
- 멈춤이 이미 알려진 날: TQQQ 팔기가 이어진다. 평균을 안 바꾸고 종가가 다 있어도 똑같고 앞 코드와 글자까지 같다. 이번 고침이 만든 차이는 없다.
- 멈춘 날 실행이 실패한 날: 팔기가 나오지 않는다(지시문 글자대로). 단 빠진 종가가 9월처럼 오래된 날이면 없던 팔기가 나온다(2절 2번). 만든 쪽 설명처럼 '종가가 빠져도 안 나온다'고 넓게 말할 수는 없다.
- 판단: 멈춘 뒤 들고 있던 3배는 앞 3거래일의 할 일이 그것을 가리킬 때만 엔진 것으로 친다. 이 규칙은 앞 커밋에 있던 것이고 파는 쪽이다. 지시문의 그 한 줄이 규칙과 안 맞게 적혔다.

**B. 스스로 정한 곳.**

| 정한 것 | 판단 |
|---|---|
| 망가진 칸을 건너뛰면 며칠째가 하루 적음 | 맞음 |
| 입출금 대기와 늦은 수량이 겹치면 입출금이 먼저 | 맞음(1부 표의 순서) |
| QQQ를 든 날에는 '못 잼' 글 없음 | 맞음(있던 글의 조건 그대로) |
| 글 하나를 상수 `ENGINE_NOT_CARRIED`로 | 맞음 |

**C. 시험 약해짐 없음.** 두 시험 파일에서 바뀐 옛 줄은 맨 위 설명 글뿐이고 기대값은 그대로다. 건너뛴 시험 1개는 부모와 같은 것이다(가격 자료 파일이 저장소에 없음).

**D. 진짜 45% 급락.** 자료가 온전하면 멈춤·팔기가 날마다 나오고, 판 다음 날 'QQQ 사기'로 이어지고, REARM 날 멈춤이 풀리며 기준을 새로 잡는다. 끄는 선의 기준값은 바뀌지 않는다. 종가가 빠지면 1-1이다. 다시 켜기는 최대 200거래일 막힌다(1-1).

**E. 병합 다음 날 아침.** 꺼진 동안 바뀌는 것 없음(5번). 저장된 노출 검토 146개를 새 스키마와 옛 스키마로 봐도 결과가 모두 같다(17개는 두 스키마에서 똑같이 옛 모양). 독립 확인 스크립트는 바뀌지 않았고 그 시험이 통과한다. 12/29 낮에 합치면 다음 실행은 12/30(수) 06:15이고 12/29 미국 정규 거래일을 본다. 되돌리기는 이 커밋 하나의 `git revert`로 부모와 똑같은 상태가 된다. 본 저장소는 부모보다 문서 커밋 5개 앞서 있고(코드 변화 없음) 겹치는 파일이 없다.

**F. 승인 목록 2줄.** 새로 승인 대상이 되는 파일은 엔진 파일 6개뿐이다. 개발 큐와 문서 커밋 대기 목록은 비어 있다. 목록을 읽는 시험 셋이 통과한다. 준비 중인 exit-buy는 원래 수동 경로다. `auto_core_decide.py`의 기준 blob이 바뀌므로 그 지시문의 빈칸은 병합 뒤 채운다.

## 5. 확인 못 함·남긴 것

- TQQQ가 하루 45% 넘게 떨어진 날이 과거에 있었는지는 확인하지 않았다. 3배로 치면 QQQ가 하루 약 15% 떨어지는 날이다.
- 키움이 분할 뒤 새 수량을 넣는 데 며칠 걸리는지는 확인 필요(지시문과 같음).
- 시험이 worktree에 만든 캐시 파일 2개는 내가 지웠다. 지운 뒤 추적 밖 파일까지 3,592개가 시험 앞과 같다.
- 지금 고치지 않고 두 가지를 '아는 한계'로 받아들이면 나머지는 병합을 막지 않는다. 그 선택은 사장 결정이다.

## 6. 부모 뒤 바뀐 파일

`docs/claude/engine-3x-report.md` · `manage-us-stock-strategy/schemas/portfolio-exposure-review.schema.json` · `manage-us-stock-strategy/scripts/auto_core_decide.py` · `manage-us-stock-strategy/scripts/growth_engine.py` · `manage-us-stock-strategy/scripts/growth_engine_inputs.py` · `manage-us-stock-strategy/tests/test_growth_engine.py` · `manage-us-stock-strategy/tests/test_growth_engine_decide.py` · `tools/dev_pipeline/authority-paths.txt`

함께 바뀌는 문서·정책: 없음.

## 7. 전체 시험의 실패 이름 76개(두 코드가 모두 같음)

- `test_auto_core_decide.py` (1): test_real_registry_is_schema_valid_and_every_hash_matches
- `test_continuous_improvement_sidecar.py` (7): test_build_report_does_not_change_portfolio_or_operational_progress, test_duplicate_scheduled_run_does_not_double_count, test_manual_cannot_spoof_scheduled_eligibility, test_missing_deployment_provenance_is_unverified, test_non_manual_grade_contracts_are_unchanged, test_preopen_scheduled_provenance_never_counts, test_valid_postclose_scheduled_provenance_is_eligible
- `test_dev_pipeline_api_route.py` (2): test_repository_builder_switch_is_off, test_repository_switch_is_off
- `test_event_resolution_integration.py` (1): test_quantity_authority_and_portfolio_are_immutable
- `test_holding_baseline_observation_audit.py` (1): setUpClass
- `test_kiwoom_broker_shadow.py` (2): test_no_fill_inference_or_auto_apply, test_state_revision_is_bound
- `test_manual_portfolio_analysis.py` (2): test_03_broker_system_divergence_is_ephemeral_and_canonical_unchanged, test_05_protected_state_hashes_are_unchanged
- `test_materialize_kiwoom_session_aware_acceptance_candidate.py` (2): test_05_materialized_candidate_passes_binding_validator, test_12_allowed_drift_is_recorded_and_validates
- `test_mvll_canonical_volume_lineage.py` (1): setUpClass
- `test_nbis_v3_shadow_activation.py` (1): test_price_evidence_preserves_same_session_kiwoom_conflict
- `test_nbis_v4_kiwoom_price_authority.py` (2): test_live_price_artifact_schema_and_semantics, test_valuation_uses_kiwoom_and_no_double_count
- `test_portfolio_decision_dashboard.py` (1): test_real_historical_grade_b_fixture_is_schema_valid_but_has_no_plan
- `test_portfolio_decision_order_intent.py` (1): test_lmt_candidate_classification_is_verified_but_non_actionable
- `test_portfolio_reallocation_shadow.py` (2): test_independent_judge_recomputes_all_required_gates, test_quantity_order_and_portfolio_immutability
- `test_provider_limitation_audit.py` (1): setUpClass
- `test_test_only_scheduler_control_plane.py` (1): test_os_diagnostic_d_uses_harmless_launcher
- `test_v2_3_portfolio_strategy.py` (1): test_schemas_and_portfolio_state_immutability
- `test_v2_4_dual_phase.py` (1): test_portfolio_state_remains_immutable
- `test_v2_4_preopen_refresh.py` (1): test_cli_writes_valid_report_runtime_and_manifest
- `test_v2_6_12_holding_valuation_shadow.py` (35): test_act_01_atomic_per_ticker, test_act_02_wrong_prior_hash_rejected, test_act_03_old_baseline_remains, test_act_04_soxl_independent, test_act_05_nbis_incomplete_candidate_only, test_act_06_mvll_block_survives, test_act_07_baseline_path_traversal_rejected, test_act_08_baseline_path_is_portable_and_relative, test_comp_01_incomplete_cannot_hold, test_comp_02_unverified_cannot_add, test_comp_03_technical_from_overlay, test_comp_04_portfolio_fit_from_overlay, test_comp_05_hard_risk_priority, test_comp_06_raw_llm_signal_rejected, test_comp_07_live_strategy_preserved, test_comp_08_no_notification_runtime_input, test_comp_09_stateless_ticker_isolation, test_comp_10_quantity_null, test_comp_11_order_false, test_inv_01_portfolio_hash_unchanged, test_inv_02_strategy_version_unchanged, test_inv_09_no_order_endpoint, test_inv_10_no_fill_inference, test_mvll_04_mrvl_times_two_prohibited, test_mvll_07_complete_product_keeps_boundary_block, test_mvll_08_boundary_conflict_exact, test_mvll_09_valuation_cannot_bypass_boundary, test_link_02_stale_bundle_only_invalidates_link, test_link_05_ticker_local_failure, test_link_06_link_change_does_not_mutate_portfolio, test_soxl_03_soxx_times_three_prohibited, test_soxl_05_complete_valid_inputs_compile, test_soxl_06_activation_does_not_wait_for_other_tickers, test_soxl_07_activation_never_replays_historical_alerts, test_val_10_stale_snapshot_cannot_activate
- `test_v2_6_13_holding_event_completion.py` (1): test_event_completion_12_portfolio_and_authority_immutable
- `test_v2_6_3_free_web_new_buy.py` (1): setUpClass
- `test_v2_6_4_kiwoom_adapter.py` (1): test_portfolio_state_remains_unchanged
- `test_v2_6_5_kiwoom_replay_hardening.py` (1): test_pit_08_schema_and_portfolio_immutability
- `test_v2_6_7_session_aware_kiwoom_priority.py` (1): test_inv_01_to_05_strategy_and_threshold_files_unchanged_by_helpers
- `test_v2_6_8_finalized_postmarket_automation.py` (1): test_auto_10_portfolio_hash_remains_unchanged
- `test_v2_6_9_current_event_risk.py` (1): test_event_10_portfolio_immutable_and_hash_recorded
- `test_v2_6_holding_research_baseline.py` (1): test_hrb_22_portfolio_hash_unchanged
- `test_v2_6_integration.py` (1): test_int_10_portfolio_immutable_integrated_pipeline
- `test_validate_research_packet.py` (1): test_snapshot_fixture_declares_contract_version

VERDICT: FAIL
