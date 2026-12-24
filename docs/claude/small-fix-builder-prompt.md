# small-fix — 일반 고침 3건: 같은 30분봉 페이지 건너뛰기 · PC 밖 백업 목록 · 줄 끝 시험

근거: docs/claude/code-review-2026-12-24.md 1절 4-8·4-17, 4절 순서 4 'small-fix'(일반, 개발 큐 1건). 부딪히는 결정: 없음(PC 밖 백업의 목적지는 이미 정해진 사장 결정 "dual-ai-1020: Q2 a" 그대로).

```dev-run
{"task_id": "small-fix", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 90, "builder_timeout_min": 60, "allowed_paths": ["manage-us-stock-strategy/scripts/regular_session_close_history.py", "manage-us-stock-strategy/scripts/offsite_backup.ps1", "manage-us-stock-strategy/tests/test_regular_session_close_history.py", "manage-us-stock-strategy/tests/test_offsite_backup_static.py", "manage-us-stock-strategy/tests/test_llm_pilot_pdfcmp.py", "docs/claude/small-fix-report.md"], "target_tests": ["test_regular_session_close_history.py", "test_regular_session_close_overnight.py", "test_offsite_backup_static.py", "test_llm_pilot_pdfcmp.py"], "commit_message": "fix(small-fix): skip identical bar pages, back up newer record folders and uncommitted docs, accept CRLF checkouts in one test"}
```

## 목표 (한 줄)
같은 내용의 30분봉 페이지가 두 번 저장돼도 종가 기록 만들기가 멈추지 않게 하고, PC 밖 백업에 10/20 뒤 생긴 기록 폴더와 커밋 안 된 문서를 넣고, Windows 체크아웃에서 늘 실패하는 줄 끝 단언을 고친다.

## 바꿀 내용 ① 같은 페이지 건너뛰기 — scripts/regular_session_close_history.py
- 지금: `build_history`(226행~)가 앞에서 본 sha256과 같은 페이지를 만나면 `PAGE_DUPLICATE`로 멈춘다(241~242행). 휴장 등으로 다음 수집이 앞날과 한 글자도 다르지 않은 응답을 받으면 그 종목의 종가 기록이 멈춘다.
- 바꿀 것: 그 자리에서 멈추지 않고 그 페이지를 건너뛴다(`continue`). 파일 이름순으로 첫 페이지만 `pages`에 남는다. 폴더 이름 검사와 `parse_page`는 지금처럼 건너뛰기 전에 한다.
- 결과 스키마·필드·다른 오류는 그대로다. 파일 맨 위 docstring의 build 설명에 '같은 바이트의 페이지는 한 번만 센다'는 뜻의 영어 한 줄을 넣는다.
- 가격이 하나라도 다르면 sha256이 다르므로 `PAGE_ROWS_CONFLICT` 검사는 지금처럼 막는다. 이 검사는 건드리지 않는다.

