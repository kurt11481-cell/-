# Gemini(Neon) 협업 도구 검토 — herdr · t3-code · Orca · Antigravity (2026-12-02)

- 작성: 대화형 Claude Code 세션(일반, 사장실 스레드 아님), 2026-12-02 KST
- 목적: 사장이 Claude Max에 Google AI Pro를 더해 Gemini 4 Neon과 협업하는 방안을 사장실 프로젝트에서 별도 검토할 때, 같은 조사를 반복하지 않도록 넘기는 자료
- 성격: 조사·비교 자료. 정책·상태·권한·예약 작업·코드 변경 없음. 승인 기록이 아니며, 어떤 도구 도입도 결정되지 않았다.
- 사장 선호(이 세션에서 사장이 직접 말함): 비개발자, CLI보다 GUI, 결정은 마우스로 고르는 선택 카드

## 1. 결론

- 추천(투자 밖 프로젝트 기준): **Claude 데스크톱 앱 + Antigravity 앱 나란히**. 결정·승인은 Claude 앱 선택 카드, 검토·시안은 Antigravity(Neon). 선택 카드와 투자_V2 안전 설정(CLAUDE.md, .claude/settings.json 차단)이 유지되는 유일한 조합.
- 투자_V2에 붙이는 일은 이 세션에서 판단하지 않았다. 사장실 스레드 판단 사항(4절).

## 2. 도구 비교 (공식 페이지 기준, 2026-12-02 열람)

| 도구 | 화면 | Windows | Neon 연결 | 성숙도 | 안전 관련 |
|---|---|---|---|---|---|
| Antigravity | GUI 앱(+CLI `agy`, IDE 확장) | Win10/11 x64·ARM64 | 직접. AI Pro 유료에서 Neon·Carbon·Hydrogen, Claude Sonnet 5.5·Opus 5.5(thinking)도 제공 | 다운로드 링크 빌드 2.37.0 | 권한 프리셋 Request Review / Default(샌드박스) / Auto / Turbo, Deny>Ask>Allow 목록. 계획 카드 Proceed 버튼·인라인 댓글. 클릭식 객관식 질문은 문서에 없음 |
| Orca | GUI 데스크톱(에이전트는 내장 터미널/채팅 UI) | 설치 파일 있음, SignPath 서명 | Antigravity 지원(auto-setup·accounts), Gemini CLI도 목록에 있음 | v1.4.286 (2026-12-01), 매일 배포, MIT, 무료 | **기본값이 권한 우회**(Claude `--dangerously-skip-permissions`, Codex bypass, Gemini `--yolo`), Bots 기본 "Full access". 설정 → Agents → Agent Permissions "Manual" 필수 |
| t3-code | GUI 데스크톱(+CLI, 폰 앱) | 설치 있음(winget/scoop), 서명 여부 미기재 | Antigravity provider 지원. 각 에이전트 CLI를 설치·로그인해야 함(처음 1회 터미널) | 나이틀리 시험판만(v0.1.14-nightly, 2026-12-02), MIT | "Permission modes"·폰 승인 언급, 세부 미확인. 스레드 중 모델 변경·작업 넘기기 지원 |
| herdr | TUI(터미널) + 별도 GUI 데스크톱 앱(herdr-core) | TUI 네이티브(ConPTY), 데스크톱 Win x64 | Antigravity CLI·Gemini CLI 감지(Gemini는 "state only, less tested") | TUI v0.9.5, Apache-2.0, 무료 | 소켓 API로 에이전트끼리 지시(`agent.prompt` 등) — **인증 규정 없음**. 데스크톱 앱 텔레메트리 기본 켬(2차 자료). 바이너리 미서명(2차 자료) |

참고: Gemini CLI의 AI Pro 로그인 경로는 2026-06-18 중단됐다는 2차 보고(dev.to)가 있으나 Antigravity는 `oauth-personal` 로그인을 공식 지원하므로 Neon 사용에는 Antigravity 경로를 쓰면 된다.

## 3. 처음 판단 정정 기록 (같은 세션 안)

