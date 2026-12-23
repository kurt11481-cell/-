---
id: ops-fixes
type: runbook
status: current
as_of: 2026-12-21
summary: 막혔다가 푼 방법 모음(방법만 — 규칙·권한·판정 아님). 오류 문구로 검색해서 쓴다. 원본은 저장소 docs/claude/ops-fixes.md, 프로젝트 "투자_V2" 문서 claude/ops-fixes.md는 사본.
consumer: 사장실 모든 스레드·Claude Code 세션(옛 Cowork 세션 포함, 막혔을 때 먼저 검색), 주간 팀장회의 법률팀(3회 이상 쓰인 항목 → 플레이북·규칙 후보)
source: 사장 결정 "결정 cs-1022b: 3 a, 5 a"(2026-10-22 14:02), docs/claude/claude-setup-tips-review-2026-10-22.md 6·7절
---

# 해결법 모음 (ops-fixes)

## 쓰는 법
- 막히면 먼저 이 파일에서 **오류 문구 그대로** 검색한다(예: `needs_device_approval`, `8005`).
- 새 항목: 도구 오류·거절·예상과 다른 결과를 **두 번 이상 시도해 풀었을 때** 그 세션 끝에 1항목 추가. 같은 증상이 있으면 새로 쓰지 않고 "확인"에 날짜를 더한다(쓰인 횟수 = 확인 날짜 수).
- 저장소 판을 고치면 프로젝트 문서 사본(claude/ops-fixes.md)도 같이 고친다.
- 60일 동안 확인이 없거나 도구가 바뀐 항목은 제목 앞에 "(옛것)". 확인 3회 이상 항목은 주간 팀장회의 법률팀이 플레이북·규칙 후보로 올린다.
- 금지: 권한·정책·판정을 바꾸는 문장, 비밀 값·계좌 값. 이 파일은 방법만 — 규칙과 부딪히면 규칙이 이긴다.
- 장애 대응 정본(2026-12-02 llm-wiki-1202, 사장 결정 카드 'A 있는 자리에서 줄이기'): 막힘 푸는 방법은 이 파일 한 곳에 둔다. 스레드 기억(실수 방지 메모)에만 있던 방법도 두 번 이상 쓰였으면 여기에 1항목으로 옮긴다. 개발 큐 run 원인은 아래 '개발 큐 교훈' 절.
- 함께 지키는 일(cs-1022b 5 a): 문서를 바꾼 Cowork 세션 끝(_pending 쓸 때)에 `python3 docs/claude/make-index.py` 실행 → docs/claude/INDEX-auto.md·INDEX-outputs-auto.md 갱신(_pending 목록에 두 파일 포함). workspace/outputs 아래 새 폴더를 만들면 README.md 1개(개요·상태·다음 할 일·관제판 작업 id).
  - 확인(2026-12-02, llm-wiki-1202): Cowork 세션이 사장실 스레드로 옮겨진 뒤 make-index.py를 돌리는 세션이 없다 — INDEX-auto.md 마지막 생성 2026-11-01(c8f3fe0). 전체 목록으로 믿지 말고 직접 검색한다(검토 문서 llm-wiki-review-2026-12-02.md 한계 줄).

## 항목 (증상 · 원인 · 해결 · 하지 말 것 · 근거 · 확인)

### F01 예약 작업 지시문 교체가 `needs_device_approval`
- 원인: PC가 필요한 예약 작업은 PC 데스크톱 앱 서명이 있어야 본문이 바뀐다. 이 호출은 아무것도 바꾸지 않음.
- 해결: 사장에게 "PC 데스크톱 앱에서 이 대화를 열고 '다시 시도'"를 요청 → 같은 본문으로 update_trigger 다시 → PC 승인 창. 교체 뒤 응답 본문을 바이트 대조(F03).
- 하지 말 것: 예약 작업 삭제 후 새로 만들기(실행 기록·PC 연결이 사라짐). 모델 변경은 이 경로로 안 됨.
- 근거: scheduled-prompts/README.md 2026-10-22 06:12 줄, iv-c1c2(2026-10-22). 확인: 2026-10-21, 2026-10-22

### F02 키움 조회 `8005` 인증 오류
- 원인: options에 profile·mode가 없으면 옛 토큰으로 호출됨.
- 해결: 모든 kiwoom_query options에 `"profile": "실전계좌", "mode": "real"`.
- 하지 말 것: auth·login·토큰 재발급(다른 작업 토큰을 무효화). 실패로 기록하고 계속.
- 근거: CLAUDE.md Kiwoom query rules(2026-10-07). 확인: 2026-10-07

