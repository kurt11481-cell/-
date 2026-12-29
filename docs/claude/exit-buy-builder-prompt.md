---
id: exit-buy-builder-prompt
title: "팔 종목의 매수 막기, 멈춘 아침의 소식·알림 잇기 (exit-buy-1224) Builder"
date: 2026-12-25
class: "K3 수동 경로. 회사PC worktree Builder → 별도 읽기 전용 Judge → 병합은 사장 PowerShell"
source: "docs/claude/exit-buy-proposal-2026-12-25.md. 착수 승인 기록은 그 문서 0절 표(당일 KST 1회, 만들기와 별도 검사까지)"
status: "준비됨. 착수 승인은 수정안 0절 표를 본다. 차례가 바뀌어(사장 카드 2026-12-29 18:06:32 KST '매수 막기 먼저') 지수 3배 켜기 전 고침(engine-3x-fix2)보다 먼저 만든다"
authority: "권한 표지 줄·정책 숫자·예약·알림 지시문·지수 3배 코드 줄 변경 없음 · 키움 호출 없음 · 상태·원장·일지·대시보드 쓰기 없음 · auto_core 실행 없음"
---

## 0. 시작 확인 (하나라도 다르면 시작하지 말고 `BLOCKED`)
1. 수정안 0절 표에 **오늘(KST)** 날짜의 착수 승인 줄이 있고, '줄이기' 규칙이 ㉮ 또는 ㉯로 적혀 있다. 이 글과 시제품은 ㉮로 썼다. ㉯면 3절 E를 함께 한다.
2. 커밋 전 문서는 **본 저장소 절대 경로** `E:\사업\##금동한\코덱스저장소\docs\claude\`에서 읽는다(worktree에는 없을 수 있다). 시작 글에 적힌 sha256과 하나씩 맞춘다.
3. 기준 커밋 = 시작할 때 `codex/master-recovery-expansion`의 끝. 2026-12-29 18:07 KST에는 `e2bb58f`이고 그 뒤로는 문서 커밋만 붙을 수 있다. d26607e 뒤 `docs/` 밖은 바뀐 것이 없다. 지수 3배 켜기 전 고침(브랜치 `worktree-engine-3x-fix2`, a56aed8 · 4e3fc45)은 **들어 있지 않고, 그 브랜치와 worktree는 건드리지 않는다.** 아래 표의 blob(`git rev-parse <기준>:<파일>`)이 '착수 직전' 칸과 같아야 한다.

| 파일 | 시제품을 만든 기준(d26607e) | 착수 직전(e2bb58f, 12/29 18:07 KST) |
|---|---|---|
| manage-us-stock-strategy/scripts/auto_core_tickets.py | 2fb5d6e67d11 | 2fb5d6e67d11 |
| manage-us-stock-strategy/scripts/auto_core_decide.py | ce64b0eebc0e | ce64b0eebc0e |
| manage-us-stock-strategy/scripts/auto_core_replay.py | 4dadb219f7f1 | 4dadb219f7f1 |
| docs/claude/t2rc-oracle.py | 446e385858d7 | 446e385858d7 |
| docs/claude/t2rc-check-run.ps1 | 0841afc2c788 | 0841afc2c788 |
| manage-us-stock-strategy/references/auto-core-decision.md | c24ec1d231be | c24ec1d231be |
| manage-us-stock-strategy/tests/test_auto_core_decide.py | 606b1fac8ca9 | 606b1fac8ca9 |
| manage-us-stock-strategy/tests/test_t2rc_isolate.py | a87e9a85da0c | a87e9a85da0c |

4. worktree 이름 `exit-buy`, 브랜치 `worktree-exit-buy`. 이미 자기 worktree 안에서 시작했고 끝 커밋이 기준과 같으면 `git switch -C worktree-exit-buy <기준>`만 한다.
5. 시작 전 시험(6절 '앞')을 코드 고치기 전에 잰다.

먼저 읽을 것: CLAUDE.md(Hard safety · Change classes · Working rules) · 수정안 전체 · 시제품 patch · 아래 2절 표의 함수와 그 함수를 부르는 곳 · 4절의 시험 둘. 이 글은 행 번호 대신 함수 이름으로 적는다.

## 1. 목표와 규칙 원본
규칙의 원본은 **수정안 2절 1~8번**이다. 이 글은 만드는 법만 적는다. 둘이 다르면 멈추고 보고한다.

**시제품**(출발점, 정답이 아님): `docs/claude/exit-buy/proto-v1.patch.txt`(기준 d26607e). `git apply --check <절대 경로>` 뒤 `git apply <절대 경로>`로 넣는다(12/29 18:07 KST에 지금 기준에 그대로 들어가는 것을 확인함). 안 들어가면 기준이 달라진 것이니 `BLOCKED`. 넣은 뒤 한 줄씩 읽고 수정안 2절과 맞춘다. 시제품과 다르게 한 줄은 까닭을 보고에 적는다.

## 2. 바꿀 파일 (이 표 밖은 고치지 않음)
| 파일 | 무엇 |
|---|---|
| auto_core_tickets.py | `CARD_EXIT_NO_BUY`, 새 `card_buy_limit`, `_plan_buy` 막는 이유 1곳, `_buy_ticket` 상한과 글 |
| auto_core_decide.py | 새 `known_before`, `decide`의 `carry["known"]` 1줄, `_run`의 HOLD일 때 `facts_seen` 1줄, `_settle` 2줄, `redeploy_ranking` 조건 1줄 |
| auto_core_replay.py | `oracle`의 새 인자 `put_off`와 카드 규칙, `run_replay`가 밀린 매수를 다음 세션으로 넘김 |
| docs/claude/t2rc-oracle.py | 3절 C |
| docs/claude/t2rc-check-run.ps1 | 16행 고정 해시 값 하나 |
| references/auto-core-decision.md | 시제품의 세 곳(멈춘 판정이 넘기는 것 · 카드 · 매수 목표) |
| tests/test_auto_core_decide.py · tests/test_t2rc_isolate.py | 4절 표의 한 줄씩 |
| tests/test_auto_core_exit_buy.py · tests/test_t2rc_exit_buy.py (새) | 5절 |
| docs/claude/exit-buy-report.md (새) | 9절 |

모두 저장소 안 LF, 작업본 CRLF다. 한 파일 안에서 줄바꿈을 섞지 않는다. `scripts/`의 새 줄은 ASCII만 쓴다(한글은 `\u` 표기).

## 3. 구현 요구
**A. 카드 규칙(tickets)**
1. `card_buy_limit(check)`가 `(비중 상한 또는 None, 막는 이유 또는 None)`을 돌려준다. EXIT는 크기가 적혀 있어도 막음. TRIM은 `floor_to_step`으로 내림한 카드 크기, 크기가 없으면 `CARD_TRIM_SIZE_MISSING`. 그 밖(ADD·HOLD·WATCH·없음·카드 확인 결과 없음)은 `(None, None)`.
2. `_plan_buy`는 막는 이유를 **다른 이유들 뒤에 더한다**(일찍 돌아가지 않는다). 그래야 막힌 줄에 그날의 이유가 모두 남는다.
3. `ALLOWED_NO_TICKET`은 바꾸지 않는다. 그 묶음은 재연 도구가 '정상으로 표가 없음'을 세는 곳이고, 막힌 카드는 재연의 기대 목록에서 먼저 뺀다(B-6).
4. `_buy_ticket`의 상한은 S7 목표보다 **작을 때만** 목표를 바꾼다. 첫 매수의 절반, 지금 비중과의 견줌, 최소 주문, 현금 계산은 그다음에 지금 그대로 돈다. 상한이 안 쓰인 날의 주문표는 글자까지 지금과 같다.

**B. 멈춘 아침(decide)과 재연(replay)**
1. `known_before(앞 기록들, 오늘 폴더)`는 앞 기록 전부와 **오늘 이미 있는 `decision.json`**의 `facts_seen` 합집합, 그리고 가장 새 비어 있지 않은 `alert_states`를 돌려준다. `carry["engine"]` 줄 뒤에서 한 번 부르고 엔진 줄은 한 글자도 안 바꾼다. try 밖에서 도는 자리라 망가진 기록(목록이 아님, 글자가 아닌 id, 사전이 아닌 기록, 깨진 파일)에도 예외를 내지 않는다.
2. HOLD(G0·G1)면 `facts_seen`에 이 값을 적는다. 판정이 안 돌았거나 실패했으면 `_settle`이 같은 값을 적고, `alert_states`가 비었을 때만 앞 값을 잇는다.
3. **판정에 쓰는 `seen`은 지금 그대로 앞날 기록만으로 만든다.** 오늘 파일을 섞으면 같은 날 두 번 돌린 답이 달라진다.
4. 같은 날 다시 돌린 판정이 파일을 덮거나 옆에 남기는 길(`_finish`·`_rerun`)은 고치지 않는다.
5. 재연: 멀쩡히 끝난 세션의 밀린 매수만 다음 세션으로 넘긴다. 자료가 없거나 예외로 끝난 세션 뒤에는 넘기지 않는다.
6. 재연 `oracle`의 카드 규칙(`no_buy`)은 코어 함수를 부르지 않고 따로 적는다(검산하는 쪽이라서).

**C. 대조(t2rc-oracle.py).** 코어 코드를 import하지 않는다.
1. 자기 `card_buy_limit(env, sym)`. `ticket_check` 매수의 목표와 `should_exist`, `redeploy_candidates`에 쓴다.
2. `facts_missed`: 오늘 날짜보다 앞선 기록 폴더 가운데 유효하고 평가 세션이 이번 또는 바로 앞 거래일인 것만 읽는다. 사실의 사건 세션이 이번 거래일이거나, 바로 앞 거래일이면서 앞선 결정들의 `facts_seen`에 없는 것만 더한다. 같은 사실 id는 먼저 적힌 판을 쓰고, 오늘 기록에 있으면 오늘 것이 이긴다.
3. `buys_shown`은 번호와 종목을 함께 센다. `cmd_replay`는 앞 세션의 막힌 줄로 밀린 매수를 이어 준다.
4. t2rc-check-run.ps1 16행 = 고친 t2rc-oracle.py의 LF 정규화 sha256. **대조 파일을 마지막으로 고친 뒤 다시 잰다.**

**D. 알아 둘 것(고치지 않음)**: 수정안 4절의 남는 한계 ㉠~㉦. 같은 사실이 다음 날 고쳐 적힌 날 코어(첫 판)와 대조(오늘 판)가 다른 것은 닫힌 결정이다(t2rc-factid-1101).

**E. 사장이 ㉯(줄이기도 모두 막음)를 골랐을 때만**: 고칠 곳은 셋이다(코어 `card_buy_limit` · 대조 `card_buy_limit` · 재연 `oracle`의 `no_buy`). TRIM이면 크기와 상관없이 막는다(이유는 크기가 있으면 `CARD_TRIM_NO_BUY`, 없으면 `CARD_TRIM_SIZE_MISSING`). `_buy_ticket`의 상한 줄과 글, 대조의 `min(best, limit)`은 넣지 않는다. 시험은 x02·x03·x04·x05·p03을 하나로 바꾼다: 줄이기 카드면 크기와 상관없이 매수 0장, 막힌 줄에 이유, 그날 매수는 다음 순위 종목, 대조도 같음. x08·x15·p04는 크기가 있는 줄이기도 막힌 카드로 기대값을 바꾼다. 복사본에서 이 여덟 말고는 바뀌는 시험이 없는 것을 확인했다. 깨기 목록은 m02·m03·m04·m13·m21·m22를 빼고 19가지만 돌린다(`break_list.py <임시 폴더> m01 m05 …`처럼 이름을 적음, 끝 줄은 `not caught: 0`). 줄이기 규칙은 코어와 대조에서 한 번씩 손으로 깨 본다.

## 4. 고쳐도 되는 기존 시험
| 시험 | 고치는 법 |
|---|---|
| test_auto_core_decide `RegistryTests`의 `assertIsNone(entry["trim_target_weight"])` | 카드가 TRIM일 때만 크기가 있어야 한다로 바꾼다. 지금 실패 중인 시험이다(2026-11-20 SOXL 카드) |
| test_t2rc_isolate `test_replay_call_unchanged`의 글자 | 끝의 `mult_of)`를 `mult_of,`로. 아래의 `isolated` 확인은 그대로 |

**이 표에 없는 기존 시험이 새로 깨지면 고치지 말고 멈춰 보고한다.** 고정 해시(GOLDEN·BASE_GOLDEN)는 하나도 바뀌지 않는다. 바뀌면 틀린 것이다.

## 5. 새 시험 (번호가 시험 이름에 있다)
시제품의 두 파일을 쓴다. 코드를 고치기 전에 먼저 넣어 돌리고 실패·오류 이름을 보고에 적는다.

| 코어 `test_auto_core_exit_buy.py` | 지키는 것 |
|---|---|
| x01 | 팔기 카드(크기 있음·없음)와 크기 없는 줄이기: 매수 0장, 막힌 줄에 이유, 그날 매수는 다음 순위 종목 |
| x02 · x03 · x04 · x05 | 줄이기: 상한까지만 · 첫 매수는 절반 · 이미 그 비중이면 0장 · 상한이 목표보다 크면 글자까지 그대로 |
| x06 | 다른 카드는 글자까지 그대로 |
| x07 | 48가지 자료에서 같은 종목 매도표와 매수표가 함께 나오지 않음. 규칙이 없으면 나온다는 것도 확인. 매도표는 그대로 |
| x08 | 막힌 카드는 갈아탈 후보가 아님 |
| x09 · x10 · x11 | 멈춘 아침의 소식은 다음 거래일에 열림 · 두 거래일 뒤에는 안 열림 · 판정한 날의 소식은 다시 안 씀 |
| x12 | 멈춘 아침을 지나도 묵은 알림이 다시 안 감 |
| x13 · x14 | 같은 날 다시 돌려 파일이 덮여도 쓴 소식은 쓴 것(세 번 더 돌려도) · 망가진 앞 기록에도 멀쩡한 값만 넘김 |
| x17 | 멈춘 아침 다음 날을 세 번 돌려도 판정이 같음 |
| x15 · x16 | 재연: 막힌 카드를 기대하지 않음 · 밀린 매수가 다음 세션에 열림 |

| 대조 `test_t2rc_exit_buy.py` | 지키는 것 |
|---|---|
| p01 · p02 · p03 · p04 | 막힌 카드는 빠뜨림이 아님 · 코어가 그 매수표를 내면 MISMATCH · 줄이기 수량이 양쪽 같음 · 갈아탈 종목이 양쪽 같음 |
| p05 · p06 | 첫 장이 코드순 첫째가 아닌 날 · 번호와 종목으로 셈 |
| p07 · p08 · p09 · p09b | 멈춘 다음 날 양쪽 MATCH · 쓴 소식은 그날 파일이 덮였어도 다시 안 씀 · 한 세션에 기록이 둘인 날과 먼저 적힌 판 · 늦게 쓰인 기록의 그 세션 사실 |
| p10 · p11 · p11b | 가장 새 결정만 밀림을 만듦 · 매도 줄의 같은 글자는 밀림이 아님 · 밀린 종목의 카드가 팔기로 바뀌면 안 나옴 |
| p12 | 대조의 재연도 밀린 매수를 이음 |

## 6. 시험 명령
글자 그대로 `python -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"`.
- 앞(고치기 전)과 뒤에 한 번씩: `test_auto_core*` · `test_t2rc*` · `test_growth_engine*` · `test_policy_a*` · `test_portfolio_exposure*` · `test_*registration*` · `test_score*` · `test_reconcile*` · `test_ic_core*`, 그리고 `python manage-us-stock-strategy/scripts/validate_schema_contracts.py`.
- 앞뒤 한 번씩 전체(파일 하나씩 돌려도 된다). `test_gemini_worker.py`는 빼도 되고, 뺐으면 적는다.
- 실패·오류 이름을 모두 적고 앞뒤를 이름으로 견준다. **새 실패 0.** 원래 실패하던 `RegistryTests` 하나는 통과로 바뀐다.
- **때**: 06:00~06:40과 07:35~08:45(KST)에는 시험을 돌리지 않는다.
- 고치는 동안에는 실패한 시험만 다시 돌리고, 마지막에 위 목록을 한 번 더 돌린다.

