---
id: gemini-d2share2-report
title: "gemini-d2share2 Builder 보고 — 넓은 쪽 접은 사본·앞 가림·표지 변형"
date: 2026-12-21
builder_prompt: docs/claude/gemini-d2share2-builder-prompt.md (본 저장소 작업 트리에서 읽기만)
base: worktree-gemini-d2share 3020bbc558aae9a987ec80913854e36f67b6e44f
worktree: .claude/worktrees/gemini-d2share2 (branch worktree-gemini-d2share2)
status: COMMITTED (시간 기준 고친 지시문으로 다시 확인, 모두 통과)
---

## 결과 (먼저)

모든 확인 통과 → 커밋 1개. 지금 지시문 판(199행 시간 절·223행 판정 5번만 앞 판과 다름)으로 다시 확인했다.

- 처음 실행(같은 날)은 옛 시간 기준 '3020bbc의 2배'에서 멈췄다(셋째 글 약 3배, 0.017→0.055초).
- 사장 카드 2026-12-21 19:16:55 KST '기준 고쳐 이어 가기'로 시간 기준만 '3020bbc의 2배 이내이거나 0.5초 이내'로 고쳤다(제안서 14절 D12).
  셋째 글은 약 3배지만 0.054초라 0.5초 이내 → 통과. 첫째·둘째 글은 1.34·1.35배로 2배 이내 → 통과.
- 코드는 처음 실행에서 만든 작업 트리 변경 그대로다(새로 만들거나 되돌리지 않음). diff 대조 SAME, 시험 여섯 명령 OK, 회귀표 R 3020bbc 대비 새 P3_* 0.

셋째 글이 느려진 까닭(정보, 처음 실행의 `timing_parts.py`, 아래 (g)): 새 판 `p3_wide_hit` 약 0.065초 중 `p3_mark`가 사본 하나에
약 0.010초(정규식 17개를 사본과 camelCase 이음 사본에 두 번씩 → 옛 13개×1번의 약 2.6배), 사본이 3개→4개, `fold_text` 약 0.009초.
S9 이음 사본과 S8 넷째 사본이 구조적으로 더한 몫이다.

## (a) 고친 자리와 diff 대조

`manage-us-stock-strategy/scripts/gemini_d2_common.py`

| 항목 | 자리 |
|---|---|
| S11 모듈 docstring(접은 사본·앞 가림 한 문장) | 10~11행 |
| S9 영문 표지 17개(오른쪽 경계 `(?![A-Za-z])`, `order`·`account number` 사이 `[ \t_-]{0,3}`, 새 4개) + 한글 사이 글자 `[ \t\r\n\v\f_\u00b7-]{0,3}` | 521~539행 |
| S8 `FOLD_*` 상수 7개 | 545~560행 |
| S10 `MASK_FRONT_RE` | 562행 |
| S9 `CAMEL_SEAM_RE` | 564행 |
| S8 `fold_text` | 567행 |
| S10 `mask_front_shape` | 594행 |
| S8 `p3_copies` 넷째 사본(넓은 쪽만) + S11 docstring | 620행(docstring 621~623행), 628행 |
| S9 `p3_mark` 이음 사본 | 667행(670~672행) |
| S10·S11 `p3_wide_hit`(`mask_front_shape(copy)`, docstring) | 679행(685행) |
| S11 `recheck` docstring 끝 한 줄 | 712행 |

좁은 쪽(`p3_copies(text, False)` 길·`_narrow_shape`·`p3_narrow_hit`·`digit_shape`·`mask_shape`)과 `recheck` 본문은 바꾸지 않았다.
소스 ASCII(바이트 >127 0개), 줄 끝 CRLF 810/810, `kiwoom` 0회. 시험 파일도 ASCII, CRLF 그대로.

