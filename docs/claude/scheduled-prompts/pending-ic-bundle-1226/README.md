# pending-ic-bundle-1226 — 통합 점검 v3.12.28 초안 (승인 전, 등록 안 됨)

제안서: docs/claude/ic-bundle-1226-proposal-2026-12-26.md. 규칙 파일: docs/claude/integrated-check-prompt-v3.12.28-2026-12-26.txt.

| 파일 | 뜻 |
|---|---|
| integrated-check-daily.txt | 바꿀 예약 지시문 |
| integrated-check-daily-v3.12.27.txt | 지금 지시문 사본. 새 지시문 첫 줄이 가리키므로 옮기거나 지우지 않는다 |
| *.diff | 바뀐 글 |
| earnings-anchors-new.json · -old.json, scn27h1-triggers-new.py · -old.py | 승인 뒤 docs/claude의 같은 이름 파일과 바꿀 새것과 지금 것 |
| rollback/ | 한 조각씩 뺀 판. a 새 공시, b NET 주소, d 저장본, e QQQ 줄, g 한 종목씩 열기. 규칙 파일은 a·e만 따로 있고 b·d·g는 v3.12.28을 그대로 쓴다. a·e를 쓸 때는 규칙 파일을 docs/claude로 먼저 옮긴다 |
| h1_*.py | 시험. 만드는 도구 make.py는 회사PC가 보호 파일 이름으로 막아 여기 없음 → 사장실 공유 폴더 /mnt/project-files/ic-bundle-1226/pending-ic-bundle-1226/make.py (sha256 247b9b66…). 두 조각 이상 빼려면 그 6번째 인자에 적는다 |

시험 다시 돌리기(사본 폴더에서, 저장소에 쓰지 않음):
- `python3 h1_regress.py <저장소 사본> <규칙 v3.12.26> <지시문 v3.12.26>` — 옆에 h1_data.json, 새 규칙, 새 지시문을 둔다. 옛 판은 v3.12.26을 줘야 60/60이다.
- `python3 h1_bundle.py <저장소 사본> <새 판 폴더> <엔진 조각만 더한 판 폴더> <ic-since-fix 폴더> <옛 기준표> <NET 피드 30건.json>` — 옆에 old-rules.txt, old-loader.txt를 둔다.
