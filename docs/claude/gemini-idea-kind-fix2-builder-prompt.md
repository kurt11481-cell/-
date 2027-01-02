---
id: gemini-idea-kind-fix2-builder-prompt
title: "아이디어 종류 idea — 두 번째 검사 불합격 뒤 고침 2 Builder (gemini-idea-kind-fix2)"
date: 2027-01-02
class: "권한 경로 수동 경로. 회사PC worktree Builder → 별도 읽기 전용 Judge → 병합은 사장 PowerShell. 개발 큐에 넣지 않음"
source: "docs/claude/gemini-idea-kind-fix1-judge-report.md(2027-01-02, VERDICT: FAIL, 4번)의 필수 1과 '나중' 6·8번. 규칙의 원본은 docs/claude/gemini-idea-kind-2027-01-02.md 6판. 착수 승인은 그 문서 13절의 '고침 2' 줄(당일 KST 1회, 고치기와 별도 검사까지)"
status: "초안. 13절에 오늘 날짜의 고침 2 착수 승인 줄이 없으면 시작하지 않는다"
authority: "앞 지시문과 같음: 주문·키움·계좌·정책·상태·일지·원장·예약·대시보드 무변경 · agy 실행 없음 · Windows 작업·계정·폴더 권한·한도 파일 무변경 · 큐와 HOLD·STOP 파일 무변경"
---

첫 지시문 `gemini-idea-kind-builder-prompt.md`의 **1절(목표)·3절(하지 않는 것)·4절(시험 명령 일곱 개와 때)은 그대로 살아 있다.** 고침 1 지시문은 이미 끝난 일이라 다시 하지 않는다. 이 글은 그 위에 고칠 다섯 곳과 시험만 적는다. 다르면 이 글을 따른다.

## 0. 시작 확인 (하나라도 다르면 시작하지 말고 `BLOCKED`)
1. 설계 13절에 **오늘(KST)** '고침 2' 착수 승인 줄(카드 id·선택지·계정·시각)이 있다.
2. 커밋 전 문서는 **본 저장소 절대 경로** `E:\사업\##금동한\코덱스저장소\docs\claude\`에서 읽기만 하고 시작 글의 sha256과 맞춘다. 이 세션이 본 저장소에서 열렸다는 것만으로 `BLOCKED`하지 않는다.
3. worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\gemini-idea-kind`, 브랜치 `worktree-gemini-idea-kind`의 끝이 `8b7ab9a3b52b1015f28dee15faada8422caa6531`이고 깨끗하다. 그 부모는 `ede72f711c029496cfdec365bfcef7d0f64f8a1c`, 그 부모는 `a658975ebd65e37f3fe2e7dbd9779ebbcc742fdd`다. 이 worktree에서 일한다. 들어갈 수 없으면 새 worktree에서 같은 커밋으로 `git switch -c worktree-gemini-idea-kind-fix2 8b7ab9a3b52b1015f28dee15faada8422caa6531`만 하고 보고에 적는다. rebase·merge하지 않는다.
4. 첫 지시문 0절 3번 표의 blob 아홉 개가 본 저장소 `codex/master-recovery-expansion`의 끝에서도 그대로다. 다르면 `BLOCKED`.
5. 06:00~06:40과 07:35~08:45(KST)에는 시험을 돌리지 않는다.

먼저 읽을 것: CLAUDE.md(Hard safety · Change classes · Working rules) · 설계 3-가의 G2 가운데 '보낸 기록 대조'·'푸는 길'·'안전 칸', G3, 7절, 11절 12·13번, 13절 끝 · 고침 1 Judge 보고의 '병합 전 필수'와 '나중' · `gemini-idea-kind/sent_check.py` 전체.

## 1. 바꿀 파일 (이 표 밖은 고치지 않음)

| 파일 | 무엇 |
|---|---|
| manage-us-stock-strategy/scripts/gemini_d2_feeder.py | 2절 다섯 곳과 459행 주석의 `(5th edition)` → `(6th edition)` |
| manage-us-stock-strategy/tests/test_gemini_d2.py | 3절 |
| docs/claude/gemini-idea-kind-report.md | 끝에 '고침 2' 절 하나를 붙임. 앞의 글은 고치지 않음 |

소스는 ASCII만, 줄 끝은 지금처럼 CRLF.

## 2. 고칠 것 (feeder 다섯 곳, 글자 그대로)

**① 보낸 줄은 ASCII로** — `append_sent` 349행의 한 줄을 바꾼다.

```python
        handle.write((json.dumps(row) + "\n").encode("ascii"))  # ASCII: no character of a name can break the line
```

**② 하루 셈이 못 보는 줄은 틀린 줄** — `sent_check` 526행의 한 줄을 견본 `sent_check.py`의 두 줄로 바꾼다.

```python
            text = line.decode("utf-8")
            row = json.loads(text) if len(text.splitlines()) == 1 else None  # the daily count would not see it
```

