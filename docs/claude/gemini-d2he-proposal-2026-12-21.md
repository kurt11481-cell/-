# 수정안 gemini-d2he-1221 — 헬륨 모델 이름을 받는 이름 규칙 고침, 1단계 (수동 경로)

- 부딪히는 결정(active-decisions 'gemini-d2'·'helium' 검색 2026-12-21 16시대 KST): `gemini-helium-1221`(264행), `gemini-d2-prereg2-1221`(2판 고정 — 창 2 안 feeder·common·kind 표 병합 금지, `docs/claude/gemini-d2-prereg-2026-12-21.md`), `gemini-d2-auto-1215`(254행). 이 수정안은 **창 2(2026-12-21 14:27:39 ~ 2027-01-04 14:27:39 KST) 안에서 병합하지 않는다.** 만들기·검사만 한다.
- 근거: 사전 등록 3판 초안 `docs/claude/gemini-d2-prereg3-draft-2026-12-21.md` 6절, 분석 `docs/claude/gemini-model-effort-2026-12-21.md` 6-1절. 막힌 자리: `gemini_d2_common.py` 76행 `MODEL_RE`가 `gemini-4-(hydrogen|neon)-…`만 받음 → 헬륨 이름(공식 CLI 예시 `gemini-helium-xhigh`, '4-' 없음)은 kind 표 읽기(300행 `KINDS_MODEL`)에서 거부되고, 231행 `model_family`는 계열을 못 뽑는다.
- 사장 결정(4절): 2026-12-21 15:49:25 KST 카드 '병합 직전까지 준비' = 이 수정안의 Builder·Judge 착수. 병합·재등록·켜기는 이 카드에 들지 않는다(1/4 뒤 따로 카드).
- 일 등급 A(권한 경로 `tools/dev_pipeline/authority-paths.txt` 85행 common·92행 시험). 기준 `b98e6bc7ef5df743677ff5fb4cd21c0a75fdde4e`(codex/master-recovery-expansion). 이 문서는 승인이 아니다.

## 1. 두 단계로 나눔

| 단계 | 언제 | 고칠 것 | 왜 따로 |
|---|---|---|---|
| **1단계(이 수정안)** | 지금 Builder·Judge, 병합은 1/4 14:27:39 뒤 | 이름 규칙(`MODEL_RE`·`model_family`) + 시험 | 지금 kind 표 10줄에는 아무 영향이 없다(3절 불변식 1·2) |
| 2단계 | 1/4 판정 → 이름 실측(3판 초안 5절) → 3판 고정 카드 뒤 | kind 표 `ledger_draft` 모델 한 줄 + 시험 기대값 | kind 표 값은 사전 등록 1절 값이다. 고정 전에 바꾸지 않는다. 실측 이름이 다르면 그 이름을 쓴다 |

## 2. 고칠 것 (Builder 지시문 `gemini-d2he-builder-prompt.md` H1~H3)

| # | 무엇 | 지금 창에 주는 영향 |
|---|---|---|
| H1 | `MODEL_RE`가 옛 꼴 `gemini-4-(hydrogen\|neon)-<노력>`과 새 꼴 `gemini-helium-<노력>` 두 가지만 받게 한다(이름 있는 묶음, `re.ASCII`, 노력 4단계 그대로) | 없음(병합 안 함) |
| H2 | `model_family`가 `hydrogen`·`neon`·`helium` 셋을 따로 돌려준다. 이름이 안 맞으면 지금처럼 `None` | 없음 |
| H3 | 시험: 이름 받기·거부, 헬륨 묶음이 Hydrogen·Neon과 따로 멈춤, 옛 meta는 계속 hydrogen으로 셈 | 없음 |

