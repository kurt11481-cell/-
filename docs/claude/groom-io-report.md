---
id: groom-io-report
title: "groom-io Builder 보고 — Gemini 작업방 문 규격(넣기·꺼내기·나온 뒤 검사·방 안 실행기·설정)"
date: 2026-12-14
prompt: docs/claude/groom-io-builder-prompt.md
class: general (새 파일 8개만, 기존 파일 수정 0)
---

# groom-io Builder 보고

권한 표지 4종 줄 변경 없음. 키움 호출·주문·정책·상태·일지·원장·카드 쓰기 없음. Hyper-V·관리자 명령·Windows 작업 등록·agy·Gemini·웹 실행 없음. 실제 방 디스크 폴더와 실제 기록 폴더는 읽지도 쓰지도 않았다(시험은 임시 폴더·가짜 VHDX만).

## (a) 만든 파일·함수·상수

### `manage-us-stock-strategy/scripts/gemini_room_common.py`
- 경로·상수: `REPO_ROOT`(22) · `CONFIG_PATH`(23) · `AUTHORITY_PATHS_FILE`(24) · `GUEST_SCRIPT`(25) · `JOB_ID_RE`(28) · `CONFIG_KEYS`(40)
- 설정: `load_config`(69) · `validate_config`(80, 키 집합 정확히 일치·형·정규식 컴파일·`agy_args` 토큰·`vm_name`/`checkpoint` 이름·`in_bytes`≠`out_bytes`) · `compiled_patterns`(133) · `disk_paths`(137)
- 기록: `record_dir`(169) · `load_authority_globs`(175) · `write_json`(156, 배타 생성 선택) · `read_json`(161) · `valid_repo_path`(165)
- 글롭: `glob_match`(214, `*` 한 폴더·`**/` 0개 이상 폴더·대소문자 무시, fnmatch 안 씀) · `path_denied`(219)
- CRC: `crc32c`(238, 반사 다항식 0x82F63B78 표 방식)
- VHDX: GUID 상수(255~259) · `VhdxError`(264) · `bat_index`(272) · `_current_header`(285) · `_regions`(302) · `_metadata`(331) · `_payload_range_handle`(367) · `vhdx_payload_range`(406) · `read_payload`(412) · `write_payload`(418, `r+b`·정확히 expect_bytes·fsync) · `zero_payload`(435)
- 검사: `SECRET_RES`(442) · `CONTACT_RES`(451) · `ACCOUNT_RE`(455) · `INVISIBLE_RANGES`(456) · `INVISIBLE_RE`(462) · `SCAN_RULES`(465) · `private_words_from_env`(468) · `scan_text`(481) · `mask_invisible`(500)

### `manage-us-stock-strategy/scripts/gemini_room_pack.py`
- `MANIFEST_HEADING`(28) · `PackStop`(34) · `read_manifest`(42) · `read_job`(90) · `job_env_bytes`(134) · `build_tar`(155) · `pack`(179) · `_pack`(189) · `check_disks`(302) · `summary_line`(317) · `main`(323)

### `manage-us-stock-strategy/scripts/gemini_room_unpack.py`
- `ACCEPTED_TYPES`(28) · `Reject`(31) · `_name_ok`(37) · `read_members`(47) · `parse_meta`(107) · `unpack`(128) · `summary_line`(193) · `main`(197)

### `manage-us-stock-strategy/scripts/gemini_room_gate.py`
- `REPORT_HEADER`(20) · `_lf`(25) · `_lines`(29) · `_changes`(38) · `_decode`(51) · `run_gate`(67) · `main`(177)

### 나머지
- `manage-us-stock-strategy/scripts/gemini_room_guest.sh` — 방 안 실행기(POSIX sh, ASCII, LF). 단계 1~7을 주석 번호로 표시.
- `manage-us-stock-strategy/assets/gemini-room-config.json` — 지시문 값 그대로(시험이 dict 전체 비교).
- `manage-us-stock-strategy/tests/test_gemini_room_io.py` — 시험 77개.
- `docs/claude/groom-io-report.md` — 이 보고.

## (b) 시험 이름과 단언 요약 (`test_gemini_room_io.py`)

시험 도우미 `make_fixed_vhdx`(파일 첫머리): 헤더 2개(64·128KiB)·영역 표 2개(192·256KiB)·메타데이터(1MiB)·BAT(2MiB)·데이터(4MiB부터)를 MS-VHDX 1.0 명세대로 쓰는 가짜 고정 VHDX. 인자 `block·sector·contiguous·state·log_guid_zero·bad_crc·has_parent`.

