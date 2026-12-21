---
id: gemini-d2share2-judge-report
title: "gemini-d2share2 독립 Judge 보고 — 넓은 쪽 접은 사본·앞 가림·표지 변형 보완"
date: 2026-12-21
judge_prompt: "docs/claude/gemini-d2share2-judge-prompt.md (본 저장소 작업 트리, sha256 e3e940135af0b73c77aea21303569a65f5011f719ba4bb1a8571f4126e135b24 — 일치)"
builder_prompt: "docs/claude/gemini-d2share2-builder-prompt.md (sha256 e8db39e6435636e5799859a74e92d7777f10024dc0f997adac877174566b25df — 일치)"
base: "3020bbc558aae9a987ec80913854e36f67b6e44f (브랜치 worktree-gemini-d2share), 그 아래 b98e6bc7ef5df743677ff5fb4cd21c0a75fdde4e (codex/master-recovery-expansion 끝과 같음 — 다른 조각 병합·다시 얹기 없음)"
commit: "7f7f159616c2621b37976e32a1632b145a123623 (worktree HEAD, 브랜치 worktree-gemini-d2share2, 부모 3020bbc, 작업 트리 깨끗)"
builder_report: "docs/claude/gemini-d2share2-report.md (커밋 안, sha256 17956c2c9514ad141430c6434a5116758271d1ac189af4f23800c9482917a25f — 일치)"
session: "별도 Judge 세션(읽기만 + 시험·회귀표·반례 스크립트 실행). 사장 카드 2026-12-21 17:31:17 '지금 시작' · 18:22:30 '한 번 더 고치고 다시 검토' · 19:16:55 '기준 고쳐 이어 가기' 범위, CLAUDE.md Manual route"
---

## 0. 판정

**PASS.** 확인 항목 1~8 모두 PASS(9번은 판정 규칙). 코드는 지시문 diff 글자 그대로이고(다른 줄은 S11 docstring 4곳뿐), 막을 꼴 33 + 함께 정한 막음 28은 여섯 자리(task·excerpt·source_note, 셋 각각 '계좌 ' 앞) 모두 막히며, 3번 틀로 만든 원리 반례(유니코드 범주 전체에서 뽑은 글 678개)는 하나도 통과하지 않는다. 옛 거절은 빠지지 않았고(무작위 8만 + 앞 Judge 6만 글, 위반 0) 좁은 쪽은 3020bbc와 같다. 오탐 막이 42꼴 통과, 회귀표 R 새 P3_* 0, 시간은 세 글 모두 기준 안(1.34배 · 1.35배 · 3.2배지만 0.06초).

남는 것은 권고뿐 — 3번 틀 밖 새 꼴(닮은 글자·목록 밖 가림 기호·원문자 숫자 등, 닫힌 목록 방식의 한계, R1), 다른 글의 느려짐(VT로 채운 글 0.01→2.7초, 막는 쪽이라 유출 아님, R2), docstring 한 마디(R3), 유니코드 판 의존(R4). 받은 틈의 까닭은 사실이다(R5).

```
지시문 diff와 글자 대조 101/101 (다른 줄 11개 = S11 docstring 4곳뿐)
        ↓
막을 꼴 33 + 함께 정한 막음 28 × 여섯 자리 모두 막힘 · 받은 틈 25는 통과 그대로
        ↓
원리 반례(Cf·Me·Zs·Cc·Pd·Nd·가림 전부) 통과 0
        ↓
옛 거절 ⊆ 새 거절(무작위 8만 + 앞 Judge 6만 글) 위반 0 · 좁은 쪽 3020bbc와 다름 0
        ↓
오탐 막이 42 통과 · 회귀표 R 새 P3_* 0 · 시간 세 글 모두 기준 안
        ↓
시험 여섯 명령 직접 실행 OK
        ↓
PASS (틀 밖 새 꼴·다른 글 시간은 권고)
```

## 1. 확인 표