| 도구 | 처음 판단 | 재검토 | 이유 | 원문 |
|---|---|---|---|---|
| herdr | 명령어 창 전용 → 제외 | GUI 데스크톱 앱 있음. 다만 자동 지시 인증 없음 → 투자_V2 부적합 유지 | 처음엔 검색 요약만 봄 | herdr.dev, herdr.dev/docs/agents/, flaviocopes.com/herdr/ |
| Orca | Gemini CLI 로그인 문제로 보류 | Antigravity 직접 지원 → 구독으로 Neon 가능. 기본 권한 우회가 새 위험 | 공식 문서 열람 | orca.dev/docs/agents/supported, orca.dev/docs/bots/security |
| t3-code | 알파, Windows 확인 필요 | Windows 설치 있음, 나이틀리 시험판만, 초기 CLI 로그인 필요 | 공식 README·releases | github.com/pingdotgg/t3code |
| Antigravity | 한도만 확인 | Windows 지원, AI Pro에 Neon+Claude 5.5, Claude Code 설정 가져오기, 규칙 파일 AGENTS.md/GEMINI.md/.agents/rules | 공식 docs·pricing | antigravity.google/pricing, /docs/* |

## 4. 투자_V2에 붙일 때 사장실이 판단할 규칙 (CLAUDE.md 기준, 권한을 넓히지 않음)

1. Antigravity는 저장소의 AGENTS.md·GEMINI.md·.agents/rules/*.md를 읽는다. Gemini용 규칙 파일 신설·변경은 보호 경로(AGENTS.md 등) → 수동 절차(Builder worktree → 별도 Judge → 사장 결정).
2. Antigravity·Orca 안에서 돌리는 Claude는 CLAUDE.md와 .claude/settings.json 차단(예: auto_core.py 명령 거부)을 따른다는 보장이 없다. 주문 금지·apply 금지·비밀값 금지가 자동으로 걸리지 않는다.
3. 키움 MCP를 Gemini/Antigravity에 연결하지 않는다. .env 차단 여부는 공식 문서에서 확인하지 못함(확인 필요).
4. Gemini 결과는 참고(locator)일 뿐. auto-core의 LLM 입력은 06:40 통합점검 research-record 하나뿐이라, Gemini를 투자 근거·조사 기록에 넣으려면 별도 승인(예약 작업 변경 포함 시 그 절차).
5. Antigravity·Orca·t3-code 채팅의 말은 승인 장소가 아니다(Hard safety, Change classes).
6. 새 기능으로 붙이면 analysis-linkage-map 1절 8항 연결표(셀 2·3·5 인용) 첨부.
7. 동시 개발 작업 3개 상한·권한 변경 1개 상한에 포함된다.

## 5. 협업 방안 (이 세션에서 제안, 미결정)

1. 드라이브 우체통 교차 검토: Claude 초안 → 구글 드라이브 'AI협업' 폴더 → Gemini 앱(Neon) 검토를 문서로 저장 → Claude가 Drive 커넥터로 읽고 지적마다 선택 카드(반영/보류). 외부 업로드라 민감 자료(계좌·보유·고객 자료)는 제외.
2. 두 안 비교 카드: 같은 과제를 둘에게 → 미리보기 카드로 A/B/섞기 선택.
3. Gemini 조사 담당: Deep Research·NotebookLM 보고서 → Claude가 원문 확인 후 반영.
4. Antigravity 화면 시안 → 미리보기 카드로 선택.
5. (나중) 투자_V2 설계안 사본에 Neon 반론만 받기 — 4절 규칙 적용.

## 6. 확인 필요 (미해결)

- t3-code permission-modes 문서(GUI 승인 방식)
- Orca 병렬 비교 레시피(orca.dev/docs/recipes/parallel-agents)
- Antigravity 샌드박스의 .gitignore·.env 차단 여부(/docs/sandbox 미열람)
- herdr 데스크톱 앱 세부(텔레메트리·서명)는 2차 자료(flaviocopes)뿐
- Antigravity에 클릭식 객관식 질문 기능 존재 여부
- AI Pro 정확한 사용량 수치(공식 페이지에 숫자 없음, 5시간 갱신·주간 한도만 명시)

바뀔 조건: t3-code 정식판 출시, Antigravity 선택 카드 기능 확인, Orca 기본 권한 정책 변경.

## 7. 출처

- Antigravity: https://antigravity.google/pricing · /docs/getting-started · /docs/permissions · /docs/agent-settings · /docs/rules · /docs/artifact-review · /docs/mcp · /docs/plans · /blog/gemini-4-neon-in-google-antigravity
- Orca: https://github.com/stablyai/orca · /releases · https://orca.dev/docs/agents/supported · https://orca.dev/docs/bots/security · https://orca.dev/docs/model/worktrees
- t3-code: https://github.com/pingdotgg/t3code · /releases
- herdr: https://github.com/herdrdev/herdr · /releases · https://herdr.dev/ · https://herdr.dev/docs/agents/ · https://herdr.dev/docs/socket-api/ · https://flaviocopes.com/herdr/
- Neon: https://9to5google.com/2026/11/18/gemini-4-neon-announcement/
- Gemini CLI 로그인 보고(2차): https://dev.to/owen_fox/gemini-cli-free-tier-shut-down-6-fixes-that-work-2026-26hc

검토 완결: 원문 확인 23/30쪽(웹 읽기 도구) · 내장 재검토 0회 · 미해결 6 · 자료 시점 2026-12-02 KST · 바뀔 조건 6절
