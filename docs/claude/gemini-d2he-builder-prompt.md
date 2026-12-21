---
id: gemini-d2he-builder-prompt
title: "gemini-d2 모델 이름 규칙이 헬륨 이름(gemini-helium-<노력>)을 따로 된 계열로 받게 하기, 1단계 — gemini-d2he"
date: 2026-12-21
class: "authority(권한 경로 85·92행), 수동 경로(CLAUDE.md 152~155행 Manual route). 사장 카드 2026-12-21 15:49:25 KST '병합 직전까지 준비' 뒤 Builder worktree → 별도 읽기 전용 Judge. 병합은 2027-01-04 14:27:39 KST 뒤 따로 카드(이 지시문 범위 밖)."
source: "docs/claude/gemini-d2he-proposal-2026-12-21.md · gemini_d2_common.py MODEL_RE 76행·model_family 230~232행·hold_group 240~242행·load_kinds 300행 · gemini_d2_feeder.py holds() 189~233행 · tests/test_gemini_d2.py FeederBench 724행·D2HoldWindowTests 1512행·D2HoldToolBundleTests 1624행 · 사전 등록 3판 초안 docs/claude/gemini-d2-prereg3-draft-2026-12-21.md 6절"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · Windows 작업·계정·ACL 변경 없음 · kind 표·runner·feeder·gemini_worker.py·llm_pilot_common.py·등록 ps1·결과 모음 스크립트 수정 없음"
---

## 기준

- worktree `gemini-d2he`, 브랜치 `worktree-gemini-d2he`, 기준 = 본 저장소 codex/master-recovery-expansion `b98e6bc7ef5df743677ff5fb4cd21c0a75fdde4e`. 이 지시문은 본 저장소 경로에서 읽기만 한다(커밋 전일 수 있음).
- 소스는 ASCII만(주석 영어). 이 목록 밖은 고치지 않는다.
- 이 작업은 병합하지 않는다. 커밋 1개로 끝낸다.

## 고칠 것

### H1 이름 규칙 — `manage-us-stock-strategy/scripts/gemini_d2_common.py` 76행
- 다음 글자 그대로 바꾼다:
  `MODEL_RE = re.compile(r"^gemini-(?:4-(?P<old>hydrogen|neon)|(?P<new>helium))-(?P<effort>low|medium|high|xhigh)$", re.ASCII)`
- 바로 위 주석 한 줄(영어): helium names have no "4-" (Antigravity CLI example gemini-helium-xhigh); the exact name is measured on the dedicated account before the kind table uses it (prereg 3 draft section 5).
- 줄이 길면 `re.compile(` 뒤에서 줄을 바꿔도 된다(정규식 문자열과 플래그 글자만 같으면 됨).
- `MODEL_RE`는 지금처럼 `fullmatch`로만 쓴다. `match`·`search`로 바꾸지 않는다.

### H2 계열 — 같은 파일 230~232행 `model_family`
- 맞으면 `match.group("old") or match.group("new")`, 안 맞으면 `None`. 돌려주는 값은 `"hydrogen"`·`"neon"`·`"helium"` 셋뿐.
- `hold_group`·`TOOL_KINDS`·`load_kinds`·feeder `holds()`는 고치지 않는다(이름 규칙만 바뀌면 그대로 따라온다). `holds()` docstring의 'model family' 뜻도 그대로라 고치지 않는다.
- `MODEL_RE`의 `group(1)`·`group(2)`를 쓰는 곳이 저장소 `manage-us-stock-strategy/` 아래에 더 있는지 `grep -rn "MODEL_RE" manage-us-stock-strategy`로 찾아 보고서 (a)에 적는다(이 세션 확인: common 76·231·300행뿐). 멈춤은 `scripts/` 아래 common 밖 줄이 있거나 번호 묶음(`group(1)`·`group(2)`)을 쓰는 줄이 있을 때만이다. 그때는 고치지 말고 보고서에 적고 멈춘다. 이번에 더한 시험 줄과 `__pycache__` 이진 줄은 정상으로 적는다.

### H3 시험 — `manage-us-stock-strategy/tests/test_gemini_d2.py` 끝(`F12SourceTests` 앞)에 새 클래스
- 고정 표(모듈 상수, kind 표 파일은 그대로):
  `HELIUM_TABLE = dict(KINDS)` 다음 줄 `HELIUM_TABLE["ledger_draft"] = dict(KINDS["ledger_draft"], model="gemini-helium-medium")`. 주석: step 2 changes the real kind table after prereg 3 is fixed; this copy tests the rule only.
