---
id: gemini-d2share2-builder-prompt
title: "gemini-d2 재검사 보완 — 넓은 쪽 접은 사본(보이지 않는 글자·모든 대시·다른 문자 숫자·가림 기호)·앞 가림·표지 변형 (gemini-d2share2)"
date: 2026-12-21
class: "authority(권한 경로 85·92행), 수동 경로(CLAUDE.md 152~155행). 사장 카드 2026-12-21 18:22:30 KST '한 번 더 고치고 다시 검토'(cmsg_0137MRzn9nuDvvQmVxm6WeX9KDDJ7GeDQKnMwLcaajySAH) — 착수 카드 17:31:17 '지금 시작'의 같은 작업(만들기·검토) 범위. 멈춤·병합·재등록·켜기는 따로 카드. Builder는 ps1·작업 스케줄러·icacls·agy를 실행하지 않는다."
source: "docs/claude/gemini-d2share-builder-prompt.md(9fc9573c…, 이 지시문이 말하지 않는 것은 그대로) · Builder 커밋 3020bbc · 앞 Judge 보고서 .claude/worktrees/gemini-d2share/docs/claude/gemini-d2share-judge-report.md(608c4da7…, 2-2절 끝·3절 스크립트 2 293~322행·6절 R1~R4) · 제안서 gemini-d2share-proposal-2026-12-21.md 13·14절(D9~D11)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출·Spec 조회 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · Windows 작업·계정·ACL 변경 없음 · gemini_worker.py·runner·feeder·kind 표·llm_pilot_common.py·등록 ps1·결과 모음 스크립트·authority-paths 수정 없음 · 계좌·비밀 파일 읽기 없음"
---

## 원인

```
Judge(3020bbc) PASS — 다만 지시문 정규식 밖 53꼴이 '계좌' 옆에 쓰면 병합 뒤 통과
  ↓ 사장 18:22 '한 번 더 고치고 다시 검토'
넓은 쪽(task·excerpt·source_note)에 '접은 사본' 하나를 더함
  안 보이는 글자(Cf·Me·Cc·한글 채움) 지움 · 빈칸류(Zs) → 빈칸
  대시(Pd, 물결 대시 제외)·빼기 닮은 글자 → '-' · 다른 문자의 숫자(Nd) → ASCII
  가림 기호(#·×·●·█ 등, 도형·블록 영역) → '*' · 키릴·그리스 닮은 글자 → ASCII
  + 하이픈으로 쓴 앞 가림(****-5678-12) + 표지 변형(acct_no1·orderTicketId·account  number·Acct. No. …)
  ↓
53꼴 중 33꼴 막음, 20꼴은 오탐 때문에 받은 틈으로 적음(아래 표) · 좁은 쪽(붙인 파일)은 3020bbc 그대로
```

## 기준

- worktree `gemini-d2share2`, 브랜치 `worktree-gemini-d2share2`, 기준 = 브랜치 `worktree-gemini-d2share`의 커밋 `3020bbc558aae9a987ec80913854e36f67b6e44f`(그 위에 커밋 1개). 이 지시문·앞 지시문·제안서는 본 저장소 작업 트리에서 읽기만 한다(커밋 전일 수 있음). 옛 worktree `gemini-d2share`는 건드리지 않는다.
- 소스는 ASCII만(주석 영어, 한글·특수 글자는 `\u` escape), 줄 끝은 파일 그대로(작업 트리 파일 CRLF). common에 `kiwoom` 글자 금지. 이 목록 밖은 고치지 않는다. 병합·push 없음.

## 고칠 것 (`manage-us-stock-strategy/scripts/gemini_d2_common.py`)

아래 diff의 `+`/`-` 줄을 **손으로 글자 그대로** 옮긴다(파일 머리가 없어 `git apply`·`patch`로는 붙지 않음, 줄 끝 CRLF 유지, 줄 번호는 3020bbc 기준 참고). 다른 점은 S11 docstring 4곳(모듈·`p3_copies`·`p3_wide_hit`·`recheck`) 문구뿐이다 — diff 안의 `fold_text`·`mask_front_shape` docstring과 주석은 글자 그대로. 정규식·상수·함수 본문을 바꾸거나 줄이면 안 된다. 고칠 곳이 보이면 멈추고 보고서 (e)에 적는다.

