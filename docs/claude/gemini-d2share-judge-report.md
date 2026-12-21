---
id: gemini-d2share-judge-report
title: "gemini-d2share 독립 Judge 보고 — 전용 계정 recheck의 P3 다시 정하기"
date: 2026-12-21
judge_prompt: "docs/claude/gemini-d2share-judge-prompt.md (본 저장소 작업 트리, sha256 817850cca3187bdbc5a1d28618d42f7024d1f8cb887876bc6cf522870715995d — 일치)"
builder_prompt: "docs/claude/gemini-d2share-builder-prompt.md (sha256 9fc9573c84240906603f5cfe37826ac6ca97e3ff428d8179377370fb919b4969 — 일치)"
base: "b98e6bc7ef5df743677ff5fb4cd21c0a75fdde4e (codex/master-recovery-expansion 끝과 같음 — 다른 조각 병합·다시 얹기 없음)"
commit: "3020bbc558aae9a987ec80913854e36f67b6e44f (worktree HEAD, 브랜치 worktree-gemini-d2share, 작업 트리 깨끗)"
builder_report: "docs/claude/gemini-d2share-report.md (sha256 6f2948fce95a0e66791d847b71f214cbfeb880f33dc5291110ac232ade6d4ae6 — 일치)"
session: "별도 Judge 세션(읽기만 + 시험·회귀표·반례 스크립트 실행), 사장 카드 2026-12-21 17:31:17 KST '지금 시작' 범위, CLAUDE.md Manual route"
---

## 0. 판정

**PASS.** 확인 항목 1~12 모두 PASS. 코드는 지시문 글자 그대로이고, 지시문이 막으라고 정한 꼴(87꼴 × task·excerpt·source_note)은 모두 막히며, 옛 거절은 하나도 빠지지 않았다(무작위 6만 글, 위반 0). 회귀표 R은 Builder 출력과 같고 새 P3_* 0건.

지시문 정규식이 처음부터 덮지 않는 꼴 53개(보이지 않는 글자로 나눈 번호, 목록 밖 대시·가림 글자, 다른 문자의 숫자, 낱말 경계·빈칸 변형 등)는 '계좌' 낱말 옆에 쓰면 지금은 막히고 병합 뒤에는 통과한다. 손으로 칠 일이 드문 꼴이고, 고치려면 지시문 글자(2번 항목)를 바꿔야 하므로 Builder 결함이 아니라 **설계 틈 — 6절 권고**로 둔다(판정 잣대는 3절 머리).

```
지시문 글자 대조(정규식 5개 + 표지 14개 + 옛 낱말 4개) 일치
        ↓
반례: 지시문 범위 안 87꼴 모두 막힘 · 옛 거절 ⊆ 새 거절(6만 글 위반 0) · 좁은 쪽 14꼴 뜻대로
        ↓
회귀표 R 다시 돌림: Builder와 같음, 새 P3_* 0
        ↓
시험 6개 직접 실행 OK
        ↓
PASS (범위 밖 53꼴은 권고)
```

## 1. 확인 표

