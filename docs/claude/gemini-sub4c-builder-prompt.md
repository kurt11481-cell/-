---
id: gemini-sub4c-builder-prompt
title: "Gemini 서브 작업자 — 캐시 파일 붙이기가 쪽 머리('## p1')에 막히는 것 고치기(좁은 규칙 검사에서 줄 맨 앞 제목 표시만 뺌) — gemini-sub4c"
date: 2026-12-03
class: "general(기존 워커·시험 2개 수정 + 보고 1개 새로, 코어·정책·상태·주문·키움 경로와 무관). 개발 큐 general: Builder → Judge → READY_TO_MERGE면 사장 터미널 병합"
source: "사장 선택 2026-12-03 19:20:32 KST 결정 카드 '작은 고침 작업 따로 올리기'(사장실 스레드 'Gemini 범위 넓히기 개발 지시문') · 병합 검수 docs/claude/gemini-sub-merge-review-2026-12-03.md 15절(sub4b 재검수, 실제 캐시 111개 전부 '## pN' 쪽 머리) · 앞 보고 docs/claude/gemini-sub4-report.md (e) '알려진 한계' · 앞 지시문 docs/claude/gemini-sub4b-builder-prompt.md(병합 d1c2c91)"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드·관심 명단 쓰기 없음 · 켜기 파일을 만들지 않음 · Windows 작업을 등록·실행하지 않음 · agy를 실행하지 않음 · 웹 접속 없음"
---

## 목표
- 지금(HEAD d1c2c91) 허용 공개 파일 붙이기의 좁은 규칙 검사(`_load_public_files`, `gemini_worker.py` 1129~1135행, 고칠 줄은 1132행)는 `precheck_text`의 P1 조각 `##`(`p1_tokens` 797행)에 걸린다. 외부자료 캐시 파일은 쪽마다 `## p1`·`## p2` 머리 줄을 갖고(실제 111개 전부, 병합 검수 15절), IMAGE_READ를 뗀 뒤에도 그 머리는 남는다(교차 검토 Y5). 그래서 cache 자리 파일은 모두 `P1_NARROW` → `PUBLIC_FILES_ALL_DROPPED`로 거부된다.
- 고침: **파일 글의 좁은 규칙 검사에 넣는 글에서만** 줄 맨 앞 마크다운 제목 표시(`#` 1~6개 바로 뒤에 빈칸 또는 탭)를 지우고 검사한다. 제목의 나머지 글은 그대로 검사한다. `##홍길동`처럼 `#` 뒤에 바로 글자가 붙은 것, 줄 중간의 `##`, `#` 7개 이상은 지우지 않으므로 지금처럼 걸린다.
- **Gemini로 보내는 글은 바뀌지 않는다**(쪽 머리 줄을 포함해 바이트 그대로). 바뀌는 것은 검사 입력뿐이다.
- 바꾸지 않는 것: `p1_tokens`·`precheck_text`·`has_account_shape`·P1~P4 낱말·`P1_PATH_PREFIXES`·손으로 붙인 `public_text` 검사(`check_packet` 954행 — 손 붙임 글의 `## ` 제목은 지금처럼 걸린다, 이 작업 밖)·설정 바이트·거부 규칙·에이전트·T0·probe·걸쇠·사본 놓기.

## 바꿀 파일 (이 3개만)
- `manage-us-stock-strategy/scripts/gemini_worker.py` (수정. 작업 트리 줄바꿈 그대로, **ASCII만**)
- `manage-us-stock-strategy/tests/test_gemini_worker.py` (수정. 작업 트리 줄바꿈 그대로)
- `docs/claude/gemini-sub4c-report.md` (새로, LF, 보고)
- 그 밖(`gemini-job-rules.md`·두 .ps1·`llm_pilot_common.py`·설계·검수·교차 검토·사전 등록 문서·`gemini-sub4-report.md`)은 고치지 않는다.