- 결과·검수 도우미는 기존 `FeederBench`(724행) `result(..., model=..., started=...)`·`review`·`reviews`를 그대로 쓴다. 헬륨 결과는 `model="gemini-helium-medium"`을 꼭 준다(기본값은 실제 kind 표 값이라 hydrogen이 들어감). `holds()` 부르는 꼴은 `D2HoldToolBundleTests.held`(1639행)를 따르고 kind 표 인자에 `HELIUM_TABLE`을 넘긴다.
- ⓐ 이름 받기: `gemini-helium-` + low·medium·high·xhigh 4개 → `dc.model_family` = `"helium"`. 옛 이름 8개(`gemini-4-hydrogen-`·`gemini-4-neon-` × 4) → 각각 `"hydrogen"`·`"neon"`(사전 글자로 적어 둔 기대값과 같음).
- ⓑ 이름 거부(`dc.model_family` = `None`, 그리고 문자열 입력은 `dc.MODEL_RE.fullmatch` = `None`도 — `None` 입력은 `fullmatch`가 TypeError라 `model_family`만 단언): `None`, `""`, `gemini-4-helium-medium`, `gemini-helium-4-medium`, `gemini-helium`, `gemini-helium-`, `gemini-helium-max`, `gemini-helium-medium-preview`, `Gemini-helium-medium`, `GEMINI-HELIUM-MEDIUM`, `gemini-hydrogen-medium`, `gemini-neon-high`, `gemini-4-carbon-medium`, `gemini-helium-medium\n`, `" gemini-helium-medium"`, `gemini-hel\u0131um-medium`(점 없는 i), `gemini-helium-med\u0131um`, `gemini-hel\u0130um-medium`, `gemini-helium-\uff4dedium`(전각 m). 시험 소스에는 escape 글자 그대로 쓴다(ASCII 소스).
- ⓒ kind 표 읽기: 임시 폴더에 실제 `gemini-d2-kinds.json` 바이트를 읽어 `ledger_draft`의 `model`만 바꾼 사본을 써서 `dc.load_kinds` →
  `gemini-helium-medium` = 통과(그 줄 `model` 값 그대로), `gemini-4-helium-medium`·`gemini-helium-max`·`Gemini-helium-medium` = `ValueError("KINDS_MODEL")`.
- ⓓ 묶음 나눔(`holds()`에 `window` 인자를 주지 않음 — 1~3·5·6, `HELIUM_TABLE`). 여섯 경우는 각각 따로 된 시험 함수로 쓰고, 기대 dict는 kind 이름을 글자로 적는다(`HYDROGEN_KINDS`(1508행, `ledger_draft` 포함 5종)·`NEON_TEXT_KINDS`(3종)를 다시 쓰지 않음). 각 경우 `held` dict **전체**를 `assertEqual`로 단언한다:
  1. 헬륨 `ledger_draft` 결과 5건(검수 반려 2·반영 3) → `{"ledger_draft": "HOLD_MODEL"}`만. Hydrogen 3종(`pub_summary`·`table_extract`·`transcript_clean`)·`doc_drift`·Neon 종류 안 멈춤.
  2. Hydrogen `pub_summary` 결과 5건(meta 모델 `gemini-4-hydrogen-medium`, 반려 2) → `pub_summary`·`table_extract`·`transcript_clean`·`doc_drift` = `HOLD_MODEL`, `ledger_draft` 없음, Neon 없음.
  3. 2판 시절 `ledger_draft` 결과 5건(meta 모델 `gemini-4-hydrogen-medium`, 반려 2) → Hydrogen 4종 `HOLD_MODEL`, `ledger_draft` = `HOLD_KIND`(kind 셈은 모델과 무관 — 지금 동작을 적어 둠).
  4. 3과 같은 결과를 이전 창에 두고(started = 창 시작 이전), 검수 줄을 `self.f.reviews(rows)`로 파일에 쓰고, `self.d.limits(expires="2027-01-18 14:27:39 KST")`(창 시작 2027-01-04 14:27:39)를 부른 뒤 `D2HoldWindowTests.held`(1528행) 꼴로 창을 넘김 → `{}`.
  5. 헬륨 검수 없는 SUCCESS 3건 → `{"ledger_draft": "BACKLOG_HOLD"}`만.
  6. Neon `cross_check` 결과 5건(반려 2) → Neon 글 종류(`counter`·`prompt_lint`·`prereg_hole`·`cross_check`·`diff_review`) `HOLD_MODEL`, `ledger_draft` 없음.
