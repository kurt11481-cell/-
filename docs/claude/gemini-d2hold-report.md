---
id: gemini-d2hold-report
date: 2026-12-16
title: "gemini-d2hold Builder 보고 — 시범 창·도구 묶음 셈, 알림 작업 이름 꼴, projects 파일, 주소 정규식 ASCII"
base: f42823b7d0ec69c6613bfd215a7e6f785fdb640e
branch: worktree-gemini-d2hold
instructions: docs/claude/gemini-d2hold-builder-prompt.md (본 저장소, 읽기만)
---

# gemini-d2hold Builder 보고

이 보고는 승인이 아니다. 병합은 별도 Judge 뒤 사장 PowerShell, 재등록은 사장 관리자 창.

## (a) 고친 자리

| # | 파일:행 | 내용 |
|---|---|---|
| H1 | manage-us-stock-strategy/scripts/gemini_d2_common.py:16 | `timedelta` import |
| H1 | manage-us-stock-strategy/scripts/gemini_d2_common.py:246, 249~258 | `TRIAL_DAYS = 14`, `trial_window(limits_obj)` — `expires_kst`만 씀(approved_kst 안 씀), `check_limits` 안 부름, 못 읽으면 None |
| H1 | manage-us-stock-strategy/scripts/gemini_d2_feeder.py:189~213 | `holds(..., window=None)`: 창이 있고 `started_kst`가 읽히며 `started <= start`인 결과만 judged·rejected(검수 반려·72시간 UNREVIEWED)에서 뺌. 밀림(backlog)은 그 앞(208행)에서 창과 무관하게 셈 |
| H1 | manage-us-stock-strategy/scripts/gemini_d2_feeder.py:381~382 | `run_once`가 `fd.bin_dir / dc.LIMITS_NAME`을 `read_json_file`로 한 번 읽어 창을 넘김 |
| H2 | manage-us-stock-strategy/scripts/gemini_d2_common.py:237~243 | `TOOL_KINDS`, `hold_group(kind, model)` |
| H2 | manage-us-stock-strategy/scripts/gemini_d2_feeder.py:204, 224 | 결과 쪽·kind 표 쪽 모두 `dc.hold_group` 사용. 이유 코드 이름·판정 순서(HOLD_FILE → 묶음 → kind → 밀림) 그대로 |
| H2 | manage-us-stock-strategy/scripts/gemini_d2_feeder.py:8, 190~196 | 모듈 머리·holds docstring 사실대로 |
| H3 | manage-us-stock-strategy/scripts/gemini_d2_runner.py:56~63 | `NOISE_TASK_RES` 상수 2개(GUID 글자 그대로 펼침, `re.ASCII`) |
| H3 | manage-us-stock-strategy/scripts/gemini_d2_runner.py:304~305, 311~312, 334~335 | `_noise_task`(`fullmatch`만), docstring 한 줄, `tasks`에서만 transient 뺀 뒤 양쪽에서 뺌 |
| H4 | manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1:8~10 | 머리 주석 단계 목록에 6-projects |
| H4 | manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1:249 | PLAN 줄 1개 |
| H4 | manage-us-stock-strategy/scripts/register_gemini_d2_tasks.ps1:439~466 | `$Step = '6-projects'`(6-setup-low 뒤): `Assert-PlainDir`, `Get-Item -Force -ErrorAction SilentlyContinue`, 폴더·ReparsePoint면 `PROJECTS_FILE_BAD`, 없으면 `[IO.File]::Open(..., CreateNew, Write)`로 84바이트(BOM 없음, LF, 끝 줄바꿈 없음) 쓰고 SHA256 `66C15B284796CA599D42B844C2870FA40ABD8D41BE2422B30B372B198C8D135D` 대조, 있으면 덮어쓰지 않고 `PROJECTS_FILE OK` / `PROJECTS_FILE_KEPT`. icacls·라벨 명령 없음 |
| H5 | manage-us-stock-strategy/scripts/gemini_d2_common.py:84~88 | `re.IGNORECASE | re.ASCII`, 이유 주석 한 줄. 정규식 글자 그대로 |

## (b) 새 시험 (manage-us-stock-strategy/tests/test_gemini_d2.py)

도우미 변경: `FeederBench.result`에 선택 인자 `started`(기본 = `started_kst` 칸 안 씀). 기존 F9 시험은 그대로 통과.