고치지 않는 것: kind 표(`gemini-d2-kinds.json`), runner·feeder·`gemini_worker.py`·`llm_pilot_common.py`·등록 ps1, 결과 모음 스크립트 `gemini_d2_line.py`(예약 해시 고정 — 5절). runner는 kind 표 이름을 그대로 agy에 넘기고(runner 532~536행), `gemini_worker.agy_argv`의 이름 검사(4293행)는 runner가 쓰지 않는다(이 세션에서 runner의 `gw.` 호출 목록 확인).

## 3. 불변식 (Judge가 확인)

1. 옛 이름 8개(`gemini-4-hydrogen|neon` × low·medium·high·xhigh)의 통과 여부·계열이 기준 코드와 같다.
2. kind 표를 안 바꾸므로 지금 표로 `holds()`가 내는 멈춤은 기준 코드와 같다(`hold_group`은 `model_family`만 거침 — feeder 204·224행).
3. 헬륨 결과는 따로 센다: 헬륨 반려가 Hydrogen 3종·Neon을 멈추지 않고, 반대도 같다. 2판 시절 `ledger_draft` 결과(meta 모델 hydrogen)는 hydrogen 묶음으로 센다.
4. 꼴 밖 이름(대소문자, `gemini-4-helium-…`, 비영문 닮은 글자, 앞뒤 공백·줄바꿈, 다른 노력 낱말)은 거부(`None`·`KINDS_MODEL`).

## 4. 결정 기록과 길

| 카드 메시지 id | 제안 id | 고른 선택지 | 탭 계정 id | 탭 시각(KST) |
|---|---|---|---|---|
| cmsg_0137MRzn9nuDvvQmVxm6WeX93msfzALE6fmFeSZ6PgH5Ma | gemini-d2he-1221(전 단계 질문 '1/4 전에 헬륨용 코드 고침을 병합 직전까지 준비해 둘까요?') | 0 '병합 직전까지 준비' | user_01KuMGKfZu1SBYxtMmg4vAiH | 2026-12-21 15:49:25 |

뜻: 코드 고침 지시문·만들기(Builder)·검사(별도 Judge)까지 지금. 하지 않음: 이 카드로 병합·재등록·kind 표 변경·켜기·limits.

```
사장 카드 15:49 (착수)
      │
      ▼
Builder (Remote Control, worktree gemini-d2he, 기준 b98e6bc) → 보고서
      │
      ▼
별도 Judge (다른 세션, 읽기 전용) → VERDICT
      │
      ▼
[멈춤] 2027-01-04 14:27:39 KST까지 병합 금지 (2판)
      │
      ▼
판정 스레드 → 이름 실측(사장 손) → 3판 고정 카드
      │
      ▼
2단계 Builder (같은 브랜치, kind 표 한 줄) → 2단계 Judge
      │
      ▼
병합 카드 → 사장 PowerShell 병합 → 재등록(도구 조각과 한 번에) + 결과 모음 예약 변경 → V 재측정 → 켜기 카드
```

- 같은 파일(common·시험)을 고치는 도구 조각(`gemini-d2tools`)이 먼저 병합되면, 이 브랜치를 그 위로 다시 얹고 기준 해시를 새 기준으로 바꿔 시험 6개와 Judge 1~6·9를 모두 다시 한다.
- 1단계만 따로 병합하지 않는다. 2단계와 한 병합 카드로 묻는다.

## 5. 2단계에서 할 것 (지금 하지 않음, 메모)

- `gemini-d2-kinds.json`: `ledger_draft`의 `model`만 실측 이름으로(후보 `gemini-helium-medium`), `source` 글자를 3판 파일·고정 시각으로.
- `test_gemini_d2.py` 210~219행 기대값의 `ledger_draft` 줄. `ledger_draft`를 Hydrogen kind로 쓰는 기존 시험(1508행 `HYDROGEN_KINDS`·`hydrogen_five` 등)은 2판 표 고정 사본으로 옮겨 뜻을 그대로 둔다(기존 단언을 지우지 않음).
- 실측 이름이 `gemini-4-helium-…` 꼴이면 1단계 H1 정규식 한 줄도 같이 고친다(그 경우 Judge 1·3항 다시).
- 결과 모음 스크립트 `docs/claude/scheduled-prompts/room-digest/gemini_d2_line.py` 23·93~95행: 같은 `MODEL_RE` 꼴이라 헬륨 결과가 계열 `?`가 된다 → 지침 4절 예약 변경(승인 한 줄·독립 검토)으로, `gemini-visibility-1221` ③의 결과 모음 고침과 한 번에. 켜기 전 조건.