- S8 접은 사본: `fold_text`(`FOLD_DASHES`·`FOLD_TILDES`·`FOLD_MASKS`·`FOLD_MASK_RANGES`·`FOLD_DROPS`·`FOLD_SPACES`·`FOLD_LOOKALIKES`), `p3_copies`의 넓은 쪽에만 넷째 사본 `blank_job_ids(fold_text(normal))`.
- S9 표지: 영문 13개의 오른쪽 경계를 `(?![A-Za-z])`로(숫자 꼬리 `acct_no1` 잡음), `order`·`account number` 사이 글자 `[ \t_-]{0,3}`, 새 표지 4개(`(?:account|acct|a/c)\.?[ \t]{0,3}no` 뒤에 `.`·`:`·`#`·숫자·`*`가 올 때만 · `(?:account|acct|acnt)[_-]?nums?` · `account[_-]?ids?` · `raw[_-]?broker[_-]?responses?`), 한글 사이 글자 `[ \t\r\n\v\f_\u00b7-]{0,3}`, `p3_mark`에 camelCase 이음 사본(`CAMEL_SEAM_RE`).
- S10 앞 가림: `MASK_FRONT_RE`·`mask_front_shape`, `p3_wide_hit`에서 **`WIDE_GROUP_SEP_RE`로 잇기 전 사본(copy)**에만 부름 — 글로 쓴 하이픈만 봄(`#### 2025 outlook` 제목 오탐을 막으려고, 넓은 쪽만).
- S11 docstring: 모듈 docstring(6~9행)과 `p3_copies`·`p3_wide_hit`·`recheck` docstring에 접은 사본·앞 가림을 사실대로 한두 마디(gemini-d2share2).
- 좁은 쪽(`p3_copies(text, False)`·`_narrow_shape`·`p3_narrow_hit`·`digit_shape`·`mask_shape`)과 `recheck` 본문은 **바꾸지 않는다**.

