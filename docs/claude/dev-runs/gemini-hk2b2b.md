# dev-run gemini-hk2b2b — BLOCKED

- 시각(UTC): 2026-12-06T13:45:09Z → 2026-12-06T14:17:09Z
- 기준 커밋(base): `2fe79e12c990eee2250911321856013e7a5d91e3` · 메인 브랜치: `codex/master-recovery-expansion`
- 등급(class): general
- 상태: **BLOCKED** · 재시도: 0
- 테스트: 기준선 Ran 4634 · 실패 4 → 변경 후 Ran None · 새 실패 0 · skipped 3->None · 스키마 감사 PASS->None
- diff_hash: `None`
- Judge 파일 sha256: `None`
- 사유: 구현 요구 7(NPKI 기록 `<cfg.real_profile>\AppData\LocalLow\NPKI`)이 기존 단언 test_gemini_worker.py:10137(워커 소스 전체에 "LocalLow" 글자 없음)과 부딪히는데, 그 단언은 지시문의 '바꿔도 되는 기존 단언' 목록(그 밖 0)에 없다.
- 다음: `see docs/claude/dev-runs/gemini-hk2b2b.md`

## 바뀐 파일

- (없음)

(이 파일은 tools/dev_pipeline/devpipe.py가 씁니다. 판정 근거는 workspace/outputs/dev-runs/gemini-hk2b2b/ 의 원본 기록입니다.)
