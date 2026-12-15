---
id: gemini-d2box4-builder-prompt
title: "gemini-d2box4 Builder (수동 경로) — 상자 생성 실패(오류 203) 고침과 S4U 실패 사유 출력"
date: 2026-12-15
class: "authority(권한 일), 수동 경로(CLAUDE.md 152~155행). 사장 승인 카드 뒤 Builder → 별도 읽기 전용 Judge → 사장 PowerShell 병합"
source: "docs/claude/gemini-d2box4-proposal-2026-12-15.md · docs/claude/gemini-d2box3-builder-prompt.md · 2026-12-15 20:18 KST Donghan2 자가 시험 출력"
authority: "키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · 작업 스케줄러·LSA·icacls 실행 없음 · gemini_worker.py 수정 없음"
---

## 목표 (한 줄)

Donghan2 자가 시험에서 상자가 만들어지지 않았다(`stage=create`, `win32_error=203` = ERROR_ENVVAR_NOT_FOUND). 가장 유력한 원인은 상자에 넘기는 환경 블록에 Windows가 AppContainer 시작에 쓰는 값(TEMP·TMP·LOCALAPPDATA 등)이 없는 것이다(확인 필요 — 이 Builder가 실제 호출로 확인한다). 이것을 고치고, S4U 등록 실패 때 사유 글자를 찍게 한다.

```
고치기 전 실측(사장 계정, cmd echo) → 203 재현?
  │ 예
  ▼
boxed_env에 시작용 값 더함 → 고친 뒤 실측 → OK + 출력 'ok'
  │
  ▼
사용자 스크립트: S4U 실패 사유 글자 · 시작 예외도 Interactive로 · 관리자 판 1단계에서 옛 인자 파일 지움
  │
  ▼
시험·보고(연결표)
```

## 0. 시작