## 6. 연결표 (지침 8절)

| 자료 | 읽는 점검 | 바뀌는 행동 | 끊김 알림 | 상태 |
|---|---|---|---|---|
| kind 표 모델 이름 | `load_kinds`(common 300행) | 통과 / `KINDS_MODEL` → feeder `KINDS_INVALID`(369~371행, 넣기 안 함)·runner kind 표 실패 | 넣기 로그 → 결과 모음 Gemini 줄 | 연결(2단계 뒤 효과) |
| 결과 meta `model` | feeder `holds()` → `hold_group` | 헬륨 묶음만 `HOLD_MODEL`·`BACKLOG_HOLD` | 넣기 로그 | 연결 |
| 같은 셈의 거울 `gemini_d2_line.py` | 결과 모음 09:35 | 사장실 Gemini 줄 | — | **끊김** → 5절 예약 변경으로 메움(켜기 전 조건, 3판 초안 8절에 적힘) |
| agy가 그 이름을 모름 | runner 576행 모델 오류 낱말 | 그 일감 실패 meta | 결과 모음 | 연결 — 재등록 뒤 첫 일감으로 확인 |
| agy가 오류 없이 다른 모델로 대신 돎 | meta `init_model`(runner 539~549행, 기록만) | 없음(meta `model`은 헬륨으로 셈) | 없음 | **끊김** → 첫 헬륨 일감의 `init_model`을 판정 스레드가 눈으로 대조(켜기 조건, 3판 확정 때 적음) |

## 7. 남는 위험

- 실측 이름이 후보와 다르면 H1을 다시 고치고 Judge를 다시 받는다(5절).
- 저장된 init 도구 목록은 `init-tools.json` 하나뿐이고 모델별이 아니다(runner 66행). 헬륨 목록이 다르면 `INIT_TOOLS_CHANGED`가 걸쇠가 되어(567~568·666~668행) **Neon까지 멈춘다.** 재등록 뒤 V 재측정에서 헬륨 이름으로 먼저 재고, 다르면 켜기 전에 따로 결정한다.
- 병합부터 재등록 사이: feeder는 저장소 common을 바로 쓰고 runner는 bin 사본을 쓴다(ps1 48~56행 AppFiles). 1단계만으로는 kind 표가 같아 차이가 없지만, 2단계 kind 표는 병합과 재등록을 같은 빈 기간(창 사이, limits 만료 상태)에 한다.
- 1/4 전에 Antigravity가 자동 업데이트되면 `AGY_CHANGED`로 시범이 멈출 수 있다(분석 7절) — 이 고침과 무관하지만 같은 재등록 때 다시 잰다.

## 8. 재검토 기록

- [등급 A] 조언(Fable · high) 1번 8건 — 결론 바뀜 0 · 정정 8(ⓑ `None` 입력 단언, H2 grep 멈춤 조건, 다시 얹은 뒤 Judge 전 항목·한 병합 카드, init 도구 걸쇠가 Neon까지 멈춤, 연결표 `init_model` 끊김 줄, ⓓ 따로 된 함수·글자 기대값·ⓓ4 검수 줄·limits 부르기·cfg, H1 줄바꿈 허용, Judge manifest 확인·임시 스크립트 자리) · 미반영 0. 이 세션에서 원문 확인: runner 66·567~568행, 시험 100~113행(`self.d.limits`), feeder 189~233행. 조언이 ⓓ1~6 기대값을 판정 순서로 따져 맞다고 확인. (작업자 Fable, 약 17만 토큰, 5.4분)
