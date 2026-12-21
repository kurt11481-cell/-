---
id: gemini-d2share-report
title: "gemini-d2share Builder 보고 — 전용 계정 recheck의 P3를 '주문표·계좌번호'로 다시 정함"
date: 2026-12-21
builder_prompt: docs/claude/gemini-d2share-builder-prompt.md (본 저장소 작업 트리에서 읽기만)
base: codex/master-recovery-expansion b98e6bc7ef5df743677ff5fb4cd21c0a75fdde4e
worktree: .claude/worktrees/gemini-d2share (branch worktree-gemini-d2share)
---

## (a) 고친 자리

`manage-us-stock-strategy/scripts/gemini_d2_common.py`

| 항목 | 자리 |
|---|---|
| 모듈 docstring(사실대로) | 6~9행 |
| `import unicodedata` | 18행 |
| S2 `DASH_RE` | 507행 |
| S2 `JOB_ID_TOKEN_RE` | 509행 |
| S3 `DIGIT_GROUPS_RE`(worker `_DIGIT_RUN`과 같은 꼴, re.ASCII) | 511행 |
| S3 `WIDE_GROUP_SEP_RE` | 513행 |
| S4 `MASK_TOKEN_RE`·`MASK_INSIDE_RE` | 515·517행 |
| S5 영문 13개 + 한글 1개 `P3_MARK_RES` | 519~533행 |
| S5 옛 4낱말 `P3_OLD_WORDS` | 536행 |
| S2 `_real_date`·`blank_job_ids`·`p3_copies` | 539·548·553행 |
| S3 `digit_shape` | 563행 |
| S4 `mask_shape` | 589행 |
| S5 `p3_mark`·`p3_mark_hit` | 598·604행 |
| S6 `p3_wide_hit`·`_narrow_shape`·`p3_narrow_hit`(d2url 다시 보기를 안으로 옮김) | 608·617·621행 |
| S1 recheck docstring | 630~638행 |
| S1 넓은 글에 source_note | 667~668행 |
| S1 precheck_text의 P3_WIDE·P3_NARROW 버림 | 670~671행 |
| S1 새 P3_WIDE(task+excerpt / 주소 뺀 source_note / source_note 원문 표지) | 672~673행 |
| S1·S6 새 P3_NARROW(옛 543~544행 d2url 다시 보기는 `p3_narrow_hit` 안) | 674~675행 |

상수·함수는 505행 머리줄 아래 한 덩어리, 줄마다 영어 주석 한 줄. 크기 셈(INPUT_TOO_LARGE)은 task + excerpt 그대로.
`.gitignore` 162~164행(S7 세 줄).

참고: 지시문 S5 첫 줄은 "영문 11개"라고 쓰고 나열은 13개다(줄 끝 "(13개)"). 나열한 13개 글자 그대로 넣었다.

## (b) 새 시험 (`manage-us-stock-strategy/tests/test_gemini_d2.py`, `class F2ShareP3Tests` 365행 — F2RecheckTests 바로 뒤)

| 지시문 | 시험 |
|---|---|
| ⓐ 풀린 낱말 9개·비율 줄 `[]` | `test_a_freed_words_pass` (393행) |
| ⓑ 표지 거절(task·excerpt·source_note 각각) | `test_b_marks_refused_everywhere` (413행) |
| ⓒ 표지 아닌 것 | `test_c_not_marks_pass` (420행) |
| ⓓ 일감 id | `test_d_job_ids` (428행) |
| ⓔ 넓은 숫자 | `test_e_wide_digits` (440행) |
| ⓕ 가린 꼴 | `test_f_masked` (454행) |
| ⓖ 좁은 쪽 | `test_g_narrow` (468행) |
| ⓗ source_note 넓은 검사 | `test_h_source_note_wide` (479행) |
| ⓘ 옛 셈 ⊆ 새 셈 | `test_i_old_refusals_kept` (490행) |
| ⓙ 실행기·넣기 도구 길 | `test_j_runner_sends_holdings_words` (526행) · `test_j_runner_refuses_mark` (532행) · `test_j_feeder_refuses_mark_in_source_note` (540행) |

ⓘ의 '옛 recheck(기준 판)' 좁은 쪽은 시험 파일 안에서 기준 판을 불러올 수 없어, 기준 판 543~544행과 같은 식(`gw.has_account_shape(narrow, True) and gw.has_account_shape(strip_web_urls(narrow), True)`, narrow = `"a.md\n" + gw.narrow_check_text(text)`)으로 셈한다. 넓은 쪽은 `gw.has_account_shape(text, False)` 또는 옛 4낱말 casefold 부분 문자열. 기준 판 자체와의 비교는 회귀표 R(f)이 한다.

