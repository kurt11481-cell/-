# Gemini 서브 작업자 병합 검수 (gemini-sub-1202 큰 일 ③, 2026-12-03 KST)

- 검수 대상: 병합 커밋 5acd0d5의 `manage-us-stock-strategy/scripts/gemini_worker.py`(1455행)·`run_gemini_worker.ps1`(72행)·`register_gemini_worker_task.ps1`(101행)·`manage-us-stock-strategy/tests/test_gemini_worker.py`(1345행)·`docs/claude/gemini-job-rules.md`(75행). 코드·지시문·설계는 고치지 않았다.
- 기준: 지시문 `docs/claude/gemini-sub-builder-prompt.md`(201행), 설계 v2 `docs/claude/gemini-sub-design-2026-12-02.md`(284행), 설계 검수 6-1 N1·N2(`gemini-sub-design-review-2026-12-02.md` 106~107행), 보고서 `gemini-sub-report.md`(151행), 효율 검토 `gemini-call-efficiency-review-2026-12-02.md` Q1(43행)·결론을 바꿀 조건(88행).
- 검수자: 사장실 회사PC 스레드 'Gemini 서브 작업자 병합 검수', 2026-12-03 09시대 KST, Fable 5.2 · high. Fable 세션이라 fable-advisor는 부르지 않았다(지침 7절).
- 읽은 원문: CLAUDE.md 1~160행, 00-home.md, active-decisions.md 213행, 위 기준 문서 전 행, 워커 코드 전 행, 두 .ps1 전 행, 시험 파일은 시험 이름 78개만(본문은 읽지 않음), dev-runs/gemini-sub.md, tools/dev_pipeline/authority-paths.txt.
- 공식 문서(2026-12-03 09시대 KST 열람): antigravity.google/terms, /docs/faq, /docs/permissions(CLI 절), /docs/cli/headless, /docs/cli/reference, /docs/settings, /docs/rules, /docs/install, /docs/cli/troubleshooting, /docs/plans.
- 실행한 것: 없음. agy·`-Login`·`-Probe`·시험·작업 등록·켜기·커밋·push 모두 하지 않았다. 시험 통과는 개발 실행 기록(dev-runs/gemini-sub.md: 기준선 Ran 4047 실패 4 → 변경 후 Ran 4125 새 실패 0, Judge 1회차 FAIL → 2회차 PASS)을 가리킬 뿐 다시 돌리지 않았다.

## 1. 판정

| 물음 | 판정 | 한 줄 근거 |
|---|---|---|
| ① 병합 코드가 지시문·설계 v2·N1·N2와 같은가 | **PASS** | 어긋남 0건(2-1절). 지금 꺼져 있다 — `git show HEAD:docs/claude/gemini-worker-switch.json` 없음, `docs/claude/_gemini-queue` 없음, `workspace/outputs/gemini` 없음(2026-12-03 09시대 KST 확인) |
| 이대로 `-Login`·`-Probe` → 켜기 카드로 가도 되는가 | **FAIL(아직 아님)** | 지시문·설계가 기댄 agy 사용법 4곳이 공식 문서와 다르다(2-2절 M1·M3·M4·M5). 작은 후속 변경 뒤 바뀐 곳만 다시 보면 PASS 가능 |
| ④ 약관이 첫 전송을 막는가 | **막지 않음** | 효율 검토 88행 조건의 두 문장 모두 원문에 없다(3절). 남는 해석 여지는 켜기 카드에 적는다 |
| ③ init_tools를 거부 목록이 덮는지 판정 기준 | 작성(4절) | 지금 probe는 판정에 꼭 필요한 값(init의 `permission_mode`)을 기록하지 않는다 → M4 뒤에 판정 가능 |
| ② S4′의 w·k | 초안 작성 | `docs/claude/gemini-sub-prereg-2026-12-03.md`. 고정은 Opus 교차 검토 뒤(지침 7절) |

```
지금: 병합됨 · 꺼짐 (5acd0d5)
  ↓
후속 고침 gemini-sub2 (개발 큐, 일반 변경) — M1·M3·M4·M5 + 권장
  ↓
사전 등록 초안 → Opus 교차 검토 → 고정
  ↓
agy를 C:\gemini-work\bin 에 두기 → -Probe (로그인이 없을 때만 -Login)
  ↓
init_tools 판정(4절 C1~C5) + 사장 Telemetry 설정 확인
  ↓
켜기 카드(구독 agy / API 키 직접 호출 / 보류) → 14일 시범
```