| 항목 | 시험 |
|---|---|
| ⓐ | `D2HoldWindowTests.test_a_this_window_counts_stay` (holds 직접 + `self.f.run()` 경유, 로그 HOLD_MODEL) |
| ⓑ | `D2HoldWindowTests.test_b_approved_time_is_not_the_window` |
| ⓒ | `D2HoldWindowTests.test_c_earlier_window_results_left_out` (run 경유 포함) |
| ⓓ | `D2HoldWindowTests.test_d_missing_broken_or_unreadable_limits_count_everything` (없음·깨짐·expires 못 읽음, run 경유 1번) |
| ⓓ2 | `D2HoldWindowTests.test_d2_window_start_edge_and_after_the_end` |
| ⓔ | `D2HoldWindowTests.test_e_missing_started_is_counted` (칸 없음·못 읽음) |
| ⓕ | `D2HoldWindowTests.test_f_unreviewed_after_72_hours_per_window_backlog_always` |
| ⓖ | `D2HoldWindowTests.test_g_backlog_counts_earlier_window` |
| ⓗ | `D2HoldToolBundleTests.test_h_tool_rejects_hold_tools_only` (도우미 KINDS 사본에 `web_scout` neon-high 한 줄) |
| ⓘ | `D2HoldToolBundleTests.test_i_neon_text_rejects_do_not_hold_tools` |
| ⓙ | `D2HoldToolBundleTests.test_j_tool_backlog_holds_tools_only` |
| ⓚ | `D2HoldToolBundleTests.test_k_hold_group` |
| ⓛ | `D2HoldNoiseTaskTests.test_l_renamed_notification_tasks_match` |
| ⓜ | `D2HoldNoiseTaskTests.test_m_other_changes_still_latch` (+ 아랍 숫자 U+0661, OneDrive·Runner 삭제, 기대 쪽 Creative 없음, run 쪽 같은 꼴) |
| ⓜ 보조 | `D2HoldNoiseTaskTests.test_patterns_are_code_constants` |
| ⓝ | 기존 `F5LatchAndRestTests.test_expect_changed_and_transient_name` 그대로 통과 |
| ⓞ | `D2HoldRegisterTextTests.test_o_projects_step_after_setup_low` |
| ⓟ | `D2HoldUrlAsciiTests.test_p_non_ascii_letters_do_not_make_an_address` (기존 d2url 시험 그대로 통과) |

## (c) 시험 여섯 명령 결과 (worktree 루트에서 직접 실행)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 115 tests in 43.130s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"
Ran 71 tests in 4.787s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
Ran 631 tests in 723.276s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
Ran 15 tests in 33.015s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 265.495s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 2.335s
OK
```

## (d) `git diff f42823b --stat`

```
 docs/claude/gemini-d2hold-report.md                | 101 +++++++
 .../scripts/gemini_d2_common.py                    |  32 ++-
 .../scripts/gemini_d2_feeder.py                    |  30 +-
 .../scripts/gemini_d2_runner.py                    |  17 +-
 .../scripts/register_gemini_d2_tasks.ps1           |  34 ++-
 manage-us-stock-strategy/tests/test_gemini_d2.py   | 318 ++++++++++++++++++++-
 6 files changed, 514 insertions(+), 18 deletions(-)
```
(보고서 파일 자체 포함, 커밋 전 staged 기준)

## (e) 바꾼 기존 단언

없음. (기존 도우미 `FeederBench.result`에 선택 인자만 더함.)

## 알림

- 바뀐 다섯 파일 중 스크립트 4개와 시험 파일은 `tools/dev_pipeline/authority-paths.txt` 85~88·92행 보호 경로(수동 경로 대상). 승인 명단 `docs/claude/gemini-share-manifest-draft-2026-12-14.md`에는 이 이름이 없음(grep 0건).
- 작업 중 실수 1건: 줄 길이 확인 명령에 무해한 `python -I -c "pass"`가 한 번 섞여 실행됨(아무것도 읽거나 쓰지 않음). 지시문의 `python -c` 금지에 어긋나므로 적어 둔다.
- ps1·작업 스케줄러·icacls·agy·dev-run/dev-merge/dev-queue 실행 없음. 키움·주문·비밀 파일 접근 없음.