diff 대조 — worktree 밖 `diffcheck.py`(`python -I diffcheck.py <worktree> <지시문>`): `git diff 3020bbc -- …/gemini_d2_common.py`의 `+`/`-` 줄
(`+++`·`---` 머리 뺌)에서 줄 끝 CR을 떼고, S11 docstring 4곳의 줄 11개(모듈 +2, `p3_copies` -1 +2, `p3_wide_hit` -1 +2, `recheck` -1 +2)를 뺀
101줄을 지시문 ```diff 블록의 `+`/`-` 줄 101줄과 순서까지 비교:

```
diff lines: 112 S11 lines left out: 11 compared: 101 prompt: 101
SAME
```

## (b) 새 시험 (`manage-us-stock-strategy/tests/test_gemini_d2.py`, `class F2ShareFoldTests(D2Case)` 550행 — `F2ShareP3Tests` 바로 뒤)

`F2ShareP3Tests`를 상속하지 않고 `check`·`narrow`·`wide_each`를 클래스 속성으로 빌려 씀(자기 `setUp`은 `self.ctx`만). 기존 시험·단언 변경 0.

| 지시문 | 시험 |
|---|---|
| ⓚ 구분자 22개(task·excerpt·source_note 각각) | `test_k_separators_refused` (572행) |
| ⓛ 아라비아·데바나가리·타이 숫자, 아라비아 `5012-3456-11` | `test_l_other_script_digits_refused` (577행) |
| ⓜ 가림 글자 11개 + 앞 가림 7개 | `test_m_masks_refused` (590행) |
| ⓝ 표지 변형 24개 | `test_n_mark_variants_refused` (604행) |
| ⓞ 오탐 막이 42개(세 자리 각각 P3_WIDE 없음) | `test_o_ordinary_text_passes` (622행) |
| ⓟ 실행기 길(ZWSP 낀 번호 → REJECTED_PRECHECK·P3_WIDE·호출 0) | `test_p_runner_refuses_invisible_separator` (629행) |

새 클래스와 앞 클래스만 따로(`-k F2ShareFoldTests -k F2ShareP3Tests`): `Ran 18 tests` / `OK` (새 6 + 앞 12).

## (c) 시험 여섯 명령 (worktree 루트, 직접 실행 출력)

각 명령 출력 파일에서 `^Ran |^OK|^FAILED` 줄만 그대로 뽑음. 여섯 개 모두 종료 코드 0. 기준 고친 뒤 다시 실행한 값.

```
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 133 tests in 45.547s
OK
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"
Ran 71 tests in 4.756s
OK
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
Ran 631 tests in 644.438s
OK
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
Ran 15 tests in 26.719s
OK
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 225.601s
OK
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 0.074s
OK
```

`test_gemini_d2.py` 133개 = 3020bbc의 127개 + 새 6개.

## (d) diff stat

커밋하지 않은 작업 트리에서(보고서는 `git add -N`으로 잡음):

```
$ git diff 3020bbc --stat
 docs/claude/gemini-d2share2-report.md              | 241 +++++++++++++++++++++
 .../scripts/gemini_d2_common.py                    | 112 ++++++++--
 manage-us-stock-strategy/tests/test_gemini_d2.py   |  88 ++++++++
 3 files changed, 422 insertions(+), 19 deletions(-)
$ git diff b98e6bc --stat
 .gitignore                                         |   3 +
 docs/claude/gemini-d2share-report.md               | 223 ++++++++++++++++
 docs/claude/gemini-d2share2-report.md              | 241 ++++++++++++++++++
 .../scripts/gemini_d2_common.py                    | 231 ++++++++++++++++-
 manage-us-stock-strategy/tests/test_gemini_d2.py   | 280 ++++++++++++++++++++-
 5 files changed, 963 insertions(+), 15 deletions(-)
```

(보고서 줄 수는 이 절을 채우기 전 값이다.)

## (e) 지시문과 다르게 한 것

- 없음. diff는 글자 그대로, S11 docstring 4곳만 Builder 문구. (처음 실행은 옛 시간 기준에서 멈춰 커밋하지 않았고,
  기준을 고친 지시문(위 '결과')으로 다시 확인한 뒤 커밋했다.)

## (f) 회귀표 R

worktree 밖 임시 폴더(`C:\Users\금동한\AppData\Local\Temp\claude\s\215096650921\scratchpad\regr-r\`)에
`git show b98e6bc:…/gemini_d2_common.py` → `gemini_d2_common_base.py`, `git show 3020bbc:…` → `gemini_d2_common_prev.py`를 두고
`python -I regress_r.py <worktree> <본 저장소> <임시 폴더>`로 실행(`python -c` 아님). 앞 지시문 스크립트에 3020bbc 칸 하나를 더했다.
실명 낱말은 가짜 1개, worker_cfg의 user_name·private_root도 가짜라 P1 칸은 운영과 다르다. 큐 파일은 본 저장소
`docs/claude/_gemini-d2-queue/d2-*.json` 13건, 읽기만.

```python
"""gemini-d2share2 regression table R: recheck of b98e6bc, 3020bbc and the new common on the local queue packets.
Prints rule names only (never text or digits). Usage: python regress_r.py <worktree> <main repo> <scratch dir>"""
import json
import sys
from pathlib import Path

WT, MAIN, SCRATCH = (Path(arg) for arg in sys.argv[1:4])
sys.path.insert(0, str(SCRATCH))                              # gemini_d2_common_base / _prev (git show copies)
sys.path.insert(1, str(WT / "manage-us-stock-strategy" / "scripts"))  # new common, worker, feeder

import gemini_d2_common as dc          # noqa: E402  new
import gemini_d2_common_base as dcb    # noqa: E402  b98e6bc
import gemini_d2_common_prev as dcp    # noqa: E402  3020bbc
import gemini_d2_feeder as df          # noqa: E402
import gemini_worker as gw             # noqa: E402

assert Path(dc.__file__).parent == WT / "manage-us-stock-strategy" / "scripts"
NOW = dc.parse_kst_seconds("2026-12-24 10:00:00 KST")
WORDS = ("Fakename Zq",)  # one fake real-name word: the P1 column differs from operation
kinds = dc.load_kinds(MAIN / dc.KINDS_REL)
fd = df.Feeder(repo_root=MAIN, share_in=SCRATCH / "in", share_out=SCRATCH / "out", bin_dir=SCRATCH / "bin",
               public_root=gw.PUBLIC_CACHE_ROOT, clock=lambda: NOW, user_name="fakeuser")