경로 약칭: common = `manage-us-stock-strategy/scripts/gemini_d2_common.py`(커밋 7f7f159), test = `manage-us-stock-strategy/tests/test_gemini_d2.py`, prompt = 본 저장소 `docs/claude/gemini-d2share2-builder-prompt.md`. 스크립트는 모두 worktree 밖 `C:\Users\금동한\AppData\Local\Temp\claude\s\040786742654\scratchpad\judge2\`에 두고 `python -I <파일>`로 실행(`python -c` 없음). 기준 판은 `git show b98e6bc:…` → `gemini_d2_common_base.py`(sha256 2ddb97d2…61e7, 앞 Judge와 같음), `git show 3020bbc:…` → `gemini_d2_common_prev.py`(sha256 98dadf37…4879).

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | common 변경 = prompt diff(S11 docstring 4곳 제외), 좁은 쪽 함수·`recheck` 본문 변경 0 | PASS | 2절 `diffcheck.py`: `git diff 3020bbc`의 +/- 112줄 중 prompt diff +/- 101줄이 **순서까지 101/101** 맞음. 남는 11줄은 모두 docstring — 모듈 10~11(+2) · `p3_copies` 621~623(-1 +2) · `p3_wide_hit` 680~681(-1 +2) · `recheck` 711~712(-1 +2). AST로 다시 봄: 본문이 바뀐 함수는 `p3_copies`(628 `if wide:` 안 한 줄 더함, 좁은 길 문장 그대로)·`p3_mark`(670~672)·`p3_wide_hit`(684~685)뿐, 새 함수 `fold_text` 567·`mask_front_shape` 594, 새 상수 546~564, 바뀐 상수 `P3_MARK_RES` 521~539. `_narrow_shape` 690·`p3_narrow_hit` 694·`digit_shape` 632·`mask_shape` 658·`recheck` 702 본문(docstring 뺀 AST) 3020bbc와 같음. import 줄 변경 0 |
| 2 | 막을 꼴 33 + '53꼴 밖 함께 정한 것'의 막음이 task·excerpt·source_note·'계좌 ' 앞 모두 P3_WIDE, 받은 틈 표 | PASS | 3절 `probe2.py` ITEM2: 표 33꼴 + 함께 정한 막음 28꼴(한글 채움 4·점자 빈칸·Cc 5종·U+1680·U+20E3·블록/도형 가림 6종×(가운데·앞 가림)·`account no. 5678`·`A/C No: 5012`·`account_num`·`acct_num`) × 여섯 자리(task·excerpt·source_note, 그리고 셋 각각 앞에 '계좌 ') — 막히지 않은 곳 0/61. 받은 틈 25꼴(표 20 + U+2028·U+2029·`**** 5678 12`·`acct no`·`계좌 No`)은 여섯 자리 모두 통과 그대로(받은 틈 표는 3절 GAP 줄). 앞 Judge 53꼴로 다시 봐도 33 막힘·20 통과 — 지시문 표의 나눔과 같음(7절) |
| 3 | 원리 반례: 틀 고정, `p3_wide_hit` 직접 | PASS | 3절 ITEM3(unicodedata 17.0.0, Python 3.15.2): 구분자 `"5012{c}3456{c}11"` — Cf 170·Me 13·Zs 17·Cc(TAB·LF·CR 밖) 62·Pd(U+301C·U+3030 뺌) 25·`FOLD_DROPS` 5·`FOLD_DASHES` 5, 숫자 — Nd 770자(문자 체계 77개)마다 같은 체계 `5012345611`, 가림 — `FOLD_MASKS` 14 + U+2580~25FF 128 + U+2B1B~2B24 10 = 152자 × (`"5012{c}{c}{c}{c}11"`, `"{c}{c}{c}{c}-5678-12"`). **통과 0** |
| 4 | 옛 거절 ⊆ 새 거절(b98e6bc·3020bbc 각각, id 토큰만 예외), 좁은 쪽 = 3020bbc | PASS | 3절 FUZZ: A(4만 글, 시드 20261221, 사장이 푼 낱말 9개 뺀 조각) — b98e6bc 넓은 거절 17,273·좁은 거절 8,664, 3020bbc 넓은 거절 17,400·source_note 4,232 → 새 판에서 빠진 것 0. B(4만 글, 시드 20261222, 푼 낱말 9개 넣음) — 3020bbc 넓은 16,356·source_note 4,067 → 빠짐 0. 좁은 쪽 P3_NARROW와 `p3_narrow_hit` 다름 0, P3 밖 규칙(P1·P2·P4·P5) 다름 0(A·B 모두). 앞 Judge 퍼즈(6만, b98e6bc)도 새 판에서 넓은 35,625·좁은 19,550 → 위반 0(7절). b98e6bc 대조에서 푼 낱말을 뺀 까닭: 사장 카드 16:58:31로 일부러 푼 것이라 옛 거절 ⊆ 새 거절의 대상이 아님(앞 Judge 2-2절과 같은 잣대) |
| 5 | 오탐 막이 ⓞ, 회귀표 R 새 P3_* 0, 시간 | PASS | ⓞ: prompt 191행 42꼴을 그대로 읽어 task·excerpt·source_note → P3_WIDE 0(3절 ITEM5). 회귀표 R: Builder (f) 스크립트를 글자 그대로 뽑아 다시 돌림 — 14줄이 Builder와 같음, 3020bbc 대비 새 P3_* 0(5절). 시간(6절, 시험이 모두 끝난 뒤 3회): 첫째 글 7.89→10.52~10.54초(1.33~1.34배) · 둘째 3.17~3.19→4.28~4.32초(1.34~1.36배) — 2배 이내 · 셋째 0.019→0.060초(3.18~3.22배) — 0.5초 이내. '2배와 0.5초를 둘 다 넘는 글' 0 |
| 6 | 시험 ⓚ~ⓟ 존재·통과, 기존 시험·단언 변경 0, 여섯 명령 OK, 소스 ASCII, common에 `kiwoom` 없음 | PASS | 4절 `testlit.py`: `F2ShareFoldTests` test 550, 바로 앞 클래스 `F2ShareP3Tests`, 부모 `D2Case`(상속 안 함). 시험 6개 ⓚ572·ⓛ577·ⓜ590·ⓝ604·ⓞ622·ⓟ629. 시험 속 목록 = prompt 목록(ⓚ 22·ⓜ 가림 11·앞 가림 7·ⓝ 24·ⓞ 42 모두 같음, ⓛ 세 체계+아라비아 하이픈, ⓟ REJECTED_PRECHECK·P3_WIDE·호출 0). `-k F2ShareFoldTests -v` 6개 ok. test diff의 '-' 줄 0, skip·expectedFailure 수 2 = 3020bbc 2. common·test 바이트 모두 ASCII, CRLF 810/810·2101/2101, common `kiwoom` 0. 여섯 명령 모두 OK·종료 0(133·71·631·15·174·2 — Builder (c)와 같은 수, 4절). 시험 뒤 `git status --short`는 이 보고 파일 한 줄뿐 |
| 7 | 범위·절대 안전 | PASS | `git diff 3020bbc --stat` = 보고서·common·test 3개, 그 밖 경로 0줄. `git diff b98e6bc --name-only` = `.gitignore`·`gemini-d2share-report.md`·`gemini-d2share2-report.md`·common·test. worker·runner·feeder·ps1·assets·tools·.claude 0줄. 더한 코드 줄에 `open(`·`read_`·`Path(`·`os.`·`subprocess`·`environ`·`kiwoom`·`.env`·`socket`·`urllib`·import 0(‘write’ 한 건은 547행 주석 "they write ranges"). 새 함수는 글을 받아 글·참거짓만 돌려줌(567~602) |
| 8 | 앞 Judge 1~12가 새 HEAD에서도 그대로 | PASS | 7절 표 — 바뀐 곳(2번 S5 표지, 3번 반례, 4·7번 시험, 6·12번 회귀표)은 다시 돌려 확인, 나머지는 해당 파일·함수 변경 0 근거 |
| 9 | 1~8 글자 기준 위반만 FAIL | — | 1~8 위반 없음. 표·틀 밖 새 꼴과 새 위험은 8절 권고 R1~R5(판정을 바꾸지 않음) |

## 2. 1번 — diff 대조 `diffcheck.py` (sha256 531d5de7…b664)

`git diff 3020bbc -- manage-us-stock-strategy/scripts/gemini_d2_common.py > common.diff` 뒤 `python -I diffcheck.py common.diff <prompt> gemini_d2_common_prev.py <worktree common>`. Builder의 `diffcheck.py`는 쓰지 않고 따로 짬(순서 맞추기는 difflib, 남는 줄이 docstring뿐인지는 AST로 따로 확인).

```python
"""gemini-d2share2 Judge item 1: the common change equals the prompt diff except the S11 docstrings (4 places),
and the narrow-side functions and the recheck body are unchanged. Prints labels, counts and True/False only.
Usage: python -I diffcheck.py <git diff file> <builder prompt> <old common 3020bbc> <new common>"""
import ast
import difflib
import sys
from pathlib import Path

DIFF, PROMPT, OLD, NEW = (Path(arg) for arg in sys.argv[1:5])

# 1. +/- lines of the real diff (headers left out), line-end CR removed
real = []
for raw in DIFF.read_bytes().decode("utf-8").split("\n"):
    line = raw.rstrip("\r")
    if line.startswith("+++") or line.startswith("---"):
        continue
    if line.startswith("+") or line.startswith("-"):
        real.append(line)

# 2. +/- lines of the ```diff block in the prompt
prompt_text = PROMPT.read_text(encoding="utf-8")
block = prompt_text.split("```diff", 1)[1].split("```", 1)[0]
want = [line for line in block.split("\n") if (line.startswith("+") or line.startswith("-"))]
print("real_lines", len(real), "prompt_lines", len(want))

# 3. align: every prompt line must appear in the real lines in the same order; the rest of the real lines are listed
matcher = difflib.SequenceMatcher(a=want, b=real, autojunk=False)
matched = sum(block.size for block in matcher.get_matching_blocks())
print("prompt_lines_matched_in_order", matched, "of", len(want))
extra = []
for tag, i1, i2, j1, j2 in matcher.get_opcodes():
    if tag in ("replace", "delete"):
        print("PROMPT_LINE_NOT_IN_REAL", tag, i1, i2)
    if tag in ("replace", "insert"):
        extra.extend(real[j1:j2])
print("real_lines_not_in_prompt", len(extra))
for line in extra:
    print("EXTRA", line[:1], line[1:].strip()[:70])


# 4. AST: outside the prompt diff only docstrings of module, p3_copies, p3_wide_hit and recheck may differ
def tree(path):
    return ast.parse(path.read_text(encoding="utf-8"))


def strip_doc(node):
    node = ast.parse(ast.unparse(node)).body[0] if not isinstance(node, ast.Module) else ast.parse(ast.unparse(node))
    body = node.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and \
            isinstance(body[0].value.value, str):
        node.body = body[1:]
    return ast.dump(node)


def doc(node):
    return ast.get_docstring(node, clean=False)


old_t, new_t = tree(OLD), tree(NEW)
old_f = {n.name: n for n in old_t.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
new_f = {n.name: n for n in new_t.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
print("module_docstring_changed", doc(old_t) != doc(new_t))
print("functions_removed", sorted(set(old_f) - set(new_f)))
print("functions_added", sorted(set(new_f) - set(old_f)))
doc_changed = sorted(name for name in old_f if name in new_f and doc(old_f[name]) != doc(new_f[name]))
print("docstring_changed_in", doc_changed)
body_changed = sorted(name for name in old_f if name in new_f and strip_doc(old_f[name]) != strip_doc(new_f[name]))
print("body_changed_in", body_changed)
for name in ("_narrow_shape", "p3_narrow_hit", "digit_shape", "mask_shape", "recheck", "strip_web_urls",
             "blank_job_ids", "_real_date"):
    print("UNCHANGED_BODY", name, strip_doc(old_f[name]) == strip_doc(new_f[name]))

# p3_copies: the narrow path (wide False) keeps the same statements; only the `if wide:` block grows by one line
oc, nc = old_f["p3_copies"], new_f["p3_copies"]
o_if = [s for s in oc.body if isinstance(s, ast.If)][0]
n_if = [s for s in nc.body if isinstance(s, ast.If)][0]
o_rest = [ast.dump(s) for s in oc.body if not isinstance(s, ast.If)]
n_rest = [ast.dump(s) for s in nc.body if not isinstance(s, ast.If)]
print("p3_copies_non_if_statements_same", o_rest[1:] == n_rest[1:],  # [0] is the docstring
      "if_test_same", ast.dump(o_if.test) == ast.dump(n_if.test),
      "if_body_old_kept_as_prefix", [ast.dump(s) for s in o_if.body] == [ast.dump(s) for s in n_if.body][:len(o_if.body)],
      "if_body_added", len(n_if.body) - len(o_if.body))
print("p3_copies_added_line", ast.unparse(n_if.body[-1]))

# module-level statements other than functions/classes: list changed assignment targets
def top_assigns(t):
    out = {}
    for n in t.body:
        if isinstance(n, ast.Assign):
            out[ast.unparse(n.targets[0])] = ast.dump(n.value)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            out["import:" + ast.unparse(n)] = ""
    return out


oa, na = top_assigns(old_t), top_assigns(new_t)
print("top_assign_added", sorted(k for k in na if k not in oa))
print("top_assign_removed", sorted(k for k in oa if k not in na))
print("top_assign_changed", sorted(k for k in oa if k in na and oa[k] != na[k]))
```

출력(EXTRA 줄은 코드 docstring 글 앞 70자):

```
real_lines 112 prompt_lines 101
prompt_lines_matched_in_order 101 of 101
real_lines_not_in_prompt 11
EXTRA + The wide side also looks at a fold copy (fold_text: invisible characte
EXTRA + mask glyphs and look-alike letters folded) and at front masks such as 
EXTRA - NFKC form with other dashes turned into "-". A hit in any copy is a hi
EXTRA + NFKC form with other dashes turned into "-" and the fold copy of the N
EXTRA + A hit in any copy is a hit."""
EXTRA - """Wide account rule: any copy has a digit shape (groups joined by WID
EXTRA + """Wide account rule: any copy (the fold copy included) has a digit sh
EXTRA + masked shape, a front mask in the copy before joining (mask_front_shap
EXTRA - address tokens blanked, or a mark in source_note as it is; P3_NARROW f
EXTRA + address tokens blanked, or a mark in source_note as it is; P3_NARROW f
EXTRA + The wide copies include the fold copy and front masks (gemini-d2share2
module_docstring_changed True
functions_removed []
functions_added ['fold_text', 'mask_front_shape']
docstring_changed_in ['p3_copies', 'p3_wide_hit', 'recheck']
body_changed_in ['p3_copies', 'p3_mark', 'p3_wide_hit']
UNCHANGED_BODY _narrow_shape True
UNCHANGED_BODY p3_narrow_hit True
UNCHANGED_BODY digit_shape True
UNCHANGED_BODY mask_shape True
UNCHANGED_BODY recheck True
UNCHANGED_BODY strip_web_urls True
UNCHANGED_BODY blank_job_ids True
UNCHANGED_BODY _real_date True
p3_copies_non_if_statements_same True if_test_same True if_body_old_kept_as_prefix True if_body_added 1
p3_copies_added_line copies.append(blank_job_ids(fold_text(normal)))
top_assign_added ['CAMEL_SEAM_RE', 'FOLD_DASHES', 'FOLD_DROPS', 'FOLD_LOOKALIKES', 'FOLD_MASKS', 'FOLD_MASK_RANGES', 'FOLD_SPACES', 'FOLD_TILDES', 'MASK_FRONT_RE']
top_assign_removed []
top_assign_changed ['P3_MARK_RES']
exit=0
```

S11 docstring 4곳의 글은 사실과 맞다(접은 사본·앞 가림·좁은 쪽 그대로). 한 군데 말이 조금 넘침 → 권고 R3.

## 3. 2·3·4·5(ⓞ)번 — `probe2.py` (sha256 43aeb9e7…af9d)

`python -I probe2.py <worktree> <임시 폴더> <prompt>`. 합성 글만(큐·계좌·비밀·실명 파일 읽지 않음, 실명 낱말은 가짜 1개, worker_cfg 사용자·폴더도 가짜). 넓은 쪽 자리는 시험 `wide_each`와 같음(task = TASK + " " + 글, excerpt = 글, source_note = 글) + 셋 각각 '계좌 ' 앞.

```python
"""gemini-d2share2 Judge items 2, 3, 4 and 5 (o): blocked forms, principle counterexamples, old refusal kept,
narrow side unchanged, false-positive guard. Synthetic texts only (no queue, account, secret or real-name file is
read). Prints labels, code point numbers, rule names, True/False and counts only.
Usage: python -I probe2.py <worktree> <scratch dir holding gemini_d2_common_base.py and _prev.py> <builder prompt>"""
import codecs
import random
import re
import sys
import unicodedata
from pathlib import Path

WT, SCRATCH, PROMPT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(SCRATCH))
sys.path.insert(1, str(WT / "manage-us-stock-strategy" / "scripts"))
import gemini_d2_common as dc          # noqa: E402  new (7f7f159)
import gemini_d2_common_prev as dcp    # noqa: E402  3020bbc
import gemini_d2_common_base as dcb    # noqa: E402  b98e6bc
import gemini_d2_feeder as df          # noqa: E402

assert Path(dc.__file__).parent == WT / "manage-us-stock-strategy" / "scripts"
print("unicodedata", unicodedata.unidata_version, "python", sys.version.split()[0])
NOW = dc.parse_kst_seconds("2026-12-24 10:00:00 KST")
WORDS = ("Fakename Zq",)
kinds = dc.load_kinds(WT / dc.KINDS_REL)
fd = df.Feeder(repo_root=WT, share_in=SCRATCH / "fd" / "in", share_out=SCRATCH / "fd" / "out",
               bin_dir=SCRATCH / "fd" / "bin", public_root=None, clock=lambda: NOW, user_name="fakeuser")
cfg = fd.worker_cfg("C:\\fakeroot\\none")
CTX = {"new": dc.RecheckContext(cfg, WORDS, {}, NOW), "prev": dcp.RecheckContext(cfg, WORDS, {}, NOW),
       "base": dcb.RecheckContext(cfg, WORDS, {}, NOW)}
MOD = {"new": dc, "prev": dcp, "base": dcb}
TASK = "Make a table of the public figures below."
GY = "\uacc4\uc88c "  # 'gyejwa ' in front


def job(task=TASK, excerpt="", source_note=None):
    obj = {"kind": "table_extract", "task": task, "excerpt": excerpt}
    if source_note is not None:
        obj["source_note"] = source_note
    return obj


def rules(ver, obj, files=()):
    return MOD[ver].recheck(obj, list(files), CTX[ver], kinds)


def nfile(text):
    return [("public", "a.md", text.encode("utf-8"))]


def places(text):
    return {"task": job(task=TASK + " " + text), "excerpt": job(excerpt=text), "source_note": job(source_note=text),
            "gy_task": job(task=TASK + " " + GY + text), "gy_excerpt": job(excerpt=GY + text),
            "gy_source_note": job(source_note=GY + text)}


# ================================================================ item 2: the 33 blocked forms + agreed extra blocks
D = "5012{0}3456{0}11"
M = "5012{0}{0}{0}{0}11"
BLOCK = []
for name, sep in (("zwsp", "\u200b"), ("zwnj", "\u200c"), ("wj", "\u2060"), ("bom", "\ufeff"), ("shy", "\u00ad"),
                  ("u02d7", "\u02d7"), ("u2043", "\u2043"), ("u2e3a", "\u2e3a"), ("u30fc", "\u30fc"),
                  ("u2796", "\u2796"), ("u058a", "\u058a"), ("vt", "\v"), ("ff", "\f")):
    BLOCK.append(("33sep_" + name, D.format(sep)))
for name, zero in (("arabic", 0x0660), ("devanagari", 0x0966), ("thai", 0x0E50)):
    BLOCK.append(("33digits_" + name, "".join(chr(zero + int(c)) for c in "5012345611")))
for name, glyph in (("black_circle", "\u25cf"), ("ast_op", "\u2217"), ("times", "\u00d7"), ("hash", "#")):
    BLOCK.append(("33mask_" + name, M.format(glyph)))
BLOCK += [("33front_1", "****-5678-12"), ("33front_2", "***-**-5678"),
          ("33mark_acct_no1", "acct_no1"), ("33mark_ticket_id2", "ticket_id2"), ("33mark_camel", "orderTicketId"),
          ("33mark_2sp", "account  number"), ("33mark_tab", "account\tnumber"), ("33mark_acct_dot", "Acct. No."),
          ("33mark_ko_3sp", "\uacc4\uc88c   \ubc88\ud638"), ("33mark_ko_lf", "\uacc4\uc88c\n\ubc88\ud638"),
          ("33mark_ko_dot", "\uacc4\uc88c\u00b7\ubc88\ud638"), ("33mark_cyr_o", "\u043erder_ticket"),
          ("33mark_tr_I", "LATEST_DEC\u0130SION")]
n33 = len(BLOCK)
for name, sep in (("u3164", "\u3164"), ("u1160", "\u1160"), ("u115f", "\u115f"), ("uffa0", "\uffa0"),
                  ("u2800", "\u2800"), ("c01", "\x01"), ("c1f", "\x1f"), ("c7f", "\x7f"), ("c85", "\x85"),
                  ("c9f", "\x9f"), ("u1680", "\u1680"), ("u20e3", "\u20e3")):
    BLOCK.append(("extra_sep_" + name, D.format(sep)))
for name, glyph in (("u2588", "\u2588"), ("u2593", "\u2593"), ("u25a0", "\u25a0"), ("u25fc", "\u25fc"),
                    ("u2b1b", "\u2b1b"), ("u2b24", "\u2b24")):
    BLOCK.append(("extra_mask_" + name, M.format(glyph)))
    BLOCK.append(("extra_front_" + name, "{0}{0}{0}{0}-5678-12".format(glyph)))
BLOCK += [("extra_mark_acc_no_dot", "account no. 5678"), ("extra_mark_ac_colon", "A/C No: 5012"),
          ("extra_mark_account_num", "account_num"), ("extra_mark_acct_num", "acct_num")]
print("ITEM2 forms:", n33, "of the 33 table +", len(BLOCK) - n33, "agreed extra")
bad2 = 0
for label, text in BLOCK:
    hit = {place: "P3_WIDE" in rules("new", obj) for place, obj in places(text).items()}
    ok = all(hit.values())
    bad2 += not ok
    if not ok:
        print("ITEM2_NOT_REFUSED", label, [p for p, h in hit.items() if not h])
print("ITEM2 not refused somewhere:", bad2, "of", len(BLOCK))

GAPS = []
for name, sep in (("u301c", "\u301c"), ("tilde", "~"), ("comma", ","), ("under", "_"), ("colon", ":"),
                  ("pipe", "|"), ("middot", "\u00b7"), ("bullet", "\u2022"), ("paren", ")"), ("cr", "\r"),
                  ("lf", "\n"), ("u2028", "\u2028"), ("u2029", "\u2029")):
    GAPS.append(("gap_sep_" + name, D.format(sep)))
GAPS += [("gap_mask_one", "5012-*-3411"), ("gap_mask_end", "5012-34**"), ("gap_seven", "5012345"),
         ("gap_realdate_422", "2019-03-15"), ("gap_tail4", "5678"), ("gap_account_no", "account no"),
         ("gap_ac_no", "A/C No"), ("gap_ld_sp", "LATEST DECISION"), ("gap_dj_sp", "decision journal"),
         ("gap_front_space", "**** 5678 12"), ("gap_acct_no", "acct no"), ("gap_ko_No", "\uacc4\uc88c No")]
for label, text in GAPS:
    hit = {place: "P3_WIDE" in rules("new", obj) for place, obj in places(text).items()}
    print("GAP", label, " ".join(p + "=" + str(h) for p, h in hit.items()))

# ================================================================ item 3: principle counterexamples (p3_wide_hit)
FOLD_TILDES = set(dc.FOLD_TILDES)
groups = {"Cf": [], "Me": [], "Zs": [], "Cc": [], "Pd": [], "FOLD_DROPS": list(dc.FOLD_DROPS),
          "FOLD_DASHES": list(dc.FOLD_DASHES)}
nd = []
for cp in range(sys.maxunicode + 1):
    ch = chr(cp)
    cat = unicodedata.category(ch)
    if cat in ("Cf", "Me", "Zs"):
        groups[cat].append(ch)
    elif cat == "Cc" and ch not in "\t\n\r":
        groups["Cc"].append(ch)
    elif cat == "Pd" and ch not in FOLD_TILDES:
        groups["Pd"].append(ch)
    elif cat == "Nd":
        nd.append(ch)
masks = list(dc.FOLD_MASKS) + [chr(cp) for low, high in dc.FOLD_MASK_RANGES for cp in range(ord(low), ord(high) + 1)]
bad3 = 0
for name, chars in groups.items():
    miss = [ch for ch in chars if not dc.p3_wide_hit(D.format(ch))]
    bad3 += len(miss)
    print("ITEM3 sep", name, "chars", len(chars), "passed", len(miss), " ".join("U+%04X" % ord(ch) for ch in miss))
zeros = sorted({ord(ch) - unicodedata.decimal(ch) for ch in nd})
miss = []
for zero in zeros:
    text = "".join(chr(zero + int(c)) for c in "5012345611")
    assert all(unicodedata.category(ch) == "Nd" and unicodedata.decimal(ch) == int(c)
               for ch, c in zip(text, "5012345611"))
    if not dc.p3_wide_hit(text):
        miss.append(zero)
bad3 += len(miss)
print("ITEM3 digits Nd chars", len(nd), "scripts", len(zeros), "passed", len(miss),
      " ".join("U+%04X" % z for z in miss))
for frame_name, frame in (("inside", M), ("front", "{0}{0}{0}{0}-5678-12")):
    miss = [ch for ch in masks if not dc.p3_wide_hit(frame.format(ch))]
    bad3 += len(miss)
    print("ITEM3 mask", frame_name, "chars", len(masks), "passed", len(miss),
          " ".join("U+%04X" % ord(ch) for ch in miss))
print("ITEM3 total passed (must be 0):", bad3)

# ================================================================ item 5 (o): false-positive guard from the prompt
prompt = PROMPT.read_text(encoding="utf-8")
oline = next(line for line in prompt.splitlines() if line.startswith("- \u24de"))
otexts = [codecs.decode(item, "unicode_escape") for item in re.findall(r"`([^`]+)`", oline)]
bad5 = 0
for text in otexts:
    hit = {place: "P3_WIDE" in rules("new", obj) for place, obj in list(places(text).items())[:3]}
    if any(hit.values()):
        bad5 += 1
        print("ITEM5_O_REFUSED", [p for p, h in hit.items() if h], ascii(text))
print("ITEM5 (o) texts", len(otexts), "refused somewhere:", bad5)


# ================================================================ item 4: fuzz, old refusal kept, narrow side the same
def has_valid_id(text):
    normal = unicodedata.normalize("NFKC", text)
    return dc.blank_job_ids(text) != text or dc.blank_job_ids(normal) != normal


BASE_PIECES = list("0123456789") * 4 + ["-", " ", ".", "/", "\t", "\n", ",", "_", ":", "x", "X", "*", "d", "g", "q",
                                         "a", "\uff12", "\uff0d", "\u2013", "\u00a0", "\u3000", "\u2011", "\u2212",
                                         "d2-", "gq-", "https://a.com/", " https://a.b.co/x?y=", "fc_ord",
                                         "latest_decision", "\uc8fc\ubb38\ud45c", "LATEST_DECISION",
                                         "decision_journal", "d2-20261221-05", "gq-20261209-01", "d2-12345678-05",
                                         "-05", "20261221"]
NEW_PIECES = ["\u200b", "\u00ad", "\u2060", "\ufeff", "\u0660", "\u0665", "\u0e51", "\u0966", "\u25cf", "#",
              "\u00b7", "\u2022", "\u00d7", "\u30fc", "\u02d7", "\u058a", "\v", "\f", "\x85", "\u1680", "\u3164",
              "\u2800", "\u20e3", "\u301c", "\u2588", "**", "XX", "-5678-12", "acct", "_no", " no", "no.", " #",
              "A/C", "account", "Number", "order", "Ticket", "Id", "\u043e", "\u0130", "\u039f", "\ubc88\ud638",
              "\u0301", "\ufe0f", "\u2028"]
FREED = ["portfolio_state", "broker", "reconcile", "\ud3c9\ub2e8", "\ubcf4\uc720", "\uc608\uc218\uae08",
         "\ud604\uae08", "\ub300\uc870", "\uacc4\uc88c"]


def fuzz(label, pieces, n, seed, with_base):
    random.seed(seed)
    c = dict.fromkeys(("base_w", "base_w_v", "base_n", "base_n_v", "prev_w", "prev_w_v", "prev_s", "prev_s_v",
                       "narrow_diff", "other_rule_diff", "skipped_id"), 0)
    for i in range(n):
        text = "".join(random.choice(pieces) for _ in range(random.randint(1, 18)))
        if has_valid_id(text):
            c["skipped_id"] += 1
            continue
        new_w, prev_w = rules("new", job(excerpt=text)), rules("prev", job(excerpt=text))
        new_n, prev_n = rules("new", job(), nfile(text)), rules("prev", job(), nfile(text))
        if "P3_WIDE" in prev_w:
            c["prev_w"] += 1
            c["prev_w_v"] += "P3_WIDE" not in new_w
        if ("P3_NARROW" in new_n) != ("P3_NARROW" in prev_n) or \
                dc.p3_narrow_hit(text) != dcp.p3_narrow_hit(text):
            c["narrow_diff"] += 1
        strip = lambda rs: sorted(r for r in rs if not r.startswith("P3_"))  # noqa: E731
        if strip(new_w) != strip(prev_w) or strip(new_n) != strip(prev_n):
            c["other_rule_diff"] += 1
        if i % 4 == 0:
            new_s, prev_s = rules("new", job(source_note=text)), rules("prev", job(source_note=text))
            if "P3_WIDE" in prev_s:
                c["prev_s"] += 1
                c["prev_s_v"] += "P3_WIDE" not in new_s
        if with_base:
            base_w, base_n = rules("base", job(excerpt=text)), rules("base", job(), nfile(text))
            if "P3_WIDE" in base_w:
                c["base_w"] += 1
                c["base_w_v"] += "P3_WIDE" not in new_w
            if "P3_NARROW" in base_n:
                c["base_n"] += 1
                c["base_n_v"] += "P3_NARROW" not in new_n
    print("FUZZ", label, "n", n, " ".join(k + "=" + str(v) for k, v in c.items()))
    return c["base_w_v"] + c["base_n_v"] + c["prev_w_v"] + c["prev_s_v"] + c["narrow_diff"] + c["other_rule_diff"]


v = fuzz("A(no freed words; b98e6bc and 3020bbc)", BASE_PIECES + NEW_PIECES, 40000, 20261221, True)
v += fuzz("B(freed words too; 3020bbc only)", BASE_PIECES + NEW_PIECES + FREED, 40000, 20261222, False)
print("ITEM4 violations (must be 0):", v)
```

출력(전체):

```
unicodedata 17.0.0 python 3.15.2
ITEM2 forms: 33 of the 33 table + 28 agreed extra
ITEM2 not refused somewhere: 0 of 61
GAP gap_sep_u301c task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_tilde task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_comma task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_under task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_colon task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_pipe task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_middot task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_bullet task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_paren task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_cr task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_lf task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_u2028 task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_sep_u2029 task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_mask_one task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_mask_end task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_seven task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_realdate_422 task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_tail4 task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_account_no task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_ac_no task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_ld_sp task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_dj_sp task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_front_space task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_acct_no task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
GAP gap_ko_No task=False excerpt=False source_note=False gy_task=False gy_excerpt=False gy_source_note=False
ITEM3 sep Cf chars 170 passed 0 
ITEM3 sep Me chars 13 passed 0 
ITEM3 sep Zs chars 17 passed 0 
ITEM3 sep Cc chars 62 passed 0 
ITEM3 sep Pd chars 25 passed 0 
ITEM3 sep FOLD_DROPS chars 5 passed 0 
ITEM3 sep FOLD_DASHES chars 5 passed 0 
ITEM3 digits Nd chars 770 scripts 77 passed 0 
ITEM3 mask inside chars 152 passed 0 
ITEM3 mask front chars 152 passed 0 
ITEM3 total passed (must be 0): 0
ITEM5 (o) texts 42 refused somewhere: 0
FUZZ A(no freed words; b98e6bc and 3020bbc) n 40000 base_w=17273 base_w_v=0 base_n=8664 base_n_v=0 prev_w=17400 prev_w_v=0 prev_s=4232 prev_s_v=0 narrow_diff=0 other_rule_diff=0 skipped_id=2037
FUZZ B(freed words too; 3020bbc only) n 40000 base_w=0 base_w_v=0 base_n=0 base_n_v=0 prev_w=16356 prev_w_v=0 prev_s=4067 prev_s_v=0 narrow_diff=0 other_rule_diff=0 skipped_id=1988
ITEM4 violations (must be 0): 0
```

받은 틈 표(2번 — '통과 그대로', 막혀도 FAIL 아님):

| 받은 틈 | 여섯 자리 결과 | 까닭(지시문) |
|---|---|---|
| U+301C·`~`·쉼표·`_`·`:`·`\|`·가운뎃점·글머리표·`)`·CR·LF로 나눈 번호(11) | 모두 통과 | 범위·금액·파일 이름·시각·표·한글 나열·괄호 번호·줄 나눈 표 |
| 가림 1개·끝만 가림·7자리·실제 날짜 4-2-2·4자리 끝자리(5) | 모두 통과 | 14절 남는 틈 그대로 |
| 뒤에 번호 없는 `account no`·`A/C No`, `LATEST DECISION`·`decision journal`(4) | 모두 통과 | 보통 영어(14절 D2) |
| (53꼴 밖) U+2028·U+2029·`**** 5678 12`·`acct no`·`계좌 No`(5) | 모두 통과 | 줄바꿈류·`#### 2025` 제목 오탐·보통 영어 |

까닭이 사실인지는 8절 R5(`reasons.py`)로 확인 — 14건 모두 '지금 통과, 단순히 막으면 보통 글이 거절됨'.

## 4. 6번 — 시험

### 시험 목록 대조 `testlit.py` (sha256 b732ea5d…5164)

```python
"""gemini-d2share2 Judge item 6: the new test class holds every example the prompt lists for (k), (m), (n), (o), sits
right after F2ShareP3Tests, does not subclass it, and the test and common sources are ASCII without 'kiwoom'.
Prints labels, counts and True/False only. Usage: python -I testlit.py <worktree> <builder prompt>"""
import ast
import codecs
import re
import sys
from pathlib import Path

WT, PROMPT = Path(sys.argv[1]), Path(sys.argv[2])
TEST = WT / "manage-us-stock-strategy" / "tests" / "test_gemini_d2.py"
COMMON = WT / "manage-us-stock-strategy" / "scripts" / "gemini_d2_common.py"
tree = ast.parse(TEST.read_text(encoding="utf-8"))
classes = [n for n in tree.body if isinstance(n, ast.ClassDef)]
names = [c.name for c in classes]
i = names.index("F2ShareFoldTests")
print("class_after", names[i - 1], "bases", [ast.unparse(b) for b in classes[i].bases])
cls = classes[i]
consts = {}
for node in cls.body:
    if isinstance(node, ast.Assign) and isinstance(node.value, ast.Tuple):
        consts[node.targets[0].id] = [ast.literal_eval(e) for e in node.value.elts]
tests = [n.name for n in cls.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]
print("tests", tests)

prompt = PROMPT.read_text(encoding="utf-8")


def items(mark):
    line = next(l for l in prompt.splitlines() if l.startswith("- " + mark))
    return [codecs.decode(x, "unicode_escape") for x in re.findall(r"`([^`]+)`", line)]


k = items("\u24da")
m = items("\u24dc")
n = items("\u24dd")
o = items("\u24de")
print("k prompt", len(k), "test SEPARATORS", len(consts["SEPARATORS"]), "same", k == consts["SEPARATORS"])
print("k first item is the frame", k[0] == '"5012{0}3456{0}11"', "rest same", k[1:] == consts["SEPARATORS"])
glyphs = [x for x in m if len(x) == 1]
fronts = [x for x in m if len(x) > 1 and "{c}" not in x]
print("m prompt glyphs", len(glyphs), "same", glyphs == consts["MASK_GLYPHS"],
      "fronts", len(fronts), "same", fronts == consts["FRONT_MASKS"])
print("n prompt", len(n), "test MARK_VARIANTS", len(consts["MARK_VARIANTS"]), "same", n == consts["MARK_VARIANTS"])
print("o prompt", len(o), "test ORDINARY", len(consts["ORDINARY"]), "same", o == consts["ORDINARY"])
for path in (COMMON, TEST):
    raw = path.read_bytes()
    print("ascii", path.name, all(b < 128 for b in raw), "crlf_lines", raw.count(b"\r\n"), "lf_lines", raw.count(b"\n"))
print("kiwoom_in_common", COMMON.read_text(encoding="utf-8").lower().count("kiwoom"))
```

출력:

```
class_after F2ShareP3Tests bases ['D2Case']
tests ['test_k_separators_refused', 'test_l_other_script_digits_refused', 'test_m_masks_refused', 'test_n_mark_variants_refused', 'test_o_ordinary_text_passes', 'test_p_runner_refuses_invisible_separator']
k prompt 23 test SEPARATORS 22 same False
k first item is the frame True rest same True
m prompt glyphs 11 same True fronts 7 same True
n prompt 24 test MARK_VARIANTS 24 same True
o prompt 42 test ORDINARY 42 same True
ascii gemini_d2_common.py True crlf_lines 810 lf_lines 810
ascii test_gemini_d2.py True crlf_lines 2101 lf_lines 2101
kiwoom_in_common 0
```

(ⓚ의 '23 vs 22'는 prompt 줄 첫 백틱이 틀 `"5012{0}3456{0}11"`이라서다 — 틀을 빼면 22개가 순서까지 같음.) ⓛ(577~588: 0x0660·0x0966·0x0E50 10자리 + 아라비아 `5012-3456-11`)와 ⓟ(629~636: `put_in(task=TASK + " " + "5012\u200b3456\u200b11")` → `run()` → REJECTED_PRECHECK·P3_WIDE·`calls() == []`)는 눈으로 대조 — 지시문 188·192행과 같음. `git diff 3020bbc -- test` '-' 줄 0(기존 시험·단언 변경 0), skip·expectedFailure 글자 수 새 판 2 = 3020bbc 2.

새 클래스만 따로(`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py" -k F2ShareFoldTests -v`):

```
test_k_separators_refused (test_gemini_d2.F2ShareFoldTests.test_k_separators_refused) ... ok
test_l_other_script_digits_refused (test_gemini_d2.F2ShareFoldTests.test_l_other_script_digits_refused) ... ok
test_m_masks_refused (test_gemini_d2.F2ShareFoldTests.test_m_masks_refused) ... ok
test_n_mark_variants_refused (test_gemini_d2.F2ShareFoldTests.test_n_mark_variants_refused) ... ok
test_o_ordinary_text_passes (test_gemini_d2.F2ShareFoldTests.test_o_ordinary_text_passes) ... ok
test_p_runner_refuses_invisible_separator (test_gemini_d2.F2ShareFoldTests.test_p_runner_refuses_invisible_separator) ... ok
Ran 6 tests in 0.290s
OK
```

### 시험 여섯 명령 (worktree 루트에서 직접 실행)

명령은 지시문 207~212행 글자 그대로. 각 출력 파일에서 `Ran`·`OK`·종료 코드 줄만 뽑음. test_gemini_worker.py는 따로, 나머지 다섯은 차례로(두 줄이 같은 때 돎).

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"         Ran 133 tests in 46.066s   OK  exit=0
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"     Ran 71 tests in 4.687s     OK  exit=0
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"     Ran 631 tests in 677.565s  OK  exit=0
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"      Ran 15 tests in 27.158s    OK  exit=0
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"      Ran 174 tests in 257.970s  OK  exit=0
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py" Ran 2 tests in 0.079s      OK  exit=0
```

시험 수는 Builder (c)와 같다(133 = 3020bbc의 127 + 새 6). 시험 뒤 `git status --short` = 이 보고 파일 한 줄뿐(시험이 남긴 파일 0).

## 5. 5번 — 회귀표 R 다시 돌림

Builder 보고서 (f)의 파이썬 블록(131~174행, 44줄)을 글자 그대로 뽑아(줄 끝 CR만 뗌) worktree 밖 `…\judge2\regr-r\regress_r.py`(sha256 08af2c27…66f0)로 두고, 같은 폴더에 `gemini_d2_common_base.py`(b98e6bc)·`gemini_d2_common_prev.py`(3020bbc)를 두어 Builder와 같은 인자로 실행: `python -I regress_r.py <worktree> <본 저장소> <그 임시 폴더>`. 큐 13건은 읽기만, 출력은 규칙 이름만. 실행 뒤 임시 폴더에 새 파일은 `__pycache__`와 출력 파일뿐.

```
id | kind | packet rules | b98e6bc | 3020bbc | new | new P3_* vs 3020bbc
d2-20261216-01 | ledger_draft | - | - | - | - | -
d2-20261216-02 | ledger_draft | - | - | - | - | -
d2-20261216-03 | ledger_draft | - | - | - | - | -
d2-20261216-04 | ledger_draft | - | - | - | - | -
d2-20261216-05 | ledger_draft | - | - | - | - | -
d2-20261216-06 | ledger_draft | - | - | - | - | -
d2-20261216-07 | cross_check | - | - | - | - | -
d2-20261221-01 | ledger_draft | - | - | - | - | -
d2-20261221-02 | diff_review | P5_SOURCE_NOTE | - | - | - | -
d2-20261221-03 | diff_review | P5_SOURCE_NOTE | - | - | - | -
d2-20261221-04 | cross_check | - | - | - | - | -
d2-20261221-05 | diff_review | - | - | - | - | -
d2-20261221-06 | diff_review | - | P3_NARROW | P3_NARROW | P3_NARROW | -
new P3_* count vs 3020bbc: 0
exit=0
```

Builder (f) 출력과 14줄 모두 같다. 3020bbc 대비 새로 생긴 P3_* 0건. 한계(앞 Judge와 같음): 실명 낱말·worker_cfg가 가짜라 P1 칸은 운영과 다르고, 02·03은 꾸러미 단계에서 멈춰 recheck까지 가지 않는다.

## 6. 5번 — 시간 `timing2.py` (sha256 d278ed72…a73d)

시험 여섯 개가 모두 끝나 뒤에서 도는 일이 없을 때(2026-12-21 19:58~20:00 KST) `python -I timing2.py <worktree> <임시 폴더>`. 3020bbc 판은 `git show` 사본(`gemini_d2_common_prev.py`). 잣대(지시문 199행, 사장 카드 19:16:55 '기준 고쳐 이어 가기'): 글마다 새 판이 3020bbc의 2배 이내 **또는** 0.5초 이내면 통과, 둘 다 넘는 글이 있으면 FAIL. ADVICE 줄은 다른 글이라 권고(R2)만.

```python
"""gemini-d2share2 Judge item 5 time rule: p3_wide_hit once per text on 3020bbc and on the new common, three rounds.
FAIL rule (prompt): a text of the three is over both 2x the 3020bbc time and 0.5 s. Other texts are advice only.
Prints labels, bytes and seconds only. Usage: python -I timing2.py <worktree> <scratch dir holding _prev.py>"""
import sys
import time
from pathlib import Path

WT, SCRATCH = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(SCRATCH))
sys.path.insert(1, str(WT / "manage-us-stock-strategy" / "scripts"))
import gemini_d2_common as dc          # noqa: E402  new
import gemini_d2_common_prev as dcp    # noqa: E402  3020bbc

assert Path(dc.__file__).parent == WT / "manage-us-stock-strategy" / "scripts"
RULE = (("t1", "1" + " " * 24574 + "a"), ("t2", "1X" * 12288), ("t3", "abc 123 " * 3072))
ADVICE = (("a_vt", "1" + "\v" * 24574 + "a"), ("a_ogham", "1" + "\u1680" * 8191 + "a"),
          ("a_camel", "aA" * 12288), ("a_front", "XX-" * 8192), ("a_acct_no_spaces", "acct no" + " " * 24569),
          ("a_ff_digits", ("1" + "\f") * 12288))


def clock(fn, text):
    start = time.perf_counter()
    fn(text)
    return time.perf_counter() - start


worst = {}
for rnd in range(3):
    for label, text in RULE:
        old, new = clock(dcp.p3_wide_hit, text), clock(dc.p3_wide_hit, text)
        over = new > 2 * old and new > 0.5
        worst[label] = worst.get(label, False) or over
        print("RULE", label, "bytes=" + str(len(text.encode("utf-8"))), "round=" + str(rnd + 1),
              "prev=" + format(old, ".4f"), "new=" + format(new, ".4f"), "x=" + format(new / old, ".2f"),
              "over_both=" + str(over))
for label, text in ADVICE:
    old, new = clock(dcp.p3_wide_hit, text), clock(dc.p3_wide_hit, text)
    print("ADVICE", label, "bytes=" + str(len(text.encode("utf-8"))), "prev=" + format(old, ".4f"),
          "new=" + format(new, ".4f"), "x=" + format(new / old, ".2f"))
print("RULE texts over both limits in any round:", sum(worst.values()))
```

출력:

```
RULE t1 bytes=24576 round=1 prev=7.8892 new=10.5416 x=1.34 over_both=False
RULE t2 bytes=24576 round=1 prev=3.1930 new=4.3183 x=1.35 over_both=False
RULE t3 bytes=24576 round=1 prev=0.0187 new=0.0595 x=3.18 over_both=False
RULE t1 bytes=24576 round=2 prev=7.8887 new=10.5443 x=1.34 over_both=False
RULE t2 bytes=24576 round=2 prev=3.1742 new=4.3031 x=1.36 over_both=False
RULE t3 bytes=24576 round=2 prev=0.0188 new=0.0606 x=3.22 over_both=False
RULE t1 bytes=24576 round=3 prev=7.8950 new=10.5238 x=1.33 over_both=False
RULE t2 bytes=24576 round=3 prev=3.1920 new=4.2840 x=1.34 over_both=False
RULE t3 bytes=24576 round=3 prev=0.0188 new=0.0602 x=3.21 over_both=False
ADVICE a_vt bytes=24576 prev=0.0144 new=2.6738 x=186.23
ADVICE a_ogham bytes=24575 prev=0.0048 new=0.3046 x=63.61
ADVICE a_camel bytes=24576 prev=0.0134 new=0.0679 x=5.07
ADVICE a_front bytes=24576 prev=0.0183 new=0.0598 x=3.27
ADVICE a_acct_no_spaces bytes=24576 prev=0.0144 new=0.0512 x=3.56
ADVICE a_ff_digits bytes=24576 prev=0.0319 new=0.0636 x=1.99
RULE texts over both limits in any round: 0
exit=0
```

| 글 | 3020bbc(초) | 새 판(초) | 배수 | 2배 이내 | 0.5초 이내 | 판정 |
|---|---|---|---|---|---|---|
| `"1" + " " * 24574 + "a"` | 7.889~7.895 | 10.524~10.544 | 1.33~1.34 | 예 | 아니오 | 통과 |
| `"1X" * 12288` | 3.174~3.193 | 4.284~4.318 | 1.34~1.36 | 예 | 아니오 | 통과 |
| `"abc 123 " * 3072` | 0.0187~0.0188 | 0.0595~0.0606 | 3.18~3.22 | 아니오 | 예 | 통과 |

Builder (g)(1.34·1.35·3.08~3.14배, 셋째 0.054초)와 같은 모양이다. 셋째 글의 배수는 Builder보다 조금 높지만(3.2배) 절대 시간이 0.5초의 약 1/8이라 잣대와 거리가 멀다.

## 7. 8번 — 앞 Judge 항목 1~12를 새 HEAD에서

앞 Judge 스크립트 두 개를 그 보고서(본 저장소 `.claude/worktrees/gemini-d2share/docs/claude/gemini-d2share-judge-report.md`, sha256 608c4da7…e2cc)에서 글자 그대로 뽑음 — `literal_check.py`(103~141행, sha256 1f0d8a85…53e6)·`probe.py`(169~362행, sha256 01f45787…fbf2), 둘 다 앞 보고서에 적힌 해시와 같음. 새 worktree에 그대로 실행.

| # | 앞 항목 | 새 HEAD | 근거 |
|---|---|---|---|
| 1 | S1 recheck가 P3를 버리고 다시 정함·source_note·크기 셈 | 그대로 | `recheck` 본문 AST가 3020bbc와 같음(2절). 줄만 밀림: P3 버림 745, P3_WIDE 747, P3_NARROW 749 |
| 2 | S2~S5 정규식 글자 | 그대로 + S5는 이번 지시문대로 바뀜 | `literal_check.py`(앞 지시문 기준): DASH_RE·JOB_ID_TOKEN_RE·WIDE_GROUP_SEP_RE·MASK_TOKEN_RE·MASK_INSIDE_RE 글자 같음·DIGIT_GROUPS_RE ASCII·옛 4낱말 같음·JOB_ID IGNORECASE 없음·DASH_RE 값 같음 = True. `S5_code_count 17`·`S5_same_order_same_text False`·한글 표지 False는 이번 지시문 S9가 바꾼 것이며 새 글자는 1번에서 prompt diff와 같음을 확인. 영문 17개 모두 IGNORECASE·ASCII True |
| 3 | 불변식·반례 | 그대로(더 막음) | `probe.py` 새 HEAD: 퍼즈 넓은 35,625·좁은 19,550 위반 0, 지시문 범위 87꼴 모두 세 자리 막힘·'계좌' 옆 새로 열림 0, 좁은 쪽 14꼴 어긋남 0. 범위 밖 53꼴 → 33 막힘·20 통과(아래 출력, 지시문 표와 같은 나눔) |
| 4 | 시험 ⓐ~ⓙ·지운 시험 0·바뀐 단언 256·343뿐 | 그대로 | 이번 diff의 시험 '-' 줄 0 → 앞 판 시험·단언 그대로. test_gemini_d2.py 133개 OK(4절) |
| 5 | 범위·승인 명단 | 그대로 | `git diff b98e6bc --name-only` 5개(.gitignore·보고서 둘·common·test). common은 승인 명단 표에 없음(grep 0), 권한 경로 `tools/dev_pipeline/authority-paths.txt:85` 그대로 |
| 6·12 | 회귀표 R | 그대로 | 5절 — 새 P3_* 0 |
| 7 | 시험 여섯·ASCII·kiwoom | 그대로 | 4절 — 여섯 OK, common·test ASCII, `kiwoom` 0 |
| 8 | 절대 안전 | 그대로 | 1번 표 7행 — 새 파일·네트워크·환경 접근 0, import 변경 0 |
| 9 | 넣기 도구→recheck 꾸러미의 source_note, 병합 즉시/재등록 때 | 그대로 | common 454(`"source_note": source_note`), feeder 421·426, runner 483·606 — feeder·runner·ps1 변경 0이라 앞 판 설명 그대로(병합 즉시 넣기 도구, 재등록 때 실행기 bin 사본) |
| 10 | 새 위험은 권고 | — | 8절 |
| 11 | F1~F4·F9·F10, D1~D8 | 그대로 | 해당 코드(recheck·S2~S4·.gitignore) 변경 0. 이번 D9~D11은 넓은 쪽만 더 막음(4번 퍼즈: 옛 거절 빠짐 0) |

`literal_check.py` 출력:

```
DASH_RE prompt_found True source_same_text True
JOB_ID_TOKEN_RE prompt_found True source_same_text True
WIDE_GROUP_SEP_RE prompt_found True source_same_text True
MASK_TOKEN_RE prompt_found True source_same_text True
MASK_INSIDE_RE prompt_found True source_same_text True
DIGIT_GROUPS_RE True ascii True
S5_prompt_count 13
S5_code_count 17
S5_same_order_same_text False
S5_flags_all_IGNORECASE_ASCII True
S5_korean_prompt_found True source_same_text False
S5_korean_pattern_value False no_ignorecase True
S5_old_words True
JOB_ID_no_ignorecase True
DASH_RE_value True
exit=0
```

`probe.py` 출력 — 지시문 범위 87줄은 모두 `task=True excerpt=True source_note=True with_gyejwa_old=True new=True`(grep으로 '=False' 0줄 확인), 나머지는 그대로:

```
FUZZ ga wide: old_refused 35625 kept_violations 0
FUZZ ga narrow: old_refused 19550 kept_violations 0
PROBE gap_sep_zwsp out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_zwnj out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_wj out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_bom out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_shy out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_u02d7 out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_u2043 out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_u2e3a out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_u301c out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_u30fc out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_u2796 out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_u058a out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_comma out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_under out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_colon out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_pipe out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_tilde out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_middot out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_bullet out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_cr out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_vt out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_ff out-of-spec sep in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_sep_lf out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_sep_paren out-of-spec sep in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_arabic_indic out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_devanagari out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_thai out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_m_black_circle out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_m_ast_op out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_m_times out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_m_hash out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_m_front out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_m_front2 out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_m_one out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_m_end out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_seven out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_realdate_422 out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_tail4 out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_acct_no_digit out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_tid2 out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_camel_id out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_2sp out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_tab out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_acc_no_sp out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_acct_dot out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_ac out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_ko_3sp out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_ko_lf out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_ko_dot out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_cyr_o out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_tr_I out-of-spec form in_spec=False task=True excerpt=True source_note=True with_gyejwa_old=True new=True
PROBE gap_k_ld_sp out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
PROBE gap_k_dj_sp out-of-spec form in_spec=False task=False excerpt=False source_note=False with_gyejwa_old=True new=False
IN_SPEC wide probes: 87 not refused somewhere: 0 newly opened next to gyejwa: 0
OUT_OF_SPEC probes: 53 newly opened next to gyejwa: 20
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
TIME spaces_after_digit n=4000 seconds=0.33
TIME x_after_digit n=4000 seconds=0.01
TIME 1X_alternating n=4000 seconds=0.15
exit=0
```

(끝 TIME 세 줄은 시험이 뒤에서 도는 동안 잰 짧은 글이라 참고만 — 시간 잣대는 6절.)

## 8. 권고 (9번 — FAIL 아님, 병합을 막지 않음)

| # | 무엇 | 무게 | 언제·어디서 |
|---|---|---|---|
| R1 | **3번 틀 밖 새 꼴 33개가 지금 통과**(아래 `adv.py`) — 닮은 글자 목록 밖(키릴 к·һ·ԛ·ԝ·ӏ, 아르메니아 ս, 작은 대문자 ᴏ, 그리스 κ: `ticкet_id`·`quantity_autһority`·`account_nսmber`), 목록 밖 가림 기호(✕·✖·✗·※·⚫·✴·⋆·・·ㆍ·`_`·`?`, 앞 가림 `✕✕✕✕-5678-12`), Nd가 아닌 원문자 숫자(❶·⓵ 꼴 10자리), 틀 밖 구분자(U+0903(Mc)·U+FFFD·ㆍ·・·U+2E31), 표지 사이 다른 글자(`order.ticket`·`order·ticket`·`account.number`·`계 좌 번 호`). 막을 때의 오탐 예: `ㆍ`·`・`를 구분자로 → `2024・2025` 나열 거절(가운뎃점과 같은 까닭), 원문자 숫자를 숫자로 → `❶ ❷ ❸ ❹ ❺ ❻ ❼ ❽` 목록이 8자리로 거절, `_` 가림 → `report_2024__2025.csv` 거절, 닮은 글자 목록 넓힘 → 러시아어·그리스어 본문 낱말이 우연히 표지 꼴(드묾) | 낮음 — 손으로 칠 일 드묾, 닫힌 목록 방식에는 늘 다음 꼴이 남음 | 다음 고침(d2he 다시 얹기·글 창구 12/23 판정) 때 '목록을 계속 늘릴지'와 '유니코드 혼동 글자 표(UTS #39)를 들일지(새 자료 파일·K3)'를 한 번에 정하기. 그 전까지는 문서 규칙 `docs/claude/gemini-job-rules.md` 133행(계좌 현황은 excerpt에 손으로 쓴 비율·노출 E·종목 기호 줄만, 계좌번호 꼴은 전용 계정 `UNSAFE_LEAK`로 기록)이 덮음 |
| R2 | 다른 글의 시간 — 접은 사본이 VT·FF·U+1680을 빈칸으로 바꾸면서, 3020bbc에서는 빠르던 '숫자 뒤 VT 24,574개' 글이 첫째 글과 같은 느린 길(빈칸 정규식 되짚기)을 탐: 0.014→2.67초(186배), U+1680 8,191개 0.005→0.30초. camelCase·앞 가림·`acct no`+빈칸 글은 0.05~0.07초 | 매우 낮음 — 막는 쪽(유출 아님), 넣기 도구 10분 한도(ps1 519행) 안, 최악은 여전히 첫째 글 10.5초 | 기록만. 앞 Judge R5(빈칸 되짚기)를 고칠 때 함께 |
| R3 | 모듈 docstring 10행 'all dashes' — 물결 대시 U+301C·U+3030은 그대로 두므로 엄밀히는 '물결 대시 밖 모든 대시' | 문구만 | 코드·판정 영향 없음(S11은 1번 대조 밖) |
| R4 | 범주(Cf·Me·Zs·Cc·Pd·Nd)는 실행하는 파이썬의 `unicodedata` 판을 따름 — 이 검토는 17.0.0(Python 3.15.2). 넣기 도구는 PATH의 python.exe(ps1 514행), 실행기는 bin\py 사본(ps1 36행). 같은 설치본이면 결과 같음, 판이 오르면 대개 글자가 늘어 더 막는 쪽 | 매우 낮음 | 파이썬을 바꿀 때 3번 반례만 다시 돌리기 |
| R5 | 받은 틈 까닭 사실 확인(아래 `reasons.py`): 14건 모두 '지금 통과, 단순히 막으면 보통 글 거절'(범위 `6000~6100`, 금액 `12,345,678원`, 파일 `data_2024_2025.csv`, 시각 `09:30 10:00 10:30`, 표, 한글 나열, 괄호 번호, 줄 나눈 표(LF·CR·U+2028), `#### 2025 outlook`, `1920×1080`). 한 가지: 지시문 ⓞ의 `09:30:00 to 16:00:00`은 `:`를 구분자로 해도 6자리라 거절되지 않음 — 까닭은 시각 나열에서 사실 | — | 없음(지시문 표의 까닭이 맞음) |

앞 Judge 권고 R1~R3은 이번 보완으로 53꼴 중 33꼴이 닫혔고, R4(받은 틈)는 그대로, R5(첫째 글 시간 8.7초대)는 1.34배로 늘어 10.5초대, R6(앞 Builder 보고서 문구)은 그대로.

### `adv.py` (sha256 ce256f1d…115a, R1)

```python
"""gemini-d2share2 Judge advice: forms outside the item-3 frames (not a FAIL criterion). Calls p3_wide_hit of the
new common directly and prints label and True (refused) / False (passes) only.
Usage: python -I adv.py <worktree>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]) / "manage-us-stock-strategy" / "scripts"))
import gemini_d2_common as dc  # noqa: E402

D = "5012{0}3456{0}11"
M = "5012{0}{0}{0}{0}11"
CASES = [
    # look-alike letters not in FOLD_LOOKALIKES
    ("lk_cyr_ka_ticket_id", "tic\u043aet_id"), ("lk_cyr_shha_quantity_authority", "quantity_aut\u04bbority"),
    ("lk_arm_se_account_number", "account_n\u057dmber"), ("lk_cyr_qa_quantity", "\u051buantity_authority"),
    ("lk_cyr_we_raw_broker", "ra\u051d_broker_response"), ("lk_cyr_palochka_latest", "\u04cfatest_decision"),
    ("lk_smallcap_o_order_ticket", "\u1d0frder_ticket"), ("lk_greek_kappa_ticket_id", "tic\u03baet_id"),
    # mask glyphs outside FOLD_MASKS and FOLD_MASK_RANGES
    ("mask_u2715_x", M.format("\u2715")), ("mask_u2716", M.format("\u2716")), ("mask_u2717", M.format("\u2717")),
    ("mask_u203b_ref", M.format("\u203b")), ("mask_u26ab_circle", M.format("\u26ab")),
    ("mask_u2734_star", M.format("\u2734")), ("mask_u22c6_star_op", M.format("\u22c6")),
    ("mask_u30fb_kata_dot", M.format("\u30fb")), ("mask_u318d_araea", M.format("\u318d")),
    ("mask_underscore", M.format("_")), ("mask_question", M.format("?")),
    ("front_u2715", "\u2715\u2715\u2715\u2715-5678-12"), ("front_question", "????-5678-12"),
    # number forms that are not category Nd and that NFKC leaves alone
    ("no_dingbat_neg_circled", "\u277a\u24ff\u2776\u2777\u2778\u2779\u277a\u277b\u2776\u2776"),
    ("no_double_circled_5912345611", "\u24f9\u24fd\u24f5\u24f6\u24f7\u24f8\u24f9\u24fa\u24f5\u24f5"),
    # separators outside the frames
    ("sep_u0903_mc", D.format("\u0903")), ("sep_ufffd", D.format("\ufffd")), ("sep_u318d_araea", D.format("\u318d")),
    ("sep_u30fb_kata_dot", D.format("\u30fb")), ("sep_u2e31_word_sep", D.format("\u2e31")),
    # mark words joined by other characters
    ("mark_order_dot_ticket", "order.ticket"), ("mark_order_middot_ticket", "order\u00b7ticket"),
    ("mark_account_dot_number", "account.number"), ("mark_ko_spaced_syllables", "\uacc4 \uc88c \ubc88 \ud638"),
    ("mark_acc_no_digits", "Acc No. 5012"),
]
for label, text in CASES:
    print("ADV", label, "refused=" + str(dc.p3_wide_hit(text)))
```

출력:

```
ADV lk_cyr_ka_ticket_id refused=False
ADV lk_cyr_shha_quantity_authority refused=False
ADV lk_arm_se_account_number refused=False
ADV lk_cyr_qa_quantity refused=False
ADV lk_cyr_we_raw_broker refused=False
ADV lk_cyr_palochka_latest refused=False
ADV lk_smallcap_o_order_ticket refused=False
ADV lk_greek_kappa_ticket_id refused=False
ADV mask_u2715_x refused=False
ADV mask_u2716 refused=False
ADV mask_u2717 refused=False
ADV mask_u203b_ref refused=False
ADV mask_u26ab_circle refused=False
ADV mask_u2734_star refused=False
ADV mask_u22c6_star_op refused=False
ADV mask_u30fb_kata_dot refused=False
ADV mask_u318d_araea refused=False
ADV mask_underscore refused=False
ADV mask_question refused=False
ADV front_u2715 refused=False
ADV front_question refused=False
ADV no_dingbat_neg_circled refused=False
ADV no_double_circled_5912345611 refused=False
ADV sep_u0903_mc refused=False
ADV sep_ufffd refused=False
ADV sep_u318d_araea refused=False
ADV sep_u30fb_kata_dot refused=False
ADV sep_u2e31_word_sep refused=False
ADV mark_order_dot_ticket refused=False
ADV mark_order_middot_ticket refused=False
ADV mark_account_dot_number refused=False
ADV mark_ko_spaced_syllables refused=False
ADV mark_acc_no_digits refused=False
exit=0
```

(`Acc No. 5012`는 번호가 4자리라 표지만 볼 때의 예 — 8자리 이상 번호면 숫자 꼴이 막음.)

### `reasons.py` (sha256 9d5d2eb7…430b, R5)

```python
"""gemini-d2share2 Judge advice: are the reasons for the accepted gaps true? For each gap, an ordinary example passes
today and is refused once the gap is closed the simple way (the gap separator read as a space, or the spaced front
mask read with written hyphens). Prints label and True/False only. Usage: python -I reasons.py <worktree>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]) / "manage-us-stock-strategy" / "scripts"))
import gemini_d2_common as dc  # noqa: E402

SEP_CASES = (("tilde_range", "~", "6000~6100"), ("wave_dash_range", "\u301c", "6000\u301c6100"),
             ("comma_amount", ",", "12,345,678\uc6d0"), ("underscore_file", "_", "data_2024_2025.csv"),
             ("colon_times", ":", "09:30 10:00 10:30"), ("pipe_table", "|", "| 150 | 152 | 30 |"),
             ("middot_list", "\u00b7", "2024\u00b72025"), ("bullet_list", "\u2022", "\u2022 2024 \u2022 2025"),
             ("paren_numbers", ")", "1) 2024 2) 2025"), ("lf_table", "\n", "150\n152\n149"),
             ("cr_table", "\r", "150\r152\r149"), ("u2028_table", "\u2028", "150\u2028152\u2028149"))
for label, sep, text in SEP_CASES:
    now = dc.p3_wide_hit(text)
    closed = dc.p3_wide_hit(text.replace(sep, " "))
    print("REASON", label, "passes_now=" + str(not now), "refused_if_closed=" + str(closed))
# spaced front mask (D10): '#### 2025 outlook' with the spaces read as written hyphens
heading = dc.fold_text("#### 2025 outlook")
print("REASON spaced_front_mask_heading", "passes_now=" + str(not dc.p3_wide_hit("#### 2025 outlook")),
      "refused_if_closed=" + str(dc.mask_front_shape(heading.replace(" ", "-"))))
# one mask letter: '1920x1080' (multiplication sign) read as two mask letters
print("REASON one_mask_resolution", "passes_now=" + str(not dc.p3_wide_hit("1920\u00d71080 screen")),
      "refused_if_closed=" + str(dc.mask_shape(dc.fold_text("1920\u00d71080").replace("*", "**"))))
```

출력:

```
REASON tilde_range passes_now=True refused_if_closed=True
REASON wave_dash_range passes_now=True refused_if_closed=True
REASON comma_amount passes_now=True refused_if_closed=True
REASON underscore_file passes_now=True refused_if_closed=True
REASON colon_times passes_now=True refused_if_closed=True
REASON pipe_table passes_now=True refused_if_closed=True
REASON middot_list passes_now=True refused_if_closed=True
REASON bullet_list passes_now=True refused_if_closed=True
REASON paren_numbers passes_now=True refused_if_closed=True
REASON lf_table passes_now=True refused_if_closed=True
REASON cr_table passes_now=True refused_if_closed=True
REASON u2028_table passes_now=True refused_if_closed=True
REASON spaced_front_mask_heading passes_now=True refused_if_closed=True
REASON one_mask_resolution passes_now=True refused_if_closed=True
exit=0
```

## 9. 하지 않은 것

이 보고 파일 밖 수정 0(worktree·본 저장소 모두), 커밋·병합·push 0, 등록 ps1·작업 스케줄러·icacls·agy 실행 0, 큐 STOP·limits·HOLD 쓰기 0, 키움 도구·Spec 조회 0, apply·결정 일지 0, 계좌·비밀·.env·실명 파일 읽기 0, `python -c` 0. 큐 13건은 회귀표 R(지시문이 정한 대로)에서만 읽고 규칙 이름만 찍음.

검토 완결: 원문 확인 9/9 항목 + 앞 Judge 12/12(코드·시험·ps1·feeder·runner 행, 지시문·제안서 14절·앞 지시문·앞 Judge 보고서·Builder 보고서를 이 세션에서 직접 엶) · 내장 재검토 0회(수동 경로 Judge는 자기 출력 계약 — CLAUDE.md Review stability 범위 밖) · 미해결 0 · 자료 시점 2026-12-21 19:44~20:00 KST, 커밋 7f7f159 · 바뀔 조건: 다른 조각이 3020bbc·b98e6bc 위에 먼저 병합되어 이 브랜치를 다시 얹으면 1~9 모두 다시, 실행 파이썬의 unicodedata 판이 바뀌면 3번 다시, 같은 컴퓨터에서 세 글 시간이 '2배와 0.5초를 둘 다 넘게' 재지면 5번 FAIL(지금 여유: 1.34배 · 1.36배 · 0.06초)

VERDICT: PASS
