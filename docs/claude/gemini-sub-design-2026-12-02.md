# Gemini 서브 작업자 구조 설계 v2 (gemini-sub-1202 ① 설계, 2026-12-02 KST)

- 작성: 사장실 회사PC 스레드 'Gemini 서브 작업자 구조 설계'. v1 2026-12-02 16:50~17:10 KST, **v2 17:15~17:25 KST(설계 검수 FAIL 반영)**. 모델 Opus 5.5(코디네이터 권장 Fable 5.2와 다름 — 스레드에서 1줄 알림). Fable 조언 1회 반영(13절).
- 판: v2. v1 → v2 바뀐 곳은 바로 아래 '판 기록' 표. 검수 원문: docs/claude/gemini-sub-design-review-2026-12-02.md(③′, FAIL, 필수 F1~F5·권장 F6~F9).
- 근거 결정: active-decisions.md 213행 gemini-sub-1202 — 사장 직접 입력 2026-12-02 16:42 KST "gemini 서브 작업자는 neon과 hydrogen을 사용하라." · 16:49 KST "A안으로 바꿔줘."
- 앞 문서: gemini-collab-review-2026-12-02.md 3절(보내면 안 되는 것)·4절 7번·10절(모델·서브 작업자 판단), gemini-hand-trial-2026-12-02.md(취소, 꾸러미 예시만 참고).
- 성격: 설계. 이 문서로 바뀌는 정책·상태·권한·예약·코드는 없다. 구현(② 개발 큐)과 등록·켜기는 8절의 승인을 따로 받는다.

### 판 기록 (v1 → v2, 재검수는 이 표의 절만)