바꾼 뒤 네 함수의 몸통은 견본(6판)과 글자까지 같아야 한다(`dc` 인자와 설명글만 다름).

**③ 못 읽는 답은 안전 칸에 걸린 것** — `idea_meta_unsafe` 258행의 설명글을 바꾸고 첫 줄로 두 줄을 더한다.

```python
    """True when a result record breaks one of the safety fields (design section 3, G2), or cannot be read at all
    (META_INVALID): then nobody knows whether a tool ran."""
    if meta.get("status") == "META_INVALID":
        return True
```

**④ 못 읽는 답을 받은 글은 다시 안 나감** — `idea_gate` 664행의 한 줄을 세 줄로 바꾼다(앞의 `len(same) >= 2`는 그대로).

```python
    if len(same) >= 2 or any(view.metas.get(job_id, {}).get("status") in ("SUCCESS", "META_INVALID")
                             for job_id in same):  # a result that cannot be read may have been an answer
```

**⑤ 답 기록이 있는데 못 읽었으면 기다림** — `flight_code` 626행의 설명글을 바꾸고, 조건의 끝 줄(`out\_archive`를 보는 줄)을 아래 두 줄로 바꾼다.

```python
        """A sent idea without a result: for 49 hours, and for as long as the runner's side still has its folder or a
        record is there that this run could not read."""
```
```python
                    or os.path.lexists(self.fd.share_out / dc.ARCHIVE_DIR / row["id"]) \
                    or os.path.lexists(self.fd.out / "jobs" / row["id"] / dc.META_NAME):
```

`sent_rows`·`bring_back`·`holds`·`idea_hold`·`since_approval`·문지기의 차례는 고치지 않는다. 고칠 까닭을 더 찾으면 고치지 말고 보고에 적는다.

## 3. 시험 (`tests/test_gemini_d2.py`)

기준 커밋 `a658975`에 있던 시험은 앞 커밋들이 바꾼 표 한 줄 말고 하나도 고치지 않는다. **앞 두 커밋이 더한 시험** 가운데 이번에 맞지 않는 것은 하나로 본다: `IdeaSameTextTests.test_one_more_after_a_failure_and_no_third`의 `META_INVALID` 쪽(못 읽는 답을 받은 글을 한 번 더 보내던 것). `AUTH` 쪽은 그대로 두고, `META_INVALID` 쪽은 ⓢ로 옮긴다. 다른 것이 걸리면 까닭을 먼저 찾고, 지키던 것을 느슨하게 바꾸지 않는다.

