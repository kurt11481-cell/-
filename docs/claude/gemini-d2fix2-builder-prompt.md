---
id: gemini-d2fix2-builder-prompt
title: "gemini-d2 기대 목록(expect.json) 고침 — 시작 폴더 이름을 글자로, 쓴 뒤 자가 확인, 실행기 비교 방어 — gemini-d2fix2"
date: 2026-12-16
class: "authority(권한 일), 수동 경로(CLAUDE.md 152~155행 Manual route). 사장 착수 카드(같은 날 1회) 뒤 Builder worktree → 별도 읽기 전용 Judge → 사장 PowerShell 병합 → 사장 관리자 창 재등록. Builder는 ps1·작업 스케줄러·icacls·LSA·agy를 실행하지 않는다(시험은 가짜·정적 검사만)."
source: "2026-12-16 09:49 KST 전용 계정 창 --preflight 'expect=EXPECT_MISSING' · C:\\gemini-d2-bin\\expect.json 3,949,101바이트(2026-12-15 23:02:27), startup 칸이 문자열이 아니라 PSPath·PSParentPath 등 붙은 객체로 직렬화됨 · register_gemini_d2_tasks.ps1 442~446행 · gemini_d2_runner.py compare_expect 292~307행 · gemini_d2_common.py read_json_file 186~194행(JOB_FILE_MAX_BYTES 65536)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · Windows 작업·계정·ACL·LSA 변경 없음(스크립트만 고치고 실행하지 않음) · gemini_worker.py 수정 없음"
---

## 원인

```
register_gemini_d2_tasks.ps1 7단계
  Get-ChildItem -LiteralPath $startupDir -Force -Name   ← 이름 글자에 PSPath 등 숨은 속성이 붙어 나옴(Windows PowerShell 5.1)
  ↓ ConvertTo-Json -Depth 6
  startup = [ {"value":"desktop.ini","PSPath":...,"PSProvider":{...깊게...}} ]  → 파일 3.9MB
  ↓
실행기 read_json_file: 65,536바이트 넘음 → None → compare_expect → EXPECT_MISSING (쉼, 보냄 0)
```

## 기준

- worktree `gemini-d2fix2`, 브랜치 `worktree-gemini-d2fix2`, 기준 = 본 저장소 codex/master-recovery-expansion `b0aa64f242d11aaff7350bca8258ed81550e8eb9`(gemini-d2fix 병합). 이 지시문은 본 저장소 경로에서 읽기만 한다(커밋 전일 수 있음).

## 고칠 것 (이 목록 밖은 고치지 않는다)

### G1 등록 스크립트 — 이름을 순수 글자로
- `register_gemini_d2_tasks.ps1` 7단계의 startup 목록을 `@(Get-ChildItem -LiteralPath $startupDir -Force | ForEach-Object { [string]$_.Name } | Sort-Object)`처럼 **순수 [string]**으로 만든다. `Get-AccountTasks`·`Get-ValueNames`도 같은 위험이 있으면(이름이 ETS 속성 붙은 글자로 나올 수 있으면) 각 원소를 `[string]`으로 바꿔 돌려준다(뜻·순서 불변). `$TransientOk`도 글자 배열인지 확인. 핵심은 startup의 `-Name`을 없애고 객체에서 `$_.Name`을 꺼내는 것이다. `Get-AccountTasks`(`$_.TaskName`, CIM 속성값)·`Get-ValueNames`(레지스트리 `.Property`, string[])는 공급자 속성이 붙지 않고 446~447행 `@()`로 다시 감싸므로 바꾸지 않아도 된다 — 바꾸지 않았으면 보고 (e)에 이 근거를 적는다.
- 다른 단계·출력 줄은 바꾸지 않는다.

### G2 등록 스크립트 — 쓴 뒤 자가 확인
- expect.json을 쓴 직후 이 순서로 확인하고, 하나라도 아니면 `Stop-Install 'EXPECT_BAD'`(8-enable 전이라 실행기 작업은 '사용 안 함'으로 남음):
  ⓐ 크기를 `(Get-Item -LiteralPath $path).Length`(바이트)로 **먼저** 보고 65,536 넘으면 파싱 없이 멈춤(5.1 `ConvertFrom-Json`은 약 2MB 넘는 글에서 예외 — 그러면 `REGISTER_FAILED`로 잘못 나옴).
  ⓑ 읽기는 `[IO.File]::ReadAllText($path, $Utf8)`(`Get-Content` 금지 — BOM 없는 파일을 ANSI로 읽음), 파싱은 try로 감싸 예외도 `EXPECT_BAD`.
  ⓒ `schema`가 `gemini-d2-expect-1`.
  ⓓ `tasks`·`run`·`runonce`·`startup`·`transient_ok` 다섯 칸을 각각 `$o.<칸> -is [array]`로 **속성에 직접** 묻는다(`@()`로 감싸거나 파이프로 넘기면 글자 하나·null도 배열로 보여 통과하므로 금지). 원소는 `foreach`로 `-is [string]`.
  통과하면 `expect.json bytes=<크기> tasks=<수> run=<수> runonce=<수> startup=<수>` 한 줄(수는 다시 읽은 객체의 `.Count`).