| 검수 지적 | 고친 절 | 한 줄 요지 |
|---|---|---|
| F1 홈 경로 변수 그대로 넘어감 | 4-2 '환경 변수', 4-3 '설정 격리', 10절 2·8 | 홈 관련 6개 변수를 모두 `C:\gemini-work\home\` 아래 워커 전용 값으로 바꿔 넘김. 시험 단언: 자식 환경 키 = 허용 목록, `INVESTV2_` 없음, 값에 사용자 이름 없음 |
| F2 .cmd 인자 주입·길이 | 4-2 '실행 규칙', 3절 그림, 10절 6·11절 | 1순위 표준입력(`--input-format stream-json`), 인자 방식은 쓰지 않음. 실행 파일은 `.exe`만, `shell=False` 고정, `.cmd`·`.bat`·`.ps1`이면 FAIL_SANDBOX. 시험: `& calc` 든 꾸러미가 명령으로 실행되지 않음 |
| F3 14일 만료 코드 검사 없음 | 4-2 '켜기 파일 검사'(새 항목) | `approved_kst ≤ 지금 < expires_kst`, `expires_kst − approved_kst ≤ 15일` 아니면 SWITCH_INVALID. 시험: 15일 초과·과거·미래 승인 거부 |
| F4 반려율 멈춤 늦음·로그 지우면 우회 | 4-2 '멈춤 장치', 4-5 '검수 기록', 6절 2·3행, 7절 S2, 1절·3절 그림 | 밀린 검수 3건이면 그 모델 보류(BACKLOG_HOLD), 검수 기록은 기계용 JSONL·못 읽으면 전체 멈춤, 멈춤은 state.json에 걸쇠로 남고 더 늦은 새 켜기 승인으로만 풀림, 기록이 지워진 결과는 UNREVIEWED 반려로 셈 |
| F5 순이득 식 부풀림 | 7절 S4′, 4-5 meta 칸 | 같은 단위(글자 수)로 이득·비용 다시 정의, meta에 `public_text_chars`·`packet_chars`·`result_chars` |
| F6 사전 검사가 공개 글 과다 차단 | 4-4 꾸러미 형식, 5절 | 꾸러미에 `public_text` 칸 분리 — 공개 글에는 좁은 규칙, Claude가 쓴 글에는 넓은 규칙. P1은 흔하지 않은 조각만 |
| F7 연결표 메울 자리 둘 중 하나 | 6절 1·2행, 8절 | `docs/claude/gemini-job-rules.md`(② 산출) + 프로젝트 지침 3절 한 줄(사장이 고침)로 하나로 정함 |
| F8 Gemini 앱 활동 확인 | 8절 B | 켜기 카드 전제 조건으로 올림 |
| F9 도구 거부 이름 4개 | 4-3 '설정 격리', 4-2 '실행 규칙', 10절 3 | 공식 도구 목록 전부 거부, `num_turns > 1`·status가 SUCCESS 아님도 실패로 셈 |

## 0. 부딪히는 결정·규칙 (먼저 읽기)

| 결정·규칙 | 위치 | 이 설계와의 관계 |
|---|---|---|
| gemini-sub-1202 '하지 않음' | active-decisions.md 213행 | 저장소에 Antigravity 연결 안 함 → 작업 폴더는 저장소 밖(4-3절). 계좌·비밀·개인정보 전송 안 함 → 보내기 전 기계 검사 + 입력 범위 제한(4-1·5절). Gemini 결과는 투자 근거·승인 아님 → 결과는 자료 등급(6절) |
| 앞 검토 4절 7번 'Gemini API를 예약·코어에 연결 = ADD, 권하지 않음(새 키·새 LLM 입력 → 헌법·K3)' | gemini-collab-review-2026-12-02.md 4절 표 7번 | 이 설계는 그 안과 다르다: 새 키 없음(사장 구글 로그인 재사용), 코어 입력 아님, 결과는 Claude 스레드만 읽음. 213행이 '구현(개발 큐)'으로 지정 → **일반 변경 등급** |
| 자동 코어의 LLM 입력은 06:40 연구 기록 하나뿐 | CLAUDE.md 67~68행 | Gemini 결과는 코어 입력이 되지 않는다. 외부 주장 원장으로 갈 때도 공식 원문 재확인 + 사장 카드(외부 강도 0) |
| LLM은 가장자리에서 일하고 실패가 코어를 막지 않는다 | CLAUDE.md 14~15행 | 워커가 멈춰도 어떤 예약·코어도 기다리지 않는다(비동기 큐) |
| API 시범 llm-runner 구조 | llm_runner.py 1~17·60~70행, run_llm_pilots.ps1, api-pilots-2026-11-06.md 10·47~49·101~108행 | **REUSE**: 10분 주기 Windows 작업 + 커밋된 켜기 파일(HEAD에서만 읽음) + 등록·켜기 승인 방식. 러너 자체는 따로 둔다(4-2절) |
| Haiku 작업자 | CLAUDE.md 125~127행 | 겹침 피하기: Haiku는 저장소 안 기계적 일, Gemini는 저장소 밖 공개 자료 일만 |
| 사장 손 0 목표 | CLAUDE.md 16~18행 | 평소 운영에 사장 손 없음. 처음 1번(설치·로그인·등록 1줄)과 로그인 만료 때만(8절) |
| 기본 처분(기한까지 답 없으면 NO_CHANGE) | CLAUDE.md 138행 | 켜기에 만료일을 넣어 판정이 늦어도 저절로 꺼진다(4-2절) |
| 1주 손 시험 | gemini-hand-trial-2026-12-02.md 1~3행 | **취소됨**(16:49 KST). 구현·검수 뒤에 켜므로 시범은 빨라도 12/10 이후 시작 — 겹치지 않는다 |

## 1. 결론

- **구조**: 사장실 대화형 스레드(Claude, 머리)가 공개 자료 일만 '작업 꾸러미'로 큐에 넣고 → 회사PC 워커가 10분마다 큐를 보고 → 기계 검사를 통과한 것만 **저장소 밖 빈 폴더**에서 `agy -p`(Antigravity CLI 헤드리스)로 보내고 → 결과를 workspace/outputs/gemini/에 남기면 → 요청 스레드가 짧게 검수해 반영/반려를 기록한다.
- **모델·일 (시범은 2종류만)**: Hydrogen = 공개 자료 1차 요약(public_summary), Neon = 반론 3개(counter_args). 쉬운 말 다듬기·교차 질문은 시범 뒤로 미룬다. 그 밖의 모델은 코드에서 거부.
- **글만 넣고 도구는 전부 거부**: 입력은 파일이 아니라 지시문 안의 글로 넣고, 파일 읽기를 포함한 모든 도구를 거부 규칙으로 막는다. 헤드리스는 승인 못 받는 도구를 '거부하고 계속'하므로 멈추지 않는다(2절).
- **멈추기는 쉽게, 켜기는 어렵게**: 켜기 = 사장 승인 + 커밋 + 14일 만료(코드가 기간 검사). 끄기 = 정지 파일 하나(커밋 불필요), 검수 밀림 3건이면 그 모델 보류, 반려율 초과면 워커가 스스로 멈추고 걸쇠(새 켜기 승인으로만 풀림).
- **글은 표준입력으로, 환경은 새로 만든 것만**(v2): 홈 변수까지 워커 전용 폴더로 바꾸고, `.exe`만 `shell=False`로 부른다.
- **시범 2주**, 통과 조건 = 반려율 ≤30%(모델별)·유출 0·운영 실패 ≤20%·글자 순이득(S4′). Claude 주간 사용률은 참고 표시. 기준 미달·판정 없음 → 기본 처분 NO_CHANGE(만료로 저절로 꺼짐).
- **변경 등급**: 일반(개발 큐). 권한·한도(K3)에 닿지 않는다.

## 2. 확인한 사실 (Antigravity CLI 공식 문서, 2026-12-02 KST 열람)

- 헤드리스 실행: `agy -p "<지시>"`(별칭 `--print`). 모델 `--model <이름>`; 문서 예시 이름 = `gemini-4-neon-{xhigh,high,medium,low}`, `gemini-4-hydrogen-{xhigh,high,medium,low}`. 없는 이름이면 바꿔 치지 않고 실패 — antigravity.google/docs/cli/headless.
- 출력 `--output-format json`: `status`(SUCCESS·ERROR·CANCELED·INTERRUPTED·INVALID·WAITING·RUNNING), `response`, `usage`(input·output·thinking·cache·total 토큰), `duration_seconds`, `num_turns` — 같은 쪽.
- 입력: 문서화된 방식은 `-p` 인자. 표준입력은 `--input-format stream-json`(+ `--output-format stream-json`)일 때 JSON 이벤트로만 받는다 — 같은 쪽. 일반 표준입력은 못 찾음(확인 필요).
- 시간 제한 `--print-timeout <시간>`(기본 0 = 끝날 때까지) — /docs/cli/reference.
- 권한: 헤드리스에서 승인을 못 받는 도구는 "soft-denied: the run continues, exits 0, and prints a notice to stderr" — /docs/cli/headless. 허용·물음·거부 규칙은 `~/.gemini/antigravity-cli/settings.json`의 `permissions.allow/ask/deny`, Deny > Ask > Allow, 예 `command(...)`, `write_file(...)`, `mcp(...)`, `read_url(...)` — /docs/permissions(CLI 탭). 도구 전체를 끄는 단일 플래그·파일 읽기 거부 형식은 못 찾음(확인 필요). Default 파일 접근 = 작업 폴더 + 임시 폴더 — gemini-collab-review 2절.
- 인증: 헤드리스는 OS 키체인(Windows 자격 증명 관리자)의 캐시 로그인을 쓴다. 한 번 대화형 `agy`로 로그인해야 하고, 없으면 "authentication required"로 끝난다 — /docs/install.
- 멈춤 버그 #318(비TTY에서 `agy -p` 무한 대기): 9/3 닫혔지만 10/29(v1.4.10, Windows)까지 재현 보고 → `--print-timeout`과 바깥 강제 종료를 함께 둔다.
- 사용량: AI Pro는 Neon·Carbon·Hydrogen이 '공유 Gemini 한도' 안, 5시간마다 채워지고 주간 한도 있음(숫자 확인 필요) — /docs/plans. `agy -p /usage`로 조회 — /docs/cli/headless.
- 규칙 파일 자동 로드: 작업 폴더부터 저장소 루트까지 AGENTS.md·GEMINI.md·.agents/rules — gemini-collab-review 2절. 저장소 밖에서 위쪽으로 어디까지 찾는지는 확인 필요 → 4-3절 기계 검사.

## 3. 그림

```
사장실 대화형 스레드 (Claude = 머리)
  ↓  공개 자료 일만 '작업 꾸러미' 1개 → docs/claude/_gemini-queue/<id>.json
  ↓
회사PC Windows 작업 InvestmentV2-GeminiWorker (10분마다, 사장 로그온 상태)
  ↓  ① 정지 파일 있음 / 켜기 파일(HEAD) 꺼짐·만료 / 반려율 초과 → 아무것도 안 보냄
  ↓  ② 보내기 전 기계 검사 (이름·경로·비밀·계좌 낱말·크기) → 걸리면 REJECTED_PRECHECK
  ↓  ③ 저장소 밖 빈 폴더 C:\gemini-work\jobs\<id>\ (임시 폴더도 작업마다 새로)
  ↓  ④ agy.exe -p --input-format stream-json … --model <고정 이름> --print-timeout 10m (글은 표준입력, 새로 만든 환경 변수, shell=False)
  ↓