- ⓔ `dc.hold_group`: (`ledger_draft`, `gemini-helium-medium`) → `"helium"`, (`ledger_draft`, `gemini-4-hydrogen-medium`) → `"hydrogen"`, 도구 3종 + 헬륨 이름 → `"tools"`.
- ⓕ 실행기 인자: `HELIUM_TABLE["ledger_draft"]`로 runner `child_argv`(532행)를 직접 부르면 `--model` 다음 값이 `gemini-helium-medium`. cfg는 기존 시험이 쓰는 것(예: `self.d.rt.cfg`, 이름이 다르면 기존 runner 시험을 따름)을 쓴다(못 쓰면 보고서 (b)에 이유를 적고 이 항목만 뺀다).
- 기존 시험·단언은 지우거나 바꾸지 않는다(kind 표가 그대로라 210~219행 기대값도 그대로 통과해야 한다). 바꿔야 하면 멈추고 보고서 (e)에 이유를 적는다.

## 하지 않는 것
- `manage-us-stock-strategy/assets/gemini-d2-kinds.json`(2단계 몫), runner·feeder·`gemini_worker.py`·`llm_pilot_common.py`·`register_gemini_d2_tasks.ps1`·`docs/claude/scheduled-prompts/` 아래 파일·`tools/dev_pipeline/authority-paths.txt` 수정.
- ps1·스케줄러·icacls·agy 실행, `python -c`, 시험 지우기·skip, 병합·push.

## 시험 (worktree 루트에서 글자 그대로, 모두 OK)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
```

## 보고 (worktree `docs/claude/gemini-d2he-report.md`)
(a) H1·H2 고친 자리(파일:행)와 `grep -rn "MODEL_RE" manage-us-stock-strategy` 출력 그대로 (b) 새 시험 이름과 ⓐ~ⓕ 대응 (c) 시험 여섯 명령 결과 줄(직접 실행 출력 그대로, '예상'·'미실행' 문장 금지) (d) `git diff b98e6bc --stat` 출력 그대로 (e) 바꾼 기존 단언(없으면 '없음'). 커밋 1개(ASCII, 200자 이내, `feat(gemini-d2): model name rule accepts gemini-helium-<effort> as its own family; kind table unchanged (gemini-d2he step 1)` 꼴).

## Judge 확인 항목
1. H1: `MODEL_RE`의 정규식 문자열과 플래그가 지시문과 같음(줄바꿈 위치는 보지 않음), `re.ASCII`, 쓰는 곳이 모두 `fullmatch`(scripts·tests grep).
2. 불변식 1·2: 옛 이름 8개의 통과·계열이 기준과 같음. `MODEL_RE`의 번호 묶음(`group(1)` 등)을 쓰는 다른 코드 0. kind 표 변경 0이므로 지금 표의 `holds()` 결과가 기준과 같음.
3. 불변식 4: 꼴 밖 이름이 통과하는 입력을 직접 찾아본다(대소문자, 유니코드 닮은 글자, 줄바꿈·공백, 덧붙은 낱말, `4-helium`). 하나라도 통과하면 FAIL(시험 파일에 더하지 말고 보고서에만).
4. 불변식 3: 시험 ⓓ 1~6이 `held` 전체를 단언하고, 헬륨·Hydrogen·Neon 묶음이 서로 멈추지 않음을 보임.
5. 범위: `git diff b98e6bc --stat`이 `gemini_d2_common.py`·`test_gemini_d2.py`·보고서 밖 0. kind 표·runner·feeder·worker·ps1·결과 모음 스크립트·authority-paths 변경 0. 바뀐 파일이 승인 명단(manifest, `docs/claude/gemini-share-manifest-draft-2026-12-14.md`) 해시 고정 대상인지 확인.
6. 시험 여섯 명령 직접 실행 OK. 소스 ASCII. 지운 시험·skip·바뀐 기존 단언 0.
7. 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀·토큰 파일 경로를 여는 새 코드 0.
8. 새 위험은 '권고'로: 결과 모음 거울(`gemini_d2_line.py` 23·93~95행)이 헬륨을 `?`로 셈, 헬륨 init 도구 목록(`INIT_TOOLS_CHANGED`), 실측 이름 차이, 같은 파일을 고치는 도구 조각과의 병합 순서.

## 재검토 기록
- 조언 기록: docs/claude/gemini-d2he-proposal-2026-12-21.md 8절.