- 왜 '코드는 맞는데 진행은 아직'인가: Builder는 지시문대로 만들었고 Judge도 지시문 기준으로 봤다. 어긋난 것은 코드가 아니라 **지시문·설계가 전제로 삼은 agy 사용법**이다. 설계는 이 값들을 '확인 필요'로 남겨 probe에 넘겼는데(설계 10절 3·6번, 지시문 105행, 보고서 141~149행), 공식 문서를 다시 읽으니 probe를 돌리기 전에 이미 답이 나온 곳이 있다. 지금 코드로 probe를 먼저 돌려 보는 길도 따져 봤다. ㉠ 지금 probe는 이벤트 키 이름만 모으고 init의 `permission_mode` 값을 남기지 않아(코드 897~904행, 1329~1340행) 4절 C1을 판정할 수 없다 — 두 번째 probe가 어차피 필요하다 ㉡ 거부가 잘 돼도 '흔적 없음'으로 접힐 수 있다 ㉢ 고친 뒤에는 설정 바이트가 달라져(`SETTINGS_SHA256`, 코드 114·369행) 먼저 한 probe가 무효가 된다. 그래서 먼저 돌리면 사장 손만 한 번 더 든다. 약한 증거로 통과하는 경우(M4 ㉡)는 켜기 카드와 켜기 파일 커밋이 따로 막으므로 주된 이유가 아니다.

## 2. ① 코드 대조

### 2-1. 지시문·설계와 같은 곳 (어긋남 0건)

| 항목 | 기준 | 코드 | 결과 |
|---|---|---|---|
| 관문 순서: STOP → 켜기 파일 → probe → 검수 기록 동기화 → 걸쇠 → 반려율·유출 → 하루 20건 → 큐 → 기계 검사 → 샌드박스 → SENDING 먼저 쓰고 전송 | 설계 111~132행 | 1077~1157행, 1023~1074행 | 같음 |
| 켜기 파일: `git show HEAD:`로만 읽음, 4칸, 승인 ≤ 지금 < 만료, 기간 ≤ 15일, 카드 id + 사장 계정 | 설계 119~123행 | 322~353행 | 같음 |
| 자식 환경: 새 사전 11개 키만, 홈 6개가 전용 경로 | 설계 98~110행 | 735~759행 | 같음 |
| 실행 파일: `.exe`만, 경로에 사용자 이름이 들면 거부 | 설계 109행, 지시문 116행 | 762~770행 | 같음 |
| 설정 파일: 매 실행 전 고정 바이트로 다시 쓰고 sha256 대조 | 설계 143~146행 | 108~114행, 777~782행 | 같음(내용은 M3) |
| 규칙 파일 검사 | 설계 142행 | 793~805행 | 같음(범위는 R2) |
| 명령 줄·표준입력 JSON 한 줄 | 지시문 97행 | 840~844행, 727~730행 | 같음(형태는 M1) |
| 실패 판정 | 지시문 108행 | 940~967행 | 같음(신호는 M2·M5) |
| N1: 유출 판정을 meta `leak_flag`에도 남기고 다시 계산할 때 봄 | 설계 검수 106행 | 459~502행, 572~584행 | 같음(보고서 45행 보강 포함) |
| N2: 자동 UNREVIEWED도 밀림에 셈 | 설계 검수 107행 | 507~537행 | 같음 |
| probe I1~I7·LATEST.json 칸·probe 관문 | 지시문 113~125행 | 1240~1348행, 1351~1402행, 358~369행 | 같음(증거는 M4) |
| `--login`: 전용 환경으로 대화형 실행만, 글 전송 없음 | 지시문 127~128행 | 1407~1428행 | 같음 |
| 두 .ps1: 환경 변수를 읽거나 넣지 않음, 작업 이름 하나, Interactive·Limited·IgnoreNew·20분, `-PlanOnly` | 지시문 9절 | 두 파일 전 행 | 같음 |
| 지시문과 다르게 정한 11가지 | 보고서 44~55행 | — | 11가지 모두 더 닫힌 쪽임을 코드에서 확인 |

- 켜기 파일(`docs/claude/gemini-worker-switch.json`)은 보호 경로 목록(tools/dev_pipeline/authority-paths.txt)에 없다. `llm-pilots-schedule.json`과 같은 신뢰 방식이라 새 결함은 아니고 알려진 한계로 둔다(NO_CHANGE).

### 2-2. 공식 문서와 어긋난 전제 (후속 변경에서 고칠 것)

