---
id: gemini-d2hold-builder-prompt
title: "gemini-d2 넣기 도구 멈춤 셈을 시범 창·도구 묶음으로 나누기 + 알림 작업 이름 꼴·projects 파일·주소 정규식 ASCII — gemini-d2hold"
date: 2026-12-16
class: "authority(안전 장치), 수동 경로(CLAUDE.md 152~155행 Manual route). 사장 착수 카드(같은 날 1회) 뒤 Builder worktree → 별도 읽기 전용 Judge → 사장 PowerShell 병합 → 사장 관리자 창 재등록. Builder는 ps1·작업 스케줄러·icacls·agy를 실행하지 않는다."
source: "docs/claude/gemini-d2hold-proposal-2026-12-16.md · gemini_d2_feeder.py holds() 189~229행 · gemini_d2_common.py WEB_URL_RE 84~86행·model_family 228행·REJECT_MIN 114행 · gemini_d2_runner.py compare_expect 296~324행 · register_gemini_d2_tasks.ps1 6-home 410~414행·6-setup-low 432~434행 · 사전 등록 docs/claude/gemini-d2-prereg-2026-12-15.md 2절·57·141·149행·12-1"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · Windows 작업·계정·ACL 변경 없음 · gemini_worker.py·kind 표·limits 스키마 수정 없음"
---

## 기준

- worktree `gemini-d2hold`, 브랜치 `worktree-gemini-d2hold`, 기준 = 본 저장소 codex/master-recovery-expansion `f42823b7d0ec69c6613bfd215a7e6f785fdb640e`. 이 지시문은 본 저장소 경로에서 읽기만 한다(커밋 전일 수 있음).
- 소스는 ASCII만(주석 영어). 이 목록 밖은 고치지 않는다.

## 고칠 것

### H1 시범 창 안 결과만 반려 셈 (F8) — `gemini_d2_feeder.py` holds()
- `gemini_d2_common.py`에 상수 `TRIAL_DAYS = 14`(주석: prereg section 2, 14 days from switch-on)와 함수 `trial_window(limits_obj)`를 둔다: 입력은 bin `limits.json`을 `read_json_file`로 읽은 dict(또는 None). `expires_kst`가 `parse_kst_seconds`로 읽히면 `(expires - TRIAL_DAYS 일, expires)`, 아니면 `None`. `approved_kst`는 **쓰지 않는다**(같은 종료 시각의 다시 쓰기로 창이 바뀌면 안 됨). `check_limits`는 부르지 않는다(만료된 limits로도 창은 계산).
- feeder: `run_once`가 `fd.bin_dir / dc.LIMITS_NAME`을 한 번 읽어 창을 구해 `holds(..., window=...)`로 넘긴다(인자 기본값 `None` = 지금과 같음). 읽기 실패·없음 = `None`.
- `holds()`: 창이 있으면 결과의 `started_kst`(파싱)가 창 시작 **이하**(`started <= start`)인 결과만 `judged`·`rejected`(검수 반려와 72시간 `UNREVIEWED` 둘 다)에서 뺀다. 위쪽 끝은 없다(종료 뒤 시작한 결과도 셈). `started_kst`가 없거나 못 읽으면 **센다**(닫힌 쪽). 창이 `None`이면 지금처럼 전부 센다. `trial_window`는 `(start, end)`를 돌려주되 판정에는 start만 쓴다.
- 밀림(`BACKLOG_HOLD`, 검수 없는 SUCCESS 3건)은 창과 무관하게 지금처럼 전부 센다.

### H2 도구 묶음과 모델 계열 나누기 (F17)
- `gemini_d2_common.py`: `TOOL_KINDS = ("public_calc", "code_draft", "web_scout")`(주석: prereg 12-1, judged as one tool bundle, prereg 141 and 149)와 `hold_group(kind, model)` = kind가 `TOOL_KINDS`면 `"tools"`, 아니면 `model_family(model)`.
- `holds()`: 결과 쪽 셈(judged·rejected·backlog)과 kind 표 쪽 판정에서 `model_family` 대신 `hold_group`을 쓴다. 이유 코드 이름은 그대로(`HOLD_MODEL`·`HOLD_KIND`·`BACKLOG_HOLD`·`HOLD_FILE`) — 결과 모음 스크립트가 이 이름을 읽는다. 판정 순서(HOLD_FILE → 묶음 → kind → 밀림)도 그대로.
- kind 표(`gemini-d2-kinds.json`)는 고치지 않는다. 시험은 도우미 KINDS에 도구 kind 한 줄(neon-high, KIND_KEYS 칸 그대로)을 더한 사본을 `holds()`에 직접 넘긴다.
- docstring(holds 190~192행, 모듈 머리 8행)을 사실대로 고친다.