### F03 예약 작업 본문이 승인본과 같은지 바이트로 확인하기
- 원인: list_triggers 응답은 화면 글로만 보여 해시를 바로 못 냄.
- 해결: 세션 기록 JSONL(/root/.claude/projects/<프로젝트>/<세션id>.jsonl)을 python으로 읽어 tool_result의 `derived_state.prompt`(현재 본문)와 tool_use의 `input.prompt`(보낸 본문)를 각각 sha256. 파일 쪽은 그대로 sha256.
- 근거: iv-c1c2 교체(2026-10-22 13:3x, 6f65c89b… 일치·1101af45… 일치). 확인: 2026-10-22

### F04 `list_triggers`가 몇 건만 주고 끝남
- 원인: 응답에 지시문 전문이 들어가 크기 때문에 2~19건에서 끊김.
- 해결: next_cursor가 없을 때까지 같은 인자로 계속 부른다. 특정 작업만 필요하면 recurring 필터를 쓰고 페이지를 넘긴다.
- 근거: ceo-weekly-meeting 지시문 5), 2026-10-22 조회(5페이지). 확인: 2026-10-17, 2026-10-22

### F05 예약 세션에서 device_bash의 `$HOME/mnt/<폴더>`가 안 보임
- 원인: 예약 실행 세션은 마운트가 없을 수 있음.
- 해결: 예약 작업은 device_list_dir·device_stage_files·device_commit_files만 쓴다(Cowork 대화 세션은 device_bash 가능).
- 근거: auto-core-alert.txt·ceo-weekly-meeting 지시문. 확인: 2026-10-19

### F06 저장소 파일 해시가 매번 다름(CRLF)
- 원인: Windows 저장소가 줄 끝을 CRLF로 바꿀 수 있음.
- 해결: 해시 전에 `tr -d '\r'` 또는 python `b.replace(b'\r\n',b'\n')`로 LF 정규화한 값으로 비교.
- 하지 말 것: 줄 끝 일괄 변환(증거 해시가 원본 바이트를 씀).
- 근거: CLAUDE.md Working rules, 통합 점검 로더 1단계. 확인: 2026-10-22

### F07 키움 해외 시세·일봉 `1903` "종목 정보가 없습니다"
- 원인: 거래소가 틀림.
- 해결: NASDAQ → NYSE → AMEX 순서로 다시.
- 근거: 현황판 마감 정리·관심 명단 재채점 지시문. 확인: 2026-10-10

### F08 키움 연속 조회 `429`
- 해결: 종목마다 `sleep 2`. 큰 결과는 "파일로 저장됨" 경로를 cp로 옮기고 원문을 대화에 붙이지 않는다.
- 근거: 관심 명단 주간 재채점 지시문 4). 확인: 2026-10-17

### F09 `device_commit_files`가 mtime으로 거절
- 원인: stage 뒤 PC 파일이 바뀜(사람이나 다른 작업이 고침).
- 해결: 다시 stage해서 새 내용 위에 병합한 뒤 기록. 
- 하지 말 것: force로 덮어쓰기.
- 근거: device_commit_files 설명, 관심 명단 지시문 7)㉯. 확인: 2026-10-17

### F10 python으로 파일을 다시 쓰다 빈 파일이 됨
- 원인: `open(p,'w', newline=...)`에 잘못된 값(heredoc 안 `'\\r\\n'` 이중 이스케이프) → 파일이 먼저 비워진 뒤 ValueError.
- 해결: 클라우드에서 전체 내용을 만들어 device_commit_files로 쓰거나, 쓰기 전에 원본을 임시 사본으로 복사. CRLF로 쓸 때는 따옴표 heredoc 안에서 `newline='\r\n'`(백슬래시 1개).
- 근거: claude-setup-tips-review-2026-10-22.md 수정 중(2026-10-22 14:0x, 즉시 복구). 확인: 2026-10-22

### F11 폴더 접근 요청이 "auto mode classifier … Cowork Folder Access"로 거절
- 원인: 자동 승인 검사가 넓은 폴더 요청을 막음.
- 해결: 사장이 PC 데스크톱 앱 "폴더 추가"로 직접 연결.
- 하지 말 것: 다른 도구로 우회.
- 근거: cs-1022 5절(2026-10-22 13:57). 확인: 2026-10-22

### F12 Notion 공개 페이지가 WebFetch로 안 열림
- 해결: 내장 브라우저로 열고, 본문이 화면에 안 나오면 javascript로 페이지의 /api/v3/loadPageChunk 응답을 읽는다(값이 value.value로 한 번 더 감싸짐).
- 근거: ext-three-links-review-2026-10-22.md. 확인: 2026-10-22