## 먼저 읽을 것 (고치지 않는다)
- 지금 코드 `gemini_worker.py`(HEAD d1c2c91, 2,782행): `p1_tokens` 793~807, `precheck_text` 835~856, `check_packet` 912~(954행 손 붙임 검사), `_split_keep` 1007, `strip_image_read` 1016~, `_cache_text` 1068~, `_load_public_files` 1084~1141(좁은 규칙 1129~1135), `load_public_files` 1144~1153. 상수 `PAGE_HEAD_RE`(187행).
- 시험 `test_gemini_worker.py` `Sub4PublicFileTests`(3554행~), `PRIVATE_ROOT`(38행 — 가짜 사적 폴더에 `##`가 든 조각이 있다), `CACHE_LINES`(3546행), `test_page_head_hits_the_private_rule_known_limit`(3796행).
- 앞 보고 `docs/claude/gemini-sub4-report.md` (e) '알려진 한계' 줄.

## 구현 요구 (gemini_worker.py)
1. 새 상수(파일 상수 묶음 176~192행 근처): `MD_HEAD_MARK_RE = re.compile(r"^#{1,6}(?=[ \t])", re.M)`. 주석: "Markdown heading marks at a line start (1-6 '#' then a space or tab). Removed only from the text a public file's narrow check sees, never from the text sent: a cache page head '## p1' is not a private folder name. Marks glued to text ('##name'), 7+ marks and '##' inside a line stay and are still checked."
2. 새 순수 함수 `narrow_check_text(text)` → `MD_HEAD_MARK_RE.sub("", text)`. 다른 일을 하지 않는다(`\r`·공백·대소문자 처리 없음).
3. `_load_public_files`의 좁은 규칙 줄(지금 1132행)을 `precheck_text(cfg, "", name + "\n" + narrow_check_text(text))`로 바꾼다. **`name`에는 적용하지 않는다.** `kept`에 넣는 글·`build_content`로 보내는 글·`public_file_chars` 계산은 원래 `text` 그대로다.
4. 그 밖의 줄은 바꾸지 않는다. 특히 `p1_tokens`·`precheck_text`·`check_packet`·`strip_image_read`·`_cache_text`·`build_content`·`count_quotes`·`base_meta`·`process_job`·`run_probe`와 '바꾸지 않는 것' 목록 전부. `Popen` 2개 그대로.

## 시험 (test_gemini_worker.py — 임시 폴더만)
- **고쳐도 되는 기존 시험(이 하나만)**: `Sub4PublicFileTests.test_page_head_hits_the_private_rule_known_limit`(3796행). 함수 이름은 그대로 두고(지운 시험 0), 주석을 '고친 뒤: 쪽 머리는 좁은 규칙에 걸리지 않는다'로 바꾸고 기대를 SUCCESS로 바꾼다(보낸 글에 `## p1` 줄이 그대로 있음, `public_files_dropped` = `[]`). 보고에 '옛 기대 → 새 기대'.
- 새 시험(`Sub4cHeadingTests` 또는 `Sub4PublicFileTests` 안, 기존 도우미 `cache`·`public`·`run_job`·`sent`·`assert_rejected` 재사용):
  1. 실제 모양 캐시(머리 줄 + `## p1` + 글 + `<!-- IMAGE_READ p1 -->` 블록 + `## p2` + 글)가 SUCCESS, 보낸 글에 `## p1`·`## p2` 줄이 바이트 그대로 있고 IMAGE_READ 블록은 없음, `public_file_chars`가 원래 글 기준(제목 표시를 지우기 전) 길이.
  2. `#`·`##`·`###`·`######` 뒤 빈칸, `##` 뒤 탭인 제목 줄이 든 public 자리 파일이 SUCCESS.
  3. 여전히 걸림(`PUBLIC_FILES_ALL_DROPPED`, `public_files_dropped` `[{"index": 1, "rules": ["P1_NARROW"]}]`) — 각 건은 subTest로 나누고 건 사이에 `jobs` 폴더를 지운다(기존 `test_cache_checks` 방식): ㉠ 줄 맨 앞 `##notes`(사적 조각 없이 `#` 뒤에 바로 글자 — 정규식 앞보기를 고정)와 줄 맨 앞 `##홍길동`(`PRIVATE_ROOT`의 조각) 둘 다 ㉡ `## ` 제목 안에 그 조각의 `#`를 뗀 이름이 든 줄 ㉢ 줄 중간의 `##`(예: `a ## b`) ㉣ `#` 7개 + 빈칸 ㉤ `## ` 제목 안에 `FAKE_USER`. 각각 따로 한 건씩.
  4. 제목 안의 계좌 모양 숫자(8자리 이상 연속)는 `P3_NARROW`로 여전히 빠짐.
  5. 두 파일 중 하나만 3의 줄을 가질 때 그 파일만 빠지고 다른 파일(쪽 머리만 있음)은 보내짐.
  6. 손으로 붙인 `public_text`에 `## p1` 줄이 있으면 지금처럼 `REJECTED_PRECHECK`·`precheck` `["P1_NARROW"]`(이 작업이 손 붙임 검사를 바꾸지 않았음을 고정). `check_packet` 경로라 `public_files_dropped`는 단언하지 않는다.
  7. `narrow_check_text` 단위: `"## p1\nx"` → `" p1\nx"`, `"##x"` 그대로, `"a ## b"` 그대로, `"####### x"` 그대로, `"x\n### y"` → `"x\n y"`, CRLF 글 `"a\r\n## p2\r\n"` → `"a\r\n p2\r\n"`.
  8. 소스 계약: `MD_HEAD_MARK_RE.pattern == r"^#{1,6}(?=[ \t])"`, `precheck_text`·`p1_tokens`·`check_packet` 소스에 `narrow_check_text`가 없음, `_load_public_files` 소스에 `narrow_check_text(text)`가 정확히 한 번, `Popen` 2개.