## 바꿀 내용 ② PC 밖 백업 — scripts/offsite_backup.ps1
1. `$outputFolders`(29~30행) 끝에 이 순서로 더한다: `"secretary", "pre-open", "ic-core-values", "llm", "gemini", "next-sandisk-weekly"`. 앞의 10개와 순서는 그대로.
2. 새 변수 `$outputExcludedPrefixes = @("workspace/outputs/gemini/logs/", "workspace/outputs/gemini/probe/", "workspace/outputs/gemini/r1-trial/", "workspace/outputs/llm/runner/")`. logs와 llm/runner는 10분마다 도는 작업이 23:50에도 로그와 하루 기록(.tmp로 쓴 뒤 바꿔치기)을 쓰므로 뺀다(잠긴 파일이 1개라도 있으면 상태가 WARN이 되고, 그 작업의 바꿔치기를 막을 수도 있다). probe와 r1-trial은 이 PC 설정을 잰 점검 결과라 새 PC에서 되살릴 값이 아니어서 뺀다. `foreach ($folder in $outputFolders)` 반복 안에서 `$relative`를 만든 뒤 `/`로 바꾼 값이 이 접두사로 시작하면(대소문자 무시) 건너뛴다. `Test-SecretPath -RelativePath $relative` 검사는 그대로 둔다.
3. 커밋 안 된 문서: `-c core.quotePath=false ls-files --others --modified --exclude-standard docs/claude` 한 번으로 새 문서와 고친 문서를 받는다. `--exclude-standard`이므로 .gitignore가 막는 폴더(예: _gemini-d2-queue)는 들어가지 않는다 — 무시 파일을 따로 받는 명령(`--ignored`)은 docs/claude에 쓰지 않는다. 접두사 `$docsExcludedPrefixes = @("docs/claude/.obsidian/", "docs/claude/_to_delete/")`는 뺀다.
4. 3의 파일은 stock-strategy-system 파일과 똑같은 규칙(접두사 제외 → `Test-SecretPath -RelativePath $normalized` → 없는 파일 건너뜀 → 숨김 파일 건너뜀)을 거친다. 같은 반복문을 두 번 쓰지 말고 지금 반복문을 함수 하나로 빼서 두 곳에서 부른다. 이 함수는 파이프라인으로 아무 값도 내보내지 않는다(ArrayList.Add는 `[void]`). 새 함수의 매개 변수에 `[Parameter(Mandatory)]`를 쓰지 않는다 — 첫 호출 때 `$plan`은 빈 ArrayList라 Mandatory면 오류가 나고 백업이 통째로 안 만들어진다. 빈 계획·빈 경로 목록으로 불려도 오류 없이 끝나야 한다. git 종료 코드가 0이 아니면 지금 stock-strategy-system과 같은 방식으로 `throw`한다(글은 "uncommitted file list of docs/claude not read"). stock-strategy-system 폴더가 없어도 docs/claude는 처리한다. docs/claude 폴더가 없으면 `$Copy.missing`에 "docs/claude"를 넣는다.
5. 목록에 없는 폴더 알리기: 새 변수 `$outputLeftOut = @("official-event-intake", "activation", "dev-runs", "backup", "docs-commit", "gemini-d2", "room-shadow")`(검토하고 일부러 뺀 폴더). `workspace\outputs` 바로 아래 폴더 가운데 `$outputFolders`에도 `$outputLeftOut`에도 없고 폴더 자체의 `LastWriteTimeUtc`가 최근 30일 안인 것의 **이름만** `$copy`의 새 필드 `unlisted`(목록, `missing` 옆)에 적는다. `workspace\outputs`가 없으면 빈 목록이다. 30일 기준은 여름에 끝난 옛 폴더가 날마다 뜨지 않게 하려는 것이다.
   - 자동으로 백업에 넣지 않는다. 상태(OK·WARN) 규칙도 바꾸지 않는다.
   - 하나라도 있으면 notes에 `output folders not listed: <개수>`를 더한다. `$copy.missing.ToArray()`가 있는 곳(358행 근처)에서 `unlisted`도 같은 방식으로 배열로 바꾼다. -DryRun에서도 채워진다.
6. 27~28행 주석을 새 목록에 맞게 고친다: 일부러 뺀 폴더, 제외한 하위 폴더, private inputs 폴더를 넣지 않는 이유(계좌 자료일 수 있음)를 영어로. `private inputs`라는 말은 지금처럼 띄어 쓴다. notes의 "excluded: ..." 글은 그대로 둔다.
- push 단계, 비밀 이름 규칙, 압축·검증·보관 30개·결과 파일 쓰기·`exit 0`은 건드리지 않는다.

## 바꿀 내용 ③ 줄 끝 시험 — tests/test_llm_pilot_pdfcmp.py
- `test_script_source_contract`의 두 줄(731~732행 근처)
  `self.assertNotIn(b"\r\n", SCRIPT.read_bytes())`, `self.assertNotIn(b"\r\n", Path(__file__).read_bytes())`
  은 저장소 저장본이 LF인데도 Windows 체크아웃이 CRLF로 바꿔 늘 실패한다.
- 두 파일 각각 '줄 끝이 모두 LF이거나 모두 CRLF이고, 짝 없는 CR이 없다'를 단언하게 바꾼다: `data.count(b"\r\n")`이 0 또는 `data.count(b"\n")`과 같고, `data.replace(b"\r\n", b"\n")`에 `b"\r"`이 없다. 왜 이렇게 보는지 주석 한 줄. 이 시험의 다른 단언과 scripts/llm_pilot_pdfcmp.py는 그대로다.