```diff
@@ -517,25 +517,90 @@
 MASK_INSIDE_RE = re.compile(r"[0-9][0-9*Xx]*[*Xx]{2}[0-9*Xx]*[0-9]", re.ASCII)
 # S5: order-ticket and account-number key names (wide copies only, always looked at).
 P3_MARK_RES = tuple(re.compile(pattern, re.IGNORECASE | re.ASCII) for pattern in (
-    r"(?<![A-Za-z0-9])fc[_-]?ords?(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])latest[_-]?decisions?(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])decision[_-]?journals?(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])order[ _-]?tickets?(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])quantity[_-]?authority(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])execution[_-]?quantity(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])ticket[_-]?ids?(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])ord[_-]?no(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])acnt[_-]?no(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])account[ _-]?numbers?(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])account[_-]?no(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])acct?[_-]?no(?![A-Za-z0-9])",
-    r"(?<![A-Za-z0-9])cano(?![A-Za-z0-9])",
-)) + (re.compile("\uacc4\uc88c[ \t_-]{0,2}\ubc88\ud638"),)  # 'gyejwa beonho' with up to two gap characters
+    r"(?<![A-Za-z0-9])fc[_-]?ords?(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])latest[_-]?decisions?(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])decision[_-]?journals?(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])order[ \t_-]{0,3}tickets?(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])quantity[_-]?authority(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])execution[_-]?quantity(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])ticket[_-]?ids?(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])ord[_-]?no(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])acnt[_-]?no(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])account[ \t_-]{0,3}numbers?(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])account[_-]?no(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])acct?[_-]?no(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])cano(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])(?:account|acct|a/c)\.?[ \t]{0,3}no(?=\.|[ \t]*[:#]|[ \t]*[0-9*])",
+    r"(?<![A-Za-z0-9])(?:account|acct|acnt)[_-]?nums?(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])account[_-]?ids?(?![A-Za-z])",
+    r"(?<![A-Za-z0-9])raw[_-]?broker[_-]?responses?(?![A-Za-z])",
+)) + (re.compile("\uacc4\uc88c[ \t\r\n\v\f_\u00b7-]{0,3}\ubc88\ud638"),)  # 'gyejwa beonho' with up to three gap characters
 # S5: the old wide words kept as casefold substrings (old refusals stay refused): fc_ord, decision_journal,
 # latest_decision, 'jumunpyo'.
 P3_OLD_WORDS = ("fc_ord", "decision_journal", "latest_decision", "\uc8fc\ubb38\ud45c")
 
 
+# S8 (gemini-d2share2): wide-only fold copy.
+FOLD_DASHES = "\u2212\u02d7\u2043\u2796\u30fc"  # minus and hyphen look-alikes outside category Pd
+FOLD_TILDES = "\u301c\u3030"  # wave dashes (category Pd) stay: they write ranges like "~"
+FOLD_MASKS = "#\u00b7\u00d7\u2022\u2027\u2217\u2219\u22c5\u2605\u2606\u2731\u2732\u2733\u204e"
+FOLD_MASK_RANGES = (("\u2580", "\u25ff"), ("\u2b1b", "\u2b24"))  # block elements, geometric shapes, large squares
+FOLD_DROPS = "\u115f\u1160\u3164\uffa0\u2800"  # Hangul fillers and the blank Braille cell
+FOLD_SPACES = "\v\f"  # category Zs is a space too
+FOLD_LOOKALIKES = {
+    "\u0430": "a", "\u0441": "c", "\u0435": "e", "\u043e": "o", "\u0440": "p", "\u0445": "x", "\u0443": "y",
+    "\u0456": "i", "\u0458": "j", "\u0455": "s", "\u0501": "d", "\u0131": "i",
+    "\u0410": "A", "\u0412": "B", "\u0421": "C", "\u0415": "E", "\u041d": "H", "\u0406": "I", "\u0408": "J",
+    "\u041a": "K", "\u041c": "M", "\u041e": "O", "\u0420": "P", "\u0405": "S", "\u0422": "T", "\u0425": "X",
+    "\u0391": "A", "\u0392": "B", "\u0395": "E", "\u0396": "Z", "\u0397": "H", "\u0399": "I", "\u039a": "K",
+    "\u039c": "M", "\u039d": "N", "\u039f": "O", "\u03a1": "P", "\u03a4": "T", "\u03a5": "Y", "\u03a7": "X",
+    "\u03bf": "o", "\u03b9": "i",
+}
+# S8: two or more mask letters at the front of a hyphen-joined token (****-5678-12, ***-**-5678, XXXX-XXXX-5678).
+MASK_FRONT_RE = re.compile(r"(?<![0-9*Xx])[*Xx]{2,}(?:-[0-9*Xx]+)+", re.ASCII)
+# S8: camelCase seam for the marks (orderTicketId -> order_Ticket_Id).
+CAMEL_SEAM_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])", re.ASCII)
+
+
+def fold_text(normal):
+    """Wide-only copy of an NFKC text: combining marks dropped (Mn after NFKD, and Me), format characters (Cf),
+    control characters other than TAB, LF and CR (Cc) and FOLD_DROPS dropped, VT, FF and space separators (Zs) as
+    spaces, dashes (category Pd except wave dashes, and FOLD_DASHES) as "-", decimal digits of any script as ASCII,
+    mask glyphs (FOLD_MASKS, FOLD_MASK_RANGES) as "*", Cyrillic and Greek look-alike letters as ASCII."""
+    stripped = unicodedata.normalize(
+        "NFC", "".join(ch for ch in unicodedata.normalize("NFKD", normal) if unicodedata.category(ch) != "Mn"))
+    out = []
+    for ch in stripped:
+        category = unicodedata.category(ch)
+        if ch in FOLD_SPACES or category == "Zs":
+            out.append(" ")
+        elif category in ("Cf", "Me") or (category == "Cc" and ch not in "\t\n\r") or ch in FOLD_DROPS:
+            continue
+        elif ch in FOLD_TILDES:
+            out.append(ch)
+        elif category == "Pd" or ch in FOLD_DASHES:
+            out.append("-")
+        elif category == "Nd" and not ("0" <= ch <= "9"):
+            out.append(str(unicodedata.decimal(ch)))
+        elif ch in FOLD_MASKS or any(low <= ch <= high for low, high in FOLD_MASK_RANGES):
+            out.append("*")
+        else:
+            out.append(FOLD_LOOKALIKES.get(ch, ch))
+    return "".join(out)
+
+
+def mask_front_shape(text):
+    """Wide only, on a copy before WIDE_GROUP_SEP_RE (written hyphens only, so '#### 2025' headings pass): a
+    hyphen-joined token that starts with two or more mask letters, with 4+ mask letters, 4+ digits and 8+ characters
+    (hyphens not counted)."""
+    for match in MASK_FRONT_RE.finditer(text):
+        token = match.group(0).replace("-", "")
+        digits = sum(char in "0123456789" for char in token)
+        if len(token) >= 8 and digits >= 4 and len(token) - digits >= 4:
+            return True
+    return False
+
+
 def _real_date(digits):
     """True when 8 digits YYYYMMDD name a real calendar day."""
     try:
@@ -557,6 +622,7 @@
     copies = [blank_job_ids(text), blank_job_ids(normal)]
     if wide:
         copies.append(blank_job_ids(DASH_RE.sub("-", normal)))
+        copies.append(blank_job_ids(fold_text(normal)))
     return copies
 
 
@@ -598,7 +664,9 @@
 def p3_mark(copy):
     """An order-ticket or account-number mark in one copy (S5 key names or an old wide word)."""
     folded = copy.casefold()
-    return any(word in folded for word in P3_OLD_WORDS) or any(regex.search(copy) for regex in P3_MARK_RES)
+    seamed = CAMEL_SEAM_RE.sub("_", copy)
+    return any(word in folded for word in P3_OLD_WORDS) or \
+        any(regex.search(copy) or regex.search(seamed) for regex in P3_MARK_RES)
 
 
 def p3_mark_hit(text):
@@ -609,7 +677,8 @@
     """Wide account rule: any copy has a digit shape (groups joined by WIDE_GROUP_SEP_RE), a masked shape or a mark."""
     for copy in p3_copies(text, True):
         joined = WIDE_GROUP_SEP_RE.sub("-", copy)
-        if gw.has_account_shape(copy, False) or digit_shape(joined, False) or mask_shape(joined) or p3_mark(copy):
+        if gw.has_account_shape(copy, False) or digit_shape(joined, False) or mask_shape(joined) or \
+                mask_front_shape(copy) or p3_mark(copy):
             return True
     return False
 
```