| 묶음 | 시험 | 단언 |
|---|---|---|
| VhdxTests(152~232) | `test_crc32c_vector` | `crc32c(b"123456789") == 0xE3069283` |
| | `test_default_32mib_range_write_read_round_trip` | 32MiB·블록 32MiB 자리 = (4MiB, 32MiB), 쓰고 읽기 되돌림, 남은 자리 0, 머리 4MiB 바이트 그대로, 파일 크기 그대로, zero_payload |
| | `test_many_blocks_of_one_mib` | 블록 1MiB×32, 섹터 4096도 자리 찾기 |
| | `test_bat_index_skips_one_slot_per_chunk` | ratio 4096에서 4095→4095, 4096→4097, 8192→8194; ratio 128 |
| | `test_bad_file_signature`·`test_bad_header_crc`·`test_bad_region_signature`·`test_log_pending`·`test_has_parent`·`test_not_fixed`·`test_not_contiguous`·`test_size_mismatch`·`test_truncated` | 각각 `BAD_SIGNATURE`·`BAD_HEADER`·`BAD_REGION`·`LOG_PENDING`·`HAS_PARENT`·`NOT_FIXED`·`NOT_CONTIGUOUS`·`SIZE_MISMATCH`·`TRUNCATED` |
| | `test_write_too_big_and_missing_file` | 넘치면 ValueError, 없는 파일은 FileNotFoundError·새로 만들지 않음 |
| ConfigTests(244~275) | `test_real_config_loads_and_matches_prompt_values` | 실제 설정이 load_config 통과, 지시문 값 dict 전체와 같음 |
| | `test_missing_key_fails`·`test_bad_values_fail` | 키 빠짐·0·bool·나쁜 agy 토큰·깨진 정규식·나쁜 이름·`../`·모르는 키 → ValueError |
| | `test_no_start_up_keys` | 띄우기 키(시간대·ACL·메모리·방화벽) 없음 |
| | `test_deny_globs_and_patterns` | 금지 글롭 5종 있음, `re.compile(`은 반려 정규식에 안 걸리고 `compile(`·`exec (`·`".env"`은 걸림 |
| GlobTests(286) | `test_glob_match` | `tools/**`·`test_*.py` 한 폴더·`**/conftest.py` 최상위·대소문자 무시·권한 글롭 |
| ScanTests(306~342) | 규칙별 6개 + 순서 + 환경 | 각 규칙 걸림·안 걸림, 전부 걸리는 글은 `SCAN_RULES` 순서 그대로·중복 없음, `mask_invisible`, `private_words_from_env` |
| PackTests(457~674) | `test_real_manifest_has_29_listed_rows` | 실제 명단 29행, 표 해시 = 설정 값, 모두 scripts 아래, 금지·권한 글롭에 안 걸림(읽기만) |
| | `test_manifest_row_changed_stops`·`test_manifest_row_count_stops` | `MANIFEST_CHANGED`(디스크·pack.json 그대로)·`MANIFEST_ROWS` |
| | `test_ok_tar_disks_record_and_copies` | tar 순서·REG·0o644·mtime 0·uid/gid 0·이름 빈 값, job.env 키 순서·값에 따옴표·공백·`$`·백틱·`;` 없음, AGY_ARGS 한 줄 모양, in 디스크 = tar + 0, out 디스크 0(미리 넣은 찌꺼기 지움), pack.json 키·해시, sent 사본, 끝 줄 |
| | `test_crlf_guest_has_no_cr_in_tar`·`test_guest_missing`·`test_print_timeout_floor` | run.sh에 CR 없음, `GUEST_MISSING`, PRINT_TIMEOUT_MIN 하한 1 |
| | `test_hash_changed_doc_scan_drops_and_continues`·`test_hash_changed_dev_make_stops`·`test_all_dropped` | doc_scan은 `HASH_CHANGED`로 빼고 계속, dev_make는 `FILES_DROPPED`(디스크·기록 그대로), `ALL_DROPPED` |
| | `test_not_in_manifest_and_denied_stop`·`test_private_word_drops_file`·`test_task_scan_stops` | `NOT_IN_MANIFEST:`·`DENIED:`(명단에 있어도), `SCAN:PRIVATE`로 빠짐, `TASK_SCAN:CONTACT` |
| | `test_job_invalid` | 키·kind·max_minutes·중복·`../`·allow_new 글롭 밖·doc_scan allow_new·권한 글롭·금지 글롭·이미 있는 파일·빈/비UTF-8 task·job_id → `JOB_INVALID:<칸>`, 맞는 allow_new는 OK |
| | `test_second_pack_refused`·`test_dry_run_writes_only_its_record`·`test_too_big`·`test_bad_disk_writes_nothing`·`test_check_disks_reads_only` | `ALREADY_PACKED`; dry-run은 디스크 바이트 그대로·`pack-dryrun.json`만·덮어씀·뒤 진짜 pack 됨; `TOO_BIG`; VHDX 틀리면 `DISK:BAD_SIGNATURE`·아무것도 안 씀; check_disks 결과·쓰기 없음 |
| UnpackTests(719~858) | `test_ok_numbered_names_only` | OK, out/에 `0001.bin`~`0004.bin`만, 방이 준 이름의 파일·폴더 없음, unpack.json 칸, gate PASS, `ALREADY_UNPACKED` |
| | `test_special_members_reject_whole_result` | 바로가기·하드링크·FIFO·문자/블록 장치·CONTTYPE·pax 머리 → `REJECT:TYPE`, out/ 없음, files 빈 목록, gate 안 돎 |
| | `test_name_rules`·`test_unexpected_names`·`test_meta_missing_and_bad`·`test_broken_tar`·`test_duplicate_name` | `../x`·`/x`·`a\b`·`C:x`·`..`·빈 조각 → `NAME`; 받지 않는 이름 → `UNEXPECTED`; meta 없음·키 빠짐·값 모양 → `META`; 깨진 tar·끝 뒤 찌꺼기 → `TAR`; `DUP` |
| | `test_size_and_count_limits`·`test_run_id_mismatch`·`test_no_output`·`test_not_packed` | 파일·개수·로그·합 → `SIZE`, 항목 수 → `TOO_MANY`; `RUN_ID`; `NO_OUTPUT`; pack 없음·dry-run만 → `NOT_PACKED` |
| | `test_source_never_materializes_members` | 소스에 `extractall`·`.extract(`·`isreg()` 없음 |
| GateTests(919~1038) | `test_modified_pass_and_bundle` | PASS, files 칸, bundle.patch 글자 그대로, gate.json 키, 끝 줄, report 첫 줄 |
| | `test_crlf_sent_and_lf_out_is_no_change`·`test_long_line`·`test_report_masks_invisible_characters` | 바뀐 파일 0; 401자 `LONG_LINE`·400자 PASS; report에서 폭 0·태그 글자 `?` |
| | `test_allowed_new_file`·`test_new_file_outside_allow_list`·`test_denied_paths` | new PASS(`/dev/null` 머리); `NOT_ALLOWED_PATH`; `conftest.py`·`x.ps1`·`tools/a.py` → `DENIED_PATH`, 세 파일 씀 |
| | `test_secret_word`·`test_zero_width_masked_in_bundle`·`test_net_exec_flag_only_on_added_lines`·`test_not_text` | 환경 변수 읽기 줄·폭 0 → `SECRET_WORD`, `re.compile`은 PASS; bundle에서 `?`; 더한 `import subprocess`·드라이브 경로 → PASS + `NET_EXEC`(줄 2), 원래 줄은 표시 없음; 비UTF-8·NUL → `NOT_TEXT` |
| | `test_init_file_human_check`·`test_too_large`·`test_changed_sent_copy_is_rejected`·`test_gate_needs_unpack_record` | `HUMAN_CHECK`; `TOO_LARGE`(세 파일 씀)·한도 안 PASS; sent 사본이 바뀌면 `SENT_CHANGED`; unpack.json 없으면 `NOT_UNPACKED`·gate.json 안 씀 |
| GuestRunnerTests(1051) | `test_guest_text` | ASCII, `#!/bin/sh`, 필수 글자들, 금지 낱말 낱말 경계 검사, `--dereference`·`-follow`·`cp`/`find` 뒤 `-L` 없음, `$AGY_ARGS` 따옴표 없음 |
| SourceContractTests(1066~1077) | 2개 | 네 .py ASCII·줄 120자 이하·실행 낱말 없음, 검사 낱말은 설정에만 |

