---
id: gemini-d2share-builder-prompt
title: "gemini-d2 재검사 — 전용 계정 P3를 '주문표·계좌번호'로 다시 정하기(계좌 현황 낱말 풂, 숫자 꼴 넓힘) — gemini-d2share"
date: 2026-12-21
class: "authority(권한 경로 85·92행), 수동 경로(CLAUDE.md 152~155행 Manual route). 사장 카드 2026-12-21 16:58:31 KST '같은 창 다시 켜기'(결정 색인 gemini-d2share-1221) 뒤 Builder worktree → 별도 읽기 전용 Judge. 멈춤·병합·재등록·켜기는 따로 카드(이 지시문 범위 밖). Builder는 ps1·작업 스케줄러·icacls·agy를 실행하지 않는다."
source: "docs/claude/gemini-d2share-proposal-2026-12-21.md 2·3·10·14절 · gemini-d2share-xreview-2026-12-21.md F1~F4·F9·F10 · gemini_d2_common.py recheck 499~548행·WEB_URL_RE 86~88행 · gemini_worker.py P3_WIDE_WORDS 1097~1099행·has_account_shape 3003~3025행·precheck_text 3028~3050행 · tests/test_gemini_d2.py F2RecheckTests 236~361행·FeederBench 724행·D2HoldUrlAsciiTests 1788행·F12SourceTests 1807행"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출·Spec 조회 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · Windows 작업·계정·ACL 변경 없음 · gemini_worker.py·runner·feeder·kind 표·llm_pilot_common.py·등록 ps1·결과 모음 스크립트·authority-paths 수정 없음 · 계좌·비밀 파일 읽기 없음"
---

## 원인

```
사장 12/21 16:15:48 "계좌 현황이 제미나이에게 공유되어도 상관없다"
  ↓
지금 P3_WIDE = 숫자 꼴 OR 낱말 13개(보유·현금·계좌 …) → 비율 줄도 거절
  ↓ 그런데
주문표 키(quantity_authority·ORDER_TICKET…)는 13개에 없어 안 막힘
띄어 쓴·가린·전각 번호, 4-2-2 꼴 번호는 숫자 꼴이 못 잡음('계좌' 낱말이 덮던 것)
  ↓
전용 계정 recheck 한 곳에서 P3를 지우고 다시 정함(글 창구 gemini_worker.py는 그대로)
```

## 기준

- worktree `gemini-d2share`, 브랜치 `worktree-gemini-d2share`, 기준 = 본 저장소 codex/master-recovery-expansion `b98e6bc7ef5df743677ff5fb4cd21c0a75fdde4e`. 이 지시문과 제안서는 본 저장소 경로에서 읽기만 한다(커밋 전일 수 있음).
- 소스는 ASCII만(주석 영어, 한글은 `\u` escape). common에 `kiwoom` 글자 금지(F12SourceTests). 이 목록 밖은 고치지 않는다. 커밋 1개, 병합·push 없음.
- 같은 파일을 고친 `worktree-gemini-d2he`(41e8028)는 이 작업 뒤에 다시 얹는다 — 읽거나 합치지 않는다. 새 시험 클래스는 **F2RecheckTests 바로 뒤**(파일 끝이 아님)에 둔다.

## 고칠 것 (`manage-us-stock-strategy/scripts/gemini_d2_common.py`)

### S1 recheck — P3를 지우고 다시 정함 (F1·F9)
- 넓은 글 `wide = task + "\n" + excerpt + "\n" + source_note`(`job.get("source_note") or ""`). P1 실명 낱말(`word_hits`)도 이 `wide`를 본다. `INPUT_TOO_LARGE` 크기 셈은 지금처럼 task + excerpt.
- `gw.precheck_text(ctx.worker_cfg, wide, narrow)` 결과에서 `P3_WIDE`·`P3_NARROW`를 **버리고**, `p3_wide_hit(task + "\n" + excerpt)` 또는 `p3_wide_hit(strip_web_urls(source_note))` 또는 source_note 원문 사본의 S5 표지가 참이면 `P3_WIDE`(출처 주소 속 글 번호 오탐 막음 — task·excerpt 속 주소 숫자는 지금처럼 거절, 323행), 넣기 도구는 `check_packet`이 꾸러미에 넣은 source_note(common 449행)를 그대로 넘긴다. 그리고 `p3_narrow_hit(narrow)`가 참이면 `P3_NARROW`를 넣는다(이름 그대로 — 집계가 이 이름을 셈). 다른 규칙 이름은 그대로.
- 지금 543~544행(d2url 다시 보기)은 S6 `p3_narrow_hit` 안으로 옮긴다(뜻 그대로).
- 모듈 docstring(6~7행)과 recheck docstring을 사실대로 고친다.

