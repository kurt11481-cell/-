# ceo-mask2 보고 (Builder)

## 고친 식과 방법

- 방법: 모든 단위(만원·억원·억·원·달러·USD·KRW) 뒤에 한국어 조사가 오면 맞게 한다. 조사는 lookahead로만 보므로 조사 글자는 가려지지 않고 남는다("1,250,000원을" -> "[금액]을").
- 바꾼 곳: `manage-us-stock-strategy/scripts/ceo_view_extract.py:23` (MONEY 두 번째 식) 한 줄. `mask()`·BIGNUM·`cut()`·출력 모양은 그대로.
- 고친 식(이스케이프 풀어 쓴 글자):

```
\d[\d,]*(?:\.\d+)?\s?(?:만원|억원|억|원|달러|USD|KRW)(?:(?=(?:에서|으로|이다|이고|이며|정도|가량|어치|까지|씩|을|를|이|가|은|는|의|에|로|과|와|도|만))|(?![가-힣]))
```

- 조사 목록: 에서·으로·이다·이고·이며·정도·가량·어치·까지·씩·을·를·이·가·은·는·의·에·로·과·와·도·만 (지시문의 최소 목록 전부 포함).
- 시험 파일 `manage-us-stock-strategy/tests/test_ceo_view_extract.py`:
  - 35행 주석 1줄 추가, 37~40행 `PILOT_MONEY` 둘째 글자를 새 식으로 교체(PILOT_BIGNUM은 BIGNUM을 안 바꿨으므로 그대로).
  - 새 시험 2개: `test_mask_hides_amount_followed_by_unit_and_particle`, `test_mask_keeps_unit_words_that_are_not_amounts` (236행 근처, 기존 `test_mask_keeps_years_versions_ids_and_counts` 바로 앞).
  - 기존 시험 함수·단언은 바꾸지 않음.

## 결과 표 (새 시험 단언에서 옮김; 시험 통과로 확인됨)

가려야 함 — `ex.mask(입력) == 기대`, 그리고 결과에 숫자 없음:

| 입력 | mask 결과 |
|---|---|
| 출금 1,250,000원을 확인 | 출금 [금액]을 확인 |
| 5000원이 남음 | [금액]이 남음 |
| 300원에 샀다 | [금액]에 샀다 |
| 1,000원으로 | [금액]으로 |
| 2,500원과 3,000원 | [금액]과 [금액] |
| 1,234.5원은 | [금액]은 |
| 99원을 | [금액]을 |
| 50만원을 출금 | [금액]을 출금 |
| 3억을 넘음 | [금액]을 넘음 |
| 30억원이 | [금액]이 |
| 1.5억원을 | [금액]을 |
| 20달러에 삼 | [금액]에 삼 |

그대로 둠 — `ex.mask(입력) == 입력`: 3원짜리 · 500원짜리 · 오류 300 원인 · 2 원인 · 10개 원본 · 120건 원문. 기존 `test_mask_keeps_years_versions_ids_and_counts`의 모든 문장도 그대로 통과.

## 대상 시험 (Builder가 직접 실행)

명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_ceo_view_extract.py"`

```
.................
----------------------------------------------------------------------
Ran 17 tests in 0.078s

OK
```

Ran 17, 실패 0. (`test_escaped_text_matches_pilot`, `test_source_hygiene` 포함 통과.)

## git diff --ignore-cr-at-eol --stat (Builder가 직접 실행)

```
 .../scripts/ceo_view_extract.py                    |  2 +-
 .../tests/test_ceo_view_extract.py                 | 26 +++++++++++++++++++++-
 2 files changed, 26 insertions(+), 2 deletions(-)
```

(보고 파일 `docs/claude/ceo-mask2-report.md`는 새 파일이라 추적 전이므로 stat에 없음.) `git diff --stat`(줄바꿈 무시 없음)도 같은 수치라 CRLF가 유지됨. `ceo_view_extract.py`에 비ASCII 문자 0개(검색으로 확인).

## 하지 않은 것

- sha256은 적지 않음(지시문대로). 병합 뒤 리뷰 스레드가 회사PC에서 재어 연결표 2행 담당에 넘김.
- 전체 테스트는 돌리지 않음(지시문대로). 스키마 감사도 이 변경과 무관해 돌리지 않음.

## 남은 위험

- 단위 뒤에 조사 목록 밖의 낱말이 오면(예: '원짜리') 가리지 않는다.
- 조사 목록의 글자로 시작하는 다른 낱말(예: '원이름', '원만')은 가려질 수 있다(과하게 가리는 쪽 — 안전한 쪽).