### F13 대시보드 화면 시험에서 저장소 가짜(stub)가 안 붙음
- 원인: Playwright add_init_script는 이동(goto) 때만 실행 — 첫 페이지 set_content에는 안 붙음.
- 해결: `page.goto('about:blank')` 뒤 `set_content`.
- 근거: iv-c1c2 1단계 시험(2026-10-22). 확인: 2026-10-22

### F14 ArtifactData `out_dir`로 받았는데 파일이 없어 보임
- 원인: `<out_dir>/<collection 경로>/<doc_id>.json`으로 하위 폴더에 저장됨.
- 해결: out_dir 아래 collection 이름 폴더(예 tasks/)를 본다.
- 근거: ceo-weekly-meeting 지시문 2), 2026-10-22 관제판 조회. 확인: 2026-10-22

### F15 runs 문서를 node로 시험할 때 JSON 구조가 다름
- 원인: 받은 문서가 `{"data": …}`로 감싸져 있을 때와 아닐 때가 있음.
- 해결: `(o => o.data || o)(…)`(python은 `o.get('data', o)`).
- 근거: iv-c1c2 시험(2026-10-22). 확인: 2026-10-22

### F16 대시보드(관제판·통합점검·현황판)를 고쳐 다시 올리기
- 해결: 먼저 Artifact read로 살아 있는 판을 읽고 그 파일 위에서 고친다. 게시 뒤 버전 id를 기록. 화면 시험은 375·1280px × 라이트·다크, 가로 넘침 0, 다른 칸 글자 동일 비교.
- 하지 말 것: 예전 로컬 사본으로 덮어쓰기. 디자인 규칙 artifact-design-rules-2026-10-14.md 무시.
- 근거: CLAUDE.md Working rules(Artifact page design), iv-c1c2. 확인: 2026-10-22

### F17 예약 지시문 안 스크립트를 AI가 다시 적다 틀림
- 해결: 스크립트를 저장소 파일로 빼고 sha256으로 고정(받은 뒤 `tr -d '\r'` → 해시 → 다르면 실행하지 않음).
- 근거: pb-r1(자동 운영 코어 결과 알림 v2.5, 2026-10-22). 확인: 2026-10-22

### F18 PC에 MCP(예: Desktop Commander)를 깔았는데 이 세션 도구 목록에 안 나옴
- 원인: Claude 앱 창만 닫으면 트레이에 남아 새 MCP 설정을 읽지 않음.
- 해결: 트레이 아이콘 오른쪽 클릭 → 종료 → 앱 다시 열기. 확인은 기기 정보(get_device_info)의 localMcpServers와 ToolSearch "+remote-devices Desktop_Commander".
- 참고: 설치 방법에 따라 같은 서버가 두 번 보일 수 있음(데스크톱 확장 판 + npx 판) — 설정 파일은 하나를 같이 씀.
- 근거: cs-pc-setup(2026-10-22 14:14~14:26). 확인: 2026-10-22

### F19 PC 앱에서 "폴더 추가"를 했는데 이 세션의 connectedFolders가 그대로
- 원인: 확인 필요 — 클라우드 세션(휴대폰·웹에서 시작해 PC에 연결된 대화)에는 PC 앱 폴더 추가가 반영되지 않는 것으로 보임. 세션 안 폴더 요청(device_request_folder_access)은 자동 승인 검사가 거절(F11).
- 해결(대신 쓰는 길): Desktop Commander(allowedDirectories 빈 배열 = 전체)로 PC 파일·PowerShell을 쓴다. 연결 폴더가 꼭 필요한 일(device_stage_files·device_commit_files, 예약 작업 폴더)은 기존 연결 폴더 안에서 한다.
- 하지 말 것: 같은 추가를 반복 요청(사장 손만 늘어남).
- 근거: cs-pc-setup(2026-10-22 14:44·14:47 두 번, get_device_info 변화 없음). 확인: 2026-10-22

### F20 `device_commit_files`가 "written"인데 기기에는 앞 판이 들어감
- 원인: 커밋 도구는 세션 저장 파일에서 읽어, /mnt/project-files의 같은 경로를 방금 다시 쓴 내용이 몇 초 늦게 반영된다.
- 해결: 고친 판은 **새 파일 이름**으로 /mnt/project-files에 쓰고 그 경로로 커밋한다. 커밋 뒤 device_bash로 sha256·크기·grep(내 줄과 남의 최근 줄 둘 다)을 다시 읽는다. 공유 문서(active-decisions.md 등)는 저장 직전에 다시 stage해 해시가 그대로인지 본다.
- 하지 말 것: "written"만 믿기.
- 근거: 원장 반영 스레드(2026-10-27 13:2x·19:1x·21:1x KST), '사장 전용 회사 운영 대시보드 만들기' 스레드(2026-12-01 09:21~09:23 KST, 240,960→242,017 B), llm-wiki-1202(2026-12-02, 10,463→11,901 B). 확인: 2026-10-27, 2026-12-01, 2026-12-02

