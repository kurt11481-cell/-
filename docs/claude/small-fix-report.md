# small-fix 보고 — 같은 30분봉 페이지 건너뛰기 · PC 밖 백업 목록 · 줄 끝 시험

지시문: docs/claude/small-fix-builder-prompt.md. 세 가지 모두 넣었고 대상 시험 4개가 통과했다. 권한 표지 줄 변경 없음.

## 1. 바뀐 곳

### ① 종가 기록 — manage-us-stock-strategy/scripts/regular_session_close_history.py
- 242~243행: 앞에서 본 것과 바이트가 같은 페이지는 오류 대신 `continue`로 건너뛴다. 폴더 이름 검사와 `parse_page`는 그 앞에 그대로 있다.
- 19~20행: docstring의 build 설명에 같은 바이트의 페이지는 한 번만 센다는 영어 한 줄.
- `PAGE_ROWS_CONFLICT` 검사와 결과 필드는 그대로다.

### ② PC 밖 백업 — manage-us-stock-strategy/scripts/offsite_backup.ps1
- 28~43행: `$outputFolders`에 6개를 더함. 새 변수 `$outputExcludedPrefixes`·`$outputLeftOut`·`$docsExcludedPrefixes`와 30일 기준 `$unlistedMaxAgeDays`. 주석을 새 목록에 맞게 고침. 2~3행 머리말에도 커밋 안 된 문서를 적음.
- 196행 `Test-ExcludedPrefix`: 접두사 검사(대소문자 무시). 세 목록이 같이 쓴다.
- 205행 `Add-ListedFiles`: 원래 stock-strategy-system 반복문을 뺀 공용 함수. 249행(stock-strategy-system)과 258행(docs/claude)에서 부른다.
- 251~259행: docs/claude의 새 문서·고친 문서를 받는다. 폴더가 없으면 `missing`에 적고, git 종료 코드가 0이 아니면 `throw`. stock-strategy-system 폴더가 없어도 실행되는 자리다.
- 268행: `workspace/outputs` 반복 안에서 제외 접두사를 계획에 넣기 전에 거른다.
- 223행 `Add-UnlistedFolders`: 두 목록 어디에도 없고 최근 30일 안에 바뀐 폴더의 이름만 `unlisted`에 적고, 있으면 notes에 개수를 더한다. 필드는 280행, 배열 변환은 410행. 상태 규칙은 그대로다.
- 지시문에 없던 작은 차이 1건: 숨김 파일 안내 글이 두 곳에서 나올 수 있어 끝에 어느 목록인지 괄호로 붙였다. 예: `hidden files left out: 2 (docs/claude)`.

### ③ 줄 끝 시험 — manage-us-stock-strategy/tests/test_llm_pilot_pdfcmp.py
- 731~735행: 두 파일 각각 줄 끝이 모두 LF이거나 모두 CRLF이고 짝 없는 CR이 없음을 단언한다. 고치기 전에는 이 시험이 731행에서 실패했다(직접 돌려 확인).

### 바꾼 기존 단언
- test_regular_session_close_history.py의 T8 세 줄, test_offsite_backup_static.py의 `OUTPUT_FOLDERS`, test_llm_pilot_pdfcmp.py의 두 줄. 이 밖에는 없다.

## 2. 새 시험

| 항목 | 함수 |
|---|---|
| (a) | `test_identical_page_is_counted_once` |
| (b) | `test_update_continues_after_an_identical_page` |
| (c) | `test_conflicting_page_after_identical_pages_is_still_rejected` |
| (d) | `test_exclusion_lists_are_exact` |
| (e) | `test_uncommitted_docs_are_listed_without_ignored_files` |
| (f) | `test_prefix_and_secret_checks_run_before_a_file_is_planned` |
| (g) | `test_unlisted_folders_are_named_only` |
| (h) | `test_left_out_folders_are_not_copied` |
| (i) | `test_functions_accept_empty_lists_and_write_no_output` |

(a)~(c)는 test_regular_session_close_history.py, (d)~(i)는 test_offsite_backup_static.py에 있다. (i)는 `Mandatory`가 없는지와 새 함수 두 개의 `.Add(`가 모두 `[void]`인지를 글로 본다. 빈 목록으로 실제 불러 본 시험은 아니다.

## 3. 시험과 git 출력

test_regular_session_close_history.py
```
Ran 24 tests in 0.827s

OK
```
test_regular_session_close_overnight.py
```
Ran 6 tests in 0.098s

OK
```
test_offsite_backup_static.py
```
Ran 22 tests in 0.018s

OK
```
test_llm_pilot_pdfcmp.py
```
Ran 43 tests in 1.535s

OK
```

`git diff --stat` (새 파일인 이 보고서는 나오지 않는다)
```
 .../scripts/offsite_backup.ps1                     | 91 +++++++++++++++++-----
 .../scripts/regular_session_close_history.py       |  5 +-
 .../tests/test_llm_pilot_pdfcmp.py                 |  7 +-
 .../tests/test_offsite_backup_static.py            | 82 ++++++++++++++++++-
 .../tests/test_regular_session_close_history.py    | 39 +++++++++-
 5 files changed, 196 insertions(+), 28 deletions(-)
```
고친 5개 파일은 작업 폴더에서 모두 CRLF 그대로다(`git ls-files --eol -m`에서 전부 `w/crlf`).

## 4. 남는 한계
- PowerShell은 글로만 검사했다. 실행 없이 문법만 분석하는 명령과 docs/claude 목록 git 명령을 직접 돌려 보려 했으나 이 세션의 권한에서 막혔다. 실제 실행 확인은 병합 뒤 첫 23:50 실행에서 한다.
- `unlisted`는 폴더 바로 아래가 바뀔 때만 시각이 움직이므로, 깊은 곳만 바뀐 옛 폴더는 안 잡힌다.
- `unlisted`는 `missing`처럼 복사 계획을 만들 때만 채워진다(-DryRun 포함). -SkipCopy이거나 OneDrive 폴더가 없으면 빈 목록이고, 그때는 복사 상태가 SKIPPED·FAIL이다.
- 비밀 검사는 파일 이름·경로만 보므로 문서 본문에 적힌 비밀은 걸러지지 않는다.
- `unlisted`를 읽는 점검은 아직 없다. 지시문 연결표대로 병합 뒤 docs/claude/dev-dashboard-protocol.md와 docs/claude/new-pc-recovery-procedure.md를 고쳐 메운다.