- 시험 표식에 권한 표지 글자를 쓰지 않는다. 실제 외부자료 폴더를 읽지 않는다.

## 지켜야 할 것
1. 허용 파일 3개 밖은 손대지 않는다. 켜기 파일·검수 기록·큐 폴더·state·probe 기록을 만들지 않는다.
2. 위 '바꾸지 않는 것'을 지킨다. `SETTINGS_SHA256` 단언 시험은 그대로 통과해야 한다.
3. agy·실제 Gemini·웹·`C:\gemini-work`·실제 외부자료 폴더에 손대지 않는다. Windows 작업 등록·실행, `--probe`·`--login` 실행, pip 설치 없음.
4. 키·비밀(.env*·토큰·계좌번호)을 읽지 않는다. 주문·키움·일지·원장·예약·정책·상태와 무관. auto_core.py 실행 금지. git은 status·diff·log만. `python -c` 쓰지 않음.
5. 시험 명령은 `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` 그대로. 전체 시험은 돌리지 않는다(파이프라인이 한다).
6. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 보고 docs/claude/gemini-sub4c-report.md
- (a) 바뀐 상수·함수·줄(파일:행) · (b) 새 시험 이름과 단언 요약, 바꾼 기존 시험 1개 '옛 기대 → 새 기대' · (c) 시험 결과 마지막 3줄, `git diff --ignore-cr-at-eol --stat`
- (d) 병합 뒤 순서(이 작업 밖): 사장실 재검수(실제 캐시 몇 개가 좁은 규칙을 통과하는지 읽기만으로 셈) → 파일 관문은 점검(-Probe)의 I12·I13 결과를 그대로 씀(이 작업은 probe를 바꾸지 않음).
- (e) 남는 한계: 손 붙임 `public_text`의 제목 줄은 여전히 걸림, 제목 안의 사적 조각은 걸림(의도), 줄 맨 앞 `#`가 글자에 붙은 줄이 있는 캐시 파일은 그 파일만 여전히 빠짐(의도).
- (a)에는 바뀐 뒤 행(좁은 규칙 줄·`precheck_text`·`base_meta`·`process_job`)도 적는다(연결표 행은 HEAD d1c2c91 기준).
- 수량·금액·키 값·사용자 이름·실제 경로의 사용자 부분을 적지 않는다. 권한 표지 문자열도 적지 않고 '권한 표지 4종 줄 변경 없음'이라고만 쓴다.

## 연결표