## 7. 지켜야 할 것
**게으른 구현 묻기**
| 틀린 구현 | 잡는 시험 |
|---|---|
| 팔기 카드면 `_plan_buy`에서 바로 돌아가 막힌 줄에 아무것도 안 남김 | x01 |
| 줄이기 크기를 '지금보다 더 사도 되는 양'으로 읽음 | x02 · x04 |
| 첫 매수를 카드 크기 전부로 함 | x03 |
| 상한을 늘 덮어써 목표가 커짐 | x05 |
| 멈춘 날의 소식을 끝없이 이음 | x10 · p08 |
| '앞서 알던 것'을 앞날 기록만으로 만듦 → 덮인 날 쓴 소식으로 다음 날 또 삼 | x13 |
| '앞서 알던 것'을 판정에도 씀 → 같은 날 두 번 돌린 답이 달라짐 | x17(기존 시험은 이것을 못 잡는 것을 확인) |
| 대조가 코어 함수를 불러 늘 '맞음' | p02, Judge 6번 |
| 매수를 모두 막아도 통과 | x01(다음 종목 1장) · x02 |

**일부러 깨기(D09)**: 25가지(m01~m25)가 `docs/claude/exit-buy/break_list.py`에 줄 단위로 적혀 있다. 검토할 커밋을 저장소 밖 임시 폴더에 풀고(`git archive`) `python <본 저장소>\docs\claude\exit-buy\break_list.py <임시 폴더>`로 돌린다. 이 스크립트는 `.git`이 있는 폴더를 거절하고, 깨기 전에 맡은 시험이 모두 통과하는지 먼저 보고, 깬 줄을 스스로 되돌린다. 모두 `CAUGHT`이고 끝 줄이 `not caught: 0`이어야 한다. 코드 글자가 달라져 `NOT APPLIED`가 나오면 그 줄만 임시 폴더에서 손으로 깨 본다(스크립트는 고치지 않는다). 출력 전체를 보고에 붙인다.