| 묶음 | 시험할 것 |
|---|---|
| ⓠ 손으로 고친 줄 | 오늘 다른 종류 20건이 나간 날(모두 검수함), 그 가운데 한 줄의 `model` 또는 `files`의 이름에 U+2028·U+2029·U+0085를 글자 그대로(`ensure_ascii=False`) 넣음, 줄의 `{` 뒤에 홀로 `\r`을 넣음 → 새 `idea`는 `IDEA_SENT_BAD LINE n`, `in\`에 아무것도 안 생김 · 모든 줄의 끝이 CRLF인 바른 기록은 지금처럼 지나감 |
| ⓡ 넣기 도구가 적은 줄 | 이름에 U+2028이 든 공개 파일을 `table_extract`로 **넣기 도구가 직접** 보냄 → `sent.jsonl`이 모두 ASCII이고 `\n`으로 나눈 줄 수가 글 수와 같고, 읽은 `files` 이름이 원래 이름 그대로임 · 그것까지 20건인 날 21번째는 `DAILY_CAP`(`idea`와 다른 종류 둘 다) · 같은 글이 다음 실행에서 `IN_EXISTS`를 되풀이하지 않고 뒤의 글이 나감 · 이름에 U+2028이 든 큐 파일은 거절 줄이 하나만 생기고 다음 실행은 `QUEUE_EMPTY` |
| ⓢ 못 읽는 답 | `out\<번호>\meta.json`이 깨짐·목록·없음·크기 넘음(대괄호 6만 개)·다른 번호인 때를 넣기 도구가 가져옴 → 하나만으로 `IDEA_META_UNSAFE`(로그에 그 번호, `channel.json`의 쉬는 까닭도 같음), 새 글은 안 나가고 **같은 글은 `IDEA_DUPLICATE`로 끝남** · 승인 시각이 보낸 시각과 같은 초면 그대로 멈춤, 1초 뒤면 풀려 새 글이 나감. 이때도 같은 글은 `IDEA_DUPLICATE` · 두 개면 지금처럼 `HOLD_IDEA_FAIL`(지금 시험 그대로) · 도구가 돈 답(검수 줄 없음)의 기록이 `jobs\`와 `out\` 둘 다 깨진 때: `RESULT`로 쉼 → `jobs\`의 것을 치워도 `IDEA_META_UNSAFE`로 쉼 · 확인 안 한 답 2건 가운데 하나가 그렇게 된 때도 안 나감 · 다른 종류의 `META_INVALID`는 지금과 같음 |
| ⓣ 푸는 길의 자리 | 시계가 9일 앞으로 튄 성공 하나 뒤 실패 2번(그리고 0개 4번)으로 멈춘 기록에서 첫 줄을 뺌 → `IDEA_SENT_BAD`, 사본대로 만든 줄을 **원래 자리에** 넣음 → `HOLD_IDEA_FAIL`(`HOLD_IDEA`) 그대로 · 시계가 9시간만 튄 것도 같은 법으로. 시각대로 맨 뒤에 넣으면 나가는 것과, 같은 줄 둘 가운데 뒤엣것을 남기면 나가는 것은 `known`으로 적음 · 검수 줄까지 적은 답의 `jobs\` 기록이 깨진 때 `out\`이나 보관함의 것을 **복사**하면 풀리고 셈은 그대로 |
| ⓤ 비어 있던 네 곳 | 글에 다섯 자리 수 `12345`만 있음, `24.12.31`만 있음, `12345 원칙 10자` → 넣기 도구와 실행기 둘 다 거절 · 한 번호에 SENT와 REJECTED 줄이 함께 있음 → `IDEA_SENT_BAD` |
| ⓥ 하나만 상함 | 설계 11절 12번의 보장 ㉠~㉣을 표로 돈다. 쉬는 상태마다(답 기다림, 실패 2번, 0개 4번, 확인 안 한 답 2건, 도구가 돈 답, 같은 글, 40건, 하루 20건, 시계가 튄 실패 2번과 0개 4번. 답 폴더는 `out\`에 있을 때와 보관함에 있을 때, 답이 난 지 몇 시간일 때와 80시간일 때) 파일 하나를 지움·빈 것·깨진 글·목록·반쪽으로 바꾸고 넣기 도구를 세 번 돌림 → 새 `idea`가 `in\`에 안 생김 · 넣기 도구가 읽는 차례마다 그 읽기 하나만 `PermissionError`로 실패시킴 → 안 생김(80시간 지난 실패 2번에서 `out\` 폴더도 없을 때가 ⑤다) |
| ⓦ 알면서 두는 것 | 이름에 `known`을 넣은 시험으로 지금 모습만 적어 둠: 시계가 튄 기록에서 줄을 끝에 덧붙임(⑤), 미래 시각 때문에 거절된 줄을 지움(④), 사본도 흔적도 없는 줄을 지움(③), 보낸 뒤 새 승인이 있었고 두 곳이 다 깨짐(①). 번호는 설계 11절 12번 '보장 밖'의 것 |

- **고치기 전에** 시험 파일만 먼저 넣고 `test_gemini_d2.py`를 돌려 실패한 이름을 적는다. ⓠ의 글자 넷, ⓡ, ⓢ의 하나짜리와 같은 글, 둘 다 깨진 때, 확인 안 한 답 2건, ⓥ의 읽기 실패(80시간)는 실패해야 하고, ⓣ·ⓤ·ⓦ와 CRLF는 지나가야 한다(ⓦ의 ①은 고치기 전에도 나간다). 다르면 까닭을 적는다.
- **일부러 깨기**: 저장소 밖 임시 폴더에 새 커밋을 꺼내 한 곳씩 깨고 잡히는지 본다. 적어도 ①을 되돌림, ②의 견줌을 `<= 2`로·`line.splitlines()`(바이트)로·없앰, ③을 없앰·`False`로·SUCCESS 가지 안으로 옮김, ④의 두 이름을 하나씩 뺌, ⑤의 새 줄을 뺌, ⓤ의 네 곳. 안 잡힌 것은 시험을 더하거나 까닭을 적는다.
- 끝에 첫 지시문 4절의 일곱 명령을 글자 그대로 한 번 모두 돌린다. '앞'은 고침 1 Judge 보고 11번 표의 '검토' 칸이다(다시 재지 않아도 된다). **새 실패 0, 지운 시험·skip 0**(옮긴 것은 적는다).

## 4. 끝내기

커밋 1개를 **더한다**(앞 커밋을 고치지 않음): `fix(gemini-d2): ASCII sent lines, a line the daily count cannot see is bad, an unreadable result holds the idea gate (gemini-idea-kind-fix2)`. 병합·push 없음, worktree 깨끗.

보고서의 '고침 2' 절: (a) ①~⑤ 고친 자리(파일:행) (b) ⓠ~ⓦ와 시험 이름 (c) 고치기 전 실패한 시험 이름 (d) 일곱 명령의 결과 줄 (e) 고친 앞 시험과 까닭 (f) 일부러 깬 목록과 결과 (g) 이 글과 다르게 한 것과 까닭(없으면 '없음') (h) 남은 걱정. 모델 이름·계정 이름·계좌 숫자를 적지 않는다.
마지막 답: 커밋 전체 해시와 부모 · 바뀐 파일 · 보고 sha256 · 위 (c)(d)(g)(h) 요약. 마지막 줄은 `BUILDER_STATUS: DONE` 또는 `BUILDER_STATUS: BLOCKED`.