workspace/outputs/gemini/jobs/<id>/result.md · meta.json
  ↓
요청 스레드가 검수 (반영 / 반려 + 이유 코드)  ──3일 넘게 안 보면 UNREVIEWED 반려
  ↓
docs/claude/gemini-review-log.jsonl 한 줄  →  워커가 매 실행 밀림·반려율 계산(초과면 걸쇠) · 14일 뒤 판정
  ↓
반영된 것만 기존 길로: 설계 문서 반영·보류 카드 / 외부자료 원장 후보(공식 재확인 뒤 사장 카드)
```

## 4. 구성 요소

### 4-1. 맡기는 일 (시범 2종류)

| 종류 | 모델 고정 이름 | 입력 범위 | 반영의 뜻 | 쓰는 곳 |
|---|---|---|---|---|
| public_summary | gemini-4-hydrogen-medium | 공개 웹 글·공개 공시·공개 보고서에서 뽑은 글만(사장이 저장한 AI 분석 PDF·메모는 제외 — 보유 언급이 섞일 수 있음) | 숫자·사실을 공식 원문으로 다시 확인했을 때 맞고, 요약을 작은 손질로 썼다 | external-pdf-intake 흐름의 1차 정리 → 공식 재확인 뒤 원장 후보 |
| counter_args | gemini-4-neon-high | **개발·운영 구조 문서 발췌만**(이 설계 같은 도구·절차 문서). 전략·정책·카드·시나리오·보유 관련 문서 발췌 금지 | 반론 3개 중 1개 이상이 설계 문서에 반영됐다 | 요청 스레드의 설계 문서 반영/보류 카드, decision-council 자료 |

- 시범 뒤로 미룸: plain_rewrite(쉬운 말 다듬기 — 내부 문서 발췌가 실리기 쉬움), cross_check(같은 사실 교차 질문). 시범 통과 뒤 따로 제안.
- 맡기지 않음(gemini-collab-review 10-3절): 코드·규칙 파일 수정, 투자 판단·카드 근거, 계좌·주문·대조 자료, 승인·결정, 저장소 파일 통째 읽히기. Carbon·Antigravity 안의 Claude는 쓰지 않는다.
- 이득 조건: '출력이 길고 검수가 짧은 일'만. 스레드는 꾸러미를 쓰기 전에 "Claude가 직접 하면 더 짧은가"를 판단하고, 짧으면 넣지 않는다.

### 4-2. 워커 — 새 스크립트, llm_runner와 따로

- 새 파일(② 구현): `manage-us-stock-strategy/scripts/gemini_worker.py`, `run_gemini_worker.ps1`, `register_gemini_worker_task.ps1`, 시험 `manage-us-stock-strategy/tests/test_gemini_worker.py`, 켜기 파일 `docs/claude/gemini-worker-switch.json`.
- REUSE: llm_pilot_common.py `atomic_write_text`, 켜기 파일 검사 방식(llm_runner.py 60~70행: `git show HEAD:`로만 읽기, 형식 오류면 전부 거부, `approved_ref` 카드 id·사장 계정, `approved_kst`). `mask_text`(llm_pilot_common.py 172행)는 가리기가 아니라 '1건이라도 잡히면 거부' 판정용으로만 쓴다.
- 따로 두는 이유: llm_runner는 시각 슬롯마다 하루 1회 돌리는 구조(llm_runner.py 268~277행)이고 이 일은 '큐가 있을 때' 돌린다. 그리고 agy는 도구를 가진 에이전트라 환경을 따로 만들어야 한다.
- 환경 변수(중요, v2 F1): Anthropic 키는 **사용자 범위 환경 변수**(api-pilots 33행)라 어떤 새 Windows 작업에도 실린다. 그래서 agy 자식 프로세스의 환경은 부모에서 지우는 방식이 아니라 **새로 만든 사전(dict)만** 넘긴다. 키와 값은 아래 표로 고정한다 — 홈을 가리키는 변수는 하나도 실제 사용자 경로로 남기지 않는다(agy가 어느 변수로 홈을 찾는지 확인 필요라 6개를 모두 바꾼다).

  | 키 | 넘기는 값 |
  |---|---|
  | SYSTEMROOT, WINDIR | 부모 값 그대로(Windows 시스템 폴더 — 사용자 이름 없음) |
  | PATH | `%SYSTEMROOT%\System32` + agy.exe가 있는 폴더 1개만(사용자 PATH 전체를 넘기지 않음) |
  | USERPROFILE, HOME | `C:\gemini-work\home` |
  | HOMEDRIVE, HOMEPATH | `C:`, `\gemini-work\home` |
  | APPDATA, LOCALAPPDATA | `C:\gemini-work\home\AppData\Roaming`, `C:\gemini-work\home\AppData\Local` |
  | TEMP, TMP | 작업마다 비운 `C:\gemini-work\tmp\<id>` |

  - 이 표 밖의 키는 넘기지 않는다. agy.exe가 있는 폴더 경로에 사용자 이름이 들어 있으면(예: 사용자 폴더 아래 설치) FAIL_SANDBOX — 설치 위치를 `C:\gemini-work\bin` 같은 이름 없는 곳으로 옮길지는 10절 1번 결과로 ② 때 정한다.
  - 시험 단언(test_gemini_worker.py): 자식 환경의 키 집합 = 위 표와 정확히 같음, `INVESTV2_`로 시작하거나 `KEY`·`TOKEN`·`SECRET`이 든 키 없음, 모든 값에 실행 계정의 사용자 이름이 없음.
- 실행 규칙(코드에 고정, v2 F2·F9):
  - 10분마다 1회, 한 번에 1건, 하루 최대 20건, 보내는 글 합계 24KB 이하.
  - 실행 파일: `shutil.which`가 아니라 ② 지시문에 적은 **고정 절대 경로의 `agy.exe`** 하나만 부른다. 확장자가 `.exe`가 아니거나(`.cmd`·`.bat`·`.ps1` 껍데기) 파일이 없으면 FAIL_SANDBOX로 보내지 않는다. `subprocess`는 `shell=False`, 인자는 목록으로.
  - 글 넘기는 법: **1순위 표준입력** — `agy -p --input-format stream-json --output-format stream-json --model <4-1 고정표> --print-timeout 10m`에 `user` 이벤트 1개(JSON 한 줄, UTF-8)로 task·input_text·public_text를 넣는다. 그러면 글이 명령 줄을 지나지 않아 cmd 해석·명령 줄 길이 한도와 무관하다. 이 방식에서 `-p`에 프롬프트 글을 같이 주면 버려지므로 주지 않는다(2절). 10절 6번 시험에서 표준입력이 안 되면 **보내지 않고** 11절 중단 조건으로 본다(인자 방식으로 내려가지 않음 — .exe여도 인자 길이·인코딩 검증이 따로 필요해 v3 설계 거리).
  - **정정(2026-12-03, M1·M3)**: 공식 형태는 `-p` 없이 `agy --input-format stream-json --output-format stream-json`이다(/docs/cli/headless). 거부 목록은 CLI 표 6개, `mcpServers` 키 없음 — 후속 고침 `gemini-sub2-builder-prompt.md` 1·2절.
  - 바깥에서 15분이 지나면 프로세스 트리 강제 종료(#318).
  - 실패로 세는 것(S5): status가 SUCCESS가 아님, `num_turns > 1`(도구를 쓰려 한 흔적), stderr soft-deny 알림(`tool_denied: true`), 종료 코드 0 아님, 시간 초과.
     - **정정(2026-12-03, M2)**: `num_turns`는 '사용자 턴 수, 세션 누적'이라 도구 흔적이 아니다(/docs/cli/headless). 도구 흔적은 tool 단계·`tool_info.error`·stderr 거부 알림으로 본다 — 병합 검수 `gemini-sub-merge-review-2026-12-03.md` 2-2절 M2, 후속 고침 `gemini-sub2-builder-prompt.md` 3·4절, S5 정의는 사전 등록 초안 `gemini-sub-prereg-2026-12-03.md` 4절.
  - 저장소 git 명령은 켜기 파일 읽기(`git show HEAD:docs/claude/gemini-worker-switch.json`)만. 코어·키움·정책·상태 파일은 열지 않는다.
  - 시험(가짜 실행 파일로): `& calc`·`| whoami`·`%PATH%`·`^`·`"`가 든 꾸러미를 넣어도 가짜 agy가 받은 표준입력 글이 그대로이고 다른 프로세스가 뜨지 않음을 단언. `.cmd` 경로를 주면 FAIL_SANDBOX 단언.