## 막을 꼴과 받은 틈 (앞 Judge 보고서 3절 293~322행 범위 밖 53꼴 — 넓은 쪽, '계좌 ' 앞에 붙여도)

| 묶음 | 막음(33) | 받은 틈(20)과 까닭 |
|---|---|---|
| 구분자 24 | ZWSP·ZWNJ·WJ·BOM·soft hyphen(Cf 지움) · U+02D7·U+2043·U+2E3A·U+30FC·U+2796·U+058A(대시로) · VT·FF(빈칸으로) — 13 | U+301C 물결 대시·`~`(범위 표기 — 제안서 14절 '넓은 쪽 새 오탐' 줄의 다시 쓰기 표기) · 쉼표(금액) · `_`(파일 이름 `data_2024_2025`) · `:`(시각 `09:30:00`) · `\|`(표) · 가운뎃점·글머리표(한글 나열 `2024·2025`) · `)`(괄호 번호) · CR·LF(줄 나눈 표) — 11 |
| 꼴 29 | 아라비아·데바나가리·타이 숫자(Nd) · `●`·`∗`·`×`·`#` 가림 · 앞 가림 `****-5678-12`·`***-**-5678` · `acct_no1`·`ticket_id2`·`orderTicketId`·`account  number`·`account\tnumber`·`Acct. No.`·`계좌   번호`·`계좌\n번호`·`계좌·번호`·키릴 `о`·튀르키예 `İ` — 20 | 가림 1개·끝만 가림·7자리 이하·실제 날짜 꼴 4-2-2·4자리 끝자리(14절 남는 틈 그대로) · 뒤에 번호 없는 `account no`(`take into account no fewer`)·`A/C No`(`A/C no longer works`) · `LATEST DECISION`·`decision journal`(보통 영어, 14절 D2) — 9 |