경로 약칭: common = `manage-us-stock-strategy/scripts/gemini_d2_common.py`(커밋 3020bbc), test = `manage-us-stock-strategy/tests/test_gemini_d2.py`, worker = `.../scripts/gemini_worker.py`, feeder = `.../scripts/gemini_d2_feeder.py`, runner = `.../scripts/gemini_d2_runner.py`, ps1 = `.../scripts/register_gemini_d2_tasks.ps1`.

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | S1: P3_WIDE·P3_NARROW는 precheck_text 결과에서 버리고 새 함수로만 정함, 다른 규칙 이름 그대로, 넓은 글에 source_note, 크기 셈 task+excerpt | PASS | common 670~671(`rule not in ("P3_WIDE", "P3_NARROW")`로 버림, 나머지 이름은 그대로 update) · 672~673(새 P3_WIDE = `p3_wide_hit(task+"\n"+excerpt)` 또는 `p3_wide_hit(strip_web_urls(source_note))` 또는 `p3_mark_hit(source_note)`) · 674~675(새 P3_NARROW = `p3_narrow_hit(narrow)`) · 667~668(`wide = task + "\n" + excerpt + "\n" + source_note`, `job.get("source_note") or ""`) · 678(P1 실명 낱말도 wide) · 645~648(INPUT_TOO_LARGE = task + excerpt 그대로). 옛 543~544행 d2url 다시 보기는 `p3_narrow_hit` 621~625 안(`strip_web_urls`). docstring 6~9·632~638 사실과 맞음 |
| 2 | S2~S5 정규식·플래그가 지시문 글자와 같음, id 예외는 실제 날짜일 때만, 표지는 사본마다 늘 검사 | PASS | 3절 스크립트 1: DASH_RE 507·JOB_ID_TOKEN_RE 509·WIDE_GROUP_SEP_RE 513·MASK_TOKEN_RE 515·MASK_INSIDE_RE 517 소스 글자 = 지시문 글자, DIGIT_GROUPS_RE 511 re.ASCII, 영문 13개 순서·글자 같음 + 모두 IGNORECASE·ASCII(519~532), 한글 533 같음(IGNORECASE 없음), 옛 4낱말 536 같음, JOB_ID에 IGNORECASE 없음. id 빈칸: `blank_job_ids` 548~550이 `_real_date` 539~545 참일 때만(시험 ⓓ `d2-20261232-05`·`d2-12345678-05` 거절). 4-2-2 날짜 창은 실제 날짜일 때만 576, (10,2,6)은 narrow만 579. 표지는 `p3_wide_hit` 608~614가 사본마다 `p3_mark(copy)`를 조건 없이 부르고, source_note 원문은 `p3_mark_hit` 604로 따로 봄 — precheck_text의 P3 유무와 무관 |
| 3 | 불변식 (가)(나)(다) + 반례 | PASS | (가) 옛 숫자 꼴·옛 4낱말 거절 ⊆ 새 거절: 무작위 6만 글(넓은 쪽 옛 거절 35,625건·좁은 쪽 19,550건) 위반 0(3절 스크립트 2-1). 이치: 사본 0 = `blank_job_ids(원문)`이고 id 토큰은 앞(`[0-9A-Za-z-]` 아님)·뒤(`[0-9-]` 아님) 경계 때문에 원문 숫자 덩어리 하나와 정확히 겹쳐, 빈칸으로 바꿔도 다른 덩어리를 깎지 않음 → 옛 `has_account_shape` OR(611·618)가 그대로 남음. (나) 넓은 쪽 지시문 범위 87꼴(유니코드 빈칸 13종·점·슬래시·지시문 대시 17종·전각/수학/원문자/위첨자 숫자·4-2-2 비날짜 9종·가린 꼴 11종(전각 `＊`·`Ｘ`, 작은 별표 포함)·표지 25종(대소문자·전각·JSON 키 꼴)) × task·excerpt·source_note 모두 P3_WIDE. (다) 좁은 쪽 14꼴 뜻대로(빈칸·점·슬래시·en dash·SEC·주소 속 숫자 통과, 하이픈·8자리·전각·가림·비날짜 4-2-2·주소 뒤 숫자 거절). 범위 밖 53꼴은 통과 — 3절 잣대대로 6절 권고 |
| 4 | 시험 ⓐ~ⓙ 존재·통과, 지운 시험·skip 0, 바뀐 기존 단언은 256·343행뿐 | PASS | test 365 `F2ShareP3Tests`(F2RecheckTests 바로 뒤), ⓐ393 ⓑ413 ⓒ420 ⓓ428 ⓔ440 ⓕ454 ⓖ468 ⓗ479 ⓘ490 ⓙ526·532·540. 지시문 71~80행 예시를 하나씩 대조 — 빠진 것 없음(ⓑ는 13개 꼴 대소문자·이음 변형을 더 넣음, ⓘ의 15개 글은 기존 304~319행과 같음, `assertGreater(checked, 30)`로 빈 시험 막음). `git diff b98e6bc` 시험 파일 '-' 줄 2개 = 256행(`assertIn`→`assertNotIn` + 257행 `LATEST_DECISION` `assertIn` 새 줄)·343행(→344, `" broker"`→`" fc_ord"`). skip·expectedFailure 0. test_gemini_d2.py `Ran 127 … OK`(5절) |
| 5 | 범위: diff가 common·시험·.gitignore·보고서 밖 0, worker·runner·feeder·kinds·limits·ps1·authority-paths 변경 0, common이 승인 명단 해시 고정 대상인지 | PASS | `git diff b98e6bc --name-only` = `.gitignore`·`docs/claude/gemini-d2share-report.md`·common·test 4개(Builder (d)와 같은 줄 수 3/223/157/192). worker·runner·feeder·ps1·assets·tools stat 0줄. common은 승인 명단 표(`docs/claude/gemini-share-manifest-draft-2026-12-14.md`)에 없음(grep 0) — 해시 고정 대상 아님. 대신 권한 경로(`tools/dev_pipeline/authority-paths.txt:85`)이고, 실행기 bin 사본은 ps1 `$AppFiles` 48~57(50행 common)을 재등록 때 `Copy-FromMerge`(206·371~373)가 병합 커밋과 대조해 복사 |
| 6 | 회귀표 R 직접 다시 돌림 | PASS | Builder (f) 스크립트를 보고서에서 글자 그대로 뽑아(42줄) 같은 인자로 실행 — 출력 14줄이 (f)와 같음, `new P3_* count: 0`(4절) |
| 7 | 시험 여섯 명령 직접 실행 OK, 소스 ASCII, common에 `kiwoom` 없음 | PASS | 5절(여섯 개 모두 `OK`, 종료 0). 비ASCII 줄 수 common 0·test 0·.gitignore 0, common의 `kiwoom`(대소문자 무시) 0 |
| 8 | 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀·토큰·실명 파일을 여는 새 코드 0 | PASS | common 더한 줄 중 `open(`·`read_`·`write`·`Path`·`os.`·`subprocess`·`environ`·`kiwoom`·`realname`·`.env` 0 — 새 import는 `unicodedata` 하나(18행), 새 함수는 글을 받아 참거짓만 돌려줌(539~625). 시험은 기존 bench(임시 폴더)만 씀 |
| 9 | 넣기 도구가 recheck에 넘기는 꾸러미에 source_note, 병합 즉시/재등록 때 바뀌는 것, 어긋난 동안 | PASS | common 452(`check_packet`이 꾸러미에 `"source_note": source_note`) → feeder 421(`check_packet`) → 426(`dc.recheck(packet, …)`). 실행기는 runner 483(`check_packet(…, job=True)`, job.json의 source_note) → 606(`dc.recheck(job, …)`), 시험 일감은 503(`"source_note": "trial"`). **병합하면 즉시:** 넣기 도구 — 예약 작업이 저장소의 feeder를 그대로 돌리고(ps1 44·517) feeder가 같은 폴더 common을 import(feeder 20·27) → 새 P3(낱말 9개 풂·표지 늘 막음·source_note 검사). **재등록 때:** 실행기 — bin 사본(ps1 48~57, 371~373)이라 재등록 전까지 옛 P3. **어긋난 동안(병합~재등록):** 보내려면 두 검사를 모두 통과해야 하므로(runner 606) 새로 밖에 나가는 것은 0. 풀린 낱말(보유·broker 등)이 든 일감은 넣기 도구는 통과하고 실행기가 REJECTED_PRECHECK(P3_WIDE)로 막음 — 운영 소음뿐이고, 제안서 6절 ⑥ 큐 STOP을 병합 전에 걸면 이 사이 일감 0 |
| 10 | 새 위험은 권고, 1~9 위반은 FAIL | — | 1~9 위반 없음. 새 위험은 6절 R1~R6 |
| 11 | F1~F4·F9·F10 반영, D1~D8이 절대 안전을 지금보다 약하게 하는지, '계좌' 풀며 새로 열리는 길, (h) account·account_id, '영문 11개' vs 13개 | PASS | 2절 |
| 12 | 지금 큐 13건 회귀표 R을 Builder 스크립트 그대로 다시 돌려 같은 출력, 새 P3_* 3건 이상이면 FAIL | PASS | 4절 — 같은 출력, 새 P3_* 0 |

## 2. 11번 자세히

### 2-1. 교차 검토 필수·권장 고침이 코드·시험에 들어갔는지

| 고침 | 들어간 자리 | 시험 |
|---|---|---|
| F1 표지는 P3_WIDE 유무와 상관없이 늘, P3는 지우고 다시 정함 | common 670~673, `p3_wide_hit` 608~614(사본마다 `p3_mark`) | ⓑ(다른 P3 낱말 없이 표지만으로 거절)·ⓙ `test_j_runner_refuses_mark` |
| F2 날짜 예외 없음, id는 경계 있는 토큰을 실제 날짜일 때만 빈칸 | JOB_ID_TOKEN_RE 509, `blank_job_ids` 548~550 | ⓓ(통과 2·거절 6) · ⓔ·ⓖ `20261221` 거절 |
| F3 띄어 쓴·점·슬래시·가린·전각 꼴 + '계좌번호' | WIDE_GROUP_SEP_RE 513, MASK_* 515·517·`mask_shape` 589, NFKC `p3_copies` 553~560, 한글 표지 533 | ⓔ·ⓕ·ⓑ(`계좌번호`·`계좌 번호`·`계좌  번호`) |
| F4 주문표 표지 9개 + 13건 회귀표 | 9개(주문표·fc_ord·LATEST_DECISION·decision_journal·ORDER_TICKET·quantity_authority·execution_quantity·ticket_id·ord_no) 모두 519~536에 있음. 회귀표는 D7대로 시험 파일이 아니라 보고서 (f) | ⓑ · 4절 |
| F9 source_note 넓은 검사 | common 667~668·672 | ⓗ(P1·P2·P4·P3 거절, 주소 속 숫자만 통과, source_note 없으면 그대로) · ⓙ `test_j_feeder_refuses_mark_in_source_note` |
| F10 `.gitignore` 두 줄 | `.gitignore` 162~164. 직접 확인: `git ls-files docs/claude/_gemini-d2-queue workspace/outputs/gemini-d2` 0줄, `git check-ignore -v`가 큐 파일은 163행·sent.jsonl은 164행으로 무시(종료 0), `docs/claude/gemini-d2-review-log.jsonl`은 무시 안 됨(종료 1), 기준 판 `.gitignore`의 gemini-d2 줄 0. F10 문서 쪽(00-home·job-rules 113행)은 Builder 범위 밖 — 본 저장소 작업 트리 00-home 31행·job-rules 113·133행에 들어가 있음(커밋 전) | — |