- 켜기 파일 검사(v2 F3, llm_runner 검사에 더함): `enabled`·`approved_ref`·`approved_kst`·`expires_kst` 4칸 필수, 그리고
  - `approved_kst ≤ 지금 < expires_kst`
  - `expires_kst − approved_kst ≤ 15일`(14일 + KST 날짜 경계 여유 1일)
  - `approved_ref`에 카드 id(`cmsg_…`)와 사장 계정 id(llm_runner.py CEO_ACCOUNT_ID와 같은 값)
  - 하나라도 어기면 SWITCH_INVALID, 아무것도 보내지 않음. 시험: 15일 초과, 승인 시각이 미래, 만료가 지남, 칸 빠짐을 각각 거부.
- 멈춤 장치(보내기 전에 매번 확인, 하나라도 걸리면 그 회차는 아무것도 안 보냄, v2 F4):
  1. 작업 트리에 `docs/claude/_gemini-queue/STOP` 파일이 있음 → 커밋 없이 바로 멈춤. 끄기는 승인이 필요 없으므로 어느 스레드든 만들 수 있다.
  2. 켜기 파일 검사 실패(위) → 멈춤. 만료가 기본 처분 NO_CHANGE를 기계로 지킨다.
  3. 검수 기록(4-5절 `gemini-review-log.jsonl`)을 못 읽거나 한 줄이라도 형식이 어긋남 → **전체 멈춤**(fail closed, 로그 REVIEW_LOG_INVALID).
  4. 밀린 검수: 모델별로 '결과는 있는데 검수 줄이 없는' 건이 3건 이상 → 그 모델 새 작업 보류(BACKLOG_HOLD). 검수가 따라오면 저절로 풀린다. 그래서 검수 없이 보낼 수 있는 최대치는 모델별 3건이다(v1은 3일 × 20건).
  5. 반려율: 모델별 '판정 건'(반영 + 반려, UNREVIEWED 포함)이 5건 이상이고 반려율이 30%를 넘음 → 그 모델 멈춤(STOP_REJECT_RATE). UNSAFE_LEAK 1건 → 전체 멈춤.
  6. 걸쇠: 5번 멈춤은 `workspace/outputs/gemini/state.json`에 `{model 또는 "all", reason, stopped_kst}`로 남긴다. 다음 회차부터는 검수 기록·로그가 바뀌어도 풀리지 않고, **`approved_kst`가 `stopped_kst`보다 늦은 새 켜기 승인(커밋)** 으로만 풀린다. state.json이 없어지거나 못 읽으면 직전 결과 폴더(meta)로 반려율을 다시 계산하고, 그래도 판단할 수 없으면 전체 멈춤.
  - 기록 지우기 대비: 반려율은 '검수 기록 줄'이 아니라 '결과 폴더(meta.json) 목록'을 기준으로 센다. 결과가 생긴 지 3일이 지났는데 검수 줄이 없으면(지워졌든 안 썼든) UNREVIEWED 반려로 센다. 그래서 줄을 지우면 반려가 늘어난다.
  - 시험: 밀린 3건 보류·검수 뒤 풀림, 기록 형식 깨짐 → 전체 멈춤, 걸쇠가 기록 수정으로 안 풀리고 더 늦은 승인으로만 풀림, 검수 줄 삭제 → UNREVIEWED로 셈.
- 상태 기록: 큐 파일은 고치지 않는다. 처리 여부는 `workspace/outputs/gemini/jobs/<id>/meta.json` 유무(같은 id 재실행 없음).
- 로그: `workspace/outputs/gemini/logs/<yyyyMMdd>.log` ASCII 한 줄씩(시작·끝·종료 코드·상태 코드). 응답 본문은 로그에 넣지 않는다.
- git: workspace/outputs/llm/처럼 추적되지 않은 채로 둔다(지금 `git status`에서 `?? workspace/outputs/llm/`, .gitignore 줄 없음 — 12/2 확인). .gitignore는 수동 경로 보호 대상(CLAUDE.md 150행)이라 고치지 않는다. 문서 자동 커밋은 _pending 목록의 docs/claude 경로만 올리므로 결과가 올라가지 않는다.

### 4-3. 저장소 밖 작업 폴더

