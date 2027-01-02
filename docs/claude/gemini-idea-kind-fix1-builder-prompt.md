---
id: gemini-idea-kind-fix1-builder-prompt
title: "아이디어 종류 idea — 검사 불합격 뒤 고침 1 Builder (gemini-idea-kind-fix1)"
date: 2027-01-02
class: "권한 경로 수동 경로. 회사PC worktree Builder → 별도 읽기 전용 Judge → 병합은 사장 PowerShell. 개발 큐에 넣지 않음"
source: "docs/claude/gemini-idea-kind-judge-report.md(2027-01-02, VERDICT: FAIL, 3·4·5번)의 '병합 전 필수' 셋과 '나중' 1·2·4번. 규칙의 원본은 docs/claude/gemini-idea-kind-2027-01-02.md 5판. 착수 승인은 그 문서 13절의 '고침 1' 줄(당일 KST 1회, 고치기와 별도 검사까지)"
status: "초안. 13절에 오늘 날짜의 고침 1 착수 승인 줄이 없으면 시작하지 않는다"
authority: "앞 지시문과 같음: 주문·키움·계좌·정책·상태·일지·원장·예약·대시보드 무변경 · agy 실행 없음 · Windows 작업·계정·폴더 권한·한도 파일 무변경 · 큐와 HOLD·STOP 파일 무변경"
---

앞 지시문 `gemini-idea-kind-builder-prompt.md`의 **1절(목표)·3절(하지 않는 것)·4절(시험 명령 일곱 개와 때)은 그대로 살아 있다.** 이 글은 그 위에 고칠 것만 적는다. 둘이 다르면 이 글을 따른다.

## 0. 시작 확인 (하나라도 다르면 시작하지 말고 `BLOCKED`)
1. 설계 13절에 **오늘(KST)** '고침 1' 착수 승인 줄(카드 id·선택지·계정·시각)이 있다.
2. 커밋 전 문서는 **본 저장소 절대 경로** `E:\사업\##금동한\코덱스저장소\docs\claude\`에서 읽기만 하고 시작 글의 sha256과 맞춘다. 이 세션이 본 저장소에서 열렸다는 것만으로 `BLOCKED`하지 않는다.
3. worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\gemini-idea-kind`, 브랜치 `worktree-gemini-idea-kind`의 끝이 `ede72f711c029496cfdec365bfcef7d0f64f8a1c`이고 깨끗하다. 그 부모는 `a658975ebd65e37f3fe2e7dbd9779ebbcc742fdd`다. 이 worktree에서 일한다. 들어갈 수 없으면 새 worktree에서 같은 커밋으로 `git switch -c worktree-gemini-idea-kind-fix1 ede72f711c029496cfdec365bfcef7d0f64f8a1c`만 하고 보고에 적는다. 본 저장소의 끝이 더 나아갔어도 rebase·merge하지 않는다.
4. 앞 지시문 0절 3번 표의 blob 아홉 개가 본 저장소 `codex/master-recovery-expansion`의 끝에서도 그대로다. 다르면 `BLOCKED`.
5. 06:00~06:40과 07:35~08:45(KST)에는 시험을 돌리지 않는다.

먼저 읽을 것: CLAUDE.md(Hard safety · Change classes · Working rules) · 설계 3-가의 G2·G3·G4·G6과 7절, 11절 12번, 13절 끝 다섯 줄 · Judge 보고 전체 · `gemini-idea-kind/idea_rules_ascii.py`와 `sent_check.py` 전체.

## 1. 바꿀 파일 (이 표 밖은 고치지 않음)

| 파일 | 무엇 |
|---|---|
| manage-us-stock-strategy/scripts/gemini_d2_common.py | 2절 ①④ |
| manage-us-stock-strategy/scripts/gemini_d2_feeder.py | 2절 ②⑥ |
| manage-us-stock-strategy/scripts/gemini_d2_runner.py | 2절 ③⑤ |
| manage-us-stock-strategy/tests/test_gemini_d2.py | 3절 |
| docs/claude/gemini-idea-kind-report.md | 끝에 '고침 1' 절 하나를 붙임. 앞의 글은 고치지 않음 |

`gemini-d2-kinds.json`과 앞 지시문에서 '안 함'이던 파일은 이번에도 그대로다. 소스는 ASCII만, 줄 끝은 지금처럼 CRLF.

## 2. 고칠 것