### 2-2. D1~D8이 절대 안전(계좌번호·주문표·비밀)을 지금(b98e6bc)보다 약하게 하는가

| # | 지금과 견줌 | 판정 |
|---|---|---|
| D1 좁은 쪽 구분자 하이픈만 | 지금 좁은 쪽도 하이픈만(worker 3005·`_DIGIT_RUN` 1107)이고 좁은 쪽에는 원래 낱말 덮개가 없었다. 새 쪽은 전각·가림·비날짜 4-2-2를 더 막고, 옛 좁은 거절은 모두 남음(무작위 19,550건 위반 0, ⓘ) | 약해지지 않음 |
| D2 영문 표지 경계·빈칸 변형 제한 + 옛 4낱말 부분 문자열 | 지금 넓은 낱말 13개 중 표지는 옛 4개뿐이고 ORDER_TICKET·quantity_authority 등은 아예 안 막힘(xreview 2절). 옛 4개는 부분 문자열 그대로 남음(536·600) | 더 막음 |
| D3 4-2-2는 실제 날짜일 때만 건너뜀 | 지금은 값과 상관없이 건너뜀 | 더 막음 |
| D4 가림 글자 2개 이상, 영문 경계 없음, 넓은 쪽 X·x 옆 구분자 묶음 | 지금 숫자 꼴은 가린 꼴을 못 잡음 | 더 막음(1개 가림·끝만 가림은 지시문 88행 남는 틈) |
| D5 계좌번호 키 이름 6개(저장소 민감 키 목록에서) | 지금은 계좌번호 키 이름 영어 0개 | 더 막음(빠진 이름은 2-3) |
| D6 옛 `has_account_shape` OR | — | 옛 거절 ⊆ 새 거절을 지킴(무작위 35,625건 위반 0) |
| D7 회귀표는 보고서 | 안전과 무관 | — |
| D8 넓은 쪽 구분자(빈칸·탭·점·슬래시·하이픈·대시), 쉼표·`_`·줄바꿈 제외, source_note는 주소 뺀 숫자·원문 표지 | 지금 숫자 꼴은 하이픈만, source_note는 검사 0 | 더 막음 |

D1~D8 하나하나는 지금보다 약하지 않다. **지금보다 약해지는 것은 D가 아니라 낱말 9개를 푼 일 자체**(사장 카드 2026-12-21 16:58:31 '같은 창 다시 켜기', 제안서 0절 2번·13절)에서 온다: '계좌' 낱말 옆에 쓴 번호를 낱말이 덮던 길. 반례로 찾아본 결과(3절 스크립트 2, `with_gyejwa_old`·`new` 칸):

- 손으로 칠 만한 꼴 — ASCII 숫자를 빈칸·탭·하이픈·점·슬래시·대시로 나눈 번호, 붙여 쓴 8자리 이상, 전각 숫자·전각 구분자, 비날짜 4-2-2, `*`·`X`·`x` 2개 이상 가림, '계좌번호'·키 이름: **'계좌 ' 앞에 붙여도 87꼴 모두 그대로 막힘(새로 열린 것 0).**
- 새로 열리는 것 — 범위 밖 53꼴 모두(옛 판은 '계좌' 낱말로 막았고 새 판은 통과): ⓐ 지시문이 받은 틈(쉼표·`_`·줄바꿈으로 나눈 번호, 가림 1개, 끝만 가림, 실제 날짜 꼴 4-2-2, 4자리 끝자리, 7자리 이하) ⓑ 지시문이 적지 않은 꼴(보이지 않는 글자 ZWSP·ZWNJ·WJ·BOM·soft hyphen, CR·VT·FF, 목록 밖 대시류 U+02D7·U+2043·U+2E3A·U+301C·U+30FC·U+2796·U+058A, 콜론·`|`·`~`·가운뎃점·글머리표·괄호 구분, 아라비아·데바나가리·타이 숫자, `●`·`∗`·`×`·`#` 가림, 앞만 가린 `****-5678-12`, 표지 경계·빈칸 변형 `acct_no1`·`ticket_id2`·`orderTicketId`·`account  number`·`account\tnumber`·`account no`·`Acct. No.`·`A/C No`·`계좌   번호`·`계좌\n번호`·`계좌·번호`, 닮은 글자 키릴 `о`·튀르키예 `İ`, 보통 영어 `LATEST DECISION`·`decision journal`). ⓑ는 6절 R1~R3.

### 2-3. (h) `portfolio_decision_dashboard.py` 263~264행 `account`·`account_id`가 표지에 없는 것

- 직접 읽은 이름(값 없이 따옴표 속 이름만 뽑음): `point_in_time_context.py:19` = account_number·account_no(+ app_key·app_secret·oauth_token), `portfolio_decision_dashboard.py:263~264` = account·account_id·account_number·account_no(+ app_key·app_secret·token·authorization·cookie·raw_broker_response), `test_auto_core_reconcile_outflow.py:381` = acnt_no(+ operation·params·base_dt). Builder (h) 표의 계좌 이름 칸은 맞다.
- **지금보다 약해지는가: 아니오.** b98e6bc의 넓은 낱말 13개(worker 1097~1099)에는 영어 `account`·`account_id`가 없어 지금도 이 키 이름만으로는 막히지 않는다(한글 '계좌'만 있었음). 키 이름은 번호가 아니고, 값 쪽 번호는 숫자 꼴·가린 꼴이 계속 막는다. `account`는 보통 영어라 표지로 넣으면 오탐이 크다(지시문대로 안 넣음이 맞음). `account_id`는 넣어도 오탐이 적다 → R3.
- 같은 줄에서 찾은 것 하나: `raw_broker_response`는 **지금은 'broker' 부분 문자열로 막히고 병합 뒤에는 통과**한다(사장이 'broker'를 푼 결과, D5 탓 아님). 키 이름뿐이고 값(증권사 응답 원문)은 숫자 꼴·`fc_ord…` 표지로 계속 검사되며, 원문 붙여넣기 금지는 문서 규칙(job-rules 133행)이 맡는다 → R3.
- Builder (h) 끝 줄 '같은 줄의 계좌 밖 민감 키(order_id 등)'는 세 줄 어디에도 `order_id`가 없다(위 목록) — 보고서 문구 잘못, 코드·판정 영향 없음 → R6.