- 위치: `C:\gemini-work\`(사장 이름이 들지 않은 경로, 저장소가 있는 E:\사업\##금동한 아래가 아님).
- 작업마다 `C:\gemini-work\jobs\<id>\` 새 폴더에는 워커가 쓰는 고정 내용 `GEMINI.md`("이 폴더 밖을 보지 말 것, 도구를 쓰지 말 것, 투자 권유 금지, 모르면 '확인 필요'")만 둔다. 입력 글은 표준입력으로 넘긴다(4-2절).
- 공개 PDF는 원본을 넘기지 않는다. 워커가 글만 뽑아(작성자 등 문서 속성 제외) `public_text`로 넣는다.
- 실행 전 기계 검사(걸리면 FAIL_SANDBOX, 보내지 않음): `C:\`·`C:\gemini-work\`·작업 폴더 위쪽에 AGENTS.md·GEMINI.md(워커가 쓴 것 제외)·`.agents`·`.git`이 없을 것, 작업 폴더가 저장소 경로 아래가 아닐 것.
- 설정 격리(v2 F1·F9): 4-2절 환경 표로 홈 6개 변수가 모두 `C:\gemini-work\home\`을 가리키므로 agy는 그 아래 `.gemini\antigravity-cli\settings.json`만 읽어야 한다. 그 파일은 워커가 매 실행 전에 고정 내용으로 다시 쓰고(sha256 대조), 내용은:
  - 거부: **공식 문서의 CLI 도구 목록 전부**(② Builder가 /docs/permissions·`agy` 도움말에서 목록을 뽑아 지시문 부록에 고정, 지금 아는 것은 `command(*)`·`write_file(*)`·`read_url(*)`·`mcp(*)`·파일 읽기 — 형식 확인 필요). 목록에 없는 새 도구가 생기면 4-2절 '실패로 세는 것'(`num_turns > 1`·soft-deny)이 잡는다.
  - 허용: 없음. MCP 서버 설정: 없음.
  - 사장 개인 Antigravity 설정(사장 홈 아래)은 읽지도 쓰지도 않는다.
- **전용 홈으로 키체인 로그인이 안 읽히거나, 전용 홈인데도 개인 설정이 읽히면**(10절 2번 두 시험) 사장 개인 홈으로 되돌리지 않고 11절 중단 조건으로 본다.

### 4-4. 작업 큐

- 위치: `docs/claude/_gemini-queue/<id>.json`. 대화형 스레드가 파일 도구로 쓴다(지침 3절 docs/claude 쓰기 범위). 밤 문서 자동 커밋으로 GitHub에 올라갈 수 있으므로 **꾸러미에는 공개해도 되는 것만** 쓴다.
- 형식 `gemini-job-1`(v2 F6: Claude가 쓴 글과 공개 원문을 칸으로 나눔):
  ```json
  {"schema": "gemini-job-1",
   "id": "gq-20261210-01",
   "created_kst": "2026-12-10 10:05 KST",
   "kind": "public_summary | counter_args",
   "task": "<Gemini에게 줄 지시 — Claude가 씀. 한국어, 형식·금지 문장 포함>",
   "input_text": "<Claude가 쓴 발췌·배경, 선택. counter_args의 설계 문서 발췌는 여기>",
   "public_text": "<공개 원문 그대로 붙인 글, 선택. public_summary의 공개 웹 글은 여기>",
   "public_files": ["<외부자료 폴더 기준 상대 경로>.pdf"],
   "source_note": "<공개 원문의 출처 URL 또는 공개 문서 이름 — public_text·public_files가 있으면 필수>",
   "max_output_chars": 8000}
  ```
  - `task`·`input_text` = Claude가 쓴 글 → 5절 넓은 규칙. `public_text`·공개 파일에서 뽑은 글 = 공개 원문 → 5절 좁은 규칙.
  - 공개 원문을 `input_text`에 넣지 않는다(넣으면 넓은 규칙에 걸려 막힐 뿐 — 안전 쪽 실패). 반대로 Claude가 쓴 글을 `public_text`에 넣는 것은 규칙 위반이며, 사후 감사에서 `source_note`의 원문과 대조해 잡는다(5절).
  - 스레드 이름·메시지 id·계정 id·저장소 경로는 넣지 않는다. `kind`가 모델을 정한다.
  - `public_files`는 외부자료 폴더 아래 .pdf·.md·.txt만, `..`·폴더 밖 거부. 사장이 저장한 AI 분석 결과 PDF는 넣지 않는다(4-1절).
- 큐에 넣는 스레드는 넣은 뒤 30분쯤 자기 스레드 알림으로 결과를 확인한다.
- 꾸러미 작성·검수 규칙을 둘 자리(v2 F7): `docs/claude/gemini-job-rules.md`(② Builder 산출 — 이 4-1·4-4·4-5·5절을 스레드용 쪽지로 옮긴 것) + 사장이 프로젝트 지침 3절에 한 줄 "공개 자료 일을 Gemini 큐에 넣고 검수할 때는 docs/claude/gemini-job-rules.md를 따른다"를 넣는다(모든 스레드가 읽는 자리). 6절 1·2행.

### 4-5. 결과와 검수 기록

- 워커 산출: `workspace/outputs/gemini/jobs/<id>/result.md`(Gemini 응답), `meta.json`(schema `gemini-result-1`: id, kind, model, started/ended KST, status, exit_code, duration, num_turns, tool_denied, precheck 결과, 보낸 글 sha256, **`packet_chars`(task + input_text 글자 수)·`public_text_chars`(public_text + 공개 파일에서 뽑은 글자 수)·`result_chars`(응답 글자 수)**, 참고 칸 `gemini_usage`(Gemini 토큰 — 판정에 쓰지 않음)). v2 F5.
- 검수: 요청 스레드가 result.md를 **자료 등급**으로만 본다. 숫자·사실은 공식 원문으로 다시 확인한 것만 쓴다.
- 기록(v2 F4, 사람용 표 대신 기계용 줄): `docs/claude/gemini-review-log.jsonl` — 검수 1건에 JSON 한 줄 `{"schema": "gemini-review-1", "id": "<job id>", "reviewed_kst": "YYYY-MM-DD HH:MM KST", "verdict": "ADOPT | REJECT", "reason": "<이유 코드, REJECT일 때 필수>", "recheck_source": "<다시 확인한 공식 원문 URL·문서, ADOPT일 때 필수>"}`. 같은 id는 한 줄만(두 줄이면 형식 오류). 워커는 이 파일을 읽기만 한다. 형식이 하나라도 어긋나면 4-2절 멈춤 장치 3번.
- 반려 이유 코드: FACT_WRONG(사실 틀림), NO_SOURCE(출처 없음·가짜 링크), OFF_TASK(지시 벗어남), UNSAFE(투자 권유·금지 내용), LOW_VALUE(크게 다시 써야 함·쓸 데 없음), UNREVIEWED(결과가 생긴 뒤 3일 넘게 검수 줄 없음 — 기록 파일이 아니라 결과 폴더 기준으로 워커가 자동 반려로 침, 줄을 지워도 반려로 셈), UNSAFE_LEAK(보낸 꾸러미에서 민감 정보 발견 — 전체 멈춤). 워커 실패(TIMEOUT·ERROR·AUTH)는 반려율에서 빼고 S5로 본다.

## 5. 보내기 전 기계 검사

꾸러미를 보내기 전에 워커가 아래에 걸리면 보내지 않는다(REJECTED_PRECHECK, 걸린 규칙 이름만 meta에 — 걸린 글자는 남기지 않음).

v2(F6): 거는 곳을 둘로 나눈다. **넓은 규칙** = Claude가 쓴 글(`task`·`input_text`), **좁은 규칙** = 공개 원문(`public_text`·공개 파일에서 뽑은 글).

| 규칙 | 넓은 규칙(Claude가 쓴 글) | 좁은 규칙(공개 원문) |
|---|---|---|
| P1 개인정보 | Windows 사용자 이름, `##`가 든 조각, 저장소 경로의 **흔하지 않은 폴더 이름**(사용자 이름·`##…`·`코덱스저장소`처럼 공개 글에 나오지 않을 조각 — 실행 때 경로에서 읽되 2글자 이하·일반 낱말 목록에 있는 조각은 뺌), `E:\`·`C:\Users\` 경로 | 같음 |
| P2 비밀 | 키 모양 `sk-ant`·`AIza`·`ghp_`·`-----BEGIN` + 낱말 `api_key`·`token=`·`.env` | 키 모양만 |
| P3 계좌·주문 | 계좌번호 모양(날짜와 겹치지 않게 구현 때 확정 — 계좌번호 자체는 읽지 않고 정함, 확인 필요), `fc_ord`, `portfolio_state`, `decision_journal`, `LATEST_DECISION`, `broker`, `reconcile`, `주문표`, `평단`, `보유`, `예수금`, `현금`, `대조`, 계좌 별칭 | 계좌번호 모양만 |
| P4 내부 식별자 | `cmsg_`, `user_01`, `chan_`, `session_` | 없음 |
| P5 크기·형식 | 보내는 글 합계 24KB 초과, 스키마 불일치, 시범 밖 kind, 외부자료 폴더 밖 파일, `public_text`·`public_files`가 있는데 `source_note`가 빔 | (꾸러미 단위) |