### S2 P3용 사본 (보내는 글·meta·sent.jsonl은 그대로)
- 사본: 좁은 쪽 = (`blank_job_ids(text)`, `blank_job_ids(n)`), 넓은 쪽 = 그 둘 + `blank_job_ids(DASH_RE.sub("-", n))`. `n = unicodedata.normalize("NFKC", text)`. 아래 검사는 **어느 사본이든** 걸리면 걸림.
- `DASH_RE = re.compile("[\u2010-\u2015\u2212\ufe58\ufe63\uff0d]")`(소스에는 escape 그대로) — NFKC가 `-`로 안 바꾸는 하이픈·대시·빼기표. 넓은 쪽만(좁은 쪽 공개 글의 `2020–2025` 연도 범위 오탐 — 14절 D1).
- `JOB_ID_TOKEN_RE = re.compile(r"(?<![0-9A-Za-z-])(?:d2|gq)-([0-9]{8})-[0-9]{2}(?![0-9-])", re.ASCII)` — 글자 그대로(IGNORECASE 없음). 8자리가 실제 날짜(`datetime(y, m, d)` 성공)일 때만 토큰을 빈칸 하나로, 아니면 그대로 둔다.

### S3 숫자 꼴 (F2·F3)
- `digit_shape(text, narrow)`: `[0-9]+(?:-[0-9]+)*`(re.ASCII) 묶음마다 `gw.has_account_shape`와 같은 셈. 다른 점 하나 — (4,2,2) 창은 세 묶음이 **실제 날짜일 때만** 건너뜀(`5012-34-56`은 셈). (10,2,6)은 narrow일 때만 건너뜀.
- 넓은 쪽: 사본 c마다 `gw.has_account_shape(c, False)` 또는 `digit_shape(WIDE_GROUP_SEP_RE.sub("-", c), False)`.
  `WIDE_GROUP_SEP_RE = re.compile(r"(?<=[0-9*Xx])[ \t]*[-./ \t][ \t]*(?=[0-9*Xx])", re.ASCII)` — 글자 그대로. 탭·빈칸 여러 개·띄운 하이픈(`5012 - 3456 - 11`)도 묶음. 줄바꿈·쉼표·`_`는 구분자 아님(쉼표는 금액 `12,345,678`을 막지 않으려고 — 14절 D8).
- 좁은 쪽: 사본 c마다 `gw.has_account_shape(c, True)` 또는 `digit_shape(c, True)`. **구분자는 하이픈만**(제안서 14절 D1 — 공개 파일의 `150.25 152.30`·`12/21/2026`·행사가 나열 오탐).
- `gw.has_account_shape`를 OR로 남기는 까닭: 새 셈이 옛 셈보다 덜 막는 입력(날짜 창 정렬이 밀리는 꼴)을 없앰. 옛 숫자 꼴 거절 ⊆ 새 거절(유효한 일감 id 토큰만 예외).

### S4 가린 꼴 (F3)
- `MASK_TOKEN_RE = re.compile(r"[0-9*Xx]+(?:-[0-9*Xx]+)*", re.ASCII)`(앞뒤 영문 경계 없음 — `acct5012****11`도 잡음)
- `MASK_INSIDE_RE = re.compile(r"[0-9][0-9*Xx]*[*Xx]{2}[0-9*Xx]*[0-9]", re.ASCII)`
- 토큰에서 `-`를 뺀 c가 `MASK_INSIDE_RE.search` 참 **그리고** c의 숫자 4개 이상 **그리고** `len(c) >= 8`이면 걸림(가림 글자 2개 이상이 숫자 사이 — 14절 D4). 넓은 쪽은 `WIDE_GROUP_SEP_RE.sub("-", 사본)`에, 좁은 쪽은 사본에 그대로.

### S5 막는 낱말 — 넓은 쪽만, 늘 (F1·F4)
- 영문 11개(각각 `re.IGNORECASE | re.ASCII`, 글자 그대로):
  `(?<![A-Za-z0-9])fc[_-]?ords?(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])latest[_-]?decisions?(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])decision[_-]?journals?(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])order[ _-]?tickets?(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])quantity[_-]?authority(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])execution[_-]?quantity(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])ticket[_-]?ids?(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])ord[_-]?no(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])acnt[_-]?no(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])account[ _-]?numbers?(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])account[_-]?no(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])acct?[_-]?no(?![A-Za-z0-9])` · `(?<![A-Za-z0-9])cano(?![A-Za-z0-9])` (13개)
