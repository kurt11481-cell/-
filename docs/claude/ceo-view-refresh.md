---
id: ceo-view-refresh
title: "회사 운영 대시보드 통째로 다시 뽑는 법 (ceo-view-1201)"
date: 2026-12-01
source: "사장 결정 ceo-view-1201(2026-12-01 09:14:04 KST, active-decisions.md 83행) · 설계 ceo-view-design-2026-12-01.md 11·12절 · dev-dashboard-protocol.md 1절 6번"
---

# 회사 운영 대시보드 통째로 다시 뽑는 법

대시보드: https://claude.ai/artifact/CvhWansKL4iexvFsZGskYb (Dashboard 유형, 자료 칸 `datasets/ops` 1개)
원본: 개발 관제판 https://claude.ai/artifact/PM54MdPfrgYt4LfFxQT9Tu 의 `tasks` 전체(+ `meta/board`)

## 0. 누가, 언제
- **2026-12-09부터 기본 = 예약 '사장실 결과 모음'의 7)** (사장 결정 ceo-view-1209, 사장 직접 입력 2026-12-09 10:59 KST `예약 작업 변경 승인: 사장실 결과 모음`; 2026-12-15 v1.8 — 뽑은 파일을 세션 스크래치 폴더에 둠, 사장 카드 12:53 KST, 결정 ceo-view-1215). 월~토 09:35·일 10:05 KST 결과 모음 하위 작업자가 이 2절과 같은 순서로 다시 뽑는다(도구 db_list·db_get·db_write·upload_asset·delete_asset, 관제판 JSONL은 /mnt/project-files/ceo-view-autorefresh-1209/tool/jsonl_to_dir.py로 폴더로 바꿈). 실패한 날은 결과 모음 스레드에 '🟡 대시보드 다시 뽑기 실패' 1줄.
- **사장실 코디네이터(손 갱신)**: 그날 사장 첫 답 **전에**, `datasets/ops` updated.at이 오늘 결과 모음 시각(월~토 09:35·일 10:05 KST) 뒤가 아니면 1번(멈춤·권한 창 대기 날도 잡힘).
- **관제판 tasks를 바꾼 대화형 세션**: 끝날 때 1번(관제판 갱신 바로 뒤).
- 하지 않는 주체: 결과 모음 7) 밖의 예약 작업, Builder, Judge, 결과 모음이 부른 하위 작업자 밖의 하위 작업자. 예약이 대시보드·관제판에 쓰지 않는다는 결정(active-decisions.md 29·30·85행)은 결과 모음 7)의 `datasets/ops` 1문서(source·updated·history)와 자산 올리기·지우기에 한해 ceo-view-1209가 대체한다. 관제판에는 어떤 예약도 쓰지 않는다.
- 새 예약은 만들지 않는다. 뽑지 못한 날은 화면 머리에 '낡음'(24시간)이 저절로 뜬다.
- 확인 필요: 결과 모음 스레드에서 쓰기 칸(db_write)이 권한 검사를 통과하는지는 첫 예약 실행(2026-12-10 09:35 KST)이 처음 확인한다. 첫 두 실행이 모두 쓰기에서 막히면 되돌린다(제안서 docs/claude/ceo-view-autorefresh-proposal-2026-12-09.md 8절).
- 확인 필요: 6·7·8번은 쓰기 호출이라 세션 권한 방식에 따라 승인 창이 뜰 수 있다(만든 스레드는 자동 모드라 뜨지 않음). 코디네이터 첫 실행 때 몇 번 떴는지 이 줄에 적고, 첫 답이 승인 대기로 늦어지면 사장실이 시점을 다시 정한다.