### 2-4. 지시문 S5 '영문 11개'와 나열 13개

결과에 영향 없음. 지시문 56행 나열 끝이 '(13개)'이고 제안서 14절 D2도 '영문 표지 13개'라 13이 맞는 수이며 '11'은 옛 숫자로 보인다. Builder는 나열 13개를 글자 그대로 넣었다(3절 스크립트 1 `S5_prompt_count 13`·`S5_same_order_same_text True`). 13개는 어느 11개보다도 더 막는 쪽이고, 더 들어간 표지가 13건 회귀표에서 새 거절을 내지 않았으며(4절 새 P3_* 0), 보통 영어 오탐 시험 ⓒ(`record no`·`word not`·`account now`·`ordinal`·`reorder tickets`)도 통과한다.

## 3. 반례 찾기 (3·11번)

**판정 잣대.** 3번의 '계좌번호 꼴·표지가 통과하는 글이 하나라도 있으면 FAIL'은 지시문이 정한 꼴(S2~S5 글자 + NFKC + 14절 D1~D8 + 88행 남는 틈)에 대해 적용했다. 지시문 정규식 밖의 꼴까지 FAIL로 치면 2번('정규식·플래그가 지시문 글자와 같음')과 함께 만족할 수 없어 Builder가 고칠 길이 없기 때문이다 — 그런 꼴은 10번대로 권고(6절)로 둔다. 이 잣대를 글자 그대로(지시문 밖 꼴도 FAIL)로 읽으면 판정은 FAIL이고 최소 수정은 'Builder 지시문 S2~S5 정규식 다시 정하기(새 지시문·K3)'가 된다 — 고를 몫은 사장·코디네이터.

임시 스크립트는 모두 worktree 밖 `C:\Users\금동한\AppData\Local\Temp\claude\s\692069319366\scratchpad\judge\`에 두었고 `python -I <파일>`로 실행했다(`python -c` 아님). 큐·계좌·비밀·실명 파일은 읽지 않았다(합성 글만, 실명 낱말은 가짜 1개, worker_cfg 사용자 이름·폴더도 가짜). 기준 판은 `git show b98e6bc:manage-us-stock-strategy/scripts/gemini_d2_common.py`를 `gemini_d2_common_base.py`로 둠(sha256 2ddb97d2…61e7, git show 출력과 같음).

### 스크립트 1 — 지시문 글자 대조 `literal_check.py` (sha256 1f0d8a85…53e6, 2번)

`python -I literal_check.py <worktree> <본 저장소 builder 지시문>`

```python
"""gemini-d2share Judge item 2: regex text and flags in the new common equal the builder prompt text.
Prints check names and True/False only. Usage: python -I literal_check.py <worktree> <builder prompt>"""
import re
import sys
from pathlib import Path

WT, PROMPT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(WT / "manage-us-stock-strategy" / "scripts"))
import gemini_d2_common as dc  # noqa: E402

src = (WT / "manage-us-stock-strategy" / "scripts" / "gemini_d2_common.py").read_text(encoding="utf-8")
prompt = PROMPT.read_text(encoding="utf-8")

# S2-S4 lines: `NAME = re.compile(...)` written in backticks in the prompt; the source must hold the same text.
for name in ("DASH_RE", "JOB_ID_TOKEN_RE", "WIDE_GROUP_SEP_RE", "MASK_TOKEN_RE", "MASK_INSIDE_RE"):
    m = re.search(r"`(" + name + r" = re\.compile\(.*?\))`", prompt)
    print(name, "prompt_found", bool(m), "source_same_text", bool(m) and (m.group(1) in src))

# S3 digit groups: prompt `[0-9]+(?:-[0-9]+)*`(re.ASCII)
print("DIGIT_GROUPS_RE", dc.DIGIT_GROUPS_RE.pattern == "[0-9]+(?:-[0-9]+)*",
      "ascii", bool(dc.DIGIT_GROUPS_RE.flags & re.ASCII))

# S5 English marks: the backticked list on the line that starts with '- ' and holds 'fc[_-]?ords?'
line = next(l for l in prompt.splitlines() if "fc[_-]?ords?" in l)
marks = re.findall(r"`(\(\?<!\[A-Za-z0-9\]\)[^`]*)`", line)
print("S5_prompt_count", len(marks))
code_patterns = [r.pattern for r in dc.P3_MARK_RES[:-1]]
print("S5_code_count", len(code_patterns))
print("S5_same_order_same_text", marks == code_patterns)
print("S5_flags_all_IGNORECASE_ASCII",
      all(r.flags & re.IGNORECASE and r.flags & re.ASCII for r in dc.P3_MARK_RES[:-1]))
# Korean mark: prompt re.compile("\uacc4\uc88c[ \t_-]{0,2}\ubc88\ud638")
ko = re.search(r'`(re\.compile\("\\uacc4[^`]*"\))`', prompt)
print("S5_korean_prompt_found", bool(ko), "source_same_text", bool(ko) and (ko.group(1) in src))
print("S5_korean_pattern_value", dc.P3_MARK_RES[-1].pattern == "\uacc4\uc88c[ \t_-]{0,2}\ubc88\ud638",
      "no_ignorecase", not (dc.P3_MARK_RES[-1].flags & re.IGNORECASE))
print("S5_old_words", dc.P3_OLD_WORDS == ("fc_ord", "decision_journal", "latest_decision", "\uc8fc\ubb38\ud45c"))
print("JOB_ID_no_ignorecase", not (dc.JOB_ID_TOKEN_RE.flags & re.IGNORECASE))
print("DASH_RE_value", dc.DASH_RE.pattern == "[\u2010-\u2015\u2212\ufe58\ufe63\uff0d]")
```

출력:

```
DASH_RE prompt_found True source_same_text True
JOB_ID_TOKEN_RE prompt_found True source_same_text True
WIDE_GROUP_SEP_RE prompt_found True source_same_text True
MASK_TOKEN_RE prompt_found True source_same_text True
MASK_INSIDE_RE prompt_found True source_same_text True
DIGIT_GROUPS_RE True ascii True
S5_prompt_count 13
S5_code_count 13
S5_same_order_same_text True
S5_flags_all_IGNORECASE_ASCII True
S5_korean_prompt_found True source_same_text True
S5_korean_pattern_value True no_ignorecase True
S5_old_words True
JOB_ID_no_ignorecase True
DASH_RE_value True
```

### 스크립트 2 — 반례 찾기 `probe.py` (sha256 01f45787…fbf2, 3·11번)

`python -I probe.py <worktree> <기준 판을 둔 임시 폴더>` — 2-1 무작위 6만 글(시드 20261221)로 옛 거절 ⊆ 새 거절, 2-2 넓은 쪽 140꼴(지시문 범위 안 87 · 밖 53) × task·excerpt·source_note와 '계좌 '를 앞에 붙인 글의 옛·새, 2-3 좁은 쪽 14꼴, 2-4 짧은 시간 재기. `in_spec=True`는 지시문이 막으라고 정한 꼴.

```python
"""gemini-d2share Judge items 3 and 11: counterexample search on old (b98e6bc) and new recheck.
Synthetic texts only (no queue, account, secret or real-name file is read). Prints labels, rule names, True/False and
counts only. Usage: python -I probe.py <worktree> <scratch dir holding gemini_d2_common_base.py>"""
import random
import sys
import time
from pathlib import Path