- 한글: `re.compile("\uacc4\uc88c[ \t_-]{0,2}\ubc88\ud638")`.
- 옛 낱말 4개는 사본의 casefold **부분 문자열**로도 본다(OR — 옛 거절 ⊆ 새 거절): `fc_ord`·`decision_journal`·`latest_decision`·`\uc8fc\ubb38\ud45c`(`fc_orders`·`xLATEST_DECISION`도 거절).
- 빈칸 변형은 `order ticket`·`account number`·`계좌 번호`만(14절 D2 — `latest decision` 같은 보통 영어 오탐). 계좌번호 키 이름은 저장소의 민감 키 목록(`point_in_time_context.py` 19행, `portfolio_decision_dashboard.py` 263~264행, `test_auto_core_reconcile_outflow.py` 381행)에서 땄다(14절 D5). Builder는 세 파일의 계좌 관련 키 이름(이름만)을 표로 보고서 (h)에 적고, 빠진 것이 있으면 더하지 말고 적기만 한다.
- 더는 보지 않음: 보유·현금·예수금·평단·대조·계좌·`portfolio_state`·`broker`·`reconcile`.

### S6 합치기
- `p3_wide_hit(text)` = 사본 하나라도 (S3 넓은 숫자 꼴 또는 S4 가린 꼴 또는 S5 낱말).
- `p3_narrow_hit(text)` = (사본 하나라도 S3 좁은 숫자 꼴 또는 S4) **그리고** (`strip_web_urls(사본)` 하나라도 같은 검사). d2url 뜻 그대로.
- 상수·함수는 한 덩어리로 모으고 영어 주석 한 줄씩(gemini-d2share). 이름은 Builder가 정해도 되나 위 정규식 글자는 같아야 한다.

### S7 `.gitignore` 끝에 세 줄 (F10)
`# gemini-d2 queue and sent copies stay local (gemini-d2share)` · `docs/claude/_gemini-d2-queue/` · `workspace/outputs/gemini-d2/`. 앞뒤로 `git ls-files docs/claude/_gemini-d2-queue workspace/outputs/gemini-d2`가 0줄인지, `git check-ignore`로 두 폴더가 무시되는지 보고서에 적는다(`docs/claude/gemini-d2-review-log.jsonl`은 무시되면 안 됨).