### H3 Windows 알림 작업 이름 꼴 (Z9) — `gemini_d2_runner.py` compare_expect
- 모듈 상수(ASCII, `re.ASCII`, `fullmatch`만):
  - `NOISE_TASK_RES = (re.compile(r"(?:ActionCenter|SoftLanding)(?:Deferral|RefreshForExpiration)Task-\{G\}"), re.compile(r"(?:ActionCenter|SoftLanding)TriggerTask-[0-9]{1,30}-render-\{G\}"))`, 여기서 G = `[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}`(글자 그대로 펼쳐 쓴다).
- `tasks`를 비교할 때만, transient를 뺀 뒤 이 꼴에 **온전히** 맞는 이름을 want·have 양쪽에서 뺀다. `run`·`runonce`·`startup`은 그대로. `SoftLandingCreativeManagementTask`, OneDrive 작업 3개, `InvestmentV2-*`는 꼴에 안 맞아 지금처럼 비교된다.
- 꼴은 코드 상수뿐 — expect.json·limits·다른 파일에서 읽지 않는다. register ps1의 expect.json 쓰기는 바꾸지 않는다.
- docstring(297~299행)에 한 줄.

### H4 projects 파일 미리 만들기 — `register_gemini_d2_tasks.ps1`
- `6-setup-low` 단계 **뒤**(runner --setup-low가 0으로 끝난 다음), 새 단계 `$Step = '6-projects'`:
  - `Assert-PlainDir (Join-Path $HomeRoot 'home\.gemini\config\projects')`
  - 있는지 검사는 `Get-Item -LiteralPath <파일> -Force -ErrorAction SilentlyContinue`로 한다(`Test-Path`는 끊긴 링크를 '없음'으로 봄). ReparsePoint 속성이거나 폴더면 `Stop-Install 'PROJECTS_FILE_BAD'`.
  - 파일 `default-cli-project.json`이 없으면 `[IO.File]::Open(<파일>, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)`로 열어(링크를 따라 쓰는 길 없음) 다음 84바이트를 BOM 없이, 줄바꿈 LF, 끝 줄바꿈 없이 쓴다: `{` LF `  "id": "default-cli-project",` LF `  "name": "CLI Project",` LF `  "projectResources": {}` LF `}`. 쓴 뒤 SHA256이 `66C15B284796CA599D42B844C2870FA40ABD8D41BE2422B30B372B198C8D135D`가 아니면 `Stop-Install 'PROJECTS_FILE_BAD'`.
  - 있으면 덮어쓰지 않는다. 해시가 같으면 `Write-Output 'PROJECTS_FILE OK'`, 다르면 `Write-Output 'PROJECTS_FILE_KEPT'`(멈추지 않음).
  - icacls·라벨 명령은 더하지 않는다(상속 그대로 — 12/16 14:55 관리자가 손으로 만든 것과 같은 자리).
- 머리 주석의 단계 목록(8행 부근)에 6-projects를 더한다. PLAN 출력 줄이 있으면 한 줄 더한다.

### H5 주소 정규식 ASCII — `gemini_d2_common.py` 84~86행
- `re.IGNORECASE` → `re.IGNORECASE | re.ASCII`. 정규식 글자는 그대로. 주석에 이유 한 줄(non-ASCII letters such as U+212A must not count as A-Z).