## 바꿔도 되는 기존 단언 (이것뿐)
- tests/test_regular_session_close_history.py `test_malformed_pages_are_rejected` 끝의 T8 세 줄(`PAGE_DUPLICATE`, 201~203행) → 지우고 아래 새 시험으로 옮긴다. 이 이름을 단언하는 다른 곳은 없다(git grep 확인).
- tests/test_offsite_backup_static.py: `OUTPUT_FOLDERS`(35~36행)에 새 6개를 같은 순서로 더함.
- tests/test_llm_pilot_pdfcmp.py: 위 ③의 두 줄.
- 그 밖의 단언은 지우거나 약하게 하지 않는다. 특히 test_offsite_backup_static.py의 다음은 그대로 통과해야 한다: 금지 글자(증권사 이름·주문 이름·`--all`·`--delete` 등), git 동사 집합, 코드 줄의 git 호출 1곳, `foreach ($folder in $outputFolders)`부터 `function Invoke-CopyStage`까지의 순서, `Get-ChildItem`에 `-Force` 없음, `Remove-Item` 1번, `$Copy.skipped_secret_files++` 2번 이상, `Test-SecretPath -RelativePath $normalized`와 `$relative`, 상태 규칙 글, `exit 0`.

## 새 시험
- 종가 기록: (a) 같은 내용의 페이지 2장(p1·p2)으로 만든 기록이 p1 1장만으로 만든 기록과 완전히 같다(`pages`는 p1 하나, `history_errors`에 `pages_dir`를 줘도 빈 목록). (b) `--update` 흐름: p1로 만들고 → 같은 내용의 p2를 더해 `--update`가 0을 돌려주고 종가가 그대로 → 새 거래일이 든 p3를 더해 `--update`가 0이고 새 종가가 붙는다. (c) 종가가 다른 페이지가 섞이면 같은 페이지 2장이 앞에 있어도 `PAGE_ROWS_CONFLICT`.
- 백업(글만 읽는 시험, PowerShell을 돌리지 않는다): (d) 새 변수 3개(`$outputExcludedPrefixes`·`$docsExcludedPrefixes`·`$outputLeftOut`)의 값 전체 비교. `$outputLeftOut`과 `$outputFolders`가 겹치지 않음. (e) docs/claude의 ls-files 명령이 위 글자 그대로 1번 있고, docs/claude에 `--ignored`를 쓰는 명령이 없음. (f) 로그 접두사 검사가 `$outputFolders` 반복 안에서 `$plan`에 넣기 전에 있음. 공용 함수 안에서 비밀 검사가 `$Plan.Add` 앞에 있음. (g) `unlisted`가 `$copy` 필드에 있고 배열로 바뀌며, 상태 규칙의 `if` 글에는 들어가지 않음. (h) `gemini-d2`·`private_inputs`가 `$outputFolders`에 없음. (i) 새 함수 선언에 `Mandatory`가 없음.

## 시험 돌리는 법
`python -m unittest discover -s manage-us-stock-strategy/tests -p "<패턴>"` 글자 그대로, 패턴은 target_tests 4개. 전체 시험은 돌리지 않는다(파이프라인이 한다). PowerShell 스크립트를 실행하지 않는다.

## 지켜야 할 것
- 바꾸는 파일은 allowed_paths 6개뿐. 파일 지우기·옮기기 없음. 시험 함수를 지우지 않는다.
- 두 스크립트는 ASCII만. 이미 있는 파일은 작업 폴더의 줄 끝(CRLF일 수 있음)을 그대로 두고 섞지 않는다. 새 보고는 LF.
- 백업 스크립트에 새 git 동사·네트워크·파일 지우기·자격 증명 읽기를 넣지 않는다. 파일 내용은 읽지 않고 이름과 속성만 본다.
- 함수 매개 변수와 대소문자만 다른 변수에 값을 넣지 않는다(PowerShell은 같은 변수로 본다. 기존 시험 `case_only_parameter_assignments`가 잡는다).
- 권한 표지 글자·주문 이름이 든 줄은 더하지도 지우지도 고치지도 않는다. 보고에도 그 글자를 쓰지 않고 '권한 표지 줄 변경 없음'으로 쓴다. 해시 값은 적지 않는다.
- 대상 시험 결과와 `git diff --stat`은 직접 돌린 출력 그대로 붙인다. '예상'·'미실행' 문장 금지.
- 위 '바꿔도 되는 단언' 밖의 단언이 깨지면 고치지 말고 BLOCKED.md로 이유를 적고 멈춘다.

