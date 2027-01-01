---
id: recon-gap-builder-prompt
title: "대조 고침 (recon-gap) Builder"
date: 2027-01-01
class: "K3 수동 경로. 회사PC worktree Builder → 별도 읽기 전용 Judge → 병합은 사장 PowerShell. 개발 큐에 넣지 않음"
source: "docs/claude/recon-gap-proposal-2027-01-01.md. 착수 승인은 그 문서 0절 표(당일 KST 1회, 만들기와 별도 검사까지)"
status: "준비됨. 0절 표가 비어 있으면 착수 승인 없음"
authority: "정책·상태·원장·일지·예약·알림·대시보드 무변경 · 키움 호출 없음 · 자동 코어 실행 없음"
---

## 0. 시작 확인 (하나라도 다르면 시작하지 말고 `BLOCKED`)
1. 수정안 0절 표에 **오늘(KST)** 착수 승인 줄(카드 id·항목·계정·시각)이 있다.
2. 커밋 전 문서와 도구는 **본 저장소 절대 경로** `E:\사업\##금동한\코덱스저장소\docs\claude\`에서 읽는다(worktree에는 없을 수 있다). 시작 글에 적힌 sha256과 하나씩 맞춘다.
3. 기준 커밋 = 시작할 때 `codex/master-recovery-expansion`의 끝. 2027-01-01 18:20 KST에는 `6cc251c`이고 그 뒤로 문서 커밋만 붙을 수 있다. 5% 자리(브랜치 `worktree-entry-slot-a…`, 커밋 cc759703)는 **넣지 않는다.** 그 브랜치와 worktree는 건드리지 않는다. 이미 본 가지에 병합돼 있으면 그 위에서 시작해도 된다(겹치는 파일 없음). 아래 blob(앞 12자리)이 같아야 한다. `git ls-tree <기준> manage-us-stock-strategy/scripts/`처럼 **폴더 목록**으로 읽는다(`auto_core.py`가 글자로 든 명령은 자동 거부된다. 거부되면 이 방법을 쓰고 멈추지 않는다).

| 파일(manage-us-stock-strategy/) | 6cc251c | 고침 |
|---|---|---|
| scripts/auto_core_reconcile.py | 8729f39d5582 | 함 |
| scripts/run_portfolio_exposure_review.py | 45002b6c9941 | 함 |
| references/broker-snapshot-reconciliation.md | bafea5c2f91e | 함 |
| tests/test_auto_core.py | 90afb4f47e71 | 단언 1개 |
| scripts/cash_flow_evidence.py | dee554fce7ac | 안 함 |
| scripts/reconcile_broker_state.py | a7c88a5268ef | 안 함 |
| scripts/auto_core.py | 614d2697cc5f | 안 함 |

4. 자기 worktree에서 `git switch -C worktree-recon-gap <기준>`. 이미 자기 worktree로 시작했으면 그 안에서 한다.
5. 시작 전 시험(6절 '앞')을 코드 고치기 전에 잰다. 06:00~06:40과 07:35~08:45(KST)에는 시험을 돌리지 않는다.

먼저 읽을 것: CLAUDE.md(Hard safety · Change classes · Working rules) · 수정안 전체 · code-review-2026-12-24.md 4-3·4-4·4-9·4-11 · references/broker-snapshot-reconciliation.md의 I1~I5 절 · 견본 patch · 고칠 함수와 그 함수를 부르는 곳.

## 1. 목표와 원본
**목표**: 아침 대조가 기록 앞 체결과 날짜를 나눠 쓴다는 까닭만으로 멈추지 않는다. 지금 통과하는 아침은 수정안 4절 안전 조건 1의 두 예외 밖에서 글자까지 그대로다.
규칙의 원본은 수정안 2·4절과 이 글 3절이다. 둘이 다르면 멈추고 보고한다.
**견본**(출발점, 정답이 아님): `docs/claude/recon-gap/proto-v1.patch.txt`. `git apply --check <절대 경로>` 뒤 `git apply <절대 경로>`. 작업본이 CRLF라 안 들어가면 두 명령 모두 `git -c core.autocrlf=true apply …`로 한 번 더 하고(2027-01-01 본 저장소에서 `--check` 통과를 확인함), 그래도 안 들어가면 `BLOCKED`. 넣은 뒤 한 줄씩 읽고 원본과 맞추고, 견본과 다르게 한 줄은 까닭을 보고에 적는다.

## 2. 바꿀 파일 (이 표 밖은 고치지 않음)
| 파일 | 무엇 |
|---|---|
| scripts/auto_core_reconcile.py | 3절 A~D |
| scripts/run_portfolio_exposure_review.py | `PROPOSAL_GLOBS`에 사본 이름 하나 |
| references/broker-snapshot-reconciliation.md | I3 절 한 항목, 증거 구간, 같은 날 다시 돌리기 |
| tests/test_auto_core.py | 4절의 단언 1개 |
| tests/test_auto_core_reconcile_gap.py (새) | 5절 |
| docs/claude/recon-gap-report.md (새) | 8절 |

저장소 안은 LF, 작업본은 CRLF다. 한 파일 안에서 줄바꿈을 섞지 않는다. 코드와 시험의 새 줄은 ASCII만, 120자 이하.

## 3. 구현 요구
**A. 날짜를 나눠 쓰는 체결(4-3)**
1. `window_settlement`: 기록 뒤 체결만으로 지금 계산(`fill_settlement`)을 먼저 한다. 통과하거나, 실패 까닭 중 하나라도 `SHARED_DATE_REASONS` 다섯 밖이면 그 결과를 **그대로** 돌려준다.
   다섯 = FILL_SOURCES_DISAGREE · SETTLEMENT_OUTSIDE_FEE_RANGE · SETTLEMENT_QUANTITY_MISMATCH · SETTLEMENT_NOT_MATCHED_TO_FILLS · SETTLEMENT_BEFORE_FILL.
2. 다시 해 보는 순서: 같은 장의 기록 앞 체결 → 바로 앞 장부터 하나씩 더함(늦은 것 먼저). **모두 해 본다.** 모두 맞는 것이 둘 이상이면 현금이 서로 0.05달러(`SAME_CASH_USD`) 안에서 같아야 쓴다. 다르거나 어느 하나라도 `SETTLEMENT_AMBIGUOUS`면 맨 처음 결과다. 맞는 것이 없으면 결제 당일만 안 보이는 것, 그것도 없으면 **맨 처음 결과와 까닭**.
3. 결제일마다 전체 금액과 전체 수량을 지금과 같은 함수로 견준다. 현금에는 기록 뒤 몫만 센다: 사기·팔기 따로, 체결 금액(수량×가격) 비율.
4. 결제 당일: 전날 읽어 둔 금액이 안 맞으면, 기록 앞 체결을 되돌려 넣은 계산에서만 '아직 안 보임'으로 둔다. 기록 뒤 체결만의 계산은 지금처럼 어긋남이다(기존 시험 `test_a_carried_amount_that_does_not_match_holds_as_usual`이 지킨다). 되돌려 넣은 계산은 전날 금액이 **읽힌 뒤에** 오늘 결제될 수 있는 체결이 생겼으면 그 금액을 쓰지 않는다(`_read_too_early`). 남는 돈의 범위는 기록 뒤 몫으로 견준다.
5. 앞 장 읽기: I3가 1번의 까닭으로 멈출 때만, 한 실행에 한 번. 계획한 첫 주문일 앞 7일(`PRIOR_SESSION_DAYS`)의 월~금 ust21150, 그리고 그 날들과 계획한 날의 월~금 모두의 ust21610(이미 읽은 장은 빼고). 체결이 없는 날도 읽는 까닭은, 체결 줄이 빠진 날이 하루 합계에만 보이기 때문이다. I1에 넣지 않는다. 하나라도 못 읽거나, 답의 모양이 깨졌거나, 예외가 나면 지금 결과 그대로다.
6. 결제 목록의 새 칸 `counted_gross_sell_usd`·`counted_gross_buy_usd`는 몫이 나뉜 날짜에만 생긴다. 나뉘지 않은 날의 결과는 키까지 지금과 같다.
7. 기록 앞 체결을 되돌려 넣은 계산을 쓴 아침에는 `outflow_ledger`(ust21132, B2-N)를 부르지 않는다. 현금이 안 맞으면 `CASH_CHANGE_NOT_EXPLAINED` 하나로 멈춘다. 자동 인정의 폭을 넓히지 않기 위해서다.
8. 되돌려 넣은 계산에만 있는 조건(첫 계산에는 넣지 않는다. 넣으면 지금 통과하는 아침이 바뀐다):
   - 읽은 날 가운데 하루라도 하루 합계에 거래가 있는데 체결 줄이 없는 종목이 있거나, 앞 장의 체결 줄과 하루 합계가 다르면 아무것도 되돌려 넣지 않고 맨 처음 결과다(`_reads_disagree`).
   - 체결 줄의 금액 합 = 하루 금액(허용: 0.01 + 0.0001×수량).
   - 결제 금액의 수수료 방향이 맞다(0.05달러 넘게 거꾸로면 실패).
   - 장을 결제일에 놓는 방법을 모두 보고 현금이 0.05달러 넘게 다르면 `SETTLEMENT_AMBIGUOUS`.
   - 결제 예정 금액(전날 읽은 것 포함)이 기록 뒤 체결이 든 장 하나를 빼도 맞으면 `SETTLEMENT_AMBIGUOUS`(`_would_not_be_missed`). 끝난 결제 줄은 수량이 보이므로 해당 없다.
9. 되돌려 넣은 계산을 쓴 아침에는 I3에 `window_reasons`(맨 처음 까닭)를 넣는다. 그 밖의 아침에는 이 칸이 없다.
10. I2, `CASH_TOLERANCE_USD`, 수수료 두 상수, `FILL_WINDOW_MAXIMUM_DAYS`, 출금 점검(B2-N), 다른 파일이 가져다 쓰는 다섯(ET · US_DAY_CLOSE · _kst_moment · _clock · _decimal)은 안 바꾼다.

**B. 증거 구간의 시작(4-4)**: `evidence_period_start` = min(마지막 구간 끝, 활성일부터 이어진 확인 끝). 이어진 끝은 `cash_flow_chain`으로 센다(새 규칙을 쓰지 않는다). 활성일이 없거나 블록이 없을 때는 지금과 같다. 이어진 끝 뒤에 `PARTIALLY_DECLARED`(사람이 일부만 답함) 블록이 있으면 지금처럼 마지막 끝이다. 365일을 넘거나, 앞당긴 거래내역이 PASS가 아니거나(지금의 시작일로 한 번만 다시 읽음), 앞당긴 구간을 정리하지 못하면(분류 안 되는 줄 등) 지금의 시작일로 만든다. 이어진 끝보다 늦게 시작한 아침에는 까닭과 상관없이 경고 `CASH_FLOW_COVERAGE_STILL_OPEN:<이어진 끝>`을 남긴다.

**C. 같은 날 다시 돌리기(4-9 대조 쪽)**: 제안마다 한 번만 쓰는 사본 `reconciliation_proposal.<id 앞 16자>.json`. 결과 파일 이름은 `reconcile.json`이다. 같은 날 앞 실행이 **기록한** 체결만 결과 `fills` 앞에 두고(같은 체결은 한 번만), 그때만 `fills_recorded_earlier_today`를 더한다. 기록하지 못한 실행의 체결은 잇지 않는다. 결과 파일을 쓰는 일은 지금처럼 부르는 쪽이 한다. 중간 실행이 FAIL로 끝나면 이어지지 않는 것은 알고 둔 한계다.

**D. git 시간 초과(4-11)**: `git_provenance`가 `subprocess.TimeoutExpired`도 `UNAVAILABLE`로 돌려준다.

**알아 둘 것(고치지 않음)**: 수정안 3절.

## 4. 고쳐도 되는 기존 단언
| 파일 | 시험 | 바꿀 것 | 까닭 |
|---|---|---|---|
| tests/test_auto_core.py | `EvidenceTests.test_period_restarts_on_the_last_covered_day` 첫 줄 | 활성일 인자 `"2026-10-01"` → `"2026-10-12"`, 기대값 그대로 | 이 블록은 10/12에 시작해 활성일 10/01과 빈틈이 있다. 새 규칙에서는 빈틈이면 10/01이 맞다(g15가 지킴) |

그 밖의 기존 시험이 새로 깨지면 고치지 말고 멈춰 보고한다.

## 5. 새 시험 40개
견본의 `test_auto_core_reconcile_gap.py`. 대부분 `run_auto`를 끝까지 돈다. **코드를 고치기 전에 시험 파일만 넣어 돌리고** 실패 이름을 보고에 적는다. 견본에서는 아래 '앞에서 실패' 22개가 실패하고 18개는 통과했다.

| 시험 | 지키는 것 | 앞에서 |
|---|---|---|
| g01 · g12 | 한 장이 06:15로 갈림 · 사기와 팔기를 따로 나눔 | 실패 |
| g02 · g03 · g22 | 목+금 같은 종목 · 다른 종목 · 가까운 장부터 | 실패 |
| g04 · g05 | 두 장·세 장이 한 결제일 | 실패 |
| g10 | 결제 당일: 안 보임 · 전날 금액 맞음 · 안 맞음 · 설명 안 되는 돈 | 실패 |
| g21 | 앞 장의 결제가 섞여 '체결보다 앞선 결제'로 보임 | 실패 |
| g06 | 앞 장을 못 읽으면 멈춤과 까닭 그대로 | 통과 |
| g23 | 앞 장이 섞인 아침의 기록 없는 출금은 그대로 멈추고 ust21132를 안 읽음 | 실패(멈춤은 같고 까닭만 다름) |
| g07 · g08 · g09 | 안 맞는 현금·결제 금액·수량은 그대로 멈춤 | 통과 |
| g24 · g31 · g36 | 답이 둘이면 멈춤: 한 계산 안 · 오늘 안 보이는 결제 · 앞 장 둘 | 통과 |
| g37 | 앞 장의 두 자료가 다르면(금액·체결 줄·하루 합계) 멈춤 | 통과 |
| g38 | 작은 체결의 돈이 안 보이면 멈춤 | 통과 |
| g25 · g26 | 체결 가격의 합 · 빠진 체결 자리를 앞 장이 못 메움 | 통과 |
| g27 | 뒤 체결 전에 읽어 둔 금액은 안 씀 | 실패(멈춤은 같고 까닭만 다름) |
| g28 | 수수료 방향: 맞으면 통과, 거꾸로면 멈춤 | 실패(통과해야 하는 쪽) |
| g29 | 앞 장의 깨진 답 | 통과 |
| g30 | 사람 대조와 견주는 계산도 자기 기준의 앞 장을 찾음 | 실패 |
| g11 | 통과하거나 다른 까닭이면 더 읽지 않음 | 통과 |
| g13 · g16 | 이어진 구간과 활성 전 블록은 지금과 같음 | 통과 |
| g14 · g15 | 선언 안 한 하루·빈틈 뒤 블록은 다시 읽음 | 실패 |
| g32 | 일부만 답한 구간은 다시 안 읽음 | 통과 |
| g33 · g34 · g39 | 못 정리하는 줄·365일 넘는 빈틈·쪽수 넘침은 경고만 남기고 지금처럼 | 실패 |
| g40 | 일부만 답해 열린 구간은 경고로 알림 | 실패 |
| g17 · g18 | 앞 제안이 남음 · 기록한 체결이 남음 | 실패 |
| g19 · g35 | 기록 못 한 체결은 안 이음 · 같은 체결은 한 번만 | 통과 |
| g20 | git 시간 초과 | 실패 |

## 6. 시험 명령
글자 그대로 `python -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"`.
- 앞과 뒤에 한 번씩: `test_auto_core*` · `test_reconcile*` · `test_cash_flow*` · `test_run_portfolio_exposure*` · `test_portfolio_exposure*` · `test_kiwoom*` · `test_t2rc*` · `test_growth_engine*`, 그리고 `python manage-us-stock-strategy/scripts/validate_schema_contracts.py`.
- 앞뒤 한 번씩 전체(파일 하나씩 돌려도 된다). `test_gemini_worker.py`는 빼도 되고, 뺐으면 적는다.
- 실패·오류 이름을 모두 적고 앞뒤를 이름으로 견준다. **새 실패 0.** 고치는 동안에는 실패한 시험만 다시 돌린다.