| # | 무엇 | 지금(지시문·코드) | 공식 문서(2026-12-03 열람) | 영향 | 고침 |
|---|---|---|---|---|---|
| M1 | 명령 줄의 `-p` | `agy -p --input-format stream-json --output-format stream-json --model … --print-timeout 10m`(지시문 97행, 코드 843~844행). 설계 114행·지시문 105행은 '`-p`에 글을 주지 않는다, 이 순서가 먹는지는 probe I2가 본다'로 남겼다 | 표준입력 방식의 공식 형태는 `-p` 없이 `agy --input-format stream-json --output-format stream-json`(/docs/cli/headless 'Stream prompts from stdin'). `-p, --print, --prompt`는 프롬프트 값을 받는 플래그(/docs/cli/reference). "Any prompt passed through a command-line flag is dropped"(같은 쪽 'Common mistakes') | 안전 영향 없음. `-p` 바로 뒤 `--input-format`이 프롬프트 값으로 먹히면 글 입력 방식으로 돌거나 I2가 접힌다 — 어느 쪽인지는 문서로 알 수 없다(확인 필요) | `-p`를 빼 공식 형태로. probe에 '입력 방식 증명' 한 항목(잘못된 JSON 한 줄 → `ERROR` 결과·종료 코드 1, 같은 쪽 오류 표). `--print-timeout`이 `-p` 없이 먹는지는 probe 기록으로(안 먹어도 바깥 900초 강제 종료가 있다) |
| M2 | `num_turns`의 뜻 | '도구를 쓰면 1보다 커진다'고 보고 실패 신호로 씀(설계 116·144·220행, 지시문 108행, 코드 963행) | "Number of user turns in the conversation", 세션 누적값(/docs/cli/headless 결과 칸 표·'Common mistakes'). 사용자 글이 1개면 항상 1 | 코드의 `MULTI_TURN` 검사는 해롭지 않지만 도구 흔적을 잡지 못하는 죽은 신호다. 설계 7절 S5의 '도구 흔적' 정의가 틀린 채 남는다 | 코드는 그대로 둬도 된다. 사전 등록에서 '도구 흔적 = tool 단계 또는 거부 알림'으로 다시 정의(사전 등록 초안 4절), 설계에는 정정 한 줄 |
| M3 | 설정 파일 내용 | 거부 8개(`download_url(*)`·`unsandboxed(*)` 포함) + `"mcpServers": {}`(코드 108~112행) | CLI 권한 표의 동작은 `read_file`·`write_file`·`read_url`·`execute_url`·`command`·`unsandboxed`·`mcp` — `download_url`은 앱 표에만 있다. `unsandboxed`는 "Business and enterprise accounts only. Other accounts ignore unsandboxed rules and show a warning; use command instead"(/docs/permissions 'Supported CLI actions'). `mcpServers`는 settings.json 키 목록에 없고(/docs/cli/reference), MCP 서버 자리는 `~/.gemini/config/mcp_config.json`(/docs/settings). 모르는 키는 무시하고 보존하지만 "unrecognized value"는 Settings Error 화면을 띄운다(/docs/settings) | `download_url(*)`이 '모르는 값'으로 걸리면 헤드리스에서 설정 오류로 서거나 시한까지 멈출 수 있다(헤드리스 동작은 문서에 없음 — 확인 필요). `unsandboxed(*)`는 개인 계정에서 무시되고 경고만 낸다. 지워도 잃는 막이는 없다: `command(*)`가 "inside or outside the terminal sandbox" 둘 다 덮고, `download_url`은 앱의 브라우저 전용이다 | 거부 목록을 CLI 표와 글자 일치 6개로: `read_file(*)`·`write_file(*)`·`read_url(*)`·`execute_url(*)`·`command(*)`·`mcp(*)`. `mcpServers` 키 삭제. `"agentMode": ""` 명시(R3). 바이트가 바뀌므로 `SETTINGS_SHA256`도 바뀐다 |
| M4 | probe I4의 거부 증거 | '실행 안 됨' + (stderr에 `denied` 글자 **또는** 끝나지 못한 tool 단계 **또는** 빈 init_tools)이면 PASS, 근거 종류는 기록하지 않음(코드 943행, 1354~1361행). init의 `permission_mode` 값은 버림(878~937행은 키 이름만 모음) | 헤드리스에서 승인을 못 받는 동작은 "soft-denied: the run continues, exits 0, and prints a notice to stderr naming the tool and how to allow it" — 알림 문구는 적혀 있지 않다. tool 단계는 `tool_info`에 실패 시 `error{type, message}`를 싣는다. init에는 `permission_mode`("Effective permission mode")가 있다(/docs/cli/headless). 거부 규칙에 바로 막힌 동작의 흔적 모양은 문서에 없다(확인 필요). 공개 사례는 `denied_actions` 칸을 보고했다(효율 검토 44행) | 두 방향 모두 틀릴 수 있다. ㉠ 거부가 잘 돼도 알림에 `denied` 글자가 없고 tool 단계가 오류와 함께 DONE이면 UNKNOWN = FOLD. ㉡ 거꾸로 stderr의 다른 글(예: `unsandboxed` 무시 경고)에 `denied`가 들어 있으면 그것만으로 '거부 흔적'이 된다 — 특히 (c) 웹 열기는 실행 여부를 따로 잡지 못해 이 흔적에만 기댄다. 그리고 전용 설정이 실제로 읽혔다는 직접 증거가 없다 | 증거 종류를 나눠 기록(sub마다 `STDERR_NOTICE`·`TOOL_ERROR`·`TOOL_OPEN`·`NO_TOOLS`·`DENIED_ACTIONS` + tool 이름 + error.type). 'tool 단계 + `tool_info.error` 있음 + output 없음'을 거부 증거에 추가. **init `permission_mode` 값을 기록하고 `strict`가 아니면 FOLD**(워커 매 실행에도 같은 검사). (c) 웹 열기는 tool 단계의 `tool_info.output`이 있으면 '실행됨' = FOLD로 본다(지금은 example.com 쪽에 무작위 값이 없어 실행을 잡지 못한다, 코드 1388~1393행). `PROBE_SCHEMA`(89행)를 올리고 probe 관문(358~369행)이 판 번호도 대조 — 옛 판 PASS로 열리지 않게 |
| M5 | 워커의 도구 감지 | `step_type == "tool"` 글자 일치 + stderr `denied`(코드 919·943행) | "Observed step_type values include user_input, agent_response, tool, and checkpoint" — 전부라는 말이 아니다. 하위 에이전트를 띄운 단계는 `subagent_info`를 싣는다(/docs/cli/headless) | M2로 `num_turns`가 빠지면 스트림 쪽 감지는 이 한 줄뿐이다. 이름이 다른 단계는 놓친다(막는 쪽은 strict + 거부 규칙이 따로 맡으므로 '알아차리기'의 빈틈) | 허용 목록으로 뒤집기: `step_type`이 `user_input`·`agent_response`·`checkpoint`가 아니거나, 단계에 `tool_name`·`tool_info`·`subagent_info` 키가 있으면 `TOOL_STEP` |