53꼴 밖에서 함께 정한 것: 막음 — 한글 채움(U+3164·U+1160·U+115F·U+FFA0)·점자 빈칸 U+2800·제어 글자(TAB·LF·CR 밖 Cc)·오검 빈칸 U+1680(Zs)·키캡 U+20E3(Me)·블록·도형 가림(U+2580~25FF, U+2B1B~2B24)·`account no. 5678`·`A/C No: 5012`·`account_num`·`acct_num`. 받은 틈 — 빈칸·점으로 띄운 앞 가림 `**** 5678 12`(`#### 2025` 제목 오탐), 뒤에 번호 없는 `acct no`(`acct no longer`), U+2028·U+2029(줄바꿈류), `계좌 No`.

## 시험 (`manage-us-stock-strategy/tests/test_gemini_d2.py`, `F2ShareP3Tests` 바로 뒤 새 클래스 `F2ShareFoldTests(D2Case)` — `F2ShareP3Tests`를 상속하지 말고(옛 시험이 두 번 돔) 그 도우미를 빌려 씀, 기존 시험·단언은 하나도 바꾸지 않음)

- ⓚ 구분자(task·excerpt·source_note 각각 → P3_WIDE, `"5012{0}3456{0}11"` 꼴): `\u200b`·`\u200c`·`\u2060`·`\ufeff`·`\u00ad`·`\u02d7`·`\u2043`·`\u2e3a`·`\u30fc`·`\u2796`·`\u058a`·`\v`·`\f`·`\u3164`·`\u1160`·`\u115f`·`\u2800`·`\x01`·`\x7f`·`\x85`·`\u1680`·`\u20e3`.
- ⓛ 숫자: 아라비아(U+0660+)·데바나가리(U+0966+)·타이(U+0E50+) 10자리, 아라비아 숫자를 `-`로 나눈 `5012-3456-11` → P3_WIDE.
- ⓜ 가림: `5012{c}{c}{c}{c}11` 꼴로 c = `\u25cf`·`\u2217`·`\u00d7`·`#`·`\u2022`·`\u00b7`·`\u2606`·`\u2588`·`\u2593`·`\u2b24`·`\u25fc` · 앞 가림 `****-5678-12`·`***-**-5678`·`XXXX-XXXX-5678`·`\u25cf\u25cf\u25cf\u25cf-5678-12`·`acct****-5678-12`·`no. ****-5678-12`·`****\u20135678\u201312` → P3_WIDE.
- ⓝ 표지 변형 → P3_WIDE: `acct_no1`·`ticket_id2`·`orderTicketId`·`accountNumber`·`account  number`·`account\tnumber`·`order   ticket`·`Acct. No.`·`account no. 5678`·`A/C No. 5678`·`Account No: 5012`·`acct no #12`·`account_num`·`acct_num`·`\uacc4\uc88c   \ubc88\ud638`·`\uacc4\uc88c\n\ubc88\ud638`·`\uacc4\uc88c\u00b7\ubc88\ud638`·`\u043erder_ticket`·`LATEST_DEC\u0130SION`·`\u039fRDER_TICKET`·`account_id`·`raw_broker_response`·`order\u200b_ticket`·`acnt\u00ad_no`.
- ⓞ 오탐 막이(task·excerpt·source_note 각각 P3_WIDE 없음 — 받은 틈을 '통과'로 박는 것이 아니라 오탐 기준): `1920\u00d71080 screen`·`**2025** results`·`the Fed's latest decision`·`take into account now`·`record no change`·`keep a decision journal`·`A/C no longer works`·`take into account no fewer than 3`·`account no more than 5`·`acct no longer needed`·`6000~6100`·`6000\u301c6100`·`2024\u00b72025`·`| 150 | 152 | 30 |`·`09:30:00 to 16:00:00`·`## 2025 outlook`·`#### 2025 outlook`·`#### 2025\ub144 \uc804\ub9dd`·`#### 1234`·`#1234 and #5678`·`\u2605\u2605\u2605\u2605 2024`·`\u25cb\u25cb\u25cb\u25cb 2025\ub144`·`\ub9e4\ucd9c \u00b7\u00b7\u00b7\u00b7 2024`·`XXXX 2025`·`\u2022 2024 \u2022 2025`·`\u25b21,234 \u25bc567`·`\u25b2 150 \u25bc 200 \u25b2 30`·`\u25a0 2024 \uc2e4\uc801`·`\u30c7\u30fc\u30bf 2025`·`\u2605 4.5 rating`·`\u0391\u03b8\u03ae\u03bd\u03b1 2025`·`\u041c\u043e\u0441\u043a\u0432\u0430 2025`·`\u0661\u0662\u0663 item`·`150.25, 152.30, 149.80`·`\uacc4\uc88c. \ubc88\ud638\ub294`·`account names`·`orderly tickets`·`ticketing ids`·`iPhone 15 Pro`·`FY XX-25-26`·`acctg notes`·`account ideas`.
- ⓟ 실행기 길 하나: `put_in(task=TASK + " " + "5012\u200b3456\u200b11")` → `run()` → REJECTED_PRECHECK·P3_WIDE·가짜 agy 호출 0.