아래 셋은 기준과 고친 커밋을 저장소 밖 임시 폴더에 `git archive --format=zip -o <파일>.zip <커밋>`으로 받아 풀고 돌린다(PowerShell 파이프로 넘기지 않는다. `.git`이 있는 폴더는 도구가 거절한다). 도구를 먼저 읽는다. 경로는 모두 따옴표로 감싼다. break_list.py는 폴더 안 코드를 잠깐 고쳤다가 되돌리므로 **그것만 쓰는 사본**에서 돌리고, 중간에 끊기면 그 사본을 버린다.
```
python "<docs>\recon-gap\compare_days.py" "<기준 폴더>" "<고친 폴더>" 1500 1        (끝 숫자 1~8로 여덟 번, 이어서 끝에 `small`을 붙여 여덟 번. 동시에 돌려도 됨)
   → changed where old passed: 0 · cases not reconciled: … new 0 · wrong passes: cash 0 …, fill 0 … · only in new: 0(두 줄 모두)
python "<docs>\recon-gap\break_list.py" "<고친 폴더의 사본>"                        → 40개 CAUGHT, not caught: 0
python "<docs>\recon-gap\real_blocks.py" "<기준 폴더>" "<고친 폴더>" "<본 저장소>\stock-strategy-system\reconciliation_ledger.jsonl" <활성일>
```
활성일은 `auto_core.json`이 아니라 코드가 쓰는 값(run_auto가 `evidence_period_start`에 넘기는 S5 활성일)을 찾아 넣는다. 2026-10-01로 보이지만 확인 필요다.
real_blocks.py는 실제 원장을 **읽기만** 하고 날짜만 찍는다. 달라지는 것은 revision 24·25 무렵뿐이고 마지막 값은 앞뒤가 같을 것으로 본다(눈으로 센 것이라 확인 필요). 다르면 멈춰 보고한다.