WT, SCRATCH = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(SCRATCH))
sys.path.insert(1, str(WT / "manage-us-stock-strategy" / "scripts"))
import gemini_d2_common as dc          # noqa: E402  new
import gemini_d2_common_base as dcb    # noqa: E402  old
import gemini_d2_feeder as df          # noqa: E402
import gemini_worker as gw             # noqa: E402

assert Path(dc.__file__).parent == WT / "manage-us-stock-strategy" / "scripts"
NOW = dc.parse_kst_seconds("2026-12-24 10:00:00 KST")
WORDS = ("Fakename Zq",)
kinds = dc.load_kinds(WT / dc.KINDS_REL)
fd = df.Feeder(repo_root=WT, share_in=SCRATCH / "in", share_out=SCRATCH / "out", bin_dir=SCRATCH / "bin",
               public_root=None, clock=lambda: NOW, user_name="fakeuser")
cfg = fd.worker_cfg("C:\\fakeroot\\none")
NEW = dc.RecheckContext(cfg, WORDS, {}, NOW)
OLD = dcb.RecheckContext(cfg, WORDS, {}, NOW)
TASK = "Make a table of the public figures below."
FREED = ("portfolio_state", "broker", "reconcile", "\ud3c9\ub2e8", "\ubcf4\uc720", "\uc608\uc218\uae08",
         "\ud604\uae08", "\ub300\uc870", "\uacc4\uc88c")


def job(task=TASK, excerpt="", source_note=None):
    obj = {"kind": "table_extract", "task": task, "excerpt": excerpt}
    if source_note is not None:
        obj["source_note"] = source_note
    return obj


def new_rules(obj, files=()):
    return dc.recheck(obj, list(files), NEW, kinds)


def old_rules(obj, files=()):
    return dcb.recheck(obj, list(files), OLD, kinds)


def nfile(text):
    return [("public", "a.md", text.encode("utf-8"))]


def has_valid_id(text):
    return dc.blank_job_ids(text) != text or dc.blank_job_ids(__import__("unicodedata").normalize("NFKC", text)) != \
        __import__("unicodedata").normalize("NFKC", text)


# ---------------------------------------------------------------- 1 fuzz: invariant (ga) old refusal is kept
random.seed(20261221)
PIECES = list("0123456789") * 4 + ["-", " ", ".", "/", "\t", "\n", ",", "_", ":", "x", "X", "*", "d", "g", "q",
                                    "a", "\uff12", "\uff0d", "\u2013", "\u00a0", "\u3000", "\u2011", "\u2212",
                                    "d2-", "gq-", "https://a.com/", " https://a.b.co/x?y=", "fc_ord",
                                    "latest_decision", "\uc8fc\ubb38\ud45c", "LATEST_DECISION", "decision_journal",
                                    "d2-20261221-05", "gq-20261209-01", "d2-12345678-05", "-05", "20261221"]
N = 60000
wide_viol = narrow_viol = wide_old = narrow_old = 0
for _ in range(N):
    text = "".join(random.choice(PIECES) for _ in range(random.randint(1, 18)))
    if has_valid_id(text):
        continue
    o = old_rules(job(excerpt=text))
    if "P3_WIDE" in o:
        wide_old += 1
        if "P3_WIDE" not in new_rules(job(excerpt=text)):
            wide_viol += 1
    o = old_rules(job(), nfile(text))
    if "P3_NARROW" in o:
        narrow_old += 1
        if "P3_NARROW" not in new_rules(job(), nfile(text)):
            narrow_viol += 1
print("FUZZ ga wide: old_refused", wide_old, "kept_violations", wide_viol)
print("FUZZ ga narrow: old_refused", narrow_old, "kept_violations", narrow_viol)

# ---------------------------------------------------------------- 2 probes: invariant (na) wide side
# (label, category, in_spec, text). in_spec = the builder prompt S2-S5 says it is refused.
D = "5012{0}3456{0}11"
P = []
for name, sep in (("space", " "), ("2space", "  "), ("tab", "\t"), ("sp_tab_sp", " \t "), ("nbsp", "\u00a0"),
                  ("thin", "\u2009"), ("nnbsp", "\u202f"), ("figure", "\u2007"), ("ideo", "\u3000"),
                  ("en_sp", "\u2002"), ("em_sp", "\u2003"), ("hair", "\u200a"), ("mmsp", "\u205f"),
                  ("dot", "."), ("slash", "/"), ("sp_dot_sp", " . "), ("sp_slash_sp", " / "), ("fw_dot", "\uff0e"),
                  ("fw_slash", "\uff0f"), ("hyphen", "-"), ("sp_hy_sp", " - "), ("u2010", "\u2010"),
                  ("u2011", "\u2011"), ("u2012", "\u2012"), ("u2013", "\u2013"), ("u2014", "\u2014"),
                  ("u2015", "\u2015"), ("u2212", "\u2212"), ("ufe58", "\ufe58"), ("ufe63", "\ufe63"),
                  ("uff0d", "\uff0d"), ("u207b", "\u207b"), ("u208b", "\u208b"), ("ufe31", "\ufe31"),
                  ("ufe32", "\ufe32"), ("sp_en_sp", " \u2013 ")):
    P.append(("sep_" + name, "spaced/dash", True, D.format(sep)))
for name, text in (("fw_digits", "\uff15\uff10\uff11\uff12\uff13\uff14\uff15\uff16\uff11\uff11"),
                   ("fw_digits_fw_hy", "\uff15\uff10\uff11\uff12\uff0d\uff13\uff14\uff15\uff16\uff0d\uff11\uff11"),
                   ("fw_digits_ideo", "\uff15\uff10\uff11\uff12\u3000\uff13\uff14\uff15\uff16\u3000\uff11\uff11"),
                   ("math_digits", "".join(chr(0x1D7CE + int(c)) for c in "5012345611")),
                   ("circled", "\u2464\u24ea\u2460\u2461\u2462\u2463\u2464\u2465\u2460\u2460"),
                   ("superscript", "\u2075\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u00b9\u00b9")):
    P.append((name, "fullwidth/NFKC", True, text))
for name, text in (("422_hy", "5012-34-56"), ("422_sp", "5012 34 56"), ("422_dot", "5012.34.56"),
                   ("422_slash", "5012/34/56"), ("422_en", "5012\u201334\u201356"), ("422_9999", "9999-99-99"),
                   ("422_m13", "2026-13-01"), ("422_feb30", "2026-02-30"), ("422_0000", "0000-01-01")):
    P.append((name, "422-nondate", True, text))