### F21 문서 자동 커밋 로그 `STOP … git commit failed (exit 1)`
- 원인: 같은 실행의 앞 커밋에 그 파일이 이미 담겨 커밋할 차이가 없음('no changes added to commit'). 내용 손실 아님.
- 해결: 로그에서 'no changes added' 줄을 찾고 `git show HEAD:<파일>`로 내용이 들어갔는지 본다. 들어갔으면 사장 조치로 올리지 않는다.
- 근거: workspace/outputs/docs-commit/2026-11-30.log 126·265·361행(obs-shrink-1130·video-ideas-1130·wtwarn-1127-merged-1130). 확인: 2026-12-01

### F22 device_bash가 120초 시간 초과(저장소 전체 검색)
- 원인: 회사PC 저장소는 네트워크 마운트라 `find .`·폴더 전체 grep이 느리다.
- 해결: `git grep`, `git log -- <경로>`, 좁힌 폴더(`docs/claude/`)와 파일 이름으로만 찾는다. 경로 끝에 `/`를 붙인다.
- 근거: llm-wiki-1202 조사(2026-12-02, `find .` 시간 초과 → 좁힌 경로·git 명령으로 풀림). 확인: 2026-12-02

## 개발 큐 교훈 (2026-12-02 추가, harness2-rules-1202)
개발 큐 run이 재시도·BLOCKED·STOP·Judge FAIL로 끝났을 때 원인을 꼬리표 하나로 남기는 장부. 방법만 적는다(규칙·권한·판정 아님).
- 적는 때: 개발 큐 결과를 읽은 스레드가 그 원인이 처음이면 새 항목, 이미 있으면 그 항목 '실행 id'·'확인'에 덧붙인다(쓰인 횟수 = 실행 id 수).
- 같은 꼬리표가 3회가 되면 tools/dev_pipeline/builder-rules.md(Builder용) 또는 README.md '## 지시문'(작성자용) 줄 후보로 올린다. tools/는 보호 경로라 사장 직접 입력 → 수동 경로로만 바뀐다.
- 새 지시문을 쓸 때 이 절을 먼저 읽는다(2026-12-21 고침, harness-light-1221 S6). 설명 글은 목표 · 완료 기준(`## Judge 확인 항목`) · 경계(allowed_paths·하지 않음) 세 칸으로 쓰고, 단계 순서는 순서가 중요할 때만 적는다. tools/dev_pipeline/README.md 19~20행이 요구하는 칸(테스트·보고 위치·`## 연결표`·dev-run 블록)은 그대로 둔다. 참고 크기 12KB — 상한이 아니다. 넘으면 지시문 머리에 사유 한 줄.
  - 옮겨 적지 않는 것: '승격'이 병합 커밋으로 공통 규칙에 들어간 항목만. 지금은 D01(builder-rules.md 10행)·D02(builder-rules.md 9행)·D03(README.md 19행), 셋 다 8f11549(2026-12-02). Builder는 builder-rules.md를, 지시문 작성자는 README.md를 이미 읽는다. 단 D03 '덧붙임'(12/10, 구조 개수·소스 sha256·'없어야 한다' 단언까지 git grep)은 README에 없으므로 맞으면 계속 옮겨 적는다.
  - 계속 옮겨 적는 것: 승격이 '후보'뿐인 항목(D04~D08 등)은 맞으면 지시문 '## 지켜야 할 것'과 '## Judge 확인 항목'에 옮겨 적는다.
  - 예외: Sonnet Builder가 도는 지시문은 세 칸 줄이기와 옮겨 적기 생략을 쓰지 않는다 — 맞는 항목을 D01~D03까지 모두 옮겨 적는다(낮은 모델은 짧은 하네스에서 결과가 나빴던 외부 실험, harness-lightening-proposal-2026-12-21.md 4절 S6).
  - 재기: 4주 앞뒤로 지시문 평균 크기와 2차 Judge 비율을 비교하고, 나빠지면 이 줄을 되돌린다(같은 문서 4절 '재는 것'). 크기와 재시도율의 관계는 아직 안 쟀다(확인 필요).
  - 검사 횟수(2026-12-22 추가, opus56-playbook-1222): 파이프라인으로 도는 **Opus Builder** 지시문의 '## 지켜야 할 것'에 이 문단을 넣는다 — "바꾼 코드와 그 코드를 부르는 기존 시험만 돌리되, 이 지시문에 '큰 시험'으로 적힌 파일은 파이프라인에 맡긴다(수정 회차에 그 안의 시험이 실패했을 때만 돌린다). 스키마를 건드렸으면 스키마 감사도 돌린다. 고친 뒤와 수정 회차(fix-N.md)에는 실패했던 시험을 반드시 다시 돌린다. 전체 시험은 파이프라인이 돌리므로 돌리지 않는다. 시키지 않은 성능 측정·옛판 비교와, 파일이 안 바뀐 통과 시험 다시 돌리기는 하지 않는다. 다른 할 일이 보이면 보고에 목록으로만 적는다. 재현이 어려운 버그·자료 이전·동시 실행·회복 처리는 필요한 만큼 확인한다." 수동 경로(K3) Builder·Judge·Sonnet Builder에는 넣지 않는다. 지시문을 쓰는 사람은 D04에 해당하는 큰 시험 파일 이름을 함께 적는다. 되돌림 조건은 opus56-playbook-review-2026-12-22.md 6절.
  - 실제 모델(2026-12-22 추가, 같은 근거): 결과를 읽을 때 builder-N.json·judge-N.json의 modelUsage를 본다. 주 모델이 claude-opus-5-6이 아니면 기록하고, Judge의 주 모델이 Opus 계열이 아니거나 modelUsage가 없으면 병합을 멈추고 사장에게 알려 답을 기다린다(보조로 찍히는 Haiku는 정상).