## 시험 (`manage-us-stock-strategy/tests/test_gemini_d2.py`, F2RecheckTests 바로 뒤 새 클래스 — source_note를 받는 자기 도우미를 두고 기존 `check` 242행은 그대로, `put_in` 121행·`FeederBench` 724행은 그대로 씀)
- ⓐ 풀린 낱말: 9개 각각 task에만 → P3_WIDE 없음. 비율 줄 하나(`QQQ 40% · 현금 12% · 노출 E 0.85 · 보유 6종목`) → `[]`.
- ⓑ 표지 거절(task·excerpt·source_note 각각 → P3_WIDE): 영문 11개 꼴 + `quantity_authority: ORDER_TICKET_HUMAN_ENTRY, ticket_id`(xreview 2절) · `ORDER-TICKET` · `decisionJournal` · `ticket_ids` · `LATEST_DECISION.json` · 전각 `\uff2c\uff21\uff34\uff25\uff33\uff34\uff3f\uff24\uff25\uff23\uff29\uff33\uff29\uff2f\uff2e` · `주문표` · `계좌번호` · `계좌 번호` · `계좌  번호` · `account number` · `order ticket` · `acct_no` · `CANO` · 옛 부분 문자열 `fc_orders`·`LATEST_DECISION2`·`xLATEST_DECISION`.
- ⓒ 표지 아닌 것(P3_WIDE 없음): `latest decision` · `record no` · `word not` · `account now` · `ordinal` · `reorder tickets` · `주문 표`.
- ⓓ 일감 id: 통과 `d2-20261221-05`·`gq-20261209-01`(task·좁은 파일 둘 다) · 거절 `xd2-20261221-05`·`d2-20261221-051`·`d2-20261221-05-11`·`d2-12345678-05`·`d2-20261232-05`·`D2-20261221-05`.
- ⓔ 넓은 숫자: 거절 `1234 5678 12`·`1234.5678.12`·`1234/5678/12`·전각 `\uff15\uff10\uff11\uff12\uff13\uff14\uff15\uff16\uff17\uff18`·`5012-34-56`·`12/21/2026`·`20261221`·`2026 12-34-56-78`·`1234\u20105678`·`1234\u20135678`·`1234\u22125678`·`1234\u30005678 12`·`5012\t3456\t11`·`5012  3456 11`·`5012 - 3456 - 11` · 통과 `2026-12-21`·`2026.12.21`·`2026/12/21`·`2026-12-21 14:27:39 KST`·`2026-12-21 2027-01-04`·`v1.2.3`·`RSI 14 50 70`·`12,345,678\uc6d0`·`Max 2 3`·`계좌 끝자리 5678`(남는 위험 — 4자리).
- ⓕ 가린 꼴: 거절 `5012****11`·`5012-**-3411`·`5012 **** 11`·`5012 XXXX 11`·`5012.xx.3411`(넓은 쪽)·`5012XX3411`·`5012xx3411`·`acct5012****11` · 통과 `**2025**`·`1920x1080`·`0x1234ABCD`·`2**32`·`10**18`.
- ⓖ 좁은 쪽: 통과 `1234 5678 12`·`150.25 152.30`·`12/21/2026`·`2020\u20132025`·SEC `0001193125-26-123456`·d2url `FM_URL` · 거절 전각 10자리·`5012****11`·`5012-34-56`·`20261221`·`number 123456789012`·`FM_URL + " 123456789012"`.
- ⓗ source_note 넓은 검사: P2 키 꼴 → P2_WIDE, 실명 → P1_WIDE, `cmsg_` → P4_WIDE, 표지 → P3_WIDE, `acct 1234 5678 12` → P3_WIDE. source_note = `FM_URL`(주소 속 11자리) → P3_WIDE **없음**. source_note 없는 일감은 지금처럼 통과.
- ⓘ 옛 셈 ⊆ 새 셈: 이 파일 `test_digits_outside_url_still_refused` 글 15개 + `2026 12-34-56-78`·`12-34-56-78`·`1234-5678` + 옛 낱말 4개 꼴마다 — 넓은 쪽은 `gw.precheck_text`가 숫자 꼴·옛 4낱말로 P3_WIDE를 낸 글, 좁은 쪽은 옛 `recheck`(기준 판)가 P3_NARROW를 낸 글이면 새 recheck도 같은 이름을 냄.
- ⓙ 실행기·넣기 도구 길: `put_in(task=TASK + " broker 보유 40%")` → `run()` → SUCCESS·가짜 agy 1회 · `put_in(task=TASK + " LATEST_DECISION")` → REJECTED_PRECHECK·P3_WIDE·호출 0 · FeederBench `add(..., source_note="see quantity_authority")` → 보낸 것 0, sent 줄 상태 거절.
- 기존 단언은 지우지 않는다. 뜻이 바뀐 두 곳만 반대 뜻으로 다시 쓴다: 256행(`portfolio_state` → `assertNotIn`, 바로 다음 줄에 `LATEST_DECISION` `assertIn`) · 343행(`" broker"` → `" fc_ord"`, 나머지 단언 그대로). 그 밖에 바꿔야 하는 단언이 나오면 멈추고 보고서 (e)에.

## 회귀표 R (시험 파일에 넣지 않음 — 큐 파일은 git 밖이고 일감 글을 저장소에 옮기지 않음)
- worktree **밖** 임시 폴더에 스크립트 하나: `git show b98e6bc:manage-us-stock-strategy/scripts/gemini_d2_common.py`를 `gemini_d2_common_base.py`로 저장해 옛 판으로 쓰고, 본 저장소 `docs/claude/_gemini-d2-queue/d2-*.json` 13건마다 `dc.check_packet(obj, stem, kinds, now=2026-12-24 10:00 KST)` → `df.read_files(fd, packet, cfg)`(fd = `df.Feeder(repo_root=<본 저장소>, …, public_root=gw.PUBLIC_CACHE_ROOT, …)`, 읽기만) → 같은 바이트로 옛·새 `recheck`. 실명 낱말은 가짜 한 개(실명 파일 읽지 않음 — P1 칸은 운영과 다름).
- 출력은 규칙 이름만: `id · kind · 꾸러미 규칙 · 옛 · 새 · 새로 생긴 P3_*`. 글·숫자는 찍지 않는다. 스크립트 본문과 출력을 보고서 (f)에 붙인다. `python -c` 금지(파일로 실행).
- **새로 생긴 P3_* 3건 이상이면 고치지 말고 멈춰** 보고(제안서 10절). 1~2건이면 어느 검사(S3·S4·S5·source_note)인지 적고 계속.