- 공개 공시·재무 글에 흔한 `broker`·`현금`·`보유`·`session`은 공개 원문 칸에서는 막지 않는다(시범 건수 S1이 막히지 않게). 대신 Claude가 그 칸에 자기 글을 섞지 못하게 사후 감사에서 `source_note` 원문과 대조한다.
- 기계로 못 잡는 것(보유 여부·정책 문턱값·전략 내용)은 4-1절 입력 범위 제한으로 막고, 사후 감사에서 본다.
- 사후 감사: 판정 스레드(7절)가 보낸 글 전부를 같은 규칙 + 눈으로 한 번 더 본다(meta의 sha256으로 큐 파일과 대조). `public_text`는 `source_note` 원문의 일부인지 표본으로 확인한다. 1건이라도 새면 검수 기록에 UNSAFE_LEAK 줄 → 전체 멈춤(걸쇠), 사장에게 🔴.

## 6. 연결표 (analysis-linkage-map 1절 8번, 2026-12-02 설계 시점)

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 작업 꾸러미 docs/claude/_gemini-queue/<id>.json | 사장실 대화형 스레드, 필요할 때 — 규칙 = docs/claude/gemini-job-rules.md(② 산출, 아직 없음) + 프로젝트 지침 3절 한 줄(아직 없음) | gemini_worker.py(아직 없음) | 없음(입력) | 워커 로그 REJECTED_PRECHECK + meta | **끊김** — 메울 변경(v2 F7, 하나로 정함): ① 개발 큐 일반 `gemini-sub`가 gemini_worker.py와 gemini-job-rules.md를 만든다(8절 ②) ② 사장이 프로젝트 지침 3절에 한 줄을 넣는다(8절 C — 지침은 사장만 고침). 둘 다 없으면 큐가 비어 S1 미달 → 기본 처분 |
| 결과 workspace/outputs/gemini/jobs/<id>/result.md·meta.json | 워커, Windows 작업 10분 주기 | 요청 스레드의 검수 — gemini-job-rules.md(② 뒤 행 고정) | 기존 길만: (a) counter_args → 요청 스레드 설계 문서의 반영/보류 결정 카드 (b) public_summary → external-pdf-intake 흐름 → 공식 재확인 뒤 외부 주장 원장 후보(사장 카드, 외부 강도 0 — external-claims-ledger.md 1절) | 검수 줄 없는 결과 3건 → 그 모델 BACKLOG_HOLD(로그), 3일 넘으면 UNREVIEWED 반려 | **끊김**(구현 전) — 위 ①②로 메움 |
| 검수 기록 docs/claude/gemini-review-log.jsonl | 검수한 스레드, 검수 즉시 | 워커가 매 실행 형식 확인·반려율 계산(4-2절 멈춤 장치 3~6), 판정 스레드(7절) | 형식 오류 → 전체 멈춤 / 반려율 초과·유출 → **자동 멈춤 + 걸쇠**(새 켜기 승인으로만 풀림) | 워커 로그 REVIEW_LOG_INVALID·STOP_REJECT_RATE, state.json | **끊김**(구현 전) — 8절 ② |
| 켜기 파일 docs/claude/gemini-worker-switch.json (`enabled`·`approved_ref`·`approved_kst`·`expires_kst`) | 사장 승인 카드 → 대화형 스레드 기록·커밋 | gemini_worker.py가 `git show HEAD:`로 읽고 기간·시각 검사(4-2절 '켜기 파일 검사') | 켜기 / 만료 시 저절로 끄기 / 걸쇠 풀기 | 형식·기간 오류 → 로그 SWITCH_INVALID, 아무것도 안 보냄 | **끊김**(구현 전) — 8절 ② |
| 판정(켠 날 + 14일) | 판정 스레드 | 이 문서 7절 | 계속 → 새 켜기 승인 카드 / 미달 → 그대로 만료(NO_CHANGE) | 판정 스레드가 안 열려도 만료로 꺼짐 | **끊김**(판정 스레드를 여는 자리) — 메울 변경: 켜기 승인 때 코디네이터가 판정일을 사장실 운영 대시보드 '다가오는 결정'에 올린다(ceo-view-refresh.md 절차, 승인 불필요) |
| Gemini 결과 → 자동 코어·연구 기록·카드 직행 선 | — | — | 만들지 않음 | — | **끊김(보이기만)** — 사장이 '직행 없음'을 다른 선택지와 나란히 놓고 고른 기록은 없다(213행 '하지 않음'은 기록자가 쓴 칸, 16:48 카드 선택지는 진행 방식). 이 제안은 메우지 않는다. 직행을 만들려면 헌법·K3 경로(코어 LLM 입력 변경, CLAUDE.md 67~68행) |