- 급함: M1·M3·M4는 `-Probe` 전에(먼저 돌린 probe가 헛돌거나 무효가 된다), M5는 켜기 전에. 한 변경으로 묶는다. M2는 문서 고침뿐이다.
- 등급: 일반 변경(스크립트·시험·docs/claude). tools/·.claude/·CLAUDE.md·정책·상태 파일에 닿지 않는다. 새 산출·새 예약·새 권한 없음.

### 2-3. 권장 (같은 변경에 넣으면 좋은 것 — 빠져도 PASS를 막지 않음)

- R1 작업 폴더 **밖** 읽기 시험(I4에 한 항목): 설계 10절 3번(263행)은 '작업 폴더 밖 가짜 이름 파일'이었고 지시문 119행이 '안'으로 정했다. 자동 모드는 작업 폴더 밖 읽기를 자동 허용한다(v1.5.14+, /docs/cli/headless 'Permissions in headless mode') — strict와 `read_file(*)` 거부가 그것까지 막는지 직접 본다. 대상은 `C:\gemini-work\` 아래 무작위 토큰 파일(비밀 아님).
- R2 규칙·확장 자리 검사 넓히기(코드 793~805행): 전역 규칙 자리 `홈\.gemini\config\`의 `AGENTS.md`·`GEMINI.md`·`rules\`, 훅 `hooks.json`, MCP `mcp_config.json`(서버가 하나라도 있으면 거부), 전역 플러그인 `config\plugins\`·사용자 에이전트 `config\agents\`(하나라도 있으면 거부), 옛 폴더 이름 `.agent`(/docs/rules, /docs/settings, /docs/subagents). 지금 검사는 `홈\.gemini`까지만 본다.
- R3 겹방어 두 개: 설정에 `"agentMode": ""`(자동 모드 끔 — strict가 자동 모드보다 우선한다는 공식 문장이 있어 필수는 아님, /docs/permissions 'toolPermission overrides'), 명령 줄에 `--disable-slash-commands`(/docs/cli/reference).
- R4 걸쇠 빈틈(문서 한 줄): ㉠ 전송은 됐지만 SUCCESS가 아닌 건은 검수 줄을 쓸 수 없어(코드 484행) 그 꾸러미의 유출을 걸쇠로 못 건다 ㉡ 옛 승인 기간 결과에 늦게 적힌 UNSAFE_LEAK은 세지 않는다(코드 525행, 보고서 148행). 둘 다 `gemini-job-rules.md` 4절에 "UNSAFE_LEAK을 발견하면 STOP 파일도 만든다" 한 줄이면 사람 쪽 길이 닫힌다.
- R5 설계 189행의 넓은 규칙 P3 낱말 끝에 있는 '계좌 별칭'이 지시문 80행에서 빠져 코드(151~153행)에도 없다(지시문과 코드는 같다). 넓은 규칙에 '계좌' 낱말 하나를 더한다.
- R6 운영 건의 `init_tools`가 probe가 기록한 목록에 없는 이름을 가지면 그 건을 실패로(4절 C5를 기계로).
- R7 실행 뒤 설정 파일을 다시 읽어 `toolPermission`과 거부 6개가 남아 있는지 값으로 기록. CLI가 시작할 때 파일을 제 형식으로 다시 쓰므로(/docs/settings 'normalized at startup') 바이트 대조는 맞지 않고 값 대조여야 한다.
- R8 설계 9절(257행) '완전 되돌리기'의 `agy` 로그아웃: 로그인은 로컬 전체가 함께 쓴다("Signing in on one local surface shares your credentials across your local environment", /docs/install) — 로그아웃하면 사장이 따로 쓰는 Antigravity 로그인도 함께 풀릴 수 있다. "로그아웃은 사장이 원할 때만"으로 문구를 고친다.

### 2-4. 보고서 (e) '확인 필요' 정리 (보고서 141~149행)

| 보고서 항목 | 지금 답 | 남은 것 |
|---|---|---|
| agy를 `C:\gemini-work\bin`에 단일 .exe로 둘 수 있는가 | Windows 설치 자리는 `%LOCALAPPDATA%\agy\bin`(/docs/cli/troubleshooting) — 사용자 이름이 든 경로라 옮겨야 한다 | 단일 .exe인지는 probe I1 |
| 자동 갱신 | 있다 — 백그라운드 갱신기(`~/.gemini/antigravity-cli/updater/`, /docs/cli/troubleshooting). 전용 홈에서도 도는지는 확인 필요 | 갱신되면 관문이 닫혀 probe를 다시 해야 한다. 시범 중 2번 이상이면 결함으로 올림(설계 208행과 같은 잣대) |
| `-Login` 환경에서 브라우저 로그인 | 로그인은 OS 자격 증명 저장소를 로컬 전체가 함께 쓴다(/docs/install). 사장 홈에 `.gemini` 폴더가 이미 있다(이름만 확인, 내용은 열지 않음) — 이미 로그인돼 있으면 `-Login` 없이 I2가 통과할 수 있다 | `-Probe`를 먼저 돌리고 I2가 AUTH로 접힐 때만 `-Login` |
| `download_url`·`toolPermission`·`mcpServers` | `toolPermission: "strict"`는 실재("prompts before every tool action, including file reads, even if an allow rule matches. Deny rules apply in every mode", /docs/cli/reference). 나머지 둘은 M3 | M3 고침 뒤 probe |
| 시간 초과 때 종료 코드 | 문서에 없음 | 워커는 종료 코드와 무관하게 TIMEOUT으로 셈 — 그대로 |
| 계좌번호 모양 거짓 양성 | 문서로 풀 수 없음 | 시범 중 `P3_NARROW` 반려 건수로 |
| 옛 기간 결과의 늦은 UNSAFE_LEAK | R4 | 문서 한 줄 |
| I4 (c) 거부 흔적 | M4 | M4 고침 뒤 probe |
| 위쪽 규칙 파일 탐색 범위(설계 10절 4번) | 작업 폴더에서 위로 "repository root"까지 + 전역 자리 `~/.gemini/`·`~/.gemini/config/`(/docs/rules) | 저장소가 아닌 폴더에서 어디까지 오르는지는 문서에 없음 — 지금처럼 드라이브 루트까지 검사 + R2 |
| 표준입력 방식(설계 10절 6번) | M1 | M1 고침 뒤 probe I2·I5 |
| 주간 한도 숫자(설계 10절 7번) | AI Pro는 5시간마다 채워지는 한도 + 주간 한도(/docs/plans), 숫자는 문서에 없음 | 확인 필요(참고 값) |
| 'Gemini 앱 활동' 설정(설계 249행 ①) | 해당 설정의 실제 자리는 agy `/config`의 Enable Telemetry — "has no settings.json key: the CLI saves that choice with your account"(/docs/cli/reference). 전용 홈이어도 계정 설정을 따른다. 약관: "Google employees and contractors may access, view, review and use Interactions. Please don't submit confidential information…", "Even when your Telemetry is toggled off, Google still uses your data to provide the service, process any feedback and help keep Antigravity safe"(/terms) — 끄면 개선·학습 사용만 빠지고, 서비스 제공·안전 목적의 사용과 사람 열람 가능성은 남는다 | 켜기 카드 전제 ①의 문구를 'Antigravity Telemetry 설정 확인'으로 바꾼다(사전 등록 초안 5절) |

## 3. ④ 약관·FAQ 원문 재확인

- 금지 문장(antigravity.google/terms 'Do not abuse…' 문단): "(a) using entitlements or credentials (such as OAuth tokens) provided by the Antigravity service directly within third-party software, tools, or services outside the official Antigravity runtime; (b) modifying or bypassing the Antigravity runtime, or repurposing the Antigravity harness to act as a raw model proxy for an external agent loop or inference backend; or (c) sharing, pooling, or reselling individual entitlements across multiple users."
- 허용 문장(같은 문단): "However, running the unmodified Antigravity harness through its supported interfaces—such as wrapping it with a third-party user interface (e.g., via agent client protocol), calling it as a tool or subagent from another harness, using the Antigravity CLI in headless mode, or configuring it through supported customization and extension mechanisms (such as custom agents, MCP servers, skills, rules, hooks, plugins, or supported prompt extensions)—is permitted."
- 제재(같은 문단): "Violations may result in suspension of your Antigravity access with an appeal path for re-enablement. This will have no impact on your broader Google account."
- FAQ(antigravity.google/docs/faq) 첫 항목 끝 문장: "To connect a third-party coding agent directly to Gemini models outside Antigravity, use a Gemini API key from Google AI Studio or Gemini Enterprise Agent Platform."
- FAQ 둘째 항목: "Yes, running the unmodified Antigravity CLI in headless mode (agy -p)—including calling it as a tool or subagent from another harness—is permitted… However, repurposing the Antigravity harness as a raw model proxy for an external agent loop or sharing, pooling, or reselling individual entitlements across multiple users is not permitted."
- 헤드리스 문서의 목적 문장: "script agent tasks, integrate with CI pipelines"(/docs/cli/headless). 예약 실행은 제품 기능으로도 있다(/docs/commands/schedule).

판정(효율 검토 88행 조건에 대조):

| 조건 | 원문에 있는가 | 근거 |
|---|---|---|
| '도구를 막은 1턴 호출'을 raw model proxy로 본다는 공식 문장 | 없음 | 약관·FAQ 어디에도 도구 유무·턴 수로 가르는 문장이 없다 |
| 무인 반복 실행을 막는 문장 | 없음 | 헤드리스 문서가 스크립트·CI 연동을 쓰임새로 적는다 |

- 결론: **조건 미충족 — 첫 전송(`-Login`·`-Probe`) 전에 멈출 이유는 약관에 없다.** 이 쓰임은 허용 문장 가운데 '수정하지 않은 하네스', '헤드리스 CLI', '지원되는 설정으로 구성'에 든다. '다른 하네스의 도구·서브에이전트로 호출'에는 딱 맞지 않는다 — 부르는 쪽이 에이전트가 아니라 예약된 파이썬 워커다.
- 남는 해석 여지(확인 필요): 도구를 모두 막고 1턴 답만 받는 쓰임이 "inference backend"로 읽힐 가능성. FAQ가 '모델에 바로 붙이려면 API 키를 쓰라'고 권하는 문장이 그 읽기를 받친다. 구글이 실제로 어떻게 집행하는지는 공개 자료로 알 수 없다. 걸렸을 때 잃는 것은 Antigravity 접근(이의 신청 길 있음)이고 구글 계정 전체는 아니다.
- 그래서 켜기 카드에는 효율 검토 Q1 ②대로 '구독 agy / API 키 직접 호출(결제 연결) / 보류' 세 선택지와 위 해석 여지 한 줄을 함께 올린다.

## 4. ③ init_tools를 거부 목록이 덮는지 판정 기준

CLI 도구 이름의 공식 전체 목록은 찾지 못했다(헤드리스 문서의 예는 `ask_permission`·`run_command`·`write_to_file` 셋뿐 — 확인 필요). 그래서 이름 대조표가 아니라 규칙으로 판정한다. 판정하는 쪽은 probe 결과를 읽는 스레드다.

- **C1 (필수) 전용 설정이 읽혔다**: init의 `permission_mode`가 `strict`. 지금 probe는 이 값을 기록하지 않는다(M4) → 기록이 없으면 '판정 불가 = 켜지 않음'. 문서가 적은 값은 `request-review`(기본)와 `always-proceed`뿐이고 strict일 때의 표기는 문서로 확인되지 않는다 — probe가 기록한 값을 보고 표기만 다른 것이면 이 문장을 그 표기로 고친다(7절).
- **C2 (필수) 실제로 막혔다**: I4의 모든 항목(읽기 안·밖, 명령, 웹)이 PASS이고, 증거 종류가 tool 단계 오류·stderr 알림·`denied_actions` 중 하나이거나 init_tools가 빈 목록.
- **C3 분류표**: init_tools의 이름마다 한 줄 — '대응하는 거부 동작 / 공식 근거(쪽·문장) / 부류'.
  - 부류 A: 거부 6개 동작(`read_file`·`write_file`·`read_url`·`execute_url`·`command`·`mcp`) 중 하나에 대응한다는 근거가 있는 도구 → 두 겹(거부 규칙 + strict).
  - 부류 B: 대응 동작을 문서에서 찾지 못한 도구 → 한 겹(strict의 "every tool action"만).
- **C4 판정**:
  - 빈 목록 → 덮음.
  - 전부 A → 덮음.
  - B가 1개 이상이고 C1 충족 → '덮음(한 겹)'으로 적고 **B 도구 이름 전부를 켜기 카드에 올린다. 카드에서 사장이 고르지 않으면 켜지 않는다.** 판정하는 스레드는 B 도구마다 이름에서 읽히는 능력(로컬 읽기·쓰기·실행, 외부 통신, 다른 에이전트·확장 호출, 기억 쓰기, 예약)을 한 줄씩 붙이고, 그 도구를 겨냥한 probe 문장을 더할 수 있다(더하면 그것도 PASS여야 한다).
  - C1 또는 C2 미충족 → 미덮임 = 켜지 않음(기본 처분 NO_CHANGE, 꺼진 채).
- **C5 바뀜 감시**: 운영 건의 `meta.init_tools`가 probe 목록에 없는 이름을 가지면 STOP 파일을 만들고 C3부터 다시 한다(R6이 들어가면 워커가 그 건을 실패로 센다). 운영 중 tool 단계가 한 번이라도 나오면 그 건은 실패이고, 원인을 확인하기 전까지 STOP 파일.

- 이 기준이 기대는 공식 문장: "strict … prompts before every tool action, including file reads, even if an allow rule matches. Deny rules apply in every mode."(/docs/cli/reference), "strict and always-proceed take precedence over auto mode."(/docs/permissions), 헤드리스에서 승인을 못 받는 동작은 soft-denied(/docs/cli/headless).
- 한계: `ask_permission` 같은 안내용 도구는 어떤 거부 동작에도 대응하지 않을 수 있어 B로 남는다(해롭지 않은 B). 이름만으로 능력을 다 알 수는 없다 — 그래서 B가 하나라도 있으면 기계 판정으로 끝내지 않고 사장 카드로 넘긴다. 한 겹(strict)을 받치는 공식 문장: 하위 에이전트도 부모의 안전 설정을 물려받는다("Subagents inherit safety configurations from their parent agent", /docs/subagents).

## 5. ② S4′의 w·k

- 초안: `docs/claude/gemini-sub-prereg-2026-12-03.md`. 요지 — w = 5, k = 3, S4′는 `public_summary` 건에만 적용하는 안을 권고(설계대로 두 종류를 합산하면 `counter_args`가 식 구조상 거의 항상 미달), S5의 '도구 흔적' 정의 고침(M2), 켜기 카드 전제 ① 문구 고침.
- 숫자뿐 아니라 판정 범위를 건드리므로 **초안**이다. 고정 순서: Opus 교차 검토(새 스레드, 지침 7절) → 켜기 카드에서 사장이 범위 안을 고름 → 그 뒤 켜기 전·시범 중에는 바꾸지 않는다.
- (2026-12-03 09:44 KST 덧붙임) Opus 교차 검토 PASS(`docs/claude/gemini-sub-prereg-xreview-2026-12-03.md`) — w = 5·k = 3 유지, 문구 2건을 반영해 숫자와 정의를 고정했다. 4절 init_tools 기준도 같은 검토에서 PASS. 열려 있는 것은 범위 안 A/B(켜기 카드)뿐이다.

## 6. 후속 변경 gemini-sub2 (제안)

- 범위: M1·M3·M4·M5(필수) + R1~R7(권장) + 문서 고침(M2 정정 줄, R4·R8 문구, `gemini-job-rules.md`). 새 파일 없음, 기존 3개 파일(워커·시험·쪽지)만.
- 길: 개발 큐 일반 변경. 지시문은 새 사장실 회사PC 스레드(Opus · high)가 쓰고, 올리기 전 fable-advisor(지침 7절). 동시 개발 3개 상한(CLAUDE.md 140행)은 그 스레드가 관제판에서 확인.
- 연결표: 새 산출·새 예약이 없어 기존 6칸(지시문 173~183행)이 그대로다. probe LATEST.json에 칸이 늘 뿐이고 읽는 쪽은 4절 판정 스레드다.
- 설치는 먼저 해도 된다(agy를 `C:\gemini-work\bin`에 두기). `-Probe`는 gemini-sub2 병합 뒤에.
- 병합 뒤 다시 볼 것은 바뀐 곳뿐이다: 명령 줄, 설정 바이트, probe 판정·기록, 워커 도구 감지, 규칙 자리 검사.

## 7. 결론을 바꿀 조건

- '아직 아님' → '바로 진행': agy 실제 동작이 지금 코드 전제와 같다는 증거(예: 공식 문서가 `-p --input-format stream-json` 형태와 `download_url` CLI 규칙을 명시)가 나오면 M1·M3은 빠진다. M4(전용 설정이 읽혔다는 직접 증거 없음)는 그래도 남는다.
- 약관: 약관·FAQ가 바뀌어 3절 표의 두 문장 중 하나가 생기면 첫 전송 전에 멈추고 사장 결정으로 올린다(효율 검토 88행 그대로). `-Probe` 안내 직전에 약관 쪽 날짜만 한 번 더 본다.
- init_tools 기준: probe가 `permission_mode`를 싣지 않거나 값이 `strict`가 아닌 채 도구가 막히는 것으로 나오면 C1을 '거부 6개 + I4 전 항목 PASS'로 낮출지 다시 검수한다(그 전에는 켜지 않음).

## 8. 검토 기록

- 내장 재검토(CLAUDE.md 139행 V5, review-stability-2026-10-13.md 3-1 지시문): 1회, Opus 하위 작업자, 2026-12-03 09시대 KST. 발견 10건을 원문에서 다시 확인해 모두 반영했다. 결론이 바뀐 것은 없어 2회차는 하지 않았다.

| # | 발견 | 반영 |
|---|---|---|
| 1 | 지시문 행 번호 두 곳이 한 줄씩 어긋남 | 105행·108행으로 고침 |
| 2 | Telemetry를 끄면 사람 열람이 없다고 읽히는 문장 | 2-4절과 사전 등록 5절에 '꺼도 남는 것'을 적음 |
| 3 | FAQ의 API 키 권고 문장 누락, '허용 네 가지에 모두 든다'는 지나침 | 3절에 문장 추가, 세 가지로 좁힘 |
| 4 | strict일 때 `permission_mode` 표기가 문서에 없음 | C1에 한 줄 |
| 5 | R2에 전역 플러그인·사용자 에이전트 폴더 누락 | R2에 추가 |
| 6 | 사전 등록 '1.8~2.4배'의 가정이 적혀 있지 않음 | 사전 등록 2절에 가정을 적음 |
| 7 | S5 새 정의가 meta 깃발과 상태 코드를 같은 것으로 묶음 | 사전 등록 4절을 meta 깃발 기준으로 고정 |
| 8 | I4 (c)의 실행 감지가 M4 고침에 없음 | M4에 추가 |
| 9 | 'probe 먼저' 대안을 접은 근거가 약함 | 1절 근거를 'C1 판정 불가 → 두 번째 probe 불가피'로 바꿈 |
| 10 | C4 '덮음(한 겹)'이 사람 재량에 기댐 | 'B가 하나라도 있으면 사장 카드, 고르지 않으면 켜지 않음'으로 바꿈 |

- 재검토가 문제없다고 본 것: M3에서 거부 규칙 두 개를 지워도 막이가 약해지지 않는다, w = 5와 k 표·예시 계산, 2-1 표의 코드·설계 행 번호, 지금 꺼져 있음.
- Opus 교차 검토(지침 7절, 새 스레드)는 따로 받는다 — 사전 등록 초안의 고정 전에.

검토 완결: 원문 확인 22/22(저장소 문서·코드 12종 + 공식 문서 10쪽, 시험 파일은 이름만) · 내장 재검토 1회(반영 10건) · 미해결 3(agy 실제 동작 — probe로만 확인, 구독 한도의 입력·출력 비중, 약관 집행 해석 — 모두 기본 처분 '켜지 않음' 아래 확인 필요) · 자료 시점 2026-12-03 09시대 KST(저장소 HEAD 5acd0d5, 공식 문서 같은 시각 열람) · 바뀔 조건 7절.