## (c) 시험 결과 (직접 돌린 출력 마지막 3줄)

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_room_io.py"`
```
Ran 77 tests in 10.339s

OK
```

`python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"`
```
Ran 2 tests in 0.409s

OK
```

`git status --short`
```
?? docs/claude/groom-io-report.md
?? manage-us-stock-strategy/assets/gemini-room-config.json
?? manage-us-stock-strategy/scripts/gemini_room_common.py
?? manage-us-stock-strategy/scripts/gemini_room_gate.py
?? manage-us-stock-strategy/scripts/gemini_room_guest.sh
?? manage-us-stock-strategy/scripts/gemini_room_pack.py
?? manage-us-stock-strategy/scripts/gemini_room_unpack.py
?? manage-us-stock-strategy/tests/test_gemini_room_io.py
```

`git diff --stat` (추적 파일 변경 없음 — 출력 빈 줄)
```
```

## (d) 병합 뒤 순서 (이 작업 밖)

1. M2 — 사장 관리자 창에서 `New-VHD -Path C:\gemini-room\disks\in.vhdx -SizeBytes 32MB -Fixed`, 같은 식으로 out 48MB.
2. 사장실이 `python manage-us-stock-strategy/scripts/gemini_room_pack.py --job <빈 작업> --check-disks` → 두 디스크 `status=OK offset=… length=…` 확인(쓰기 없음).
3. 명단 29개로 `--dry-run` → 실제 해시·검사 결과(`pack-dryrun.json`의 `dropped`) 확인.
4. M3 방 정비(시동 줄 1번, agy 옵션 확인) → 지점 `clean-room-v1`.
5. groom-up(띄우기) — Opus xhigh 교차 검토 + 관리자 방법 사장 카드 뒤.