### H6 시험 (`tests/test_gemini_d2.py`, 기존 도우미 그대로 — F9FeederTests 789행, F5LatchAndRestTests 427행(시험 함수 461행), F2RecheckTests 236행, F11RegisterTextTests 967행)
H1:
- 도우미: `FeederBench.result`(768~772행)는 `started_kst`를 안 쓴다 — 선택 인자 `started`(기본 = 칸 안 씀)를 더해도 된다. 기존 F9 시험은 '시작 시각 없음 = 셈'이라 그대로 통과해야 한다.
- ⓐ 불변식: bin limits(expires `2026-12-30 16:19:38 KST`, approved `2026-12-16 18:26:59 KST`) + Hydrogen(`ledger_draft`) SUCCESS 5건(started 12/16 16:40:01·16:45:01·16:50:01·16:55:01·17:00:01), 검수 반려 2(앞 두 건)·반영 3 → Hydrogen kind 전부 `HOLD_MODEL`, `cross_check` 안 멈춤. `holds()` 직접 호출 1번 + `self.f.run()` 경유 1번(큐 Hydrogen 꾸러미 1건 → in 폴더 없음 + 로그 `HOLD_MODEL`).
- ⓑ 같은 자료에 approved만 `2026-12-29 00:00:00 KST`로 바꿈 → 결과 같음(승인 시각은 창이 아님).
- ⓒ 같은 결과 5건이 **이전 창**(started가 새 expires − 14일 이전)이고 새 limits(expires 2027-01-13 …) → Hydrogen 안 멈춤.
- ⓓ limits 없음 / JSON 깨짐 / expires 못 읽음 → ⓒ 자료에서도 `HOLD_MODEL`(지금처럼 전부 셈). `self.f.run()` 경유 1번 포함.
- ⓓ2 경계: started = 창 시작 정각(expires − 14일)은 창 밖(안 셈), 1초 뒤는 셈. 종료 시각 뒤 시작한 결과는 셈.
- ⓔ started_kst 없는 결과는 창 밖 자료여도 셈.
- ⓕ 72시간 지난 미검수 5건: 이전 창이면 이유가 `HOLD_MODEL`이 아니라 `BACKLOG_HOLD`(밀림은 창과 무관), 창 안이면 `HOLD_MODEL`.
- ⓖ 밀림: 이전 창 미검수 SUCCESS 3건 → 여전히 `BACKLOG_HOLD`.
H2:
- ⓗ 도구 kind(예: `web_scout`, neon-high) 결과 5건 중 반려 2 → `web_scout` 멈춤(`HOLD_MODEL` 이름 그대로), Neon 글 kind(`cross_check`·`counter`·`diff_review`) 안 멈춤.
- ⓘ 반대로 Neon 글 kind 반려 2/5 → `cross_check` 등 멈춤, `web_scout` 안 멈춤.
- ⓙ 도구 미검수 3건 → 도구 묶음만 `BACKLOG_HOLD`.
- ⓚ `hold_group`: 도구 3종 → "tools", 나머지 → model_family 그대로.
H3:
- ⓛ 실제 목록(12/16 18:17 expect.json tasks 11개, 아래 그대로)을 want로, 같은 꼴 6개의 GUID·숫자만 바꾸고 같은 꼴 2개를 더 넣은 목록을 have로 → `None`. 실제 목록: `ActionCenterDeferralTask-{8166b52a-bacc-4cc9-8629-e67d2243dcee}`, `ActionCenterRefreshForExpirationTask-{34462cbb-5332-464d-a8dc-a4192e098826}`, `ActionCenterTriggerTask-128000000001627409-render-{d2ee4326-5983-4ee2-bdf3-17f5fd9a0536}`, `InvestmentV2-GeminiD2Runner`, `OneDrive Reporting Task-S-1-5-21-0-0-0-1003`, `OneDrive Standalone Update Task-S-1-5-21-0-0-0-1003`, `OneDrive Startup Task-S-1-5-21-0-0-0-1003`, `SoftLandingCreativeManagementTask`, `SoftLandingDeferralTask-{2e95c1a1-01e9-4a2e-9eb4-47ee2ac986b9}`, `SoftLandingRefreshForExpirationTask-{c3a2912e-ed52-4cf8-b47e-2d0c47b56e7a}`, `SoftLandingTriggerTask-128000000001615609-render-{931a9deb-d94a-4b96-a6d5-0d79f90cc65e}` (OneDrive SID 숫자는 시험용으로 0을 넣음).
- ⓜ 그대로 걸림: `SoftLandingCreativeManagementTask` 추가·삭제, `ActionCenterDeferralTask-{not-a-guid}`, `ActionCenterDeferralTask-{GUID}x`, `XActionCenterDeferralTask-{GUID}`, `ActionCenterTriggerTask--render-{GUID}`, `EvilTask-{GUID}`, 같은 꼴 이름이 `run` 쪽에 생김 → `EXPECT_CHANGED`.
- ⓝ 기존 transient 시험(461행) 그대로 통과.
H4:
- ⓞ ps1 글 시험(F11·D2Fix 꼴): `6-projects`가 `6-setup-low` 뒤에 있음, 84바이트 내용이 위 글자와 같음(시험에서 Python으로 같은 바이트를 만들어 sha256 = 위 값), `PROJECTS_FILE_KEPT`·`PROJECTS_FILE_BAD` 글자 있음, 이 단계에 `icacls`·`Set-Content`·`WriteAllBytes` 없음(`FileMode]::CreateNew` 사용), `Get-Item`·`ReparsePoint` 글자 있음.
H5:
- ⓟ 켈빈 기호 U+212A를 쓴 `https://a.\u212aom/12345678901`(시험 소스에는 이 escape 그대로) 공개 파일 → `P3_NARROW` 그대로 거부. U+017F를 쓴 `https://a.co\u017f/10490169180` 같음(토큰이 `https://a.co`까지만 맞아 숫자가 남음). 기존 d2url 시험(ⓐ~ⓙ) 모두 그대로 통과.
- 기존 단언은 지우지 않는다(바꿔야 하면 반대 뜻으로 다시 쓰고 보고 (e)에 적음).