- 형식: `### Dnn <원인 꼬리표>` — 언제 → 이렇게 · 실행 id · 원문 · 확인 날짜.

### D01 report-marker-literal (보고·주석에 권한 표지 이름을 글자 그대로 씀)
- 언제: 보고 머리말에 "권한 표지는 바뀌지 않음"을 쓰면서 표지 이름을 그대로 적음 → 추가된 줄로 잡혀 class가 authority로 올라가고 Judge FAIL.
- 이렇게: 보고에는 '권한 표지 줄 변경 없음'처럼 풀어 쓴다. 표지 이름 목록은 tools/dev_pipeline/README.md '권한 경로' 절.
- 실행 id: d10-spy, state-fixture2, first-collect, bar-isolate
- 원문: workspace/outputs/dev-runs/<id>/judge-1.json(min_fixes·G8 FAIL 근거)
- 승격: 3회 넘음 → builder-rules.md 줄 후보(harness2-rules-1202). 확인: 2026-12-02

### D02 core-ascii (scripts/ 파이썬에 한글)
- 언제: manage-us-stock-strategy/scripts/ 바로 아래 .py에 한글 주석·문자열을 넣음 → 전체 시험 새 실패(test_python_core_is_ascii_only, test_v25_ui_07_core_python_ascii).
- 이렇게: 그 폴더 .py는 주석·문자열까지 ASCII만. 한글 문구가 필요하면 문서·보고·자산 파일에 둔다.
- 실행 id: evo-s1, postapply-d4, llm-iccheck
- 원문: workspace/outputs/dev-runs/<id>/checks-1.json reasons
- 승격: 3회 → builder-rules.md 줄 후보(harness2-rules-1202). 확인: 2026-12-02

### D03 pinned-test-outside-scope (기대값·골든·해시 고정 파일이 allowed_paths 밖)
- 언제: 바꿀 값의 기대값·골든 해시·sha256을 가진 기존 테스트·점검 파일이 allowed_paths에 없음 → Builder BLOCKED.
- 이렇게: 지시문 쓰기 전에 바꿀 값·함수 이름으로 `git grep` 해 그런 파일을 찾고, 정확한 경로로 allowed_paths에 넣거나(보호·권한 경로면 못 넣음) 범위를 줄인다.
- 실행 id: dst-label, enter-window, enter-window2, recon-cap, t2rc-corefix, t2rc-eq-none, gemini-hk3b1, gemini-hk3c2
- 덧붙임(2026-12-10, README 19행 뒤에도 2번 재발 — Judge 전 BLOCKED라 Builder 비용 $14.8만 쓰고 끝남): 바꿀 값뿐 아니라 ① 바뀌는 구조의 개수(AST로 센 Popen·호출 수) ② 소스 sha256 고정 ③ 새로 넣는 키·글자를 '없어야 한다'고 단언하는 시험(예: 새 기록 키 open_vault ↔ 10294행 'vault' 글자 부재 단언)까지 `git grep`한다 — 새 이름의 부분 글자로도 찾는다.
- 원문: workspace/outputs/dev-runs/<id>/result.json reasons
- 승격: 3회 넘음 → tools/dev_pipeline/README.md 19행에 반영됨(8f11549, 2026-12-02). 확인: 2026-12-10

