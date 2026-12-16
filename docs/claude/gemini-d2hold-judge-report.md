---
id: gemini-d2hold-judge-report
date: 2026-12-16
title: "gemini-d2hold 독립 Judge 보고 (읽기 전용)"
judge: "Builder와 다른 세션, 읽기만 (시험 6개 직접 실행, 이 파일 1개만 씀, 커밋 없음)"
worktree: "E:\\사업\\##금동한\\코덱스저장소\\.claude\\worktrees\\gemini-d2hold"
branch: worktree-gemini-d2hold
commit: 132b62d2bf60933ca6c35a99beafeae33091f551
base: f42823b7d0ec69c6613bfd215a7e6f785fdb640e
instructions: "docs/claude/gemini-d2hold-judge-prompt.md, docs/claude/gemini-d2hold-builder-prompt.md, docs/claude/gemini-d2hold-proposal-2026-12-16.md 3절 (본 저장소, 읽기만)"
---

# gemini-d2hold Judge 보고

이 보고는 승인이 아니다. 병합은 사장 PowerShell, 재등록은 사장 관리자 창.

## 판정 요약

확인 항목 1~11 모두 PASS. 시험 여섯 명령은 이 worktree 루트에서 지시문 글자 그대로 직접 돌려 모두 OK(Python 3.15.2). 이번 시범 창의 실제 자료(limits, jobs 02~07, 검수 장부)로 Hydrogen 멈춤이 그대로인 것도 확인했다. 새 위험은 아래 '권고' 6건이며, R1(종료 시각이 승인 뒤 14일보다 길면 반려 멈춤이 꺼짐)은 다음 켜기 카드 전에 막아야 한다.

## 확인 항목