## 하지 않는 것
- `gemini_worker.py`, `check_limits`·LIMITS_KEYS, kind 표, 검수 장부 형식, 결과 모음 스크립트, authority-paths.txt 수정.
- ps1·스케줄러·icacls·agy 실행, `python -c`, 시험 지우기·skip.

## 시험 (worktree 루트에서 글자 그대로, 모두 OK)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
```

## 보고 (worktree `docs/claude/gemini-d2hold-report.md`)
(a) H1~H5 고친 자리(파일:행) (b) 새 시험 이름과 ⓐ~ⓟ 대응 (c) 시험 여섯 명령 결과 줄(직접 실행 출력 그대로, '예상'·'미실행' 문장 금지) (d) `git diff f42823b --stat` 출력 그대로 (e) 바꾼 기존 단언(없으면 '없음'). 해시 값은 H4 상수 외에 적지 않는다. 커밋 1개(ASCII, 200자 이내, `fix(gemini-d2): feeder counts rejects per trial window and tool bundle; runner ignores Windows notification task ids; projects file at install; URL regex ASCII (gemini-d2hold)` 꼴).

## Judge 확인 항목
1. H1: 창 시작 = expires_kst − 14일만으로 정함(approved_kst 안 씀, 위쪽 끝 없음). 창 시작 이하·시작 시각 있음만 뺌, 없음·못 읽음·limits 없음은 셈. 밀림은 창과 무관. 불변식 ⓐ·ⓑ·경계 ⓓ2 통과.
2. H2: 도구 3종만 "tools", 그 밖 kind의 판정은 기준 코드와 같음(같은 입력 → 같은 held). 이유 코드 이름·판정 순서 그대로.
3. H3: 꼴이 코드 상수뿐, `fullmatch`·`re.ASCII`, `tasks`에만. 반례를 직접 만들어 본다: 이 꼴에 안 맞는 작업 이름 변화가 `None`이 되는 입력이 하나라도 있으면 FAIL(시험 파일에 더하지 말고 보고서에만).
4. H4: 84바이트·sha256 일치, 덮어쓰기 없음, setup-low 뒤, icacls·라벨 명령 없음.
5. H5: 정규식 글자 그대로 + ASCII. 비영문 글자가 도메인·꼬리 글자로 맞는 길 0.
6. 범위: `git diff f42823b --stat`이 gemini_d2_common.py·gemini_d2_feeder.py·gemini_d2_runner.py·register_gemini_d2_tasks.ps1·test_gemini_d2.py·보고서 밖 0. gemini_worker.py·kinds·limits 스키마·authority-paths·결과 모음 스크립트 변경 0. 바뀐 파일이 승인 명단(manifest) 해시 고정 대상인지 확인.
7. 시험 여섯 명령 직접 실행 OK. 소스 ASCII. 지운 시험·skip 0.
8. 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀·토큰 파일 경로를 여는 새 코드 0. 새 위험은 '권고'로.

## 재검토 기록
- 조언 기록: docs/claude/gemini-d2hold-proposal-2026-12-16.md 8절.
