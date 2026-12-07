---
id: ceo-mask2-builder-prompt
title: 사장 운영 대시보드 추출기 — '금액+단위+조사'(예 "1,250,000원을"·"50만원을"·"20달러에")도 [금액]으로 가린다
date: 2026-12-07
class: 일반 변경(dev-run class general)
source: docs/claude/code-review-2026-12-06.md 1절 N-2·4절 #2
authority: 권한 표지 4종 줄 변경 없음 · 주문 경로 없음 · 정책·상태 파일 쓰기 없음 · 키움 호출 없음 · 네트워크 없음
approval: 사장 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX954TPZG1g3WRMxew26BJ7rY "N-1 + N-2 착수" 2026-12-07 00:30:30 KST(code-review-2026-12-06.md 7절)
weekly_user_touch: 1 (READY_TO_MERGE 뒤 사장 PowerShell `.\tools\dev-merge.ps1 ceo-mask2` 1회 — 승인 장소 표 3행. 병합 뒤 Library 사본 교체는 아래 연결표 2행)
rerun_of: "ceo-mask — 2026-12-07 10:48 KST BLOCKED(docs/claude/dev-runs/ceo-mask.md). 코드·시험은 Judge가 맞다고 봤으나(G1), 보고에 넣으라고 한 작업 트리 sha256을 Builder 환경이 해시 명령 자동 거부로 못 잼. 이 판은 sha256 요구를 빼고, 시험·diff stat을 직접 돌려 싣는 것을 미리 적었다"
---

```dev-run
{"task_id": "ceo-mask2", "class": "general", "builder_model": "sonnet", "builder_effort": "high", "max_turns": 50, "builder_timeout_min": 30, "allowed_paths": ["manage-us-stock-strategy/scripts/ceo_view_extract.py", "manage-us-stock-strategy/tests/test_ceo_view_extract.py", "docs/claude/ceo-mask2-report.md"], "target_tests": ["test_ceo_view_extract.py"], "commit_message": "fix(ceo-view): mask an amount followed by won and a Korean particle (e.g. 1,250,000 won + eul) that slipped past both the money and the bare-number patterns"}
```

## 목표

`manage-us-stock-strategy/scripts/ceo_view_extract.py`의 `mask()`(39~48행)는 관제판 작업 글의 금액·수량을 가린 뒤 사장 전용 대시보드 자료(`ops`)를 만든다. 그런데 "출금 1,250,000원을 확인"처럼 금액 뒤에 '원'과 한글 조사가 붙으면 아무 식에도 걸리지 않는다.
- MONEY 두 번째 식(23행)은 '원' 뒤에 한글이 오면 맞지 않는다(`(?![가-힣])`, 본래 뜻: "3원짜리" 같은 낱말을 금액으로 보지 않음).
- BIGNUM(29행)은 뒤에 '원'이 오는 숫자를 일부러 건너뛴다(MONEY가 잡는다고 보고).
- 둘 사이로 빠진다. 단위가 만원·억원·억·달러여도 같다: "50만원을 출금", "3억을 넘음", "30억원이", "1.5억원을", "20달러에 삼", "99원을"이 모두 그대로 나온다(12/7 같은 식을 옮겨 돌려 확인). "300만원이"는 숫자가 100 이상이라 BIGNUM이 숫자만 [숫자]로 바꿀 뿐이다.

12/7 01시 KST 기준 Library의 대시보드 자료(`/mnt/project-files/ceo-view-1201/dash/ds-ops.json`)에는 이 형태가 없었다. 앞으로 새어 나가지 않게 막는다.

## 바꿀 것

1. `ceo_view_extract.py` MONEY 두 번째 식(23행)을 고친다. 방법은 하나로 정한다: **모든 단위(만원·억원·억·원·달러·USD·KRW) 뒤에 한국어 조사가 오면 맞게 한다.** 지금의 `(?![가-힣])`는 '단위 뒤에 조사가 오거나, 한글이 오지 않음'으로 바꾼다. 조사 목록은 Builder가 정하되 적어도 을·를·이·가·은·는·의·에·에서·으로·로·과·와·도·만·까지·씩·이다·이고·이며·정도·가량·어치를 넣는다.
   - BIGNUM(29행)은 바꾸지 않는다('원'을 빼는 방법은 100 미만 숫자를 못 잡으므로 쓰지 않는다).
   - 정규식은 지금처럼 `\uXXXX` 이스케이프로 쓴다(파일 ASCII 전용, `test_source_hygiene`).
2. `mask()`의 순서·바꿔 넣는 글자(`[금액]`·`[수량]`·`[숫자]`)·`cut()`·출력 모양(rows·meta)은 바꾸지 않는다.

가려야 함(금액 부분이 정확히 `[금액]`이 되고 원래 숫자가 남으면 안 됨):
- "출금 1,250,000원을 확인", "5000원이 남음", "300원에 샀다", "1,000원으로", "2,500원과 3,000원", "1,234.5원은", "99원을", "50만원을 출금", "3억을 넘음", "30억원이", "1.5억원을", "20달러에 삼"

그대로 둠(결과가 입력과 같아야 함):
- "3원짜리"(기존 고정), "500원짜리", "오류 300 원인", "2 원인", "10개 원본", "120건 원문", 그리고 기존 `test_mask_keeps_years_versions_ids_and_counts`의 모든 문장
- 참고: "500원짜리"는 '짜리'가 조사 목록에 없어 MONEY에 안 걸리고, BIGNUM은 뒤의 '원' 때문에 건너뛴다. "오류 300 원인"도 '인'이 조사가 아니라 같다. 둘 다 지금처럼 남아야 한다.