### D07 link-table-cell-citation (지시문·보고 연결표 칸에 파일:줄·trig id·'끊김(…)'이 없음)
- 언제: 지시문 '## 연결표'의 ②③⑤ 칸(또는 보고에 옮긴 표)에 근거 줄 없이 설명만 씀 → Judge G9 FAIL, 재시도 1번(Builder+Judge)을 씀.
- 이렇게: 칸마다 원문 파일:줄 또는 trig id를 적고, 못 적으면 '끊김(메울 변경 · 승인 경로)' 형식으로 쓴다(analysis-linkage-map-2026-10-05.md 1절 8번·32행). 보고 표로 옮길 때도 같은 형식. 올리기 전 fable-advisor 1번 형식 점검에서 이 칸을 본다.
- 실행 id: llm-news(11/18), core-timeout, gemini-hk3c3
- 원문: workspace/outputs/dev-runs/<id>/judge-1.parsed.json G9 · min_fixes
- 승격: 3회 → README.md '## 지시문' 줄 후보(tools/ 보호 — 사장 직접 입력 → 수동 경로). 확인: 2026-12-10

### D08 unrelated-reformat (지시와 관계없는 줄의 공백·줄바꿈을 바꿈)
- 언제: Builder가 손댈 필요 없는 줄(예: gemini_worker.py 1407행 `FACT_KEYS = (` → `FACT_KEYS =(`)을 바꿈 → Judge G2(범위)·G8 FAIL. 다음 지시문이 그 줄을 짚지 않아 연속 2번 같은 줄로 FAIL.
- 이렇게: 지시문 '## 지켜야 할 것'에 "지시와 관계없는 줄은 공백 하나도 바꾸지 않는다. 보고에 git diff --stat과 바뀐 hunk 줄 범위를 출력 그대로"를 넣는다. 앞 회차 Judge가 짚은 줄은 다음 지시문에 '바이트 그대로 둘 줄'로 줄 번호와 원문을 적는다.
- 실행 id: gemini-hk3a3, gemini-hk3a4
- 원문: workspace/outputs/dev-runs/<id>/judge-1.parsed.json G2 · min_fixes
- 승격: 3회 → builder-rules.md 줄 후보. 확인: 2026-12-10

### D04 big-target-test (대상 시험에 큰 시험 파일을 적음 — 시간만 두 배)
- 언제: dev-run 블록 target_tests에 test_gemini_worker*.py처럼 오래 걸리는 큰 파일을 적음 → 같은 시험이 대상 시험과 전체 시험에서 두 번 돌아 회차마다 약 19분(병합 재시험 약 21분)을 더 쓰고, 대상 시험 제한 30분(devpipe.py 73행)에 가까워진다(12/7 1,163~1,287초).
- 이렇게: 그 작업의 새·바뀐 시험만 담은 작은 새 시험 파일(예: test_gemini_<작업 id>.py)을 allowed_paths에 넣고 target_tests에 그 파일만 적는다. 큰 파일은 전체 시험이 돌리므로 검증은 그대로다. 기존 시험 파일을 나누거나 시험을 옮기지 않는다(파일별 시험 수 감소 = TEST_DEFS_DECREASED, devpipe.py 716~731행).
- 실행 id: gemini-hk3a, gemini-hk3a2, gemini-hk3a3 (12/7 사례, 시간 낭비만 — 실패 아님)
- 원문: workspace/outputs/dev-runs/<id>/attempt-1/target-1.err 'Ran' 줄, docs/claude/dev-queue-speed-proposal-2026-12-08.md 4절 C0
- 승격: 3회 → README.md '## 지시문' 줄 후보. 확인: 2026-12-08