## 7. 지켜야 할 것
**게으른 구현 묻기**
| 틀린 구현 | 잡는 시험 |
|---|---|
| 하루 합계 비교를 느슨하게 함(≥) | g09, compare_days의 wrong passes |
| 결제 금액 전체를 셈 | g01 |
| 수량 비율로 나눔 | g01 |
| 다시 해 본 계산의 까닭으로 바꿔 알림 | g08 |
| 매일 앞 장을 읽음 | g11 |
| 앞 장을 되돌려 넣은 아침에 출금 자동 인정을 열어 둠 | g23 |
| 먼저 맞은 답을 쓰고 다른 답이 있는지 안 봄 | g24 · g31 · g36 |
| 깐깐한 조건을 첫 계산에도 넣음 | compare_days의 changed |
| 앞 장의 체결로 빠진 체결을 메움 | g26 |
| 앞 장 자료가 어긋나면 그 장만 빼고 맞춰 봄 | g37 |
| 작은 체결을 수수료 범위 안에 묻어 둠 | g31 · g38, compare_days의 마지막 줄 |
| 전날 읽어 둔 금액을 늘 믿음 | g27 |
| 앞 장 읽기 실패를 I1 FAIL로 만듦 | g06 · g29 |
| 증거 시작을 늘 활성일로 함 | g13 |
| 선언 안 한 물음을 '이어짐'으로 셈 | g14 |
| 기록 못 한 체결을 다음 실행에 이음 | g19 |