## 1. 뽑는 스크립트 확인
- 지금(개발 큐 `ceo-mask2` 병합 7cfa65d 뒤, 2026-12-07 12:4x KST 교체 — '금액+단위+조사'도 [금액]으로 가림, code-review-2026-12-06.md N-2): Library `/mnt/project-files/ceo-view-1201/tool/ceo_view_extract.py` = 저장소 `manage-us-stock-strategy/scripts/ceo_view_extract.py`(커밋 7cfa65d, 회사PC 작업 폴더 CRLF 바이트) 그대로, sha256 `7f6ecdffe9fa77a6b27d40c83d0dc01ee8440563e84e05b8a07627c05c4df2de`. 바로 앞 판(fb107fd, sha256 `0e81c0f2…`)은 Library `ceo_view_extract.pre-ceo-mask2-0e81c0f2.py`로 보관만 한다(쓰지 않음).
- 옛 병합 전 시범판(sha256 `ae742f8b…`)은 Library `ceo_view_extract.pre-merge-ae742f8b.py`로 보관만 한다(쓰지 않음).
- 개발 큐 `ceo-view` 병합 뒤: 저장소 `manage-us-stock-strategy/scripts/ceo_view_extract.py`가 원본이다. 회사PC에서 그 파일을 받아(device_stage_files) Library 사본을 바꾸고, 이 절의 sha256 줄을 새 값으로 고친다. 적는 값은 **Library에 놓은 사본(실제로 돌리는 파일)**의 `sha256sum`이다(회사PC 작업 폴더 사본은 줄바꿈 때문에 다를 수 있음). 화면 meta의 '뽑은 스크립트 sha256'과 같아야 한다.
- `sha256sum`이 위 값과 다르면 **뽑지 않고** 한 줄만 알린다("회사 운영 대시보드 스크립트 해시 다름 — 확인 필요").

## 2. 순서 (클라우드 셸 + 도구, 그대로)
1. 빈 폴더 `D` 를 새로 만든다(스크래치 폴더 안, 매번 새 이름).
2. `ArtifactData` list — url = 관제판, collection `tasks`, `query.limit` 1000, `out_dir` = `D`. 결과에 `next_cursor`가 있으면 이어 받는다.
3. `ArtifactData` get — url = 관제판, collection `meta`, doc_id `board`, `out_dir` = `D`.
3-1. (관제판 작업을 바꾼 대화형 세션만, a2ui-1223 2026-12-23) 형식 검사: `python3 -I /mnt/project-files/a2ui-1223/tool/board_check.py D/tasks <이번에 바꾼 작업 id들>`(JSONL 파일도 됨, 읽기만, sha256 `117315ab62f5d9d77bb552c13dca820a7efdae35bb2b00720fe29759680a9d05`). 내가 바꾼 작업의 줄이 나오면 dev-dashboard-protocol.md 4절의 관제판 갱신으로 자기 쓰기 범위 안의 칸만 고친 뒤 2번부터 다시 한다(사장 보기 칸만 고칠 때 updatedAt은 그대로). 개발 당번은 고치지 않고 log 한 줄에만 적는다. 다른 작업은 고치지 않는다. 문제가 나와도 뽑기는 계속한다. 파일이 없거나 해시가 다르거나 종료 코드 2면 이 검사를 건너뛰고 한 줄 알린다.
4. `ArtifactData` get — url = 대시보드, collection `datasets`, doc_id `ops`. `version`, `source.url`(옛 자산 `/_blob/<옛 id>`), `history`(지난 뽑은 시각 목록, 없으면 빈 목록)를 적어 둔다.
5. 뽑기: `python3 -I <스크립트> --in D --out <다른 새 폴더>/ceo-view.json --now "$(TZ=Asia/Seoul date -Iseconds)"`
   - 끝 줄이 `OK rows=<n> open=<m>` 이어야 한다. `n`은 2번에서 받은 tasks 파일 수와 같아야 한다. 아니면 멈추고 한 줄 알림.
