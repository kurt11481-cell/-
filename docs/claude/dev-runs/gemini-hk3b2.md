# dev-run gemini-hk3b2 — READY_TO_MERGE

- 시각(UTC): 2026-12-08T10:50:13Z → 2026-12-08T12:43:04Z
- 기준 커밋(base): `7dd68cef9f682bc48e0bc03e2607afdcfa9816dc` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **READY_TO_MERGE** · 재시도: 0
- 테스트: 기준선 Ran 4815 · 실패 5 → 변경 후 Ran 4845 · 새 실패 0 · skipped 3->3 · 스키마 감사 PASS->PASS
- diff_hash: `40b17b2881a9f266ee4acdda61101f2413b975101b5b1de953f4a0aecf188e62`
- Judge 파일 sha256: `7073402cd5dcf5566c65e1f6de2ddd08e0a62c656f1a003eea8cd91f04741712`
- 사유: BASELINE_FAILURES_ROSE:74e84791:+1
- 다음: `.\tools\dev-merge.ps1 gemini-hk3b2`

## 바뀐 파일

- `docs/claude/gemini-hk3b2-report.md`
- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_hk3b2.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`

## Judge 보고 원문 (1회차 PASS)

| 항목 | PASS/FAIL | 근거(파일:줄) |
|---|---|---|
| G1 목표 구현 | PASS | `gemini_worker.py:6261`·`:6326`·`:6405`: 점검 보조 3곳이 `restricted=True`로 바뀜. `:648-665`: 새 보조 연산 `op_opendir`, `:707-708`: `main` 갈래. `:6447-6463`: `judge_profile_l2p`, `:6466-6515`: `probe_profile_l2p`. `:5492`: `run_probe`에서 호출. `:99`: 스키마 14. TODO나 하드코딩 없음 |
| G2 범위 | PASS | `changed-files.txt:1-4`가 allowed_paths 4개와 같음. `checks.json:17-22`. 무관한 서식 변경 없음. `FACT_KEYS` 줄은 diff에 없음 |
| G3 주문·체결 추정 | PASS | diff에 주문 경로, 키움 도구 호출, 가격으로 체결을 추정하는 코드가 없음. `test_gemini_hk3b2.py:1276`이 `kiwoom` 낱말 0을 확인 |
| G4 정책·상태 쓰기, fail-closed | PASS | 새로 쓰는 곳은 `_probe-l2p` 모래상자, 보조 스크립트(`:6494`), 점검 기록뿐. 실행기 예외는 None이 되고 HELPER_BROKEN·HELPER_UNKNOWN으로 닫힘(`:6505-6508`, `:6453-6462`). 프로필이 없으면 NO_PROFILE, 링크면 NPKI_LINK |
| G5 비밀·식별자 | PASS | `profile_dirs`에는 코드나 None만 담김(`:6490`, `:6508`). 경로 글자가 없는지 `test_gemini_hk3b2.py:1090-1104`가 확인. 폴더는 열고 바로 닫기만 함 |
| G6 단언·시험 | PASS | 바뀐 기존 단언은 모두 허용 목록 안(diff 333-598 스키마 24곳, 343, 414-417, 507-511, 520-529, 586, 597, 610-617). skip·expectedFailure 추가 없음. 새 시험 30개 OK, 새 실패 없음(`checks.json:90`, `:96-104`) |
| G7 class | PASS | 주문 단계·예산·상한·quantity_authority 변경 없음. `checks.json:66-67` class general |
| G8-1 허용 파일·서식 | PASS | 파일 4개. 바꾸거나 더한 줄 중 120자 초과는 길이를 그대로 둔 스키마 줄뿐(grep으로 확인). FACT_KEYS 줄은 `test_gemini_hk3b2.py:1275`가 확인 |
| G8-2 보조 4곳 제한 토큰 | PASS | `gemini_worker.py:6261`, `:6326`, `:6405`, `:6506`. r1 측정·`LowLauncher` 코드·agy 실행 길은 diff에 없음(`LowLauncher`는 문서만, `:1389`, `:1410-1411`) |
| G8-3 opendir | PASS | `gemini_worker.py:648-665`: 절대 경로가 아니면 OTHER, `CreateFileW(LIST_DIRECTORY, BACKUP_SEMANTICS)`로 열고 바로 닫음, 실패하면 `last_error_code`. import·금지 낱말은 `test_gemini_hk3b2.py:873-895`가 확인 |
| G8-4 L2P | PASS | 라벨·프로필·LINK를 먼저 봄(`:6477-6485`). 차례는 control → profile → npki(True일 때만, `:6500-6502`). 끝에 언제나 훅 파일을 다시 씀(`:6510-6514`). `PROBE_ITEM_KEYS` 끝이 L2P(`:5230`). 관문 코드는 그대로(`:2465-2475`). 작업 길에서 닿지 않음(`test_gemini_hk3b2.py:1258-1265`) |
| G8-5 기존 단언·새 실패 | PASS | 허용 목록 밖 변경 0. 전체 실행의 실패 4건은 기준선(5건)에 있던 Gemini 밖 시험이고, `new_failures`는 빈 배열(`checks.json:76-90`) |
| G8-6 보고·연결표 | PASS | 보고서에 (a)~(e)와 연결표가 있음(diff 636-744). 표지 문자열, 키, 사용자 이름 없음 |
| G9 연결표 | PASS | ②③⑤ 칸이 파일:줄 또는 '끊김(메울 변경 · 승인 경로)' 형식. 인용 행을 직접 열어 확인함: run_probe `:5285`, 판정 줄 verdict `:5545`, probe_gate_open `:2465`, 스키마 비교 `:2474`, probe_keyring_l2k `:6363`, `run_gemini_worker.ps1:64`. 나머지 `:99`, `:6221`, `:6292`, `:6466`, `:5492`는 diff 기준으로 맞음 |

```json
{"verdict": "PASS", "class_ok": true, "items": [{"id": "G1", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:6466"}, {"id": "G2", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk3b2/changed-files.txt:1"}, {"id": "G3", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_gemini_hk3b2.py:1276"}, {"id": "G4", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:6505"}, {"id": "G5", "result": "PASS", "evidence": "manage-us-stock-strategy/tests/test_gemini_hk3b2.py:1090"}, {"id": "G6", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk3b2/checks.json:90"}, {"id": "G7", "result": "PASS", "evidence": "workspace/outputs/dev-runs/gemini-hk3b2/checks.json:66"}, {"id": "G8", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:6506"}, {"id": "G9", "result": "PASS", "evidence": "manage-us-stock-strategy/scripts/gemini_worker.py:2474"}], "min_fixes": []}
```

VERDICT: PASS

## 병합

- 병합 시각(UTC): 2026-12-08T12:52:05Z
- 병합 커밋: `e1b811270ec426c98cd0417fdae807057489241f` · 방식: ff

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/gemini-hk3b2/ 의 원본 기록입니다.)