**하지 않는 것**(어기면 Judge FAIL)
- `auto_core.py`나 그 이름이 든 명령 실행(시험은 `-p "test_auto_core*"`), run_auto_core.ps1·t2rc-check-run.ps1 실행, 키움 도구, 주문·정정·취소·예약, 대조 propose·apply, 결정 일지, 예약 작업, 상태·원장·정책·카드·대시보드 쓰기, `.env`·토큰·계좌번호 읽기.
- push, 병합, 브랜치 지우기, 본 저장소 파일 고치기, 2절 표 밖 고치기, 하위 작업자 부르기, `git checkout`·`stash`·`restore`로 되돌리기.
- 권한 표지 네 가지가 든 줄 바꾸기·새로 만들기. 보고에도 그 글자를 쓰지 않고 '권한 표지 줄 변경 없음'으로 적는다.
- 시험 지우기·건너뛰기. 커밋·문서에 모델 이름, 회사 계좌의 금액·수량 넣기.
- 허락 창이 거절되거나 답이 없으면 돌아가지 말고 `BLOCKED`.

## 8. 끝내기와 보고
커밋 1개(자기 브랜치, 보고 포함), worktree 깨끗. 제목 예: `fix(auto-core): reconcile fills that share a date with recorded ones (recon-gap)`.
`docs/claude/recon-gap-report.md`: (a) 기준 커밋, `git diff --stat` 그대로, 읽은 문서 sha256 대조 결과 (b) 시험 앞뒤 표와 실패 이름 전체, 코드 고치기 전 새 시험 결과 (c) 3절 A1~A10·B·C·D의 코드 파일:행 (d) compare_days 열여섯 번, break_list, real_blocks 출력 그대로 (e) 견본에서 바꾼 줄과 까닭 (f) 수정안 7절 연결표의 새 행 번호, 스스로 정한 것, 확인 못 한 것. '예상'·'미실행'을 결과처럼 쓰지 않는다.
마지막 답: 커밋 전체 해시 · 기준 커밋 · worktree 경로 · 파일 목록 · 시험 표 · 남은 걱정. 마지막 줄은 `BUILDER_STATUS: DONE` 또는 `BUILDER_STATUS: BLOCKED`(까닭은 그 위).