| # | 항목 | 판정 | 근거(파일:행) |
|---|---|---|---|
| 1 | H1 시범 창 | PASS | `gemini_d2_common.py:246` `TRIAL_DAYS = 14`. `:249-258` `trial_window`는 `expires_kst`만 `parse_kst_seconds`로 읽고 `(end - 14일, end)`를 돌려준다. dict가 아니거나 못 읽으면 None, `approved_kst`·`check_limits`는 쓰지 않음. `gemini_d2_feeder.py:196` start만 쓰고 end는 안 씀(위쪽 끝 없음). `:207-208` 밀림은 창 검사 **앞**에서 셈. `:209-212` `started`가 읽히고 `started <= start`일 때만 judged·rejected(검수 반려와 72시간 UNREVIEWED)에서 뺌. 칸이 없거나 못 읽으면 셈. `:381-382` `run_once`가 `bin_dir/limits.json`을 `read_json_file`로 한 번 읽음(없음·링크·깨짐 = None = 전부 셈). 시험 ⓐ `test_gemini_d2.py:1544`, ⓑ `:1551`, ⓓ2 `:1582` 통과(아래 시험 출력). |
| 2 | H2 도구 묶음 | PASS | `gemini_d2_common.py:237` `TOOL_KINDS` 3종, `:240-242` `hold_group` = 도구 3종이면 `"tools"`, 아니면 `model_family(model)`. `MODEL_RE`(`:76`)가 내는 계열 이름은 `hydrogen`·`neon`뿐이라 `"tools"`와 겹치지 않음. `gemini_d2_feeder.py:204`(결과 쪽)·`:224`(kind 표 쪽)만 바뀜. 이유 코드와 판정 순서 HOLD_FILE → HOLD_MODEL → HOLD_KIND → BACKLOG_HOLD(`:225-232`)는 기준(f42823b feeder 214-223행)과 같음. 도구 kind가 아니면 묶음 함수가 기준과 같아서, 도구 kind 결과가 없는 입력에서는 held가 같다. 달라지는 것은 도구 결과가 Neon 계열 셈에서 빠지는 것뿐이고, 이는 H2가 바라는 결과다(ⓗ `:1642`, ⓘ `:1648`). 지금 kind 표(`assets/gemini-d2-kinds.json:6-15`)에는 도구 3종이 없어 이번 창에는 영향 없음. |
| 3 | H3 알림 작업 이름 꼴 | PASS | `gemini_d2_runner.py:58-63` 코드 상수 2개(`re.ASCII`, GUID 펼침, 파일에서 읽지 않음). `:304-305` `fullmatch`만 씀. `:332-335` `key == "tasks"` 안에서만, transient를 뺀 **뒤** 양쪽에서 뺌. run·runonce·startup은 그대로. 반례 시도(아래 별도 절, 시험 파일에는 넣지 않음) 14개 가운데 꼴 밖 이름 변화가 `None`이 되는 입력은 0개. |
| 4 | H4 projects 파일 | PASS | `register_gemini_d2_tasks.ps1:435-437` 6-setup-low(0이 아니면 throw) → `:441` `$Step = '6-projects'` → `:469` 7-expect 순서. `:445` sha 상수. `:447` `Get-Item -LiteralPath … -Force -ErrorAction SilentlyContinue`. `:448-450` 폴더이거나 ReparsePoint면 `PROJECTS_FILE_BAD`. `:451-456` 이미 있으면 쓰지 않고 해시만 비교해 `PROJECTS_FILE OK`/`PROJECTS_FILE_KEPT`. `:457-466` 없으면 `[IO.File]::Open(…, CreateNew, Write)`로 쓰고 해시가 다르면 `PROJECTS_FILE_BAD`. `$Utf8 = New-Object Text.UTF8Encoding($false)`(`:67`). 내용은 따로 다시 만들어 확인: `printf` 글자 84바이트, sha256 `66c15b284796ca599d42b844c2870fa40abd8d41be2422b30b372b198c8d135d`(대문자 상수와 같음). 이 단계에 icacls·라벨 명령 없음(diff). PLAN 줄 `:249`, 머리 주석 `:8-10`. |
| 5 | H5 주소 정규식 ASCII | PASS | `gemini_d2_common.py:86-88` 정규식 글자는 그대로이고 diff는 플래그 줄 `re.IGNORECASE | re.ASCII` 하나뿐(+주석 2줄). 패턴은 명시한 ASCII 글자 묶음만 쓰고 `\w`·`\d`·`\s`·`\b`가 없다. re.ASCII에서는 IGNORECASE가 ASCII 대소문자만 접으므로 도메인·TLD·뒤 글자 검사·꼬리 어디에도 비영문 글자가 맞는 길이 0이다. ⓟ `test_gemini_d2.py:1797`(U+212A·U+017F) 통과. 비영문 글자가 TLD 바로 뒤에 오면 이제 주소 조각이 거기서 끝나 숫자가 더 많이 남으므로, 거부 쪽(좁아짐)으로만 달라진다. |
| 6 | 범위 | PASS | `git diff f42823b --stat` = 6개 파일(아래 그대로): common·feeder·runner·register ps1·test_gemini_d2.py·Builder 보고서. `git diff --quiet f42823b -- gemini_worker.py assets/gemini-d2-kinds.json tools/dev_pipeline/authority-paths.txt docs/claude/gemini-share-manifest-draft-2026-12-14.md` = 바뀐 것 없음. limits 스키마(`LIMITS_KEYS` `common.py:99-100`, `check_limits` `:323-`)도 diff 밖. 결과 모음 스크립트 `docs/claude/scheduled-prompts/room-digest/gemini_d2_line.py`는 본 저장소의 커밋 안 된 파일이고 이 diff에 없음. 승인 명단(manifest) 표 29행(`gemini-share-manifest-draft-2026-12-14.md` 8행 '명단')에는 바뀐 다섯 파일이 없음. runner·common은 등록 때 병합 커밋에서 그대로 복사되는 AppFiles(`ps1:48-57`)이고, 해시는 그때 install.json에 적힐 뿐(`ps1:371-374`, `:409-411`) 미리 고정한 값이 아니다. 그래서 재등록이 필요하고, 제안서 2절과 같다. 바뀐 파일은 모두 authority-paths.txt 85~88·92행 보호 경로라 수동 경로가 맞다. |
| 7 | 시험·ASCII·지운 시험 | PASS | 시험 여섯 명령 모두 OK(아래 직접 출력). 바뀐 다섯 파일의 비ASCII 줄 수 0(`LC_ALL=C grep -c '[\x80-\xff]'`). 시험 파일에서 지운 줄은 `FeederBench.result`의 서명·본문 4줄뿐이고 같은 동작에 선택 인자만 더해 다시 썼다(`:768-774`). 시험 함수 수는 98 → 115(+17 = 보고서 (b)의 새 시험). 새로 더한 줄에 skip·expectedFailure 0. |
| 8 | 절대 안전 | PASS | 새로 읽는 것은 `C:\gemini-d2-bin\limits.json` 하나(`read_json_file`, 링크는 거부 `common.py:195-203`). 새로 쓰는 것은 ps1의 `home\.gemini\config\projects\default-cli-project.json` 하나. 주문·키움·계좌·정책·상태·일지·원장·비밀/토큰 경로를 여는 새 코드 0. realname 접근도 새로 생기지 않음. |
| 9 | 3절 불변식 | PASS | 불변식 1 = ⓐ(`:1544`, holds 직접 호출과 `run()` 경유 + 로그 HOLD_MODEL), 2 = ⓑ(`:1551`), 3 = ⓓ(`:1564`, 없음·깨짐·expires 못 읽음, run 경유)·ⓔ(`:1596`). 모두 통과. 실제 자료 대조와 막힌 길은 아래 '이번 창 실제 자료' 절. 남은 길은 하나다. limits를 **다른 종료 시각**으로 다시 쓰는 것(제안서 3절 2-1, 카드에서 알고 받아들인 길)이며, 지금은 HOLD 파일 5개가 막고 있다. |
| 10 | 결과 모음 거울과 같은 판정 | PASS | 거울(`gemini_d2_line.py:176-219`)은 창 없이 모델 계열(`:185`)·kind별로 SUCCESS를 모두 센다. 이번 창 자료에서 거울은 hydrogen 판정 5·반려 2 → 'hydrogen·ledger_draft 반려 30% 넘어 넣기 멈춤', neon 판정 1 → 멈춤 없음, 밀림 0. 넣기 도구(창 시작 12/16 16:19:38)도 Hydrogen 5건을 모두 세어 Hydrogen 묶음 멈춤(지금은 HOLD 파일이 먼저라 이유가 HOLD_FILE), Neon은 넣음. 멈추는 묶음이 같다. 다음 창부터 달라지는 점은 권고 R2. |
| 11 | 새 위험 | 권고 | 아래 R1~R6. 1~10을 어기는 것은 없다. |