## 시험 — `manage-us-stock-strategy/tests/test_ceo_view_extract.py`

1. 위 '가려야 함'·'그대로 둠' 문장으로 새 시험 함수 2개를 더한다.
2. 기존 `test_escaped_text_matches_pilot`(275~286행)은 정규식 글자를 파일 위쪽 `PILOT_MONEY`·`PILOT_BIGNUM` 상수(37~42행 부근)와 비교한다. 고친 식에 맞춰 **그 상수만** 새 글자로 바꾼다. 상수 위 주석에 한 줄을 더한다: "ceo-mask 2026-12-07: 원+조사 가리기로 바뀜(시범 명세 docs/claude/ceo-view-builder-prompt.md 95행은 옛 판)".
3. 그 밖의 기존 시험 함수와 단언은 바꾸지 않는다. 실패하면 고치지 말고 BLOCKED로 보고한다.
4. 테스트 명령은 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_ceo_view_extract.py"` 글자 그대로. 전체 테스트는 돌리지 않는다.

## 지켜야 할 것 (어기면 Judge FAIL)

1. diff는 `ceo_view_extract.py`, `test_ceo_view_extract.py`(새 시험 2개와 PILOT 상수·주석 1줄), 보고뿐이다.
2. 권한 표지 4종 글자가 들어간 줄을 만들지 않는다(시험 표식 포함). 네트워크·키움·관제판·대시보드를 부르지 않는다.
3. 두 파일 모두 git i/lf · 작업 트리 CRLF다. 줄바꿈을 지키고 보고에 `git diff --ignore-cr-at-eol --stat`을 싣는다. `ceo_view_extract.py`는 ASCII 전용이다.

## 보고 `docs/claude/ceo-mask2-report.md`

- 고친 식(이스케이프 풀어 쓴 글자)과 고른 방법, 바꾼 줄(파일:줄).
- '가려야 함'·'그대로 둠' 문장의 실제 결과 표.
- 대상 시험 결과(Ran 수, 실패 0)와 `git diff --ignore-cr-at-eol --stat`. **둘 다 Builder가 직접 돌려 출력을 그대로 싣는다.** '예상'·'미실행'·'Judge나 다른 사람이 돌려야 함' 같은 문장과 손으로 따라간 예상 표를 남기지 않는다(ceo-mask 1차 Judge FAIL 이유). '가려야 함'·'그대로 둠' 결과 표도 시험이나 직접 실행한 출력에서 옮긴다.
- sha256은 적지 않는다. 해시 명령은 Builder 환경에서 자동 거부된다(ceo-mask BLOCKED). 병합 뒤 이 리뷰 스레드가 회사PC에서 재어 연결표 2행 담당에 넘긴다.
- 남은 위험: 단위 뒤에 조사 목록 밖의 낱말이 오면(예: '원짜리'처럼) 가리지 않는다. 조사 목록에 있는 글자로 시작하는 다른 낱말(예: '원이름')은 가려질 수 있다(과하게 가리는 쪽 — 안전한 쪽).

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 대시보드 자료 `ops`(가려진 rows·meta) | 사장실 코디네이터가 그날 첫 답 전에 Library 사본으로 뽑음(`docs/claude/ceo-view-refresh.md` 14행, 2절 31행 `python3 -I <스크립트> …`) | 사장 운영 대시보드 https://claude.ai/artifact/CvhWansKL4iexvFsZGskYb (같은 문서 10행) | 사장이 보는 화면에서 '원+조사' 금액이 [금액]으로 보임 | 화면 meta '뽑은 스크립트 sha256'(`ceo_view_extract.py` 131행)이 `ceo-view-refresh.md` 21행 값과 다르면 뽑지 않고 한 줄 알림(같은 문서 24행) | 연결 |
| 병합된 새 `ceo_view_extract.py` | 개발 큐 병합(이 작업) | `ceo-view-refresh.md` 23행: 병합 뒤 회사PC 파일을 Library 사본으로 바꾸고 21행 sha256을 새 값으로 고침 | Library 사본이 새 판으로 바뀌어야 1행이 새 가리기로 뽑힘 | 바꾸지 않으면 옛 판으로 계속 뽑힘(sha256은 옛 값끼리 맞아 알림 없음) — 그래서 병합 뒤 이 리뷰 스레드가 교체를 코디네이터에 넘긴다 | 끊김 — 메울 변경: 병합 뒤 Library 사본 교체·21행 sha256 고침 · 승인 경로: 이미 정한 절차(ceo-view-refresh.md 23행), 새 승인 없음 |

## Judge 확인 항목

1. diff가 위 '지켜야 할 것 1'의 범위뿐이다. 기존 시험 함수·단언이 그대로이고, 바뀐 기존 글자는 PILOT_MONEY·PILOT_BIGNUM 상수와 주석 1줄뿐이다.
2. '가려야 함' 12문장이 모두 `[금액]`으로 가려지고 '그대로 둠' 문장과 기존 유지 시험이 그대로다.
3. `mask()` 순서·바꿔 넣는 글자·출력 모양이 그대로다.
4. 대상 시험이 전부 통과하고, 파일이 ASCII다.
5. G9: 연결표 ②③⑤의 원문 행 대조 — ceo-view-refresh.md 10·14·21·23·24·31행, ceo_view_extract.py 131행.