**① 기계 검사 식을 5판으로 (Judge 5번, 필수)** — common 750~798행
- 견본 `idea_rules_ascii.py`의 `B`·`E`·`OK`·`WORD`·`MARK`·`C`·`N`·`M`·`AMOUNT`·`BIG`·`LENGTH`·`S`·`DATE`와 `rules()`의 몸통을 **글자 그대로** 옮긴다. 이름 앞에 `IDEA_`를 붙이고 `rules()`는 지금처럼 `idea_text_rules`로 부른다. 없어진 이름(`SYMBOL`)은 지운다. 위 주석의 '4th edition'을 '5th edition'으로 고친다.
- `idea_rules(job)`은 지금 그대로다(NFKC 글과 그 `fold_text` 사본을 넘긴다). 빈칸과 강조 표시를 줄인 사본은 `idea_text_rules` 안에서 만들어지므로 모두 네 벌을 본다.
- 식을 고칠 까닭을 찾으면 고치지 말고 보고에 적는다.

**② 보낸 기록 대조 (Judge 4번, 필수)** — feeder `IdeaView.sent` 469~504행
- 견본 `sent_check.py`의 네 함수(`line_ok`·`copy_print`·`result_ok`·`check`)를 feeder로 옮긴다. 이름은 `sent_line_ok`·`sent_copy_print`·`sent_result_ok`·`sent_check`, 몸통과 칸 이름 셋(`REJECTED_KEYS`·`SENT_KEYS`·`IDEA_SENT_KEYS`)은 글자 그대로(`dc` 인자만 빼고 모듈의 `dc`를 쓴다).
- `IdeaView.sent`는 `sent_check(self.now, self.kinds, self.fd.out, self.fd.share_in, self.fd.share_out)`의 값을 그대로 돌려준다. 첫 칸이 True·False에서 **None 또는 까닭 글**로 바뀐다. 이 값을 쓰는 곳(`idea_decide` 598행, `general_code` 571행)은 참·거짓으로만 보고 지금도 참이 '나쁨'이므로 뜻이 같다.
- `idea_decide`의 `os.path.lexists(fd.share_in / stem)` 검사는 그대로 둔다.
- 로그: `IDEA_SENT_BAD` 줄에 번호 뒤로 까닭 글(`LINE 3`, `COPY d2-…`, `RESULT d2-…`, `FOLDER d2-…`)을 붙인다. 까닭이 없으면(`in\` 폴더가 이미 있음) 번호만. `channel.json`에는 지금처럼 이름만 나간다.
- 다른 종류의 글은 이 대조를 지나지 않는다. 대조에서 예외가 나면 지금처럼 `IDEA_GATE_ERROR`로 그 글만 기다린다.

**③ 못 읽는 `job.json`이 앞 일감을 막지 않게 (Judge 3번, 필수)** — runner `_ready_ages` 564행
- 한 폴더의 `job.json`을 읽고 시각을 셈하는 데서 **어떤 예외**가 나도 그 번호만 `None`(시각 모름, 후보로 남음)으로 둔다. `read_json_file`은 고치지 않는다(다른 종류와 다른 파일의 동작이 바뀐다).
- 그 일감 자기 차례가 왔을 때 `ERROR`로 끝나는 것은 기준 커밋과 같다. 고치지 않는다.

**④ 다시 보기가 카드 번호도 보게 (Judge 나중 1)** — common `check_limits` 411행
- 돌려주는 dict에 `approved_ref`를 더한다. 그러면 runner의 `fresh != limits`가 그 칸도 본다. 까닭 이름과 검사 차례는 그대로다.

**⑤ 묵은 `expect-diff.json` (Judge 나중 2)** — runner `write_expect_diff` 433행
- 이름 낱말을 못 읽거나(`words` 없음, 예외) 차이를 만들다 예외가 나면, 지금의 로그 한 줄을 남기고 **이번 `kst`와 빈 `added`·`removed`·`commands`(`{}`)**로 덮어쓴다. 칸 이름 다섯은 그대로다. 넣기 도구의 꼴 검사(`_diff_names_ok`)는 빈 객체를 받으므로 `channel.json`에도 빈 목록으로 나온다.
- 그 덮어쓰기까지 실패하면 그대로 둔다(로그는 한 실행에 한 줄이면 된다). 걸쇠가 먼저이고, 걸쇠와 끝 상태·종료 코드는 지금과 같다.

**⑥ 시계가 튄 뒤에도 이어짐 멈춤이 걸리게 (안전 검토 꼭 2)** — feeder `idea_hold` 221행
- 지금 몸통의 실패 셈과 0개 셈을 `_idea_streak(now, recent, reviewed)`로 **글자 그대로** 옮긴다(`HOLD_IDEA_FAIL`·`HOLD_IDEA`·`None` 가운데 하나를 돌려줌). `idea_hold`에 `sent=()`를 더하고, 끝난 시각 차례와 보낸 줄 차례로 두 번 세어 하나라도 걸리면 멈춘다. `IDEA_BACKLOG` 셈은 그대로 그 뒤에 둔다. `holds()`는 `idea_hold(now, ideas, reviewed, approved, sent)`로 부른다.

```python
    place = {row["id"]: number for number, row in enumerate(sent) if isinstance(row.get("id"), str)}
    by_time = since_approval(results, approved)
    by_line = sorted(by_time, key=lambda item: place.get(item[0], len(place)))
    codes = {_idea_streak(now, order, reviewed) for order in (by_time, by_line)}
    for code in ("HOLD_IDEA_FAIL", "HOLD_IDEA"):
        if code in codes:
            return code
```

## 3. 시험 (`tests/test_gemini_d2.py`)

기준 커밋 `a658975`에 있던 시험은 앞 커밋이 바꾼 표 한 줄 말고 하나도 고치지 않는다. **앞 커밋(ede72f71)이 더한 시험**은 이번 규칙 때문에 맞지 않을 때만 고치고, 고친 이름과 까닭을 보고에 적는다(보낸 줄의 칸이나 사본이 모자란 가짜 기록, `expect-diff.json`이 없어야 한다던 단언, 목록 네 묶음, 그리고 `test_folder_in_in_without_a_line`과 `test_unreadable_sent_time_stays_in_flight`처럼 기대 이름이 `IDEA_SENT_BAD`나 채널 값으로 바뀌는 것). 컨테이너에서 미리 끼워 보니 걸린 것은 모두 `Idea…`·`Channel…` 시험이었고, 대부분 `IdeaBench.line`·`done`이 줄의 모든 칸과 사본을 바르게 쓰면 풀린다. 지키던 것을 느슨하게 바꾸지 않는다.

| 묶음 | 시험할 것 |
|---|---|
| ⓙ 식 | 견본의 네 묶음 184·90·9·42를 글자 그대로 옮겨 **넣기 도구로 한 번, `in`에 바로 둔 꾸러미로 실행기에 한 번** · 견본의 `UNITS`·`ENDS`·`DATES`·`DATE_ENDS`·`GAPS`로 훑기 43,056개를 `idea_rules`에 넣어 지나간 것이 `SWEEP_PASSES` 꼴뿐 · 숫자만 24,000자, 빈칸만 24,000자, `1,`을 되풀이한 24,000자 글이 저마다 5초 안에 끝남 · 다른 열 종류의 `recheck`는 같은 글에서 기준과 같음 |
| ⓚ 보낸 기록 | 첫 `idea`를 보낸 뒤 답이 없을 때와 답을 받은 뒤, `counter` 줄이 섞인 때에: 줄의 칸을 **하나씩** 빼기·null·다른 꼴·다른 값 · 모르는 칸 더하기 · `kind`를 다른 종류 이름·`"Idea"`·목록으로 · `kst`를 과거·미래로(사본과 달라지므로 1초라도 막힘) · `status` 바꾸기 · 줄 지우기·두 번 적기 · 파일 비우기·없애기 · BOM·반 줄·목록 줄. 저마다 **사본이 있을 때와 없을 때** → 새 `idea`는 `in\`에 아무것도 안 생기고 로그가 `IDEA_SENT_BAD`, 새 `counter`는 지금처럼 나감. 대조를 지나가도 되는 것은 설계 11절 12번 끝의 '그냥 두는 것'뿐이다: `model` 글자, 다른 종류 줄의 `files` 내용, REJECTED 줄의 값과 지워짐, 사본이 있는 줄의 차례. 이때도 앞 글에서 오는 기다림(`IDEA_IN_FLIGHT` 따위)이나 `IDEA_DUPLICATE`는 그대로여야 한다 · 사본을 한 글자 고침·CRLF로 바꿈·폴더로 바꿈 → 막힘 · 답 기록(`meta.json`)이 깨짐·빔·목록·다른 번호·`status` 없음 → 막힘 · `in\`·`out\`·`out\_archive\`·`jobs\`에 줄 없는 `d2-` 폴더 → 막힘 |
| ⓛ 멀쩡한 때 | 바른 기록 · 빈 PC(기록도 폴더도 없음) · 시계가 튄 기록: 사본이 맞는 줄이 9시간 미래·30일 앞, REJECTED 줄이 미래·과거 → `IDEA_SENT_BAD`가 아님(답이 안 온 미래 줄은 `IDEA_IN_FLIGHT`로 기다리는 것이 맞다). 다른 종류의 사본이 65,536바이트를 조금 넘음(65,747) → `IDEA_SENT_BAD`가 아님. 사본이 없는 `idea` 줄(줄만 적고 죽음)은 6분 미래와 앞 SENT 줄보다 6분 앞이면 막히고 4분이면 안 막힘 · 빠졌던 줄을 사본대로 끝에 덧붙이면 풀림 · 죽는 자리 넷(보낸 줄 바로 뒤, `in\`의 `job.json` 뒤, 사본 뒤, `READY` 뒤) → `IDEA_SENT_BAD`가 아니라 지금의 까닭(`IDEA_IN_FLIGHT` 따위)으로 기다리고 같은 글이 다시 안 나감 |
| ⓜ 깊은 `job.json` | 여는 대괄호만 6만 개인 파일을 가운데 번호에 둠 → 앞 번호 일감은 `SUCCESS`, `--preflight`는 기준과 같은 종료 코드 · `job.json`을 읽다 `MemoryError`·`OSError`가 나도 앞 번호는 나감 |
| ⓝ 작은 것 | 사용량을 읽는 사이 `approved_ref`만 바뀜 → `LIMITS_CHANGED`, agy 0 · 사흘 전 `expect-diff.json`이 있을 때 이름 파일 없음·`expect_diff` 예외 → 새 시각과 빈 목록, `channel.json`의 `expect_diff`도 그것 · 쓰기가 막히면 옛 파일 그대로, 걸쇠·끝 상태·종료 코드 같음 |
| ⓞ 안 잡히던 아홉 곳 | Judge 보고 10번의 '시험이 없는 것 9'에 하나씩: 보낸 줄의 번호 꼴 · 승인과 같은 초 · 시각 없는 답의 72시간 · 끝난 차례(번호 차례와 거꾸로) · 보낸 시각으로 대신함 · 시각 없는 답의 승인 뒤 · 가린 뒤에 자르기 · 뺀 이름의 가림 · 대조에 쓴 바로 그 값 |
| ⓟ 이어짐 | 시계가 30분·9시간·9일 앞으로 튄 때의 SUCCESS(ADOPT) 하나 뒤, 바로잡힌 시계로 실패 1번 → 안 멈춤, 2번 → `HOLD_IDEA_FAIL` · 0개 3번 → 안 멈춤, 4번 → `HOLD_IDEA` · 안 튄 때의 기준은 지금 시험 그대로 · 보낸 줄이 없는 답이 섞여도 예외 없음 |

- **고치기 전에** 시험 파일만 먼저 넣고 `test_gemini_d2.py`를 돌려 실패한 이름을 적는다. ⓙ의 목록과 훑기, ⓚ, ⓜ의 첫째, ⓝ의 첫째·둘째, ⓟ의 튄 경우는 실패해야 한다(ⓚ 가운데 지금도 막히는 꼴과 ⓞ은 지나가도 된다. 이름을 적는다). 4판 식은 24,000자 시험에서 2분 넘게 안 끝나므로, 고치기 전에는 그 시험 하나만 빼고 돌린다.
- **일부러 깨기**: 저장소 밖 임시 폴더에 새 커밋을 꺼내 한 곳씩 깨고 잡히는지 본다. 적어도 `sent_line_ok`의 조건마다 하나, `sent_copy_print`의 견줌 넷, `sent_result_ok`의 조건 셋, `sent_check`의 미래·앞줄·같은 번호·사본 없음 예외의 흔적 다섯·폴더 넷, 식의 `MARK`·`C`·`M`, ③의 예외 처리, ④의 칸, ⑤의 덮어쓰기, ⑥의 두 차례(하나씩 빼기). 안 잡힌 것은 시험을 더하거나 까닭을 적는다.
- 끝에 앞 지시문 4절의 일곱 명령을 글자 그대로 한 번 모두 돌린다. '앞'은 앞 보고 (c)표의 '고친 뒤' 칸이다(다시 재지 않아도 된다). **새 실패 0, 지운 시험·skip 0**(목록 이름을 바꾼 것은 적는다).

## 4. 끝내기

커밋 1개를 **더한다**(앞 커밋을 고치지 않음, ASCII 200자 이내): `fix(gemini-d2): idea gate checks the whole sent record, 5th edition text rules, unreadable job.json no longer blocks earlier jobs (gemini-idea-kind-fix1)`. 병합·push 없음, worktree 깨끗.

보고서의 '고침 1' 절: (a) ①~⑥ 고친 자리(파일:행) (b) ⓙ~ⓟ와 시험 이름 (c) 고치기 전 실패한 시험 이름 (d) 일곱 명령의 결과 줄 (e) 고친 앞 커밋의 시험과 까닭 (f) 일부러 깬 목록과 결과 (g) 이 글과 다르게 한 것과 까닭(없으면 '없음') (h) 남은 걱정. 모델 이름·계정 이름·계좌 숫자를 적지 않는다.
마지막 답: 커밋 전체 해시와 부모 · 바뀐 파일 · 보고 sha256 · 위 (c)(d)(g)(h) 요약. 마지막 줄은 `BUILDER_STATUS: DONE` 또는 `BUILDER_STATUS: BLOCKED`.