## 시험 출력 (이 worktree 루트에서 직접 실행, 2026-12-16 21시대 KST)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 115 tests in 46.719s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"
Ran 71 tests in 4.841s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
Ran 631 tests in 753.064s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
Ran 15 tests in 32.318s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 263.712s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 0.034s
OK
```

`git diff f42823b --stat` (커밋 132b62d 기준):

```
 docs/claude/gemini-d2hold-report.md                | 101 +++++++
 .../scripts/gemini_d2_common.py                    |  32 ++-
 .../scripts/gemini_d2_feeder.py                    |  30 +-
 .../scripts/gemini_d2_runner.py                    |  17 +-
 .../scripts/register_gemini_d2_tasks.ps1           |  34 ++-
 manage-us-stock-strategy/tests/test_gemini_d2.py   | 318 ++++++++++++++++++++-
 6 files changed, 514 insertions(+), 18 deletions(-)
```

## 이번 창 실제 자료 (읽기만, 2026-12-16 21시대 KST)

- `C:\gemini-d2-bin\limits.json`(수정 시각 12/16 18:26:59): approved_kst `2026-12-16 18:26:59 KST`, expires_kst `2026-12-30 16:19:38 KST` → 창 시작 `2026-12-16 16:19:38 KST`.
- `workspace/outputs/gemini-d2/jobs/` meta: 02~06 = ledger_draft, gemini-4-hydrogen-medium, SUCCESS, started 16:40:01·16:45:01·16:50:01·16:55:01·17:00:01. 모두 창 시작 뒤라 셈. 07 = cross_check, gemini-4-neon-high, SUCCESS, started 18:35:01. v3-table·v3-ledger·v11-induce는 AGY_ERROR이고 ID 꼴도 아니라 세지 않음.
- `docs/claude/gemini-d2-review-log.jsonl`: 02·03 REJECT, 04·05·06·07 ADOPT. → hydrogen 2/5 = 40% > 30% → 멈춤 유지. neon 1건 → 멈춤 없음. 승인 시각(18:26:59)으로 창을 나눴다면 02~06이 모두 빠졌을 것이다. 이 코드는 그렇게 하지 않는다(불변식 2).
- 막힌 길: ① approved_kst는 쓰지 않음 ② started_kst가 없거나 못 읽으면 셈 ③ limits가 없거나 깨지면 전부 셈 ④ 이미 가져온 결과 meta는 저장소 사본이고 bring_back이 다시 쓰지 않음(`feeder.py:126`, dest meta가 있으면 건너뜀).
- 남은 길(알고 받아들인 것): limits를 다른 expires로 다시 쓰면 창이 옮겨 간다. 지금은 큐 `docs/claude/_gemini-d2-queue/`에 `HOLD-doc_drift`·`HOLD-ledger_draft`·`HOLD-pub_summary`·`HOLD-table_extract`·`HOLD-transcript_clean`(20:34 KST)이 있다. kind 표의 Hydrogen 5종 전부이고, HOLD_FILE이 먼저 판정되므로(`feeder.py:225-226`) 셈과 상관없이 멈춘다. 항목 9의 PASS는 이 파일들이 12/30 16:19:38까지 그대로 있고, 재등록 ④에서 종료 시각을 글자 그대로 대조하는 것에 기대고 있다.

## 반례 시도 (항목 3, 시험 파일에는 넣지 않음)

runner와 같은 정규식 글자를 `LC_ALL=C grep -xP`에 넣어 이름 14개를 대조했다(Python은 실행하지 않음).

| 이름(GUID U = `{0f1e2d3c-4b5a-6978-8796-a5b4c3d2e1f0}`) | 결과 |
|---|---|
| `ActionCenterDeferralTask-U` | 빼는 꼴 |
| `ActionCenterRefreshForExpirationTask-U` | 빼는 꼴 |
| `SoftLandingDeferralTask-{0F1E…E1F0}`(대문자 GUID) | 빼는 꼴 |
| `SoftLandingTriggerTask-<30자리>-render-U` | 빼는 꼴 |
| 소문자 `actioncenterdeferraltask-U` | 남음 → 걸림 |
| 끝에 빈칸 1개 | 남음 → 걸림 |
| 중괄호 없는 GUID | 남음 → 걸림 |
| 숫자 31자리 | 남음 → 걸림 |
| 전각 숫자 `１２` | 남음 → 걸림 |
| 폴더 경로 앞붙임 `\Microsoft\Windows\…-U` | 남음 → 걸림 |
| GUID 끝 글자 `g` | 남음 → 걸림 |
| `SoftLandingCreativeManagementTask` | 남음 → 걸림 |
| `…-render-U-render-U` 두 번 이음 | 남음 → 걸림 |
| `…Task-U` 두 개를 붙인 이름 | 남음 → 걸림 |

집합으로 따져도 같다. 두 꼴에 온전히 맞지 않고 transient_ok에도 없는 이름이 더해지거나, 빠지거나, 바뀌면 양쪽 집합의 차이에 그대로 남는다(`runner.py:333-337`). 그러면 `EXPECT_CHANGED`가 된다. 꼴에 맞는 이름이 기대한 일반 이름을 '대신'하는 경우(Creative를 지우고 Deferral-GUID를 더함)도 기대 쪽에 Creative가 남아 걸린다. 꼴 밖 변화가 `None`이 되는 입력은 찾지 못했다.

## Builder의 `python -I -c "pass"` 1회

Builder 보고서 '알림' 둘째 줄에 스스로 적었다. 지시문의 `python -c` 금지 글자에는 어긋난다. 다만 아무것도 읽거나 쓰지 않았고 커밋 산출물(diff)에도 흔적이 없다. 시험 결과는 이 Judge가 따로 다시 돌렸으므로 판정에 영향은 없다. FAIL 사유로 보지 않고 과정 기록(R6)으로만 남긴다.

## 권고

- **R1 (중요 — 다음 켜기 카드 전에)**: 창 시작이 `expires − 14일` 하나로만 정해지고 `check_limits`에는 기간 상한이 없다(`common.py:333-334`, expires > approved만 봄). 그래서 limits의 종료가 승인 뒤 14일보다 길면, 그 앞부분에 시작한 결과는 모두 '이전 창'으로 빠지고, 그 기간 동안 반려 멈춤(HOLD_MODEL·HOLD_KIND)이 꺼진다(열린 쪽). 밀림 멈춤만 남는다. 예: approved 2027-01-01, expires 2027-03-01 → 창 시작 2027-02-15 → 1/1~2/15 결과는 반려를 하나도 세지 않음. 막는 법(다음 조각, 수동 경로): `trial_window`의 시작을 `min(expires − 14일, approved)`로 하거나, `expires − approved > 14일`이면 None(전부 셈)으로 한다. min은 승인 시각이 늦어지는 다시 쓰기로는 움직이지 않고 앞당기기만 하므로 불변식 ⓑ가 유지된다. 그 전까지는 켜기 한 줄이 `expires = approved + 14일`을 글자로 만들고, 쓴 뒤 다시 읽어 대조한다.
- **R2 (다음 창부터 — 연결표 6절 2행 '끊김'과 같음)**: 결과 모음 거울 `gemini_d2_line.py`는 창도 도구 묶음도 모른다. (a) 새 켜기 뒤 이전 창의 반려를 계속 세어 'hydrogen 멈춤'으로 보이는데, 넣기 도구는 실제로 넣는다. 반대로 이전 창에 채택이 많으면 새 창의 멈춤을 거울 셈이 놓친다. 이때는 로그의 HOLD_MODEL 줄(YELLOW_LOG)로만 🟡가 된다. (b) 도구 3종을 neon 계열로 세므로(`:93`, `:185`) 도구 반려가 'neon 멈춤'으로, 도구 밀림이 neon 밀림으로 보인다. 제안서대로, 글이든 도구든 먼저 오는 켜기 카드 전에 결과 모음 예약 변경 카드로 맞춘다.
- **R3 (낮음)**: meta.json의 `started_kst`·`kind`는 실행기 쪽이 쓴 값이고, bring_back은 id 말고는 검증 없이 가져온다(`feeder.py:116-143`). 기존 `model` 칸과 신뢰 등급은 같다. 다만 이제 started_kst를 창 시작 이전으로 적으면 반려 셈에서 빠지고, kind를 도구 3종으로 적으면 묶음이 바뀐다. 셈에서 빠지는 길이 하나 늘었다. 다음 조각에서 넣기 도구 자기 기록(sent.jsonl의 보낸 시각·kind)과 대조하기를 권한다(started가 보낸 시각보다 이르거나 kind가 다르면 셈). 이번 창은 02~06이 이미 저장소 사본이고 Hydrogen을 보내지 않으므로 영향 없음.
- **R4 (낮음, 확인 필요)**: 6-projects는 관리자 권한 쓰기다. 그런데 home은 GroupSid에 하위 수정 권한을 준다(`ps1:416` `(OI)(CI)M`). `Assert-PlainDir`는 projects 폴더 하나만 그 순간에 본다. 그래서 검사와 열기 사이에 부모 폴더를 바꿔치기하는 경쟁이 가능하다. 또 Windows PowerShell 5.1의 `Get-Item -Force`가 끊긴 파일 링크를 찾아내는지는 이 세션에서 재지 않았다(확인 필요). 내용이 고정 84바이트이고 CreateNew(덮어쓰기 없음)라 피해는 '없던 자리에 이 JSON 1개 생성'으로 작다. 같은 꼴은 기존 6-home의 secret-paths.txt 쓰기(`:419`)에도 있다. 다음 등록 스크립트 고침 때 열기 직전 부모 사슬을 다시 검사하거나, 쓴 뒤 실제 경로를 다시 확인하기를 권한다.
- **R5 (참고, 이미 제안서 7절)**: 실행기는 작업 이름의 끝 이름만 본다(`runner.py:75-76` `$_.TaskName`). 그래서 Gemini 계정 주체로 이 두 꼴 이름을 단 작업은 어느 폴더에 있든 Z9가 못 본다. 'V9 등록 실측'을 도구 묶음 켜기 전 조건으로 두는 제안서 7절 그대로 유지. 시험 ⓟ는 U+212A·U+017F만 다룬다. U+0130·U+0131도 같은 re.ASCII로 막히지만, 다음 시험 보강 때 함께 넣으면 좋다.
- **R6 (과정)**: Builder가 `python -c` 금지를 1회 어겼다(무해, 스스로 보고). 다음 Builder 지시문에서도 같은 금지를 두고, 되풀이되면 과정 위반으로 다룬다.

VERDICT: PASS