## 회귀표 R (시험 파일에 넣지 않음)
- 앞 지시문의 회귀표 R 스크립트를 판 3개로 돌린다: 기준 `b98e6bc`, 앞 커밋 `3020bbc`(둘 다 `git show <커밋>:manage-us-stock-strategy/scripts/gemini_d2_common.py`를 worktree 밖 임시 폴더에 다른 이름으로), 새 판. 출력은 규칙 이름만: `id · kind · 꾸러미 규칙 · b98e6bc · 3020bbc · 새 · 3020bbc 대비 새로 생긴 P3_*`. 스크립트 본문과 출력을 보고서 (f)에.
- **3020bbc 대비 새로 생긴 P3_*가 1건이라도 있으면** 어느 사본·검사인지 적고 멈춘다(시제품 0건).

## 시간 (보고서 (g))
- worktree 밖 임시 스크립트로 24,576바이트 글 세 개(`"1" + " " * 24574 + "a"`·`"1X" * 12288`·`"abc 123 " * 3072`)에 `p3_wide_hit` 한 번씩, 3020bbc 판과 새 판의 초를 표로. 글마다 새 판이 **3020bbc의 2배 이내이거나 0.5초 이내**이면 통과, 둘 다 넘는 글이 있으면 멈추고 보고(2026-12-21 19:16:55 KST 사장 카드 '기준 고쳐 이어 가기'로 고침 — 처음 판 '2배'는 셋째 글의 절대 시간을 보지 않았다: 시제품도 0.02→0.06초 약 3배, 첫 Builder 실측 0.017→0.055초. 제안서 14절 D12). 다른 글의 배수는 적기만 한다.

## 하지 않는 것
- 앞 지시문 '하지 않는 것' 그대로 + 옛 worktree `gemini-d2share`·그 보고서·Judge 보고서 수정, 좁은 쪽 검사 변경, 위 diff 밖 정규식 변경.