### D05 big-file-append (큰 파일에 새 기능을 계속 덧붙임 — 넣을 자리를 지시문에 안 적음)
- 언제: 지시문이 '어느 파일·모듈에 넣는지'를 적지 않으면 Builder가 이미 큰 파일에 함수를 덧붙인다 → 다음 작업마다 그 파일 전체를 읽고 고려해야 해 시간·토큰이 는다(외부 글 B와 같은 현상). 예: scripts/gemini_worker.py 12/3 첫 커밋 뒤 21커밋 만에 7,926줄.
- 이렇게(사장 지침 2026-12-10 '코드는 기능·역할별 모듈화, 설계는 확장성 먼저 대화로'의 적용법 — 수치는 제안값): 지시문 '## 지켜야 할 것'에 넣을 자리(파일·모듈 이름)를 적고 새 파일 경로를 allowed_paths에 넣는다. 2,000줄(제안값)을 넘는 파일에는 새 기능을 덧붙이지 않고 새 모듈로 낸다. 새 모듈은 manage-us-stock-strategy/scripts/ 바로 아래에 두고 하위 폴더를 만들지 않는다(ASCII 시험·권한 glob이 '바로 아래'만 봄, builder-rules.md 9행·authority-paths.txt 4행). 옮기기만 하는 작업과 동작을 바꾸는 작업은 한 지시문에 섞지 않고, 원래 파일이 옮긴 이름을 다시 내보내 기존 시험·import를 그대로 둔다.
- 예외: ① 권한 경로 파일(authority-paths.txt, 예 36행 portfolio_decision_dashboard.py)을 나누는 것은 authority 작업 — 새 파일 경로를 권한 목록에 먼저 올린다(tools/ 수동 경로·사장 승인). ② gemini_worker.py는 시범 관문이 그 파일 하나의 sha256만 보므로(2446~2448·2641~2642행) 관문 해시를 먼저 넓히기 전에는 나누지 않는다. ③ 시험 파일은 나누지 않는다(D04). ④ 새 프로그램·큰 기능은 지시문 전에 설계 문서에 기능 목록·모듈 경계·나중에 붙을 기능을 적는다(지침 7절 ① 설계).
- 실행 id: gemini-hk2a, gemini-hk2b2a, gemini-hk2b2b (같은 파일에 덧붙인 예 — 비용 실측은 확인 필요)
- 원문: docs/claude/build-scale-review-2026-12-10.md 3·5절
- 승격: 3회 → README.md '## 지시문' 줄 후보. 확인: 2026-12-10

### D06 source-text-pinned-test (시험이 소스 글자·줄 순서·들여쓰기를 단언 — 구현 고정)
- 언제: 새 시험이 inspect.getsource로 특정 줄의 들여쓰기·바로 다음 줄 여부·글자 그대로를 단언 → 기능이 같아도 줄만 옮기면 깨져 다음 작업마다 시험을 고쳐 쓴다(외부 글 A와 같은 현상). 예: test_gemini_worker.py 5723~5740행, '(old:' 주석 184줄·getsource 69줄.
- 이렇게: 새 시험은 입력→출력·쓴 파일·오류 코드·판정 값을 단언한다. 소스 글자 단언은 '금지 동작이 없음'을 확인할 때만 쓴다(예: 3635~3642행 listdir·unlink 금지). 기존 소스 고정 시험을 바꿀 때는 같은 파일·같은 개수로 동작 시험으로 교체한다(지우지 않는다 — TEST_DEFS_DECREASED·RAN_DECREASED).
- 실행 id: gemini-hk2a, gemini-hk2b2a, gemini-hk2b2b (시험 주석의 old 기록)
- 원문: manage-us-stock-strategy/tests/test_gemini_worker.py 5723~5740행, docs/claude/build-scale-review-2026-12-10.md 3절
- 승격: 3회 → builder-rules.md 줄 후보(Judge G6에는 넣지 않음 — 애매한 기준은 한 번뿐인 재시도를 태움, judge-prompt 37행·README 91행). 확인: 2026-12-10

### D09 plant-a-bug (돈·안전 조건의 시험이 조건을 깨도 통과함)
- 언제: 돈·주문·한도·권한 조건을 새로 넣거나 바꾸는 지시문에만. 시험 통과만으로는 그 조건을 실제로 지키는지 모른다.
- 이렇게: ① 지시문을 쓸 때 "이 조건을 다 지키면서도 틀린 결과를 내는 구현이 있나"를 묻고 답 한 줄을 '## 지켜야 할 것'에 적는다(여러 건이 겹칠 때·값이 없을 때를 먼저 본다). ② Builder가 핵심 조건 줄을 일부러 깨 대상 시험이 실패하는지 보고, 편집으로 되돌린 뒤(git checkout·stash 금지 — 커밋 전 작업이 지워진다) 그 시험을 다시 돌려 통과를 확인한다. 보고에 깬 줄의 원문·깬 글·되돌린 글, 실패 출력, 통과 출력을 붙인다. 파이프라인은 가장 큰 조건 1개만, 수동 경로(K3)는 새 조건마다 1번. 파이프라인 Judge는 붙은 출력과 되돌린 줄을 읽어 확인하고, K3 Judge는 필요하면 직접 돌린다.
- 실행 id: 없음(12/23 사본 시험). 선례 redesign-t1-builder-report-2026-10-10.md 167행
- 원문: docs/claude/rattle-review-2026-12-23.md 2·3절
- 승격: 3회 → README.md '## 지시문' 줄 후보. 확인: 2026-12-23

