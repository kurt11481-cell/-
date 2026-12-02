---
id: library
type: index
status: current
as_of: 2026-12-02
summary: "투자_V2 문서·자료 찾기 입구 — 어떤 기록이 어디 있는지. 목록 자체는 자동 목록·각 원장이 원본."
consumers: "사장(Obsidian) · Cowork 세션(찾기 입구)"
source_decision: "duet-1022 Q1 a (2026-10-22 18:41) = obs-1022b Q1 a ③ (지식 문서 사본 제외 — R2)"
---

# 라이브러리

| 찾는 것 | 어디(원본) | 비고 |
|---|---|---|
| docs/claude 전체 문서 | [INDEX-auto.md](INDEX-auto.md) | make-index.py가 만듦(손으로 고치지 않음). **2026-11-01 기준**(c8f3fe0) — 그 뒤 문서 약 280개가 없고 다시 만드는 세션이 없음(llm-wiki-1202 한계) |
| workspace/outputs 폴더 | [INDEX-outputs-auto.md](INDEX-outputs-auto.md) | 폴더·파일 수·날짜만 |
| 현행 분석 문서(카드·리서치) | [library/INDEX.md](library/INDEX.md) | 수동 색인. 카드 현행 원본은 card-evidence-registry.json |
| 카드 원장 · 관심 명단 | card-evidence-registry.json · watchlist-registry.json | 자동 코어가 읽음 |
| 외부자료 주장 원장 | [external-claims-ledger.md](external-claims-ledger.md) | 주간 보고가 읽음 |
| 종목·옵션·기술 분석, 외부 PDF, SAVE 리포트 | E:\사업\##금동한\chatgpt_종목분석결과 (저장소 밖) | 자동 목록 INDEX-research-auto.md는 관제판 duet-idx에서 만듦 |
| 지식 문서 3개(헌법·종목 프로토콜·옵션 프로토콜) | 헌법 원본 = [constitution-v1.5.0.md](constitution-v1.5.0.md) (Revision 1.5.0, 2026-11-07 13:08 KST 사장 직접 입력 확정 — §2-1 6항 추가, sha256 2f81cf6a…f73035). 1.4.0은 역사본 [constitution-v1.4.0.md](constitution-v1.4.0.md) (2026-11-01 11:04 KST 확정, sha256 d676fda5…aa921e — 옛 문서의 1.4.0 행 인용은 이 파일 기준). 종목·옵션 프로토콜 원본 = 옛 프로젝트 백업 E:\사업\##금동한\투자_V2_옛프로젝트_백업_2026-10-25\knowledge\ (옛 claude.ai 프로젝트는 2026-10-25 보관) | 헌법 1.3.0은 역사본 [constitution-v1.3.0-readonly-copy.md](constitution-v1.3.0-readonly-copy.md) (sha256 f1859d93…059a87 = 백업의 헌법 파일과 바이트 동일, 2026-10-25 사장 D7 a) — 고치지 않음. 백업의 헌법 파일(이름 v1_2_1, 내용 1.3.0)은 옛 판 보관. 헌법을 바꿀 때는 사장 직접 입력 + 새 판 파일(덮어쓰지 않음). constitution-v*.md는 개발 큐 권한 경로(tools/dev_pipeline/authority-paths.txt, 병합 d2c9d9e). 기록: [top-guideline-review-2026-11-01.md](top-guideline-review-2026-11-01.md) 10·11절(1.4.0) · [ops-linkage-guideline-2026-11-07.md](ops-linkage-guideline-2026-11-07.md) 12절·기록(1.5.0) |
| 결정 기록 | 현행 색인 [active-decisions.md](active-decisions.md) → 각 결정 문서(*-YYYY-MM-DD.md) + git. 관제판 log는 보조. 줄이기 전 원래 줄(2026-12-02) = [active-decisions-history-2026-12-02.md](active-decisions-history-2026-12-02.md) | 결정 원장 K-1이 생기면 그쪽(관제판 duet-k1) |
| 막혔다 푼 방법 | [ops-fixes.md](ops-fixes.md) | 프로젝트 문서 claude/ops-fixes.md는 사본 |
| 일 매뉴얼(플레이북) | [playbooks/README.md](playbooks/README.md) | 새 예약 작업부터 |
| 예약 작업 지시문 사본 | [scheduled-prompts/README.md](scheduled-prompts/README.md) | 원본은 claude.ai 예약 작업 |
| 주간 운영 요약·출근부 | [ceo-weekly-report.md](ceo-weekly-report.md) | 회의 중 고치지 않음 |
| 기록 원천별 자리 전체 | [obsidian-ops-review-2026-10-22.md](obsidian-ops-review-2026-10-22.md) 5-1절 | — |

넣지 않는 것: 결정 일지·대조 기록·보유·수량·금액(git 밖), Claude 기억·대화(claude.ai).