## (c) 시험 여섯 명령 (worktree 루트, 직접 실행 출력)

각 명령의 맨 끝 두 줄(출력 파일에서 `^Ran |^OK|^FAILED` 줄만 그대로 뽑음). 여섯 개 모두 종료 코드 0.

```
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 127 tests in 42.655s
OK
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"
Ran 71 tests in 4.722s
OK
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
Ran 631 tests in 632.275s
OK
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
Ran 15 tests in 25.027s
OK
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 223.868s
OK
$ python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 0.999s
OK
```

새 클래스만 따로(`-k F2ShareP3Tests -v`): `Ran 12 tests in 0.407s` / `OK` (ⓐ~ⓙ 12개 모두 ok).

## (d) `git diff b98e6bc --stat`

커밋 직전 작업 트리에서(보고서는 `git add -N`으로 잡음):

```
 .gitignore                                         |   3 +
 docs/claude/gemini-d2share-report.md               | 223 +++++++++++++++++++++
 .../scripts/gemini_d2_common.py                    | 157 +++++++++++++--
 manage-us-stock-strategy/tests/test_gemini_d2.py   | 192 +++++++++++++++++-
 4 files changed, 560 insertions(+), 15 deletions(-)
```

## (e) 바꾼 기존 단언

- 256행: `assertIn("P3_WIDE", ... " portfolio_state")` → `assertNotIn` (같은 줄), 257행에 `assertIn("P3_WIDE", ... " LATEST_DECISION")` 새 줄.
- 344행(옛 343행): `task=TASK + " broker"` → `task=TASK + " fc_ord"`, 나머지 단언 그대로.
- 그 밖에 바꾼 기존 단언 없음. 지운 시험·skip 없음.

## (f) 회귀표 R