cfg = fd.worker_cfg("C:\\fakeroot\\none")
manifest = df._manifest_table(fd)
print("id | kind | packet rules | b98e6bc | 3020bbc | new | new P3_* vs 3020bbc")
new_p3 = 0
for path in sorted((MAIN / dc.QUEUE_REL).glob("d2-*.json")):
    stem = path.stem
    obj = json.loads(path.read_bytes().decode("utf-8-sig"))
    rules, packet = dc.check_packet(obj, stem, kinds, NOW)
    kind = obj.get("kind") if isinstance(obj, dict) else None
    if packet is None:
        print(" | ".join([stem, str(kind), ",".join(rules) or "-", "-", "-", "-", "-"]))
        continue
    file_rules, files = df.read_files(fd, packet, cfg)
    files = df.masked(files, WORDS)
    base = dcb.recheck(packet, files, dcb.RecheckContext(cfg, WORDS, manifest, NOW), kinds)
    prev = dcp.recheck(packet, files, dcp.RecheckContext(cfg, WORDS, manifest, NOW), kinds)
    new = dc.recheck(packet, files, dc.RecheckContext(cfg, WORDS, manifest, NOW), kinds)
    added = sorted(rule for rule in set(new) - set(prev) if rule.startswith("P3_"))
    new_p3 += len(added)
    print(" | ".join([stem, kind, ",".join(sorted(set(rules) | set(file_rules))) or "-", ",".join(base) or "-",
                      ",".join(prev) or "-", ",".join(new) or "-", ",".join(added) or "-"]))
print("new P3_* count vs 3020bbc:", new_p3)
```

출력:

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
```

3020bbc 대비 새로 생긴 P3_* 0건(멈춤 기준 아님). 기준 고친 뒤 같은 스크립트(보고서 본문과 같음 확인)·같은 복사본(git show와 sha256 같음)으로 다시 돌려 위와 같은 출력.

## (g) 시간 표

worktree 밖 `timing.py`(`python -I timing.py <worktree> <임시 폴더>`, 24,576바이트 글 세 개에 `p3_wide_hit` 한 번씩, `time.perf_counter`).
기준(고친 지시문 199행): 글마다 새 판이 3020bbc의 2배 이내이거나 0.5초 이내면 통과.

기준 고친 뒤, 시험이 모두 끝나 뒤에서 도는 일 없을 때 세 번:

```
text | 3020bbc s | new s | new / 3020bbc
"1" + " " * 24574 + "a" | 7.9062 | 10.5617 | 1.34
"1X" * 12288 | 3.2080 | 4.3299 | 1.35
"abc 123 " * 3072 | 0.0173 | 0.0535 | 3.09
"1" + " " * 24574 + "a" | 7.8864 | 10.5635 | 1.34
"1X" * 12288 | 3.1913 | 4.3241 | 1.35
"abc 123 " * 3072 | 0.0178 | 0.0549 | 3.08
"1" + " " * 24574 + "a" | 7.8931 | 10.6076 | 1.34
"1X" * 12288 | 3.2391 | 4.3703 | 1.35
"abc 123 " * 3072 | 0.0172 | 0.0540 | 3.14
```

| 글 | 3020bbc 판(초) | 새 판(초) | 배수 | 2배 이내 | 0.5초 이내 | 판정 |
|---|---|---|---|---|---|---|
| `"1" + " " * 24574 + "a"` | 7.89~7.91 | 10.56~10.61 | 1.34 | 예 | 아니오 | 통과 |
| `"1X" * 12288` | 3.19~3.24 | 4.32~4.37 | 1.35 | 예 | 아니오 | 통과 |
| `"abc 123 " * 3072` | 0.0172~0.0178 | 0.0535~0.0549 | 3.08~3.14 | 아니오 | 예 | 통과 |

참고: 첫째·둘째 글은 3020bbc 판부터 이미 수 초 걸리는 글이다(새 판이 더한 몫은 약 1.35배). 처음 실행(옛 기준 '2배')의 값 —
시험이 뒤에서 돌 때 셋째 글 3.13~3.18배, 끝난 뒤 2.95~3.07배, 절대 0.017→0.055초 — 과 같은 모양이다.

단계별(정보, 처음 실행의 `timing_parts.py`, 셋째 글, 새 판 접은 사본 하나 기준):

```
fold_text | 0.0092
WIDE_GROUP_SEP_RE on fold copy | 0.0005
has_account_shape | 0.0010
digit_shape | 0.0010
mask_shape | 0.0007
mask_front_shape | 0.0003
p3_mark | 0.0104
p3_wide_hit whole | 0.0650
```

판정: 세 글 모두 고친 기준 통과(첫째·둘째는 2배 이내, 셋째는 0.5초 이내).