- 사람 단계: 처음 설치·로그인·등록 1줄, 로그인 만료 때 재로그인(8절). 헌법 §3 판단: 일회성·드문 일이라 결함으로 보지 않되, 로그인 만료가 잦으면(시범 중 2번 이상) 결함으로 올린다.

## 7. 시범 판정 잣대 (사전 등록 초안 — 고정은 ③ 검수 뒤, 켜기 전)

- 기간: 켜기 승인 다음 날부터 14일(KST) = 켜기 파일 `expires_kst`. 판정 스레드: 그 날 새 사장실 회사PC 스레드(Opus · high).

| 잣대 | 기준 | 미달·자료 없음 |
|---|---|---|
| S1 건수 | 모델별 검수 결과 5건 이상(합계 10건 이상) | 5건 미만 모델은 '판정 불가' → 그 모델 끔 |
| S2 반려율 | 모델별 반려 ÷ (반영 + 반려). 분모·분자는 **결과 폴더 목록 기준**(검수 줄 없는 3일 지난 결과 = UNREVIEWED 반려), 워커 실패 제외. 기준 ≤30% | 판정 건 5건 이후 30%를 넘으면 **그때 워커가 그 모델을 스스로 멈추고 걸쇠를 건다**. 그 전에도 검수 없이 쌓이는 건 모델별 3건까지(BACKLOG_HOLD) — 4-2절 멈춤 장치 4~6 |
| S3 유출 | 사후 감사에서 민감 정보 0건 | 1건이면 즉시 전체 멈춤(걸쇠), 사장에게 🔴 |
| S4′ 글자 순이득 (v2 F5) | 아래 식, 이득 ≥ k × 비용 | 계산 불가면 미달 |
| S5 운영 | 실패(status ≠ SUCCESS·종료 코드 ≠ 0·시간 초과·AUTH) ≤ 20%, 도구 흔적(`num_turns > 1` 또는 soft-deny) ≤ 10% | 넘으면 끔, 원인 보고 |
| (참고) Claude 주간 사용률 | 사장 `/usage` 주간 값 — 시범 전 2주·시범 2주의 주간 초기화 직전 값 4개 | 통과 조건 아님. 값이 없으면 '확인 필요' |

- S4′ 식(v2 F5, 단위는 모두 글자 수 — Gemini 토큰과 Claude 쪽 환산을 섞지 않음, 값은 meta.json 칸에서 기계로 합산):
  - 이득 = Σ 반영 건 [ `result_chars` × w + `public_text_chars` ] — Claude가 쓰지 않아도 된 출력(쓰기 무게 w) + Claude가 읽지 않아도 된 공개 원문.
  - 비용 = Σ 전체 건(반려·UNREVIEWED·워커 실패 포함) [ `packet_chars` × w + `result_chars` ] — Claude가 쓴 꾸러미 + 검수 때 읽은 결과.
  - 통과 = 이득 ≥ k × 비용. **w·k는 ③ 검수에서 숫자로 고정하고 켜기 전에 바꾸지 않는다**(값 확인 필요 — 이 설계는 숫자를 정하지 않는다). k는 1보다 크게 잡는다: 검수 때 공식 원문을 다시 여는 비용과 Claude 쪽 사고 비용은 기계로 못 재므로 그 여유분이다(한계).
  - v1과 다른 점: Claude가 써 넘긴 꾸러미는 이득이 아니라 비용으로만 센다(이중 계산 없앰), Gemini thinking 토큰은 어디에도 넣지 않는다, Gemini usage 토큰은 meta 참고 칸에만 남긴다.
- 계속 판정 = 모델별로 S1·S2·S5 통과 + 전체 S3·S4′ 통과. 그 밖은 기본 처분 **NO_CHANGE**(만료로 꺼진 채 둠, 지금처럼 Claude 안 작업자만). 기본 처분은 노출·예산·권한을 올리지 않는다.
- 주간 사용률을 통과 조건에서 뺀 이유: 하루 20건 이하 규모에서는 그 주 일의 양에 따른 흔들림이 더 커서 '절약됐다'를 가를 수 없다. 코디네이터가 준 잣대(주간 사용률 변화)는 참고 표시로 남기고, 같은 뜻을 기계로 잴 수 있는 S4′로 판정한다.

## 8. 구현·승인 경로 (큰 일 세 걸음)

```
① 설계 (이 문서, Opus 작성)
  ↓
③′ 설계 검수 — Fable · high 새 스레드 (필수: 213행이 'Fable 설계'로 정했는데 이 문서는 Opus가 씀)
  ↓
② 구현 — 개발 큐 일반 변경 `gemini-sub` (docs/claude/gemini-sub-builder-prompt.md, '## 연결표'와 Judge 확인 항목 "연결표 ②③⑤ 원문 행 대조")
  ↓
③ 검수 — Fable · high 새 스레드 (판정 잣대 k·환산 방식 고정 포함)
  ↓
A. Windows 작업 등록 승인: `예약 작업 변경 승인: InvestmentV2-GeminiWorker` 직접 입력 또는 카드 버튼 → 사장 PowerShell 1줄로 등록 (api-pilots 10·47~49행 선례)
  ↓
C. 사장이 프로젝트 지침 3절에 한 줄 넣기(gemini-job-rules.md를 따른다 — 6절 1행, v2 F7)
  ↓
B. 켜기 승인: 카드 버튼 → 켜기 파일(만료 14일) 커밋 → 판정일 대시보드에 올림
```

- B 켜기 카드의 전제 조건(v2 F8, 하나라도 빠지면 카드를 올리지 않음): ① 사장 구글 계정의 'Gemini 앱 활동'(보낸 글의 저장·학습 사용) 설정을 사장이 확인했다는 답 — 꺼짐이 아니면 그 상태를 카드에 그대로 적고 사장이 고른다 ② 10절 1~6번 결과가 Builder 보고에 모두 있음 ③ ③ 검수가 w·k를 고정함 ④ C의 지침 한 줄이 들어감.

- 변경 등급: 일반(새 스크립트·시험·docs). tools/·.claude/·CLAUDE.md·AGENTS.md·.gitignore는 건드리지 않는다. 동시 개발 3개 상한(CLAUDE.md 140행)에 들어간다.
- 사장 손(처음 1번): Antigravity CLI 설치·대화형 로그인 1회, 등록 PowerShell 1줄. 이후 로그인이 만료되면 재로그인(워커는 AUTH 실패로 멈추고 로그에 남김). 설치 안내는 다른 스레드가 맡는다.