## (e) 남는 한계와 지시문 해석

한계:
- VHDX 해석은 명세 기반 가짜 파일로만 시험했다. 실제 New-VHD 파일은 M2에서 처음 잰다(블록이 한 줄로 안 이어지면 `NOT_CONTIGUOUS`로 멈춤 → 설계 7절 예비 1건).
- 메타데이터 항목 중 '모르는 필수 항목' 검사는 하지 않았다(실제 파일의 Page83·물리 섹터 항목 GUID를 시험할 수 없어서, 틀린 GUID로 실제 파일을 잘못 막지 않게). 차등 디스크는 HasParent 비트로 막는다. 영역 표의 모르는 필수 영역은 막는다.
- 방 안 실행기는 실행 시험이 없다(M3·빈 작업에서 첫 실측). `--dangerously-skip-permissions`·`--print-timeout`의 agy 1.5.30 동작, `runuser` 환경에서 agy가 PATH에 있는지 확인 필요.
- gate 낱말 목록은 우회될 수 있다. 그래서 판정 Claude가 bundle.patch 전체를 읽는다(B3). U+2028·U+2029는 지시문 INVISIBLE 목록에 없어 막지 않는다.
- 끝 줄바꿈만 다른 변경은 '바뀐 내용 없음'으로 본다(줄 목록 비교).
- 시험은 이 PC의 Python 3.15.2로 돌렸다.

지시문 해석(바꾸지 않고 적어 둠):
- 명단 머리 줄: 실제 문서는 `## 명단 (29개, 5,933줄)`이다. 줄이 `## 명단`과 같거나 `## 명단 `로 시작하면 머리로 본다(실제 명단 시험이 29행·해시 일치로 통과).
- scripts .py ASCII 규칙 때문에 `## 명단`은 `chr()` 코드 값으로, INVISIBLE 글자 목록은 코드 값 범위 표(`INVISIBLE_RANGES`)에서 정규식을 만든다(뜻은 지시문 목록과 같음).
- `private_words_from_env`의 기본 환경은 `from os import environ`으로 읽는다(검사 낱말 글자를 소스에 쓰지 않기 위해).
- 멈춤 코드 이름: VHDX 실패는 `DISK:<이유 코드>`(파일 없음 `DISK:MISSING`), 검사에 걸려 빠진 파일의 이유는 `SCAN:<규칙들>`, 파일이 없으면 `MISSING`, 권한 목록 파일을 못 읽으면 `AUTHORITY_PATHS_MISSING`, tar 이름이 ustar에 안 맞으면 `TAR_NAME`.
- dry-run은 `pack-dryrun.json`만 쓰고 `sent/` 사본은 만들지 않는다(시험 목록 'pack-dryrun.json만 생김'에 맞춤; gate는 진짜 pack 뒤에만 돈다).
- `NO_OUTPUT`도 unpack.json에 기록한다 → 같은 job_id로 다시 꺼내지 않는다(새 job_id).
- `unpack`·`run_gate`에 선택 인자 `environ`을 더했다(시험이 이 PC 사용자 이름에 흔들리지 않게). 기본값은 실제 환경.