- 남는 틈(지시문에 적고 시험으로 '통과'를 박지 않음): 가림 글자 1개(`5012-*-3411`), 끝만 가린 꼴(`5012-34**`), 줄바꿈으로 나눈 번호, 실제 날짜 꼴 4-2-2 번호, 4자리 이하 끝자리.

## 하지 않는 것
- `gemini_worker.py`(글 창구, 12/23 판정 중)·runner·feeder·kind 표·limits·`llm_pilot_common.py`·등록 ps1·`docs/claude/scheduled-prompts/`·`tools/dev_pipeline/authority-paths.txt` 수정.
- ps1·스케줄러·icacls·agy 실행, 키움 도구·Spec 조회, 시험 지우기·skip, 병합·push.

## 시험 명령 (worktree 루트에서 글자 그대로, 모두 OK)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
```

## 보고 (worktree `docs/claude/gemini-d2share-report.md`)
(a) S1~S7 고친 자리(파일:행) (b) 새 시험 이름과 ⓐ~ⓙ 대응 (c) 시험 여섯 명령 결과 줄(직접 실행 출력 그대로, '예상'·'미실행' 문장 금지) (d) `git diff b98e6bc --stat` 출력 그대로 (e) 바꾼 기존 단언(256·343행 밖이면 이유) (f) 회귀표 R 스크립트·출력 (g) S7 `git ls-files`·`git check-ignore` 출력 (h) 계좌번호 키 이름 표(S5). 해시 값은 적지 않는다. 커밋 1개(ASCII, 200자 이내, `feat(gemini-d2): recheck redefines P3 for the dedicated account - ticket and account-number marks always, wider digit shapes, holdings words allowed (gemini-d2share)` 꼴).

## Judge 확인 항목
1. S1: P3_WIDE·P3_NARROW는 precheck_text 결과에서 버리고 새 함수로만 정함. 다른 규칙 이름은 precheck_text 그대로. 넓은 글에 source_note가 들어감. 크기 셈은 task + excerpt 그대로.
2. S2~S5: 정규식·플래그가 지시문 글자와 같음. id 예외는 실제 날짜일 때만. 표지는 사본마다, P3_WIDE 유무와 상관없이 늘 검사.
3. 불변식: (가) 옛 숫자 꼴 거절 ⊆ 새 거절(유효한 id 토큰만 예외) (나) 넓은 쪽 표지·가린 꼴·띄어 쓴·4-2-2 비날짜·전각 번호 거절 (다) 좁은 쪽 구분자는 하이픈만, d2url 뜻 그대로. 반례를 직접 찾아본다(유니코드 닮은 글자, 전각 구분자, 줄바꿈 낀 번호, 대소문자, 경계 글자) — 계좌번호 꼴·표지가 통과하는 글이 하나라도 있으면 FAIL(시험 파일에 더하지 말고 보고서에만, 임시 스크립트는 worktree 밖).
4. 시험 ⓐ~ⓙ 존재·통과, 지운 시험·skip 0, 바뀐 기존 단언은 256·343행뿐.
5. 범위: `git diff b98e6bc --stat`이 common·test_gemini_d2.py·.gitignore·보고서 밖 0. gemini_worker·runner·feeder·kinds·limits·ps1·authority-paths 변경 0. common이 승인 명단(manifest) 해시 고정 대상인지 확인.
6. 회귀표 R을 직접 다시 돌려 같은 출력인지, 새로 생긴 P3_* 건수.
7. 시험 여섯 명령 직접 실행 OK. 소스 ASCII, common에 `kiwoom` 없음.
8. 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀·토큰·실명 파일을 여는 새 코드 0.
9. 넣기 도구가 recheck에 넘기는 꾸러미에 source_note가 있는지(행 번호로). 병합하면 즉시 바뀌는 것(넣기 도구는 저장소 common을 그대로 씀)과 재등록 때 바뀌는 것(실행기는 bin 사본)을 한 줄씩. 둘이 어긋난 동안(병합~재등록) 생기는 일도 한 줄.
10. 새 위험은 '권고'로. 1~9 위반은 FAIL.

## 재검토 기록
- 조언 기록: 제안서 14절(지시문 단계 고침 D1~D8과 Fable 조언 기록).