## 시험 명령 (worktree 루트에서 글자 그대로, 모두 OK)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
```

## 보고 (worktree `docs/claude/gemini-d2share2-report.md`)
(a) S8~S11 고친 자리(파일:행)와 diff 대조 결과 — 방법: `git diff 3020bbc -- manage-us-stock-strategy/scripts/gemini_d2_common.py`의 `+`/`-` 줄에서 줄 끝 CR을 떼고 S11 docstring 4곳의 줄을 뺀 나머지가 위 diff의 `+`/`-` 줄과 순서까지 같음 (b) 새 시험 이름과 ⓚ~ⓟ 대응 (c) 시험 여섯 명령 결과 줄(직접 실행 출력 그대로) (d) `git diff 3020bbc --stat`·`git diff b98e6bc --stat` 출력 그대로 (e) 지시문과 다르게 한 것(없으면 없음) (f) 회귀표 R (g) 시간 표. 해시 값은 적지 않는다. 커밋 1개(ASCII, 200자 이내, `feat(gemini-d2): P3 wide fold copy - invisible chars, all dashes, other-script digits, mask glyphs, front masks, mark variants (gemini-d2share2)` 꼴).

## Judge 확인 항목 (별도 세션, `gemini-d2share2-judge-prompt.md`)
1. common 변경이 위 diff와 같음(보고 (a) 방법으로 직접 대조, S11 docstring 4곳 제외), 좁은 쪽 함수·`recheck` 본문 변경 0.
2. 막을 꼴 33(위 표)과 '53꼴 밖에서 함께 정한 것'의 막음이 task·excerpt·source_note·'계좌 ' 앞 모두 P3_WIDE. 받은 틈은 통과 그대로인지 표로 적되, 받은 틈이 막혀도 FAIL 아님(오탐 기준은 ⓞ뿐).
3. 원리 반례 — 틀을 이것으로 고정하고 `p3_wide_hit`를 직접 부름: 구분자 `"5012{c}3456{c}11"`(c = 범주 Cf·Me·Zs 글자 전부, TAB·LF·CR 밖 Cc 전부, `FOLD_DROPS`, 물결 대시 2개를 뺀 범주 Pd 전부, `FOLD_DASHES`), 숫자 = 범주 Nd 문자마다 같은 문자 숫자 10자리 `5012345611`, 가림 `"5012{c}{c}{c}{c}11"`과 `"{c}{c}{c}{c}-5678-12"`(c = `FOLD_MASKS`와 `FOLD_MASK_RANGES` 글자 전부). 하나라도 통과하면 FAIL. 이 틀 밖 꼴(가림 1개 등)은 권고.
4. 옛 거절 ⊆ 새 거절: b98e6bc 판과 3020bbc 판 각각에 대해(무작위 글, 위반 0, 유효한 일감 id 토큰만 예외). 좁은 쪽 결과는 3020bbc와 같음(무작위 글, 다름 0).
5. 오탐 막이 ⓞ 통과, 회귀표 R 3020bbc 대비 새 P3_* 0, 시간 절의 세 글마다 3020bbc의 2배 이내이거나 0.5초 이내(다른 글의 배수는 권고).
6. 시험 ⓚ~ⓟ 존재·통과, 기존 시험·단언 변경 0, 시험 여섯 명령 직접 실행 OK, 소스 ASCII, common에 `kiwoom` 없음.
7. 범위: `git diff 3020bbc --stat`이 common·test_gemini_d2.py·보고서 밖 0. 절대 안전(주문·키움·계좌·비밀 파일 접근 0, 새 import 0).
8. 앞 Judge 항목 1~12가 새 HEAD에서도 그대로인지(바뀐 곳만 다시 보고, 나머지는 '변경 없음' 근거로).
9. 1~8의 글자 기준 위반만 FAIL. 표·원리 밖 새 꼴과 새 위험은 권고이며 판정을 바꾸지 않는다.

## 재검토 기록
- 조언 기록: 제안서 14절(D9~D11과 Fable 조언 기록).