6. `Artifact` publish — url = 대시보드, `file_path` = 5번 파일, `asset: true`. 결과의 새 `/_blob/<새 id>`를 받는다.
7. `ArtifactData` update — url = 대시보드, collection `datasets`, doc_id `ops`, `if_version` = 4번 version,
   data = `{"source": {"kind": "file", "url": "/_blob/<새 id>", "name": "ceo-view.json", "format": "json"}, "updated": {"at": "<5번 --now 값>", "by": "<누가>"}, "history": [<4번 history에 5번 --now 값을 끝에 더한 목록, 최근 30개만>]}`
   - `history`는 4주 판정 때 '이틀 넘게 낡은 날'을 세는 기록이다(같은 문서 안, 새 장부 아님 — ③ 검수 7번).
   - title·description·schedule·staleAfterHours는 건드리지 않는다.
   - 7번이 실패하거나 버전이 바뀌었다고 나오면: 방금 6번에서 올린 새 자산을 먼저 지우고(`Artifact` delete, `path` = 새 id) 4번부터 다시 한다. 8번에서 지울 옛 id는 마지막으로 성공한 4번에서 읽은 값만 쓴다.
8. `Artifact` delete — url = 대시보드, `path` = 옛 자산 id(4번). 새 자산이 7번에서 연결된 뒤에만 지운다.
9. 다 되면 따로 보고하지 않는다(코디네이터는 첫 답에 넣지 않음). 실패했으면 첫 답에 1줄: "회사 운영 대시보드 다시 뽑기 실패 — <단계 번호>".

## 3. 하지 않는 것
- 관제판에 쓰지 않는다(이 절차는 읽기만). 대시보드는 `datasets/ops`의 `source`·`updated`만 바꾼다. 화면(`files/index.html`)은 바꾸지 않는다 — 화면 고침은 대화형 세션이 따로 한다.
- 관제판 tasks의 사장 보기 칸(`line`·`result`·`resultTag`·`recheckDate`·`recheckWhat`)은 이 절차가 채우지 않는다. 채우는 규칙은 dev-dashboard-protocol.md 3절 '사장 보기 칸'.
- 금액·수량은 스크립트가 가린다(`[금액]`·`[수량]`·`[숫자]`). 가림 규칙을 고치려면 개발 큐로.

## 4. 시험 (28일) — 끝남: 유지
- **결과(2026-12-29 18:06:43 KST 사장 결정 카드 '계속 쓰기', ceo-view-keep-1229)**: 시험을 끝내고 0~3절 방식 그대로 계속 쓴다. 값과 단서는 ceo-view-design-2026-12-01.md 14절. 아래 줄들은 시험 때 기록이다.
- 시작 2026-12-01(사장에게 첫 화면을 보여 준 날), 판정 2026-12-29. 기준은 설계 ceo-view-design-2026-12-01.md 7절 그대로(4주에 끝난 작업의 결과 칸 80% 이상 + 사장 "쓸 만하다" → 유지, 아니면 B안으로 축소).
- 12/29 판정에 함께 적을 값(2026-12-23 08:43 KST 셈): 12/1 뒤 끝난 23개 중 결과 칸이 찬 것 = 채우기 전 13개(57%) → 채운 뒤 21개(91%). 8개는 판정 6일 전에 근거를 확인해 한꺼번에 채운 것이라 평소 기록률은 57%로 본다. 비워 둔 2개 = model-usage-1118·token-usage-1118(끝 기준이 요구한 시험·재측정 기록을 못 찾음). 근거 = 관제판 log/result-fill-20261223.
- 결론을 바꿀 조건(설계 213행): 다시 뽑기가 자주 빠져 화면이 이틀 넘게 낡은 날이 주 2번 이상이면, 자동 갱신 승인을 앞당겨 묻거나 B안으로 줄인다. 자동 갱신은 지금 '끊김'(설계 212행 — 3단계 예약 변경 승인으로 메움).
- 확인 필요: 낡은 날을 셀 기록이 `datasets/ops`의 `updated.at` 하나뿐이라 지난 날은 남지 않는다.