worktree 밖 임시 폴더(`C:\Users\금동한\AppData\Local\Temp\claude\s\945291043313\scratchpad\regr-r\`)에 `git show b98e6bc:manage-us-stock-strategy/scripts/gemini_d2_common.py`를 `gemini_d2_common_base.py`로 두고 아래 파일을 `python -I regress_r.py <worktree> <본 저장소> <임시 폴더>`로 실행했다(`python -c` 아님). 실명 낱말은 가짜 1개, worker_cfg의 user_name·private_root도 가짜라 P1 칸은 운영과 다르다. 큐 파일은 본 저장소 `docs/claude/_gemini-d2-queue/d2-*.json` 13건, 읽기만.

```python
"""gemini-d2share regression table R: old (b98e6bc) and new recheck on the 13 local queue packets.
Prints rule names only (never text or digits). Usage: python regress_r.py <worktree> <main repo> <scratch dir>"""
import json
import sys
from pathlib import Path

WT, MAIN, SCRATCH = (Path(arg) for arg in sys.argv[1:4])
sys.path.insert(0, str(SCRATCH))                              # gemini_d2_common_base (old)
sys.path.insert(1, str(WT / "manage-us-stock-strategy" / "scripts"))  # new common, worker, feeder

import gemini_d2_common as dc          # noqa: E402  new
import gemini_d2_common_base as dcb    # noqa: E402  old (git show b98e6bc)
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
print("id | kind | packet rules | old | new | new P3_*")
new_p3 = 0
for path in sorted((MAIN / dc.QUEUE_REL).glob("d2-*.json")):
    stem = path.stem
    obj = json.loads(path.read_bytes().decode("utf-8-sig"))
    rules, packet = dc.check_packet(obj, stem, kinds, NOW)
    kind = obj.get("kind") if isinstance(obj, dict) else None
    if packet is None:
        print(" | ".join([stem, str(kind), ",".join(rules) or "-", "-", "-", "-"]))
        continue
    file_rules, files = df.read_files(fd, packet, cfg)
    files = df.masked(files, WORDS)
    old = dcb.recheck(packet, files, dcb.RecheckContext(cfg, WORDS, manifest, NOW), kinds)
    new = dc.recheck(packet, files, dc.RecheckContext(cfg, WORDS, manifest, NOW), kinds)
    added = sorted(rule for rule in set(new) - set(old) if rule.startswith("P3_"))
    new_p3 += len(added)
    print(" | ".join([stem, kind, ",".join(sorted(set(rules) | set(file_rules))) or "-", ",".join(old) or "-",
                      ",".join(new) or "-", ",".join(added) or "-"]))
print("new P3_* count:", new_p3)
```

출력:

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
```

새로 생긴 P3_* 0건(멈춤 기준 3건 미만). d2-20261221-06의 P3_NARROW는 옛·새 같다(새로 생긴 것 아님). d2-20261221-02·03은 꾸러미 단계(P5_SOURCE_NOTE)에서 걸려 recheck까지 가지 않는다(옛·새 같음).

## (g) S7 `.gitignore`

고치기 전(기준 판 b98e6bc, worktree에서):

```
$ git ls-files docs/claude/_gemini-d2-queue workspace/outputs/gemini-d2 | wc -l
0
$ git check-ignore -v --no-index docs/claude/_gemini-d2-queue/x.json workspace/outputs/gemini-d2/x
(출력 없음 — 무시되지 않음)
```

고친 뒤(162~164행 추가):

```
$ git ls-files docs/claude/_gemini-d2-queue workspace/outputs/gemini-d2 | wc -l
0
$ git check-ignore -v docs/claude/_gemini-d2-queue/d2-20261221-01.json workspace/outputs/gemini-d2/sent.jsonl docs/claude/gemini-d2-review-log.jsonl
.gitignore:163:docs/claude/_gemini-d2-queue/	docs/claude/_gemini-d2-queue/d2-20261221-01.json
.gitignore:164:workspace/outputs/gemini-d2/	workspace/outputs/gemini-d2/sent.jsonl
exit=0
$ git check-ignore -v docs/claude/gemini-d2-review-log.jsonl
exit=1
```

두 폴더는 무시되고 `docs/claude/gemini-d2-review-log.jsonl`은 무시되지 않는다. 참고: 고치기 전 폴더 경로(끝 `/`)만 주고 `git check-ignore -v`를 부르면 `.gitignore:154:`(빈 줄)로 찍히는 git 표시 이상이 있었으나, 파일 경로로는 무시되지 않았다(위 `--no-index` 결과). 새 세 줄은 LF 줄끝(파일은 LF·CRLF가 섞여 있어 일괄 변환하지 않음).

참고(Judge 5번): `gemini_d2_common.py`는 승인 명단 표(`docs/claude/gemini-share-manifest-draft-2026-12-14.md`)에 없고, `tools/dev_pipeline/authority-paths.txt` 85행의 권한 경로다.

## (h) 계좌번호 키 이름 표 (S5, 이름만)

| 파일:행 | 계좌 관련 키 이름 | S5에서 |
|---|---|---|
| `manage-us-stock-strategy/scripts/point_in_time_context.py:19` | `account_number` | 걸림(`account[ _-]?numbers?`) |
| 같은 줄 | `account_no` | 걸림(`account[_-]?no`) |
| `manage-us-stock-strategy/scripts/portfolio_decision_dashboard.py:263~264` | `account` | **빠짐** — 낱말 하나(보통 영어라 S5에 없음) |
| 같은 줄 | `account_id` | **빠짐** |
| 같은 줄 | `account_number` | 걸림 |
| 같은 줄 | `account_no` | 걸림 |
| `manage-us-stock-strategy/tests/test_auto_core_reconcile_outflow.py:381` | `acnt_no` | 걸림(`acnt[_-]?no`) |

빠진 것(`account`, `account_id`)은 지시문대로 더하지 않고 적기만 한다. 같은 줄의 계좌 밖 민감 키(`order_id` 등)도 S5에 없다(적기만).

## 남는 틈 (지시문 그대로, 시험으로 '통과'를 박지 않음)

가림 글자 1개(`5012-*-3411`), 끝만 가린 꼴(`5012-34**`), 줄바꿈으로 나눈 번호, 실제 날짜 꼴 4-2-2 번호, 4자리 이하 끝자리.

## 지시문과 다르게 한 점

- 없음. 보탠 것: ⓑ에 영문 13개 꼴의 대소문자·이음 없는 변형(`FC-ORDS`·`fcord`·`latestDecisions` 등)을 더 넣었고, ⓓ의 거절 id는 task와 좁은 파일 둘 다에서, ⓕ의 거절은 넓은 쪽 전부 + 빈칸 없는 꼴 5개는 좁은 쪽에서도 본다.
- 하지 않은 것: 병합·push, 본 저장소 작업 트리 수정, ps1·스케줄러·icacls·agy 실행, 키움 도구·Spec 조회, limits·HOLD·큐 파일 쓰기, 계좌·비밀·.env·실명 파일 읽기, `python -c`.
