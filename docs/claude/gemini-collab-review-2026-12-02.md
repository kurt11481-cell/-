# Gemini 협업 방안·도구 4종·구글 드라이브 사장실 검토 (2026-12-02 KST)

- 작성: 사장실 회사PC 스레드 'Gemini 협업 도구 도입 검토', 2026-12-02 16시대 KST
- 입력: docs/claude/gemini-tools-review-2026-12-02.md(이하 '앞 문서', 파일 시각 2026-12-02 16:11 KST, 대화형 세션 작성) + 이번 웹 재확인 + 사장 추가 요청(구글 드라이브, 16:19 KST)
- 성격: 검토·제안. 정책·상태·권한·예약·코드 변경 없음. 사장 결정 아님.

## 0. 부딪히는 결정·선례 (먼저 읽기)

| 선례 | 위치 | 이번 검토와의 관계 |
|---|---|---|
| Harness2 도입 검토 '도구는 들이지 않고 생각만 옮긴다' (12/2) | 프로젝트 파일 tool-review/harness2-review-2026-12-02.md 3·7절, active-decisions.md 212행 | 같은 원칙. 충돌 없음 |
| 사장 "chatgpt는 안쓰고 있음" (11/01) | 프로젝트 기억 chatgpt-not-used(사장 메시지 2026-11-01 13:21 KST) | **정리 후보** — 저장소 AGENTS.md 21~28행(Codex용)이 `E:\사업\##금동한\chatgpt md_주식\`의 manifest·Codex 지침을 읽으라고 안내한다. 그 폴더가 지금도 쓰이는지는 확인 필요. Antigravity는 AGENTS.md를 자동으로 읽으므로(2절) Gemini가 Codex용 문장(runtime 상태 갱신 허용, 저장소 밖 경로 안내, 이름이 든 경로)을 제 규칙으로 받는다 |
| pvault: A·ext-1027 — 외부 투자 글은 가설 등급, 외부 주장 원장 경로 재사용, 원장 쓰기는 사장실 회사PC 스레드도 가능 (10/27) | active-decisions.md 49·50행 | Gemini 조사 결과도 이 경로로 받는다. 원장은 06:40 통합 점검이 읽으므로 코어 입력 길에 간접으로 닿는다 → 외부 강도 0 유지 |
| auto-core의 LLM 입력은 06:40 통합점검 research-record 하나뿐 | CLAUDE.md 67~68행 | Gemini 문장을 코어·카드 근거로 직접 넣지 않는다 |
| 수동 경로 보호 대상(AGENTS.md 등) | CLAUDE.md 150~154행 | AGENTS.md 수정은 수동 경로. GEMINI.md·.agents는 목록에 글자로 없으므로 AGENTS.md와 같은 급으로 다루자는 것이 이 문서의 제안 |

## 1. 결론

투자_V2 저장소(회사PC 코덱스저장소)에는 **어떤 도구도 붙이지 않는다(NO_CHANGE)**. Gemini는 **저장소 밖에서 '조사 출발점·반론 담당'으로만 쓰고(REUSE)**, 결과는 지금 있는 외부자료 → 원장 경로로 받는다. 새 도구·새 키·새 예약이 필요 없다. 구글 드라이브는 저장소 이전이 아니라 공개 자료 보관·Gemini 우체통으로 쓴다(7절).

| 도구 | 판정 | 핵심 이유 (이번 확인) |
|---|---|---|
| Antigravity | 투자_V2 저장소에는 **열지 않음**. 개인 시험은 조건부(아래) | 저장소 AGENTS.md 자동 로드 · Windows 샌드박스는 Win11 24H2+2026년 8월 업데이트 필요 · .env 차단은 '터미널 샌드박스' 기준, 파일 도구 차단은 확인 필요 · 도구 안에서 도는 Claude는 CLAUDE.md·.claude 차단을 따른다는 보장 없음(앞 문서 4절 2) |
| Orca | **도입 안 함** | 공식 문서: 새 실행에 Claude `--dangerously-skip-permissions`, Gemini `--yolo`를 미리 채움, 채팅 기본 권한 'Full access'. Manual로 바꿀 수는 있으나 기본값이 위험 쪽이고 새 에이전트마다 다시 확인해야 함 |
| herdr | **도입 안 함** | GUI 앱은 있으나 소켓 API로 `agent.prompt`·`agent.send_keys`·`pane.send_text`(글자 대신 쳐 넣기)가 가능하고 인증 규정을 못 찾음 → 사장이 직접 친 말과 기계가 넣은 말을 가를 수 없어 '사장 직접 입력 = 확인' 규칙(CLAUDE.md 29~31행)과 부딪힘 |
| t3-code | **보류** | 나이틀리 시험판만·처음 1회 터미널 로그인 필요(앞 문서). 이번 검색으로 공식 최신판 확인 못함. 저장소에는 열지 않음 |

Antigravity 개인 시험 조건(하려면): 저장소와 그 윗폴더가 아닌 **빈 새 폴더**에서만, 프리셋 Request Review, Turbo·Auto·Claude Code 설정 가져오기·MCP 연결 금지, Antigravity 안의 Claude 모델로 투자 작업 금지. 회사PC(키움 MCP 있음)에 설치할지는 사장이 정한다.

## 2. 이번 웹 재확인 (2026-12-02 KST, 공식 페이지 본문)

- Neon: 유료 AI Pro에서 Antigravity(앱·CLI·IDE 확장)에 Gemini 4 Neon 포함, 체험판 제외 — discuss.ai.google.dev 공지·antigravity.google 블로그. Gemini 앱에도 Pro·Ultra 대상. 사용량 숫자는 확인 필요.
- Antigravity 규칙 파일: 작업 폴더부터 저장소 루트까지 `AGENTS.md`·`GEMINI.md`·`.agents/rules/*.md`를 합쳐 읽음 — /docs/rules. 저장소에 AGENTS.md(192행) 있음, GEMINI.md·.agents 없음(12/2 확인).
- Antigravity 샌드박스: 기본 'Default'는 터미널 명령을 샌드박스에서 실행, `.env`·`~/.ssh`·`~/.git-credentials` 기본 차단. Windows는 'Windows 11 24H2 이상 + 2026년 8월 업데이트 이후' 필요, 없으면 'Request Review'로 내려감 — /docs/sandbox. 회사PC Windows 판 확인 필요.
- Antigravity 권한: Turbo = 제한 없음·전체 파일, Default 파일 접근 = 작업 폴더+임시 폴더 — /docs/permissions. 작업 폴더 안 .env를 파일 읽기 도구로 읽는 것까지 막는지는 못 찾음(확인 필요).
- Orca: "Orca pre-fills each supported CLI's permission-bypass flag for new launches", 바꾸려면 Settings → Agents → Agent Permissions → Manual — orca.dev/docs/agents/supported. "Orca's default chat permission is Full access" — orca.dev/docs/bots/security.
- herdr: 소켓 API 메서드에 `agent.prompt`·`agent.send_keys`·`pane.send_text` — herdr.dev/docs/socket-api. 인증 규정 못 찾음(확인 필요).

## 3. 외부 AI에 보내면 안 되는 것

🔴 하지 않는다:
- 계좌번호·보유 수량·현금·평단·주문표·대조 기록·LATEST_DECISION.json 등 계좌 상태
- .env·토큰·API 키, 사장 개인정보(이름·연락처·주소, 이름이 든 폴더 경로 포함)
- Antigravity의 Claude Code 설정 가져오기 — 회사PC Claude 설정에는 키움 MCP가 붙어 있어 함께 넘어갈 수 있다(범위 확인 필요)
- Orca·herdr로 Claude·Gemini를 권한 확인 없이 돌리기

🟡 조건부:
- 문서를 통째로 보내지 않는다. 스레드가 만든 **'질문 꾸러미'(필요한 발췌 + 질문 문장) 1개**만 보내고, 이름이 든 경로·계좌 별칭·보유 여부·평단·정책 문턱값·메시지 ID를 지운다. 사장은 붙여넣기만 한다.
- 종목 이름·공개 시장 자료 질문은 문제없음.
- Gemini 앱(개인 계정) 대화가 저장·학습에 쓰이는지와 끄는 법은 확인 필요 — 쓰기 전에 사장 계정 'Gemini 앱 활동' 설정을 본다.

## 4. 협업 아이디어 (투자_V2용, 새 도구 없이)

```
사장이 Gemini 앱(Neon)·Deep Research에 질문 (공개 자료·질문 꾸러미만)
  ↓
결과를 PDF로 저장 → 외부자료 폴더(chatgpt_종목분석결과\외부자료)
  ↓
사장실 스레드 "외부자료 새 PDF 처리해줘" (external-pdf-intake)
  ↓
스레드가 SEC·공식 원문으로 다시 확인한 주장만 원장 후보(한 번에 최대 3건), 나머지는 R0 한 줄
  ↓
사장 선택 카드 수락 → 원장 등록(가설 등급, 외부 강도 0)
```

| # | 아이디어 | 쓰는 곳 | 판단 순서 | 비고 |
|---|---|---|---|---|
| 1 | **Deep Research로 종목·섹터 조사** | 어디를 볼지 알려 주는 조사 출발점 | REUSE (pvault 경로) | Gemini 문장은 카드 근거가 아님. 원문 재확인한 것만 원장 후보 |
| 2 | **반론 담당**: 큰 일 설계안의 질문 꾸러미를 Neon에 주고 "결론을 뒤집을 근거 3개"만 받기 | 전략·설계 문서 검수 보조 | REUSE | 이득 = 검수자가 모두 Claude 계열이라 다른 회사 모델의 겹치지 않는 눈. 사장이 원할 때만 쓰는 선택 작업. 사장이 답을 스레드에 붙여넣으면 스레드가 자료로만 읽고 지적별 반영/보류 카드. Fable 검수·Judge를 대신하지 않음. **3회 써서 '반영' 0건이면 그만둔다** |
| 3 | **다툼 있는 결정 때 바깥 목소리**: decision-council에 Gemini 반론을 자료로 붙임 | K3·go/no-go 같은 결정 | REUSE (decision-council 스킬) | 승인 아님, 자료 |
| 4 | **어긋남 찾기**: 같은 공개 사실 질문을 Gemini에도 물어 답이 다르면 스레드가 공식 원문을 다시 확인 | 수치·일정 사실 확인 | REUSE | Gemini 답은 재확인 계기일 뿐 근거 아님 |
| 5 | NotebookLM으로 사장 제공 책·영상 요약 | 공부 자료 | 선례 확인 필요 | yt-dlp 자막 절차·책 자료(ta-stats-book-1118)와 겹치는지 먼저 확인 |
| 6 | 드라이브 우체통(앞 문서 5절 1) | 2·3번 결과를 받는 곳 | REUSE에 가까움 | 사장실에 Google Drive 커넥터가 있어 돌아오는 길은 읽기만으로 됨. 2번을 몇 번 써 본 뒤 붙임 |
| 7 | Gemini API를 예약·코어에 연결 | — | ADD — 권하지 않음 | 새 키(.env)·새 LLM 입력 → 헌법·K3 절차. 이득 근거 없음 |

## 5. Antigravity를 나중에 투자_V2 저장소에 열려면 (지금은 아님)

1. AGENTS.md 21~28행 정리 또는 GEMINI.md 신설 — 수동 경로(Builder worktree → 별도 Judge → 사장 결정).
2. 회사PC Windows가 샌드박스 조건을 맞는지 확인.
3. .env 파일 도구 차단 여부를 가짜 이름 파일로 시험(비밀 파일은 열지 않음).
4. 프리셋 Request Review 고정, Claude Code 설정 가져오기 안 씀, 키움 MCP 미연결.
5. 연결표(analysis-linkage-map 1절 8항) 첨부, 동시 개발 3개·권한 변경 1개 상한에 포함.

## 6. 결론을 바꿀 조건 (1줄)

Antigravity가 작업 폴더 .env를 파일 도구에서도 막는 것이 공식 확인되고, 회사PC가 Windows 샌드박스 조건을 맞고, 사장이 AGENTS.md 정리를 승인하면 5절 순서로 '읽기·검토 전용' 시범을 다시 본다.

## 7. 추가 요청: 구글 드라이브로 데이터 옮기기 (사장 12/2 16:19 KST)

### 7-1. 결론
**투자_V2 저장소와 예약이 읽는 폴더는 드라이브로 옮기지 않는다(NO_CHANGE).** 드라이브는 ① 투자 밖 개인 자료 ② 공개 자료(외부자료 PDF·책) 사본 ③ Gemini 협업 우체통으로 쓴다(REUSE — Gemini 앱·NotebookLM이 드라이브를 바로 읽고, 사장실에는 Google Drive 커넥터가 있다).

### 7-2. 확인한 사실
- 용량: 2026-04 보도로 AI Pro 저장 공간 2TB → 5TB(Drive·Photos·Gmail 공유). 한국 요금제 실제 용량은 사장 Google One 화면으로 확인 필요.
- 코드 사본: 작업 브랜치 codex/master-recovery-expansion은 GitHub origin에 있다(origin 최신 78d4758, 2026-12-01 23:30 KST, 로컬이 2커밋 앞섬). **코드·docs는 이미 PC 밖에 사본이 있다.**
- 빈 곳: .gitignore 6~31행으로 .env*, workspace/private_inputs/broker_snapshots, workspace/state/point_in_time_context, portfolio_state.json 등 **비밀·계좌·상태 자료는 git에 안 올라가 PC에만 있다.** 크기는 확인 필요.
- 저장소 루트에 `.env.local`이 있다(이름만 확인, 내용은 읽지 않음).

### 7-3. 옮기지 않는 이유

```
저장소를 드라이브 폴더로 옮김
  ↓
예약·코어에 적힌 E:\사업\##금동한\코덱스저장소 경로가 바뀜 → 예약마다 지시문 변경 승인 필요(지침 4절)
  ↓
.git 내부 파일을 동기화 프로그램이 함께 건드림 → 잠금 파일·색인 충돌 위험(일반적 위험, 이 PC에서 시험 안 함)
  ↓
.env.local·계좌 스냅숏·대조 기록이 구글 서버로 올라감 → 비밀·계좌 자료 외부 보관(🔴)
  ↓
'스트리밍' 방식이면 예약 실행 때 파일이 PC에 없을 수 있음 → 아침 코어 실패 위험(확인 필요)
```

### 7-4. 옮길 것 / 두는 것

| 구분 | 대상 | 판단 |
|---|---|---|
| 두는 것 | 코덱스저장소 전체(.git·tools·docs·workspace) | 경로·git·비밀 때문에 PC에 둠. 코드는 GitHub 사본 있음 |
| 두는 것 | .env*, workspace/private_inputs, broker 스냅숏, state, 대조·결정 일지 | 비밀·계좌 자료 — 클라우드에 올리지 않음 |
| 두는 것 | 예약이 읽는 폴더(SAVE_REPORT 등), Obsidian 시스템 기록 경로 | 예약 경로 고정 |
| 복사만 | 외부자료 PDF·책·강의 자료 등 공개 자료 | 외부자료 처리 스킬이 읽는 폴더라 원본 위치는 그대로, 드라이브엔 사본 |
| 옮겨도 됨 | 투자 밖 개인 파일(사진·문서) | 사장 개인 판단 |
| 확인 뒤 | 투자_V2_옛프로젝트_백업_2026-10-25 | 비밀·계좌번호가 섞였는지 먼저 확인 필요 |
| 새로 만들기 | 드라이브 'AI협업' 폴더 | Gemini 결과 받는 우체통(4절 6번) |

### 7-5. 남은 빈 곳 (별도 안건)
비밀·계좌·상태 자료의 PC 밖 백업이 지금 없다. 드라이브에 그대로 올리면 🔴이므로, 하려면 외장 디스크 또는 암호화 백업을 따로 검토한다. 새 예약이 필요하면 지침 4절(예약 변경 승인·연결표) 절차를 따른다.

## 8. 출처

- 앞 문서: docs/claude/gemini-tools-review-2026-12-02.md (1~71행)
- https://discuss.ai.google.dev/t/gemini-4-neon-and-orchestrator-neon-are-now-available-in-google-antigravity/202301
- https://antigravity.google/blog/gemini-4-neon-in-google-antigravity/
- https://antigravity.google/docs/rules · /docs/sandbox · /docs/permissions
- https://orca.dev/docs/agents/supported · https://orca.dev/docs/bots/security
- https://herdr.dev/docs/socket-api/
- 드라이브 용량: https://www.techradar.com/ai-platforms-assistants/google-has-doubled-its-storage-allowance-for-its-ai-pro-plan-and-its-just-one-upped-chatgpt-heres-how-they-compare · https://www.digitaltrends.com/computing/google-raises-storage-to-5tb-at-no-extra-cost-if-you-already-pay-for-ai-pro/
- 저장소: CLAUDE.md 29~31·65~68·150~154행, AGENTS.md 1~28행, .gitignore 6~31행, active-decisions.md 49·50·212행

## 9. 재검토 기록
조언(Fable) 8건 — 결론 바뀜 1(아이디어 1번 쓰는 곳) · 정정 7 · 미반영 0 (작업자 약 126k 토큰, 5.6분). 이후 7절(드라이브)은 조언 뒤 추가 — 조언 생략(같은 원칙의 짧은 추가, 새 판정은 NO_CHANGE뿐).

## 10. 추가 질문: 모델 수준과 'Claude 머리 + Gemini 서브 작업자' (사장 12/2 16:39 KST)

### 10-1. 모델 수준 (Artificial Analysis 종합 지능 지수, 12/2 열람, 제3자 측정)
| 모델 | 지수(가장 높은 설정) | 시간·비용 | AI Pro에서 |
|---|---|---|---|
| Gemini 4 Neon | 62 (Xhigh) | Low 3.7분·$0.88/과제 | 포함(유료, 체험판 제외) |
| Gemini 4 Carbon | 60 (High) | Medium 27.1분·$6.59/과제 — 느리고 비쌈 | 포함(유료) |
| Gemini 4 Hydrogen | 54 (Xhigh) | Low 1.5분·$0.37/과제 — 가장 빠르고 쌈 | 포함(무료 판에도 있음) |
| 참고: Claude Opus 5.5 | 59 (Max) | Low 3.0분·$0.98 | — |
| 참고: Claude Sonnet 5.5 | 55 (Max) | Low 2.6분·$0.51 | — |
Fable 5.2 비교는 확인 필요. 지수는 일반 과제 평균이라 우리 일(규칙 지키기·한국어 보고)의 실제 품질은 확인 필요. Antigravity AI Pro에는 Claude Sonnet·Opus 5.5(thinking)도 들어 있다(antigravity.google/pricing).

### 10-2. 서브 작업자 구조 — 판단
- 가능성: Antigravity CLI `agy -p "<지시>" --model gemini-4-hydrogen-medium`로 한 번 묻고 답을 받는 '헤드리스' 실행이 공식 지원된다(antigravity.google/docs/cli/headless). 기본 권한은 request-review라 도구 사용이 필요한 일은 멈춘다 → 글 읽고 쓰는 일만 맞다. 비TTY에서 멈추는 버그 보고(github google-antigravity/antigravity-cli #318)가 있다(현재 판 확인 필요).
- 토큰 분산 효과: Gemini 사용량은 Claude 한도와 따로 잡혀 실제로 Claude 몫이 줄어든다. 다만 Claude가 지시문을 쓰고 결과를 검수하는 비용이 남으므로, '출력이 길고 검수가 짧은 일'만 이득이다.
- 막히는 점: ① 사장실 스레드는 셸이 읽기만이라 agy를 직접 부를 수 없다(지침 3절) → 개발 큐처럼 PC 스크립트·예약으로 돌려야 하고 tools/·예약 변경 승인 절차가 든다 ② Gemini가 읽는 것은 모두 구글로 간다(3절 위험) ③ 저장소에서 돌리면 AGENTS.md를 자동으로 읽는다.
- REUSE 먼저: Claude 안의 싼 작업자(Haiku test-runner 등, CLAUDE.md 125행)와 Anthropic API 시범(llm-pdfcmp 등)이 이미 같은 역할의 일부를 한다. 이것과 겹치지 않는 일을 골라야 한다.

### 10-3. 맡길 일 / 맡기지 않을 일
- 맡김(공개 자료·출력 길고 검수 짧음): 공개 웹·PDF 1차 요약, 외부 글·영상 자막 정리, 긴 문서의 쉬운 말 다듬기 초안, 같은 사실 교차 질문(4절 4번).
- 맡기지 않음: 코드·규칙 파일 수정, 투자 판단·카드 근거, 계좌·주문·대조 자료, 승인·결정, 저장소 파일을 통째로 읽히는 일.

### 10-4. 다음 (큰 일 세 걸음)
설계(Fable 새 스레드) → 구현(개발 큐: 저장소 밖 빈 폴더에서 agy 헤드리스를 부르는 스크립트, 공개 자료 작업 큐, 연결표) → 검수. 시범 2주, 잣대 = Claude 주간 사용률 변화와 Gemini 결과 반려율(30% 넘으면 중단). 조언 생략(방향 답, 설계는 새 스레드에서 Fable이 함).

### 10-5. 사장 지시: 서브 작업자 모델 (2026-12-02 16:42 KST, 사장 스레드 직접 입력 "gemini 서브 작업자는 neon과 hydrogen을 사용하라.")
- Hydrogen: 양이 많고 쉬운 일(공개 웹·PDF 1차 요약, 외부 글 정리, 쉬운 말 다듬기 초안).
- Neon: 판단이 조금 드는 일(반론 3개 받기, 같은 사실 교차 질문).
- Carbon은 쓰지 않는다(느리고 비쌈, 10-1). 진행 방식(설계 스레드/손으로 1주/보류)은 사장 선택 카드 대기.
- 진행 방식: 사장 결정 카드 '손으로 1주 먼저 써보기'(2026-12-02 16:48 KST) → gemini-hand-trial-2026-12-02.md.
- 2026-12-02 16:49 KST 사장 "A안으로 바꿔줘." → 손 시험 취소, Fable 설계 스레드로 진행.