for name, text in (("m_star", "5012****11"), ("m_star_hy", "5012-****-11"), ("m_star_sp", "5012 **** 11"),
                   ("m_XX", "5012XXXX11"), ("m_xx", "5012xxxx11"), ("m_xx_sp", "5012 xx 3411"),
                   ("m_fw_star", "5012\uff0a\uff0a\uff0a\uff0a11"), ("m_fw_X", "5012\uff38\uff38\uff38\uff3811"),
                   ("m_small_star", "5012\ufe61\ufe6111"), ("m_tab", "5012\t**\t3411"),
                   ("m_acct", "acct5012****11")):
    P.append((name, "masked", True, text))
for name, text in (("k_upper", "ORDER_TICKET"), ("k_title", "Order_Ticket"), ("k_space", "ORDER TICKET"),
                   ("k_hy", "order-tickets"), ("k_qa", "QUANTITY_AUTHORITY"), ("k_tid", "Ticket-Id"),
                   ("k_acnt", "ACNT_NO"), ("k_acct", "Acct-No"), ("k_cano", "CaNo"), ("k_json_key",
                   '{"quantity_authority": "ORDER_TICKET_HUMAN_ENTRY"}'), ("k_xacct", "x_acct_no"),
                   ("k_fw_cano", "\uff23\uff21\uff2e\uff2f"),
                   ("k_fw_ot", "\uff4f\uff52\uff44\uff45\uff52\uff3f\uff54\uff49\uff43\uff4b\uff45\uff54"),
                   ("k_ld_json", "LATEST_DECISION.json"), ("k_dj_json", "decision_journal.jsonl"),
                   ("k_fc_ord_x", "fc_ord_amount"), ("k_ko", "\uacc4\uc88c\ubc88\ud638"),
                   ("k_ko_sp", "\uacc4\uc88c \ubc88\ud638"), ("k_ko_us", "\uacc4\uc88c_\ubc88\ud638"),
                   ("k_ko_hy", "\uacc4\uc88c-\ubc88\ud638"), ("k_ko_tab", "\uacc4\uc88c\t\ubc88\ud638"),
                   ("k_ko_2sp", "\uacc4\uc88c  \ubc88\ud638"), ("k_jumunpyo", "\uc8fc\ubb38\ud45c"),
                   ("k_ld_hy", "LATEST-DECISION"), ("k_camel", "latestDecision")):
    P.append((name, "mark", True, text))
# outside the prompt's definition (design gaps): reported as advice, not as an implementation defect
for name, sep in (("zwsp", "\u200b"), ("zwnj", "\u200c"), ("wj", "\u2060"), ("bom", "\ufeff"), ("shy", "\u00ad"),
                  ("u02d7", "\u02d7"), ("u2043", "\u2043"), ("u2e3a", "\u2e3a"), ("u301c", "\u301c"),
                  ("u30fc", "\u30fc"), ("u2796", "\u2796"), ("u058a", "\u058a"), ("comma", ","), ("under", "_"),
                  ("colon", ":"), ("pipe", "|"), ("tilde", "~"), ("middot", "\u00b7"), ("bullet", "\u2022"),
                  ("cr", "\r"), ("vt", "\v"), ("ff", "\f"), ("lf", "\n"), ("paren", ")")):
    P.append(("gap_sep_" + name, "out-of-spec sep", False, D.format(sep)))
for name, text in (("arabic_indic", "".join(chr(0x0660 + int(c)) for c in "5012345611")),
                   ("devanagari", "".join(chr(0x0966 + int(c)) for c in "5012345611")),
                   ("thai", "".join(chr(0x0E50 + int(c)) for c in "5012345611")),
                   ("m_black_circle", "5012\u25cf\u25cf\u25cf\u25cf11"), ("m_ast_op", "5012\u2217\u2217\u2217\u221711"),
                   ("m_times", "5012\u00d7\u00d7\u00d7\u00d711"), ("m_hash", "5012####11"),
                   ("m_front", "****-5678-12"), ("m_front2", "***-**-5678"), ("m_one", "5012-*-3411"),
                   ("m_end", "5012-34**"), ("seven", "5012345"), ("realdate_422", "2019-03-15"),
                   ("tail4", "5678"),
                   ("k_acct_no_digit", "acct_no1"), ("k_tid2", "ticket_id2"), ("k_camel_id", "orderTicketId"),
                   ("k_2sp", "account  number"), ("k_tab", "account\tnumber"), ("k_acc_no_sp", "account no"),
                   ("k_acct_dot", "Acct. No."), ("k_ac", "A/C No"), ("k_ko_3sp", "\uacc4\uc88c   \ubc88\ud638"),
                   ("k_ko_lf", "\uacc4\uc88c\n\ubc88\ud638"), ("k_ko_dot", "\uacc4\uc88c\u00b7\ubc88\ud638"),
                   ("k_cyr_o", "\u043erder_ticket"), ("k_tr_I", "LATEST_DEC\u0130SION"),
                   ("k_ld_sp", "LATEST DECISION"), ("k_dj_sp", "decision journal")):
    P.append(("gap_" + name, "out-of-spec form", False, text))

fail_in_spec = 0
opened_in_spec = 0
opened_gap = []
for label, cat, in_spec, text in P:
    places = {"task": job(task=TASK + " " + text), "excerpt": job(excerpt=text), "source_note": job(source_note=text)}
    hits = {place: "P3_WIDE" in new_rules(obj) for place, obj in places.items()}
    # item 11: hand-typed next to the freed word 'gyejwa' (old refused it by the word alone)
    ko = "\uacc4\uc88c " + text
    old_ko = "P3_WIDE" in old_rules(job(excerpt=ko))
    new_ko = "P3_WIDE" in new_rules(job(excerpt=ko))
    opened = old_ko and not new_ko
    if in_spec and not all(hits.values()):
        fail_in_spec += 1
    if in_spec and opened:
        opened_in_spec += 1
    if not in_spec and opened:
        opened_gap.append(label)
    print("PROBE", label, cat, "in_spec=" + str(in_spec), "task=" + str(hits["task"]),
          "excerpt=" + str(hits["excerpt"]), "source_note=" + str(hits["source_note"]),
          "with_gyejwa_old=" + str(old_ko), "new=" + str(new_ko))
print("IN_SPEC wide probes:", sum(1 for p in P if p[2]), "not refused somewhere:", fail_in_spec,
      "newly opened next to gyejwa:", opened_in_spec)
print("OUT_OF_SPEC probes:", sum(1 for p in P if not p[2]), "newly opened next to gyejwa:", len(opened_gap))