## 보고 docs/claude/small-fix-report.md
1. 셋 각각 바뀐 곳 파일:줄과 한 줄 설명.
2. 새 시험 (a)~(i)의 함수 이름.
3. 대상 시험 4개의 'Ran … / OK' 줄과 `git diff --stat` 출력.
4. 남는 한계: PowerShell은 글로만 검사했고 실제 실행 확인은 병합 뒤 첫 23:50 실행에서 한다. `unlisted`는 폴더 바로 아래가 바뀔 때만 시각이 움직이므로 깊은 곳만 바뀐 옛 폴더는 안 잡힌다. 비밀 검사는 파일 이름·경로만 보므로 문서 본문에 적힌 비밀은 걸러지지 않는다.

## 연결표
| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 종가 기록(같은 페이지 건너뜀) | 자동 코어 06:15(manage-us-stock-strategy/scripts/register_auto_core_task.ps1:10·25) → manage-us-stock-strategy/scripts/auto_core.py:327~346 | 노출 검토가 같은 함수로 다시 만들어 비교(manage-us-stock-strategy/scripts/run_portfolio_exposure_review.py:302) | 같은 페이지 때문에 종목 수집이 실패하지 않음 — 가격이 다르면 여전히 멈춤 | 수집 실패는 지금처럼 코어 결과의 실패로 드러남(manage-us-stock-strategy/scripts/auto_core.py:327~346) | 연결 |
| 넓어진 백업 zip | Windows 작업 23:50(manage-us-stock-strategy/scripts/register_offsite_backup_task.ps1:8~10) | PC 상태 점검 backup_recent(manage-us-stock-strategy/scripts/host_status.ps1:261~309) | 디스크 고장 때 기록과 커밋 안 된 문서를 되살림(docs/claude/new-pc-recovery-procedure.md:38) | 상태가 OK가 아니거나 26시간을 넘으면 아침 알림 ⑮(docs/claude/scheduled-prompts/auto-core-alert.txt:50) | 연결 |
| copy.unlisted(목록에 없는 새 폴더 이름) | manage-us-stock-strategy/scripts/offsite_backup.ps1:228~233의 `$copy` 필드(바뀐 뒤 줄은 diff 기준), 23:50(manage-us-stock-strategy/scripts/register_offsite_backup_task.ps1:8~10) | 끊김(메울 변경: docs/claude/dev-dashboard-protocol.md 6절 11번 '주 1회 되돌아보기'의 읽는 곳에 이 필드를 더함 · 승인 경로: 문서 변경이라 따로 승인 없음, 병합 뒤 이 일을 맡은 스레드가 함) | 새 폴더를 넣을지 뺄지 정해 목록 2개 중 하나에 적음 | 끊김(③과 같은 변경 · 같은 경로) | 끊김 — 병합 뒤 메움(그때 docs/claude/new-pc-recovery-procedure.md 25~26행의 폴더·제외 목록도 고침) |

## Judge 확인 항목
1. 바뀐 파일이 allowed_paths 6개뿐이고, 바뀐 기존 단언이 '바꿔도 되는 기존 단언' 목록 안이다.
2. 같은 바이트의 페이지만 건너뛰고, 값이 다른 페이지는 여전히 `PAGE_ROWS_CONFLICT`로 멈춘다. (a)~(c)가 이를 단언한다. 결과 필드는 늘지 않았다.
3. 백업에 더해진 폴더가 정확히 6개이고 `gemini-d2`·private inputs·`official-event-intake`·`activation`·`dev-runs`는 들어가지 않는다. 제외 접두사 4개가 지시문 값 그대로다.
4. 커밋 안 된 문서도 비밀 이름 규칙과 숨김 규칙을 거치고, .gitignore가 막는 파일은 들어가지 않는다.
5. 목록에 없는 폴더는 이름만 적히고 자동으로 복사되지 않으며, 상태 규칙은 그대로다.
6. push 단계·압축 검증·보관·`exit 0`이 그대로다. 새 PowerShell 코드에 문법 오류, 함수 밖으로 새는 출력, `Mandatory` 매개 변수, 빈 목록에서 죽는 곳이 없는지 줄을 읽어 확인한다.
7. 줄 끝 시험이 LF·CRLF 체크아웃 모두 통과하고 섞인 줄 끝은 실패한다.
8. 보고의 시험·git 출력이 실제 출력이고 '예상'·'미실행' 문장이 없다.
9. 연결표 ②③⑤의 원문 행 대조.

## 검토 기록
[등급 A — 바깥으로 나가는 파일이 늘어남] 조언(Opus high) 7건 — 결론 바뀜 2 · 정정 5 · 미반영 0. Neon 반론 없음(백업·보안에 닿는 일).