지시문보다 더 막은 것(fail-closed, 지시문 규칙을 약하게 하지 않음):
- unpack: tar 끝 표시 뒤 데이터 자리가 0이 아니면 `REJECT:TAR`(중간에 깨진 머리를 tarfile이 '끝'으로 볼 때 잡음). tar 전체 pax 머리가 있으면 `REJECT:TYPE`.
- VHDX: 데이터 자리가 영역(BAT·메타데이터)과 겹치면 `REGION_OVERLAP`, BAT 영역이 모자라면 `BAD_BAT`, 모르는 필수 영역은 `BAD_REGION`.
- 설정: 모르는 키도 ValueError, `in_bytes`≠`out_bytes`(방 안에서 크기로 out 장치를 찾으므로).
- gate: sent 사본·out 파일의 해시가 기록과 다르면 `SENT_CHANGED`·`OUT_CHANGED`로 반려. 홀로 있는 CR도 LF로 맞춘다(줄 덮어쓰기로 판정자를 속이지 않게). report.txt도 같은 줄 끝 맞춤.
- 방 안 실행기: agy가 끝나면 `pkill -KILL -u room`으로 room 사용자 프로세스를 모두 끈 뒤 모은다(남은 프로세스가 파일을 바로가기로 바꿔치기하지 못하게), `cp -P`(바로가기 안 따라감), `find … -links 1`(하드링크 파일 제외), `timeout -k 30`.

## 연결표

새 예약 없음. 새 산출 = 기록 폴더 `workspace/outputs/gemini-room/<job_id>/`의 pack.json·unpack.json·gate.json·bundle.patch·report.txt.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| pack.json·in 디스크 | `manage-us-stock-strategy/scripts/gemini_room_pack.py:189`(`_pack`, 사람이 부를 때, 시각 없음) | 띄우기(다음 작업) — `docs/claude/gemini-room-impl-design-2026-12-14.md:49` 띄우기 행 | run_id·in 디스크 해시가 안 맞으면 방을 켜지 않음 | pack 끝 줄 `gemini-room-pack … status=`(`gemini_room_pack.py:317`) → 넣은 스레드 | 끊김(띄우기 아직 없음 · 메울 변경: groom-up · 승인 경로: Opus xhigh 교차 검토 + 관리자 방법 사장 카드 + 병합) |
| unpack.json·gate.json·bundle.patch·report.txt | `gemini_room_unpack.py:128`(`unpack`)·`gemini_room_gate.py:67`(`run_gate`), 방이 꺼진 뒤 사람이 부를 때 | 판정 Claude 스레드 — `docs/claude/gemini-workroom-xreview-2026-12-14.md:102`(B3 순서) | PASS면 개발 큐 '붙이고 시험만' 지시문, REJECT면 반려 기록 | gate 끝 줄 `gemini-room-gate … verdict=`(`gemini_room_gate.py:170-171`, unpack이 찍음 `gemini_room_unpack.py:211`) → 판정 스레드 | 끊김(판정 절차가 `docs/claude/gemini-job-rules.md:54` 검수 절에 없음 · 메울 변경: 시범 전 그 절에 작업방 판정 줄, 문서 · 승인 경로: 사전 등록 고정 카드) |
| 허용 명단 표 | `docs/claude/gemini-share-manifest-draft-2026-12-14.md:8`('## 명단' 제목)·`:12-40`(표 행)(사장 카드 16:32:49 승인) | `gemini_room_pack.py:42`(`read_manifest`, 표 해시 = 설정 `manifest_table_sha256`) | 해시가 다르면 그 파일을 넣지 않음, 표가 바뀌면 넣기 전체 멈춤 | pack.json `dropped`(`HASH_CHANGED`, `gemini_room_pack.py:215-216`)·`MANIFEST_ROWS`/`MANIFEST_CHANGED`(`gemini_room_pack.py:64-67`)·끝 줄(`gemini_room_pack.py:317-320`) → 넣은 스레드 | 연결(이 작업 뒤) |
| 설정 `gemini-room-config.json` | `manage-us-stock-strategy/assets/gemini-room-config.json:1-36` | `gemini_room_common.py:69`(`load_config`) — pack·unpack·gate의 `main`이 부름 | 한도·금지 경로·검사 정규식 | `ValueError` → 끝 줄 `status=CONFIG_INVALID`(`gemini_room_pack.py:331-334`·`gemini_room_unpack.py:203-205`·`gemini_room_gate.py:183-185`) | 연결(이 작업 뒤) |