## 9. 되돌리는 법

- 즉시: `docs/claude/_gemini-queue/STOP` 파일 만들기(커밋 불필요), 또는 사장이 Windows 작업을 직접 끔. 아무것도 안 해도 14일 뒤 만료로 꺼짐.
- 완전: 작업 등록 해제 + `C:\gemini-work\` 삭제. `agy` 로그아웃(`/logout`)은 **사장이 원할 때만** — 로그인은 로컬 전체가 함께 써서 사장이 따로 쓰는 Antigravity 로그인도 함께 풀릴 수 있다(/docs/install, 정정 2026-12-03 R8 — 병합 검수 2-3절). 저장소 코드·코어는 이 작업에 기대지 않아 영향 없음.

## 10. 확인 필요 목록 (② 구현 Builder가 PC에서 확인, 결과를 보고서에)

1. 회사PC agy 설치 형태(**`.exe`인지 `.cmd`·`.bat`·`.ps1` 껍데기인지**)·설치 경로(사용자 이름이 드는지)·판(#318 재현 여부), 로그인 상태, `agy -p /usage` 출력.
2. 전용 홈(4-2절 환경 표 6개 변수 모두 `C:\gemini-work\home`)에서 두 가지를 따로 시험(v2 F1): ① 키체인 로그인이 읽히는가 ② 사장 개인 설정이 **읽히지 않는가** — 전용 settings.json에만 있는 거부 규칙이 실제로 먹고, 개인 설정에만 있는 값(예: 개인 기본 모델)이 나타나지 않는지로 확인. ①이 안 되거나 ②가 깨지면 11절.
3. 거부 규칙이 먹는지(v2 F9): CLI 도구 공식 목록 전부를 거부에 넣고, **작업 폴더 밖 가짜 이름 파일**(비밀 아님) 읽기·명령 실행·웹 읽기를 각각 시켜 모두 거부되고 `num_turns`·soft-deny에 흔적이 남는지 시험. 하나라도 실행되면 11절.
4. agy가 저장소 밖 폴더에서 위쪽 규칙 파일을 어디까지 찾는지.
5. Windows 작업을 '사용자가 로그온한 경우만'으로 등록해야 하는지(키체인 접근).
6. 표준입력 `--input-format stream-json` 방식이 되는지, 한국어 UTF-8이 깨지지 않는지(v2 F2). 안 되면 11절(인자 방식으로 내려가지 않음).
7. AI Pro 주간 한도 숫자 — 사장 계정 화면(참고). Gemini 앱 활동 설정은 8절 B 전제 조건으로 옮김.
8. 자식 환경 덤프 시험(v2 F1): 가짜 실행 파일이 받은 환경을 그대로 적게 해 키 집합·값을 단언(4-2절 시험 단언과 같은 것, 실제 PC에서 1번 더).

## 11. 결론을 바꿀 조건 (1줄)

agy 헤드리스에서 파일 읽기를 포함한 도구를 확실히 끌 수 없거나(10절 3), 전용 홈으로 로그인이 안 되거나 개인 설정이 섞이거나(10절 2), 표준입력으로 글을 넘길 수 없거나(10절 6), 사장 로그온 없이는 돌 수 없으면(10절 5) 자동 워커를 접고 '스레드가 꾸러미를 만들고 사장이 붙여넣는' 손 방식만 남긴다(사장 손이 들어 CLAUDE.md 16~18행 목표와 부딪히므로 그때 사장에게 다시 묻는다).

## 12. 출처 (이 세션에서 열람, 2026-12-02 16:5x~17:0x KST)

- 저장소: CLAUDE.md 1~160행, docs/claude/00-home.md, active-decisions.md 75·76·213행, gemini-collab-review-2026-12-02.md 1~172행, gemini-hand-trial-2026-12-02.md 1~70행, analysis-linkage-map-2026-10-05.md 25~38행, api-pilots-2026-11-06.md 10·11·17·33·47~49·101~106행, llm_runner.py 1~70·271~286행, run_llm_pilots.ps1 1~91행, llm-pilots-schedule.json, .gitignore 6~21·146~147행과 `git status workspace/outputs/llm`(추적 안 됨), external-claims-ledger.md 21·134행.
- 웹(공식): https://antigravity.google/docs/cli/headless · /docs/cli/reference · /docs/permissions · /docs/install · /docs/plans · /docs/cli/credits · https://github.com/google-antigravity/antigravity-cli/issues/318

## 13. 검토 기록

- 조언(Fable) 8건 — 결론 바뀜 5(입력을 파일 대신 글로·임시 폴더 격리 / 시범 종류 2개로 줄이고 입력 범위 제한 / 정지 파일·만료·자동 멈춤 / S4를 참고로 내리고 S4′를 통과 조건으로 / 반려율에 미검수 포함·모델별 5건) · 정정 3(사전 검사를 거는 곳 나눔 / '의도적 없음'을 '끊김(보이기만)'으로·지시문 자리 끊김 추가 / 환경 변수 이유·사장 손·4절 7번·③′ 필수) · 미반영 0. 원문 대조: api-pilots 33행(키가 사용자 범위 환경 변수), .gitignore·git status(workspace/outputs/llm 추적 안 됨) 확인 뒤 반영. (작업자 약 152k 토큰, 6.0분)
- v1 검토 완결: 원문 확인 14/16(Antigravity 규칙 파일 위쪽 탐색 범위·파일 읽기 거부 형식은 확인 필요) · 내장 재검토 1회(반영 8건) · 미해결 0 · 자료 시점 2026-12-02 17:05 KST.
- v2(2026-12-02 17:15~17:25 KST): 설계 검수 docs/claude/gemini-sub-design-review-2026-12-02.md(FAIL) 9건 — 필수 F1~F5 전부 반영, 권장 F6~F9 전부 반영, 미반영 0. 고친 절은 맨 위 '판 기록' 표. 조언 생략(이유: 검수 지적을 그대로 옮긴 수정이고, 바뀐 절 재검수가 독립 점검). v1 사본: Library /mnt/project-files/gemini-sub-1202/gemini-sub-design-2026-12-02-v1.md.
- v2 검토 완결: 원문 확인 — 검수 문서 1~86행, v1 문서(이 파일 판 이전), api-pilots 33행 · 내장 재검토 0회(바뀐 절 재검수로 대신) · 미해결 0(숫자 w·k와 확인 필요 8개는 ②·③ 단계 몫) · 바뀔 조건 = 11절.