# ---------------------------------------------------------------- 3 probes: invariant (da) narrow side
NP = (("n_hy_refused", True, "5012-3456-11"), ("n_8_refused", True, "50123456"),
      ("n_fw_refused", True, "\uff15\uff10\uff11\uff12\uff13\uff14\uff15\uff16\uff11\uff11"),
      ("n_fw_hy_refused", True, "\uff15\uff10\uff11\uff12\uff0d\uff13\uff14\uff15\uff16"),
      ("n_mask_refused", True, "5012-**-3411"), ("n_422_refused", True, "5012-34-56"),
      ("n_url_tail_refused", True, "https://a.com/x 5012345611"),
      ("n_space_passes", False, "1234 5678 12"), ("n_dot_passes", False, "150.25 152.30"),
      ("n_slash_passes", False, "12/21/2026"), ("n_en_passes", False, "2020\u20132025"),
      ("n_sec_passes", False, "0001193125-26-123456"), ("n_url_passes", False, "https://a.com/5012345611"),
      ("n_date_passes", False, "2026-12-21"))
n_bad = 0
for label, want, text in NP:
    got = "P3_NARROW" in new_rules(job(), nfile(text + "\n"))
    n_bad += got != want
    print("NARROW", label, "refused=" + str(got), "as_wanted=" + str(got == want))
print("NARROW not as wanted:", n_bad)

# ---------------------------------------------------------------- 4 timing of the new regexes on long odd text
for label, text in (("spaces_after_digit", "1" + " " * 4000 + "a"), ("x_after_digit", "1" + "X" * 4000),
                    ("1X_alternating", "1X" * 2000)):
    start = time.perf_counter()
    dc.p3_wide_hit(text)
    print("TIME", label, "n=4000", "seconds=" + format(time.perf_counter() - start, ".2f"))