1. `git -C <본 저장소> rev-parse codex/master-recovery-expansion`이 `fd53151182d7bd42e5b08f19e12c4800c2acba83`인지 확인(다르면 멈추고 보고). 새 worktree(브랜치 `worktree-gemini-d2box4`, 기준 그 값), `git rev-parse HEAD` 확인.
2. 이 지시문·수정안은 커밋 전이다. 본 저장소 `docs/claude/`에서 **읽기만** 한다.
3. 기준선(글자 그대로, worktree에서): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box*"` 와 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract*"` — 각 끝 3줄.

## 1. 바꿀 파일 (이 밖은 손대지 않는다)

| 파일 | 하는 일 |
|---|---|
| `manage-us-stock-strategy/scripts/gemini_d2_box.py` | 2절 |
| `manage-us-stock-strategy/scripts/gemini_d2_boxtest_user.ps1` | 3절 |
| `manage-us-stock-strategy/scripts/register_gemini_d2_boxtest.ps1` | 4절(한 곳) |
| `manage-us-stock-strategy/tests/test_gemini_d2_box.py` | 5절 |
| `docs/claude/gemini-d2box4-report.md` | 새 보고(6절) |

## 2. 상자 모듈 고침

1. **실측(고치기 전, 이 지시문이 허용하는 유일한 실제 호출)**: 사장 계정 일반 창에서 worktree의 모듈로 `run_boxed([r"C:\Windows\System32\cmd.exe", "/c", "echo", "ok"], <새 빈 폴더>, {}, None, job_id="d2box4-probe")`을 한 번 부른다(새 빈 폴더는 `%TEMP%` 아래, `check_box_dir`가 받는 조건으로 만들고 끝나면 지운다). 결과의 `status`·`stage`·`win32_error`를 보고서에 그대로 적는다. 다른 명령·다른 대상은 부르지 않는다.
2. `boxed_env`: 지금 필수 2개(SystemRoot·SYSTEMDRIVE)는 그대로 두고, **시작용 키** `TEMP`·`TMP`·`LOCALAPPDATA`·`APPDATA`·`USERPROFILE`·`ComSpec`·`PATHEXT`·`windir`를 주어진 env에 없을 때 부모 환경에서 복사한다(부모에도 없으면 건너뜀, 오류 아님). 그 밖의 부모 키는 복사하지 않는다(PATH 포함). 상수 이름은 `LAUNCH_ENV_KEYS`.
3. 실측(고친 뒤): 1번과 같은 호출을 다시 한 번. `status`가 OK이고 출력에 `ok`가 있으면 원인 확인. 여전히 203이면 **고치지 말고 멈추고**, 어느 Windows 호출이 실패했는지 좁혀 보고한다(`create_boxed` 안 `InitializeProcThreadAttributeList`·`UpdateProcThreadAttribute`·`CreateProcessW` 중 어디서 `_note()`가 불렸는지 — 임시 출력은 보고 뒤 지움).
4. AppContainer 프로필을 실측이 만들었으면 `run_boxed`의 정리 동작대로 지워졌는지 확인해 보고서에 적는다.
5. 상자 성질(능력 0·자식 프로세스 제한·핸들 목록 2개·Job·재개 전 사실 확인)은 바꾸지 않는다.

## 3. 사용자 스크립트 고침

1. S4U 등록 실패 줄을 `S4U_REGISTER_FAILED hr=0x<8자리> msg=<예외 메시지 한 줄, 줄바꿈은 공백>`으로. CimException이면 `NativeErrorCode`·`StatusCode`가 있으면 `native=<값>`도 덧붙인다.
2. S4U 작업 **시작**(`Start-ScheduledTask`)이 예외를 내도 `S4U_START_FAILED hr=… msg=…`를 찍고 작업을 지운 뒤 Interactive로 넘어간다(지금은 FAILED로 끝남).
3. `S4U_NO_RESULT` 줄에 `LastTaskResult`를 16진수(`0x<8자리>`)로도 찍는다.
4. 나머지(계정 확인·인자 검사·결과 7줄·계정 경계 규칙·finally)는 그대로.

## 4. 관리자 스크립트 고침 (한 곳)

1단계 끝(관리자 확인 뒤)에서 `C:\gemini-d2-bin\boxtest-args.json`이 있으면 지운다(중간에 멈춘 실행이 옛 인자 파일을 남기지 않게). 그 밖은 그대로.

## 5. 시험 (가짜만 — 2절 1·3번 실측은 시험 파일에 넣지 않는다)

번호 36~42를 이름에 넣어 더한다.
36. `boxed_env({}, parent)`가 parent에 있는 시작용 키 8개를 담고, parent의 `PATH`·임의 키(`SECRET_X`)는 담지 않음.
37. parent에 시작용 키가 없으면 오류 없이 빠짐, SystemRoot가 없으면 지금처럼 ValueError.
38. 주어진 env 값이 parent보다 우선(대소문자 무시).
39. `env_block` 결과가 정렬·NUL 끝 규칙 그대로(기존 시험과 겹치면 기대값만).
40. 사용자 판: `S4U_REGISTER_FAILED`·`msg=`·`S4U_START_FAILED` 글자, 시작 실패 뒤 Interactive로 감.
41. 관리자 판: 옛 인자 파일 지우기가 `6b`보다 앞.
42. 두 ps1 ASCII·사장 계정 이름 글자 없음 그대로.
- 돌리는 명령: 0절 3번 두 줄(글자 그대로).

## 6. 보고 `docs/claude/gemini-d2box4-report.md`

(a) 기준 커밋·브랜치 (b) `git diff --ignore-cr-at-eol --stat`과 새 파일 목록 (c) 0절 3번 기준선과 끝난 뒤 같은 두 명령의 끝 3줄 — 직접 돌린 출력 (d) 2절 1·3번 실측 결과(그대로) (e) 두 ps1 `Parser::ParseFile` 오류 수 (f) 시험 36~42 대응표 (g) 하지 않은 것 (h) `## 연결표`(맨 끝, 파일:행): 자료 = 모듈 `LAUNCH_ENV_KEYS` 줄과 사용자 판 실패 줄, 읽는 점검 = 사용자 판 결과 줄, 바뀌는 행동 = `docs/claude/gemini-d2box4-proposal-2026-12-15.md:<'## 3.' 줄>`(본 저장소에서 줄 번호를 읽음), 끊김 알림 = 두 창 출력 → 실행 스레드가 사장실 보고. 해시 값은 쓰지 않는다.

## 7. 지켜야 할 것

커밋·푸시·병합·dev-run·dev-merge·dev-queue·예약·설정 변경 없음. 2절 1·3번 실측 외에 상자·ps1·LSA·작업 스케줄러·icacls·관리자 명령 실행 없음. agy 실행 없음. 주문·키움 도구 없음. 토큰 파일을 열지 않는다. 바꾸는 파일은 1절 다섯 개뿐. 막히면 고치지 말고 멈추고 보고.