새 예약·새 산출 파일·새 meta 칸은 없다. 바뀌는 것은 cache 자리 파일이 좁은 규칙을 통과하는지뿐이다. 앞 지시문 `docs/claude/gemini-sub4b-builder-prompt.md` 연결표의 '허용 자리' 줄만 다시 적는다.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 허용 자리 ㉠ 외부자료 캐시(쪽 머리 `## pN`가 있는 .md) | 외부자료 폴더 `pdf_to_cache.py`(저장소 밖) — 워커 확인 `gemini_worker.py` `_cache_text` 1068~1081행(색인 sha256·대기 쪽) | 워커 `gemini_worker.py` `_load_public_files` 좁은 규칙 줄(1132행, 이 작업이 `narrow_check_text`를 끼움) → `precheck_text`(835~856행, 바꾸지 않음) | 쪽 머리만 있는 캐시 파일이 Gemini로 감 / 사적 조각·계좌 모양이 있으면 지금처럼 그 파일만 빠짐 | meta `precheck`·`public_files_dropped`(`base_meta` 559행~) → 요청 스레드(쪽지 `docs/claude/gemini-job-rules.md` 52행 '30분쯤 확인') | **끊김**(병합 전 — 지금은 cache 파일이 전부 빠짐) — 메울 변경: 이 작업 |
| meta `public_text_chars`·`public_file_chars` | 워커 `process_job`(1833~1929행, 바꾸지 않음) | 사전 등록 `docs/claude/gemini-sub-prereg-2026-12-03.md` 10-1 P2(128행) | 보낸 파일 글이 늘면 S4′ 이득 항이 늘어남(정의는 그대로 — 실제로 보낸 원래 글 길이) | 미달·자료 없음이면 NO_CHANGE(사전 등록 `docs/claude/gemini-sub-prereg-2026-12-03.md` 7행) | 연결(정의 불변, 이 작업은 값이 0이 아니게 만들 뿐) |

## Judge 확인 항목
1. diff가 허용 파일 3개뿐. `gemini-job-rules.md`·두 .ps1·설계·검수·사전 등록 문서·`gemini-sub4-report.md`·켜기 파일·큐 변경 없음.
2. `p1_tokens`·`precheck_text`·`has_account_shape`·P1~P4 낱말·`check_packet`·`build_content`·`process_job`·`run_probe`·설정 상수(SETTINGS·PUBLIC_*·PACKET_* 등)가 diff에 없음. 새 상수는 `MD_HEAD_MARK_RE` 하나뿐. `SETTINGS_SHA256` 단언 그대로 통과. `Popen` 2개.
3. `MD_HEAD_MARK_RE`가 줄 맨 앞 `#` 1~6개 + 빈칸/탭만 지우고, `narrow_check_text`가 `_load_public_files`의 좁은 규칙 입력에만 쓰이며 파일 이름·보내는 글·글자 수 계산에는 쓰이지 않음.
4. 시험: 쪽 머리 캐시 SUCCESS·보낸 글 바이트 그대로, 붙은 `##` 조각·제목 안 사적 이름·줄 중간 `##`·`#` 7개·제목 안 사용자 이름·계좌 모양이 여전히 빠짐, 손 붙임 `public_text`는 그대로 걸림, 단위·소스 계약 시험 있음.
5. 바꾼 기존 시험은 목록의 1개뿐(이름 그대로), 지운 시험 0, skip 추가 0, 새 실패 0.
6. 연결표 ②③⑤ 칸이 파일:줄 또는 '끊김(…)'이고 줄 번호가 HEAD d1c2c91 기준으로 맞음(바뀐 뒤 행은 보고 (a)). 보고서 (a)~(e) 있음, 표지 문자열·키·사용자 이름 없음.

```dev-run
{"task_id": "gemini-sub4c", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 120, "builder_timeout_min": 60, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gemini-sub4c-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "fix(gemini-sub4c): narrow check of a public file ignores markdown heading marks at line start so cache page heads no longer drop every cache file"}
```

조언 기록: 조언(Opus · medium, 주간 한도 경고로 Opus) 1번, 2026-12-03 19:2x KST — 결론 바뀜 0 · 정정 7(연결표 행 기준을 HEAD로 명시, ②⑤ 칸 파일:행, 시험 3㉠ `##notes` 추가, 좁은 규칙 행 범위 통일, Judge 2 새 상수 명시, subTest·jobs 지우기 안내, (e) 한계 1줄) · 미반영 0. 사전 등록 '6절 계산 불가면 미달' 문구는 원문에 없어 7행 문구로 바꿈. (작업자 약 121k 토큰·2분)

큐 올리기 보류(2026-12-03 19:2x KST): 같은 시각 사장 점검이 T0 FOLD(도구 목록 60개 그대로)라 파일 관문이 열릴 수 없다. 사장이 T0 뒤 길을 고른 뒤 올린다(병합 검수 16절).