**하지 않는 것**(어기면 Judge FAIL)
- `auto_core.py`나 그 이름이 든 명령 실행(시험은 `-p "test_auto_core*"`), run_auto_core.ps1·t2rc-check-run.ps1 실행, 키움 도구, 주문·정정·취소·예약, 대조 apply, 결정 일지, 예약 작업, 상태·원장·정책·카드·등록부·대시보드 쓰기, `.env`·토큰·계좌번호 읽기.
- push, 병합, 브랜치 지우기, 본 저장소 파일 고치기, 2절 표 밖의 파일 고치기, 하위 작업자 부르기, `git checkout`·`stash`·`restore`로 되돌리기.
- 기존 시험을 지우거나 건너뛰거나 느슨하게 하기.
- 권한 표지 네 가지가 든 줄, `growth_engine`·`engine`이 든 기존 줄을 만들거나 지우거나 바꾸기.
- 커밋·문서에 모델 이름, 회사 계좌의 금액이나 수량 넣기.
- 허락 창이 거절되거나 답이 없으면 돌아가지 말고 `BLOCKED`로 끝낸다.

## 8. 연결표
수정안 8절의 네 줄을 바뀐 코드의 파일:행 번호로 다시 적는다. 마지막 줄(새 막힘 이유의 시작일)은 병합 뒤 스레드가 문서로 하는 일이라 그대로 둔다.

## 9. 끝내기와 보고
커밋 1개(자기 브랜치, 보고 파일 포함), worktree 깨끗. 커밋 제목 예: `fix(auto-core): a sell card takes no buy, a stopped morning hands on its facts and alerts (exit-buy)`.
`docs/claude/exit-buy-report.md`: (a) 기준 커밋, `git diff --stat` 그대로, 읽은 문서 sha256 (b) 시험 앞뒤 표, 실패·오류 이름 전체와 비교, 코드 고치기 전 새 시험의 실패 이름 (c) 3절 A1~A4·B1~B6·C1~C4와 새 시험 31개의 위치(파일:행) (d) 일부러 깨기 출력 (e) 시제품에서 바꾼 줄과 까닭 (f) 연결표 새 행 번호, 스스로 정한 것, 확인 못 한 것. '예상'·'미실행'을 결과처럼 쓰지 않는다.
마지막 답: 커밋 전체 해시 · 기준 커밋 · worktree 경로 · 파일 목록 · 시험 표 · 스스로 정한 것 · 남은 걱정. 마지막 줄은 `BUILDER_STATUS: DONE` 또는 `BUILDER_STATUS: BLOCKED`(까닭은 그 위).