- 크기 상한 65536은 실행기 `JOB_FILE_MAX_BYTES`와 같은 값이라는 주석(영어 ASCII — ps1은 ASCII만, 시험 tests 910·921행이 ASCII로 읽음).

### G3 실행기 — 비교 방어
- `compare_expect`(runner 292~307): 기대 칸의 원소 중 문자열이 아닌 것이 있으면 `EXPECT_MISSING`(쉼, 걸쇠 아님 — 지금 꼴 그대로), 관측 칸에 문자열이 아닌 원소가 있으면 `EXPECT_UNKNOWN`. 지금은 dict 원소가 오면 `set()`에서 TypeError로 RUNNER_EXCEPTION이 날 수 있다.
- `transient_ok`도 같다: 297행 `set()` **앞에서** list이고 원소가 모두 str인지 보고, 아니면(문자열 하나·dict 원소·null 아닌 다른 꼴) `EXPECT_MISSING`. 키가 없거나 null이면 지금처럼 빈 목록. (문자열 하나가 오면 지금은 글자 집합이 되어 이름을 못 빼고 EXPECT_CHANGED 걸쇠가 됨.)
- 판정 순서·이름·걸쇠 규칙(EXPECT_CHANGED만 걸쇠)은 바꾸지 않는다.

### G4 시험
- `tests/test_gemini_d2.py`: ⓐ 기대 칸에 dict 원소 → EXPECT_MISSING(예외 아님) ⓑ 관측 칸에 dict 원소 → EXPECT_UNKNOWN ⓒ 65,536바이트 넘는 expect.json → EXPECT_MISSING(지금 동작 고정).
- ⓓ transient_ok가 문자열 하나 / dict 원소 → EXPECT_MISSING(예외·걸쇠 아님).
- ps1 정적 검사(기존 글자 검사 꼴, tests 900~940행 부근): 7단계에 `-Name`을 쓴 `Get-ChildItem`이 없고 `[string]` 변환이 있음, `EXPECT_BAD` 멈춤 문구와 65536 상한이 있음, 크기 확인이 ConvertFrom-Json보다 앞, `Get-Content`로 expect.json을 읽지 않음.
- 기존 단언은 지우지 않는다(바꿔야 하면 반대 뜻으로 다시 씀).

## 하지 않는 것

- 기대 목록의 뜻(무엇을 담나)·transient_ok 목록·관측 쪽 TASK_QUERY·gates 순서 변경. R2(관리자와 전용 계정이 같은 작업 목록을 보나)는 재등록 뒤 `--preflight`로 실측 — 코드 아님.
- ps1·스케줄러·icacls·LSA·agy·whoami 실제 실행, `python -c`, 시험 지우기·skip.

## 시험 (worktree 루트에서 글자 그대로, 모두 OK)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
```

## 보고 (worktree `docs/claude/gemini-d2fix2-report.md`)

(a) G1~G4 고친 자리(파일:행) (b) 새 시험 이름 (c) 시험 네 명령 결과 줄(직접 실행 출력 그대로) (d) 재등록 때 새로 나오는 출력 줄 (e) Get-AccountTasks·Get-ValueNames를 바꿨으면 그 이유, 안 바꿨으면 안전한 이유. 커밋 1개(ASCII, 200자 이내, `fix(gemini-d2): expect.json plain string names, self-check and runner type guard (gemini-d2fix2)` 꼴).

## Judge 확인 항목

1. G1: 7단계 목록 원소가 모두 순수 [string](ETS 속성이 JSON에 실릴 길 0). 다른 단계 변경 0.
2. G2: 쓴 직후 크기·schema·다섯 칸 배열·원소 글자 확인, 실패면 8-enable 전 `EXPECT_BAD` 멈춤.
3. G3: 비문자 원소에서 예외 대신 EXPECT_MISSING/UNKNOWN, transient_ok 방어가 set() 앞, 걸쇠 규칙·순서 변경 0.
4. G4: 새 시험 존재·통과, 지운 시험·skip 0.
5. 범위: `git diff b0aa64f --stat`이 등록 ps1·실행기·시험·보고서 밖 0. gemini_worker.py·kinds·limits·authority-paths 변경 0.
6. 시험 네 명령 직접 실행 OK.
7. 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀·토큰 파일 경로를 여는 새 코드 0.

## 재검토 기록

- 조언 기록: docs/claude/gemini-d2fix2-proposal-2026-12-16.md 4절.