## 지시 불이행 장부 (2026-12-21 추가, harness-light-1221 Q3)
Claude가 적힌 지시를 지키지 않은 일을 한 줄씩 남기는 장부. 방법만 적는다(규칙·권한·판정 아님). 목적은 '지시를 무시하게 바뀌었나'를 기록으로 답하는 것 — 지금은 세는 장부가 없어 앞뒤를 비교할 수 없었다(harness-lightening-proposal-2026-12-21.md 5절).
- 적는 때: 불이행을 본 스레드·Judge·재검토가 그 세션 끝에 1줄. 개발 큐 run 원인이면 위 '개발 큐 교훈'에도 적고 여기에는 꼬리표(Dnn)만 단다. 플랫폼 안전장치가 사장 지시를 막은 일은 불이행이 아니다 — 기존 F 항목(F01·F11)에 '확인'을 더한다.
- 칸: 날짜(KST) · 모델 · Claude Code 판 · 어디 적힌 지시(지침/CLAUDE.md/지시문/대화) · 무엇을 어겼나 · 결과. 모르는 칸은 '확인 필요'.
- 비교 기준일(공식 변경, Claude Code CHANGELOG): 2.1.347 = 2026-12-15 KST(CLAUDE_CONFIG_DIR을 쓰면 ~/.claude 지시를 안 읽음) · 2.1.348 = 2026-12-16 KST(자동 기억 MEMORY.md는 '꼭 따를 지시'가 아님). 이 날짜 앞뒤 건수를 비교한다.
- 회사PC 지시 경로 확인(2026-12-21, Q0, 읽기만): CLAUDE_CONFIG_DIR은 사용자·시스템 환경 변수 모두 없음. ~/.claude/CLAUDE.md는 graphify 호출 3줄뿐(231B). 저장소용 자동 기억(~/.claude/projects/E-----------------/memory, 13개)에 투자_V2 안전·승인 규칙은 없음 — K3 원격 실행 막힘 우회·출력 양식 위치·모드 메모 같은 작업 메모만 있다. 그래서 두 공식 변경으로 빠지는 투자_V2 규칙은 확인된 것이 없다.
- 4주 뒤(2027-01-18 무렵) 건수를 harness-light-1221 '재는 것'에 넣는다. 나빠지면 줄인 지침·지시문 항목을 되돌린다.

| 날짜 | 모델 | 판 | 어디 적힌 지시 | 무엇을 어겼나 | 결과 · 원문 |
|---|---|---|---|---|---|
| 2026-10-27 | 확인 필요 | 확인 필요 | 지침 3절(셸은 읽기만) | 회사PC 셸에서 python3 실행 2번, VM /tmp 임시 파일 4개 만들고 지움 | 저장소·정책 쓰기·키움 호출 없음 · flow-attention-review-2026-10-27.md:150 |
| 2026-12-16 무렵 | 확인 필요 | 확인 필요 | 개발 큐 지시문(`python -c` 금지) | Builder가 1번 어김, 스스로 보고 | 무해, Judge PASS · gemini-d2hold-judge-report.md:114 |
| 2026-12-07~09 | 확인 필요 | 확인 필요 | 지시문 범위(allowed 변경만) | 지시와 무관한 줄 공백을 바꿈(2 run) | Judge G2·G8 FAIL · D08 |
| ~2026-12-02 | 확인 필요 | 확인 필요 | 규칙이 지시문에 없었음(시험만 봄) | scripts/ 파이썬에 한글(3 run) | 전체 시험 새 실패 → builder-rules 9행으로 승격 · D02 |
| 2026-10-25~28 | 확인 필요 | 확인 필요 | 사장실 운영 규칙(대화) | 결과 늦게 읽음, 기억으로 답함, '썼다'고 했으나 미반영 | 운영 실수 · 사장실 기억 ceo-room-ops-rules(원문 스레드 안 엶 — 확인 필요) |
| (참고) 2026-10-22 | — | — | 사장 대화 지시 | 불이행 아님: 폴더 접근·예약 교체가 플랫폼 자동 판정·기기 서명에 막힘 | 설계대로 · F01·F11 |