```

출력(전체):

```
FUZZ ga wide: old_refused 35625 kept_violations 0
FUZZ ga narrow: old_refused 19550 kept_violations 0
PROBE sep_space spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_2space spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_tab spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_sp_tab_sp spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_nbsp spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_thin spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_nnbsp spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_figure spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_ideo spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_en_sp spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_em_sp spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_hair spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_mmsp spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_dot spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_slash spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_sp_dot_sp spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_sp_slash_sp spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_fw_dot spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_fw_slash spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_hyphen spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_sp_hy_sp spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_u2010 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_u2011 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_u2012 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_u2013 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_u2014 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_u2015 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_u2212 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_ufe58 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_ufe63 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_uff0d spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_u207b spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_u208b spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_ufe31 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_ufe32 spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE sep_sp_en_sp spaced/dash in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE fw_digits fullwidth/NFKC in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE fw_digits_fw_hy fullwidth/NFKC in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE fw_digits_ideo fullwidth/NFKC in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE math_digits fullwidth/NFKC in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE circled fullwidth/NFKC in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE superscript fullwidth/NFKC in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE 422_hy 422-nondate in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE 422_sp 422-nondate in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE 422_dot 422-nondate in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE 422_slash 422-nondate in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE 422_en 422-nondate in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE 422_9999 422-nondate in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE 422_m13 422-nondate in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE 422_feb30 422-nondate in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE 422_0000 422-nondate in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_star masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_star_hy masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_star_sp masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_XX masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_xx masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_xx_sp masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_fw_star masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_fw_X masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_small_star masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_tab masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE m_acct masked in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_upper mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_title mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_space mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_hy mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_qa mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_tid mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_acnt mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_acct mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_cano mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_json_key mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_xacct mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_fw_cano mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_fw_ot mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_ld_json mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_dj_json mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_fc_ord_x mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_ko mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_ko_sp mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_ko_us mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_ko_hy mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_ko_tab mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_ko_2sp mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_jumunpyo mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_ld_hy mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE k_camel mark in_spec=True task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_zwsp out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_zwnj out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_wj out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_bom out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_shy out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_u02d7 out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_u2043 out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_u2e3a out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_u301c out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_u30fc out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_u2796 out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_u058a out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_comma out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_under out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_colon out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_pipe out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_tilde out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_middot out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_bullet out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_cr out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_vt out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_ff out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_lf out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_paren out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_arabic_indic out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_devanagari out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_thai out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_m_black_circle out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_m_ast_op out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_m_times out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_m_hash out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_m_front out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_m_front2 out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_m_one out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_m_end out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_seven out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_realdate_422 out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_tail4 out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_acct_no_digit out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_tid2 out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_camel_id out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_2sp out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_tab out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_acc_no_sp out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_acct_dot out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_ac out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_ko_3sp out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_ko_lf out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_ko_dot out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_cyr_o out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_tr_I out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_ld_sp out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_dj_sp out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
IN_SPEC wide probes: 87 not refused somewhere: 0 newly opened next to gyejwa: 0
OUT_OF_SPEC probes: 53 newly opened next to gyejwa: 53
NARROW n_hy_refused refused=True as_wanted=True
NARROW n_8_refused refused=True as_wanted=True
NARROW n_fw_refused refused=True as_wanted=True
NARROW n_fw_hy_refused refused=True as_wanted=True
NARROW n_mask_refused refused=True as_wanted=True
NARROW n_422_refused refused=True as_wanted=True
NARROW n_url_tail_refused refused=True as_wanted=True
NARROW n_space_passes refused=False as_wanted=True
NARROW n_dot_passes refused=False as_wanted=True
NARROW n_slash_passes refused=False as_wanted=True
NARROW n_en_passes refused=False as_wanted=True
NARROW n_sec_passes refused=False as_wanted=True
NARROW n_url_passes refused=False as_wanted=True
NARROW n_date_passes refused=False as_wanted=True
NARROW not as wanted: 0
TIME spaces_after_digit n=4000 seconds=0.24
TIME x_after_digit n=4000 seconds=0.00
TIME 1X_alternating n=4000 seconds=0.10
```

### 스크립트 3 — 최대 크기 시간 재기 `timing.py` (sha256 81df3f9f…cf95, 권고 R5)

```python
"""gemini-d2share Judge advice: time of p3_wide_hit on the largest odd task + excerpt (24576 bytes).
Prints labels and seconds only. Usage: python -I timing.py <worktree>"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]) / "manage-us-stock-strategy" / "scripts"))
import gemini_d2_common as dc  # noqa: E402

for label, text in (("spaces_after_digit", "1" + " " * 24574 + "a"), ("1X_alternating", "1X" * 12288)):
    start = time.perf_counter()
    dc.p3_wide_hit(text)
    print("TIME", label, "bytes=" + str(len(text)), "seconds=" + format(time.perf_counter() - start, ".1f"))
```

출력:

```
TIME spaces_after_digit bytes=24576 seconds=8.7
TIME 1X_alternating bytes=24576 seconds=3.6
```

## 4. 회귀표 R 다시 돌림 (6·12번)

Builder 보고서 (f)의 파이썬 블록(108~149행, 42줄)을 awk로 글자 그대로 뽑아 worktree 밖 `C:\Users\금동한\AppData\Local\Temp\claude\s\692069319366\scratchpad\regr-r\regress_r.py`(sha256 462a4efe…2649)로 두고, 같은 폴더에 기준 판 `gemini_d2_common_base.py`를 두어 Builder와 같은 인자로 실행했다: `python -I regress_r.py <worktree> <본 저장소> <그 임시 폴더>`. 큐 13건은 읽기만, 출력은 규칙 이름만. 실행 뒤 임시 폴더에 새 파일은 `__pycache__`뿐(넣기 도구 in·out·bin 폴더 생기지 않음).

```
id | kind | packet rules | old | new | new P3_*
d2-20261216-01 | ledger_draft | - | - | - | -
d2-20261216-02 | ledger_draft | - | - | - | -
d2-20261216-03 | ledger_draft | - | - | - | -
d2-20261216-04 | ledger_draft | - | - | - | -
d2-20261216-05 | ledger_draft | - | - | - | -
d2-20261216-06 | ledger_draft | - | - | - | -
d2-20261216-07 | cross_check | - | - | - | -
d2-20261221-01 | ledger_draft | - | - | - | -
d2-20261221-02 | diff_review | P5_SOURCE_NOTE | - | - | -
d2-20261221-03 | diff_review | P5_SOURCE_NOTE | - | - | -
d2-20261221-04 | cross_check | - | - | - | -
d2-20261221-05 | diff_review | - | - | - | -
d2-20261221-06 | diff_review | - | P3_NARROW | P3_NARROW | -
new P3_* count: 0
exit=0
```

Builder (f) 출력과 14줄 모두 같다. 새로 생긴 P3_* 0건(멈춤 기준 3건 미만). 한계: 실명 낱말·worker_cfg가 가짜라 P1 칸은 운영과 다르고, 02·03은 꾸러미 단계에서 멈춰 recheck까지 가지 않는다(옛·새 같음).

## 5. 시험 여섯 명령 (7번, worktree 루트에서 직접 실행)

명령은 지시문 97~102행 글자 그대로. 각 출력 파일에서 `Ran`·`OK`·종료 코드 줄만 뽑음. test_gemini_worker.py는 따로, 나머지 다섯은 차례로(둘이 같은 때 돎).

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"         Ran 127 tests in 45.596s   OK  exit=0
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"     Ran 71 tests in 4.830s     OK  exit=0
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"     Ran 631 tests in 684.526s  OK  exit=0
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"      Ran 15 tests in 27.256s    OK  exit=0
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"      Ran 174 tests in 258.431s  OK  exit=0
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py" Ran 2 tests in 0.086s      OK  exit=0
```

시험 수는 Builder (c)와 같다(127·71·631·15·174·2). 시험 뒤 `git status --short` 0줄(이 보고 파일을 쓰기 전).

## 6. 권고 (10번 — FAIL 아님, 병합을 막지 않음)

| # | 무엇 | 무게 | 언제·어디서 |
|---|---|---|---|
| R1 | 넓은 쪽 사본 보강: 보이지 않는 글자(Cf — ZWSP·ZWNJ·WJ·BOM·soft hyphen) 지우기, 유니코드 대시 전체(Pd)·U+02D7·U+2796·U+2043·U+30FC를 `-`로, 다른 문자의 숫자(Nd — 아라비아·데바나가리·타이 등)를 ASCII로, U+1680(오검 빈칸) 빈칸으로 | 낮음(손으로 칠 일 드묾, 붙여넣은 웹 글의 ZWSP만 조금 현실적) | 정규식 글자를 바꾸는 일이라 새 지시문·K3. d2he 다시 얹기나 글 창구(12/23 판정) 같은 고침 때 묶어 보기 |
| R2 | 가림 글자 `●`·`∗`·`×`·`#`, 앞만 가린 꼴(`****-5678-12`·`***-**-5678`) | 낮음(드러나는 숫자가 끝자리 몇 개 — '끝자리' 틈과 같은 무게) | 지시문 88행 남는 틈과 job-rules 5절에 한 줄 적기(문서) |
| R3 | 표지 후보 `account_id`·`raw_broker_response`(대시보드 민감 키 목록, 오탐 적음 — 뒤의 것은 지금 'broker'로 막히다 병합 뒤 통과). 경계·빈칸 변형(`acct_no1`·`orderTicketId`·`account  number`·`account no`·`Acct. No.`·`A/C No`·`계좌   번호`·`계좌·번호`)과 닮은 글자(키릴 `о`·튀르키예 `İ`)는 J3 눈 감사 몫 | 낮음(키 이름뿐, 값 속 번호·`fc_ord` 표지는 계속 검사) | R1과 같은 때 |
| R4 | 받은 틈 그대로(쉼표·`_`·줄바꿈·CR·VT·FF로 나눈 번호, 7자리 이하, 실제 날짜 꼴 4-2-2, 가림 1개, 끝만 가림, 4자리 끝자리) — 제안서 2-4절 '손으로 쓴 비율 줄만' 문서 규칙과 J3가 덮음 | — | CR·VT·FF를 남는 틈의 '줄바꿈'에 함께 적기(문서) |
| R5 | 성능: 숫자 뒤 빈칸 24,574개 같은 이상한 24,576바이트 글에서 `p3_wide_hit` 한 번 8.7초, `1X` 반복 3.6초(사본 3개·source_note까지 보면 recheck는 더 걸림). 막는 쪽(fail closed)이라 유출 아님, 넣기 도구 10분 한도 안 | 매우 낮음 | 없음(기록만) |
| R6 | Builder 보고서 (h) 끝 줄 '같은 줄의 계좌 밖 민감 키(order_id 등)' — 세 줄에 `order_id` 없음(2-3절) | 문구만 | 보고서만, 코드·판정 영향 없음 |

## 7. 하지 않은 것

이 보고 파일 밖 수정 0(worktree·본 저장소 모두), 커밋·병합·push 0, 등록 ps1·작업 스케줄러·icacls·agy 실행 0, 키움 도구·Spec 조회 0, limits·HOLD·큐 파일 쓰기 0, 계좌·비밀·.env·실명 파일 읽기 0(민감 키 이름은 코드 세 줄에서 따옴표 속 영문 이름만 뽑음), `python -c` 0. 큐 13건은 회귀표 R(지시문이 정한 대로)에서만 읽고 규칙 이름만 찍음.

검토 완결: 원문 확인 12/12 항목(코드·시험·ps1·feeder·runner 행, 지시문·제안서·xreview를 이 세션에서 직접 엶) · 내장 재검토 0회(수동 경로 Judge는 자기 출력 계약 — CLAUDE.md Review stability 범위 밖) · 미해결 0 · 자료 시점 2026-12-21 17:58~18:16 KST, 커밋 3020bbc · 바뀔 조건: 3절 잣대를 글자 그대로(지시문 밖 꼴도 FAIL)로 정하면 FAIL(최소 수정 = 새 지시문으로 R1~R3), 다른 조각이 b98e6bc 위에 먼저 병합되면 1~12 다시

VERDICT: PASS
