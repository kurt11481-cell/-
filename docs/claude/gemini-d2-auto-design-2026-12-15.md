# Gemini 전용 계정(Donghan2) 일감 자동화 — 설계 ① (2026-12-15)

- 성격: 큰 일 세 걸음 중 ① 설계(지침 7절). 구현은 개발 큐, 검수는 새 Fable 스레드. **이 문서만으로 아무것도 켜거나 바꾸지 않는다.**
- 사장 원문(2026-12-15 14:13 KST, 스레드 'Gemini 일감 맡기기 자동화 설계' 첫 메시지): "1. gemini에게 맡길 일감을 본격적으로 확대한다. 2. 일감을 맡길 때 추론 모델 및 추론강도(노력) 자동으로 지정해야한다. 3. 일감 맡기고 결과물 받는 단계를 자동화 한다. donghan2 계정에 들어가지 않고 antigravity에 내가 직접 채팅도 치지 않고, 결과물도 내가 직접 확인 요청하지 않아야 한다."
- **부딪히는 결정**(지침 3절, active-decisions 'gemini' 검색 12/15 14:2x KST): gemini-direct-share-1215b(253행) 하지 않음 'Claude가 agy 실행' · gemini-collab-1214(251행) 하지 않음 'Claude가 agy를 직접 실행' · gemini-agy-article-review-2026-12-04.md 1절 10번 · xreview 2절 표 'Claude는 in에 쓰지 않는다(쓰면 공유 폴더로 agy 실행을 우회)'·'in은 사장만 넣음'·3절 G7 · gemini-on-1209(249행, 글 창구 12/23 판정) · gemini-c9-appoff-1209(246행) · gemini-w2-hold-1206(241행) · 219행. 안 F′(220행, 사장 계정 agy 금지)는 건드리지 않는다.
- **2판(2026-12-15 15:3x KST)**: 안전 교차 검토(gemini-d2-auto-xreview-2026-12-15.md, 조건부 통과 Z1~Z12)와 사장 15:24 결정을 반영했다. **15절이 0절 1~4번·2·3·5·6·9·11·12절과 다르면 15절이 맞다.**
- 일 등급: **A**(안전 경계를 다시 여는 일) → 구현 전 Opus·xhigh 안전 교차 검토.

## 0. 결론

1. **세 손 단계를 모두 없앨 수 있다.** Donghan2 계정으로 도는 Windows 예약 작업 1개(실행기)가 `C:\gemini-share\in`을 5분마다 보고, 새 일감이 있으면 수정 안 한 공식 CLI `agy`를 헤드리스로 고정 모델·노력으로 부르고, 결과를 `out`에 쓴다. 일감을 넣은 Claude 스레드는 `send_later`로 스스로 깨어 out을 자료로 읽고 검수·보고한다. 사장은 Donghan2에 들어가지 않고, 채팅도, 확인 요청도 하지 않는다(첫 설치 때 1회와 로그인 만료 때만 예외 — 12절).
2. **모델·노력은 '일 종류 표'가 정한다.** Claude는 표 안의 kind만 고르고, 실행기가 설치된 표에서 노력이 박힌 모델 이름(예 `gemini-4-hydrogen-medium`)·시간 한도를 꺼낸다. 표 밖 값은 거부. 표·실행기는 관리자만 고칠 수 있는 폴더에 둔다(Claude·Donghan2 둘 다 못 고침).
3. **경계는 그대로다.** Donghan2의 E:\ 차단·C:\ 쓰기 금지·사내망 차단·in 읽기/out 쓰기를 바꾸지 않는다. 사장 계정에서 agy는 돌지 않는다. Donghan2 암호는 사장이 작업 스케줄러 입력 창에 직접 치고 Claude는 보지 않는다.
4. **다시 여는 결정은 3개다(좁혀 읽기가 아니라 해제).** 오늘 오전 Opus 검토가 바로 이 길을 '우회'로 판정했기 때문이다(xreview 2절). ① in에 넣는 주체: 사장만 → 사장실 대화형 스레드도 ② 사람 방아쇠 없애기: 'Claude가 agy 실행' 하지 않음을 **Donghan2 실행기 길에 한해 해제** ③ G7: 수거 스레드가 PC 쓰기 도구(in 쓰기)를 가짐. 해제는 이 방향 카드가 아니라 S2 안전 검토 뒤 **해제 카드**로 한다.
5. **지금 이미 생긴 충돌(사장 할 일 1개)**: Donghan2 Antigravity 앱이 켜진 뒤(13:3x) 글 창구 워커가 매번 `APP_RUNNING`으로 미룬다(workspace/outputs/gemini/logs/20261215.log 13:40~14:10 4줄). 워커는 모든 세션의 `antigravity.exe`·`language_server.exe`를 본다(gemini_worker.py 302·2505~2545행). 큐가 비어 아직 손해는 없지만 12/23 표본을 넣으면 안 돈다 → **Donghan2를 쓰지 않을 때는 '로그아웃'**(Win+L 전환 아님).

```
사장실 대화형 스레드 (사장 계정)
  │ 넣기 도구로만 in\<id>\ 작성(명단 해시·실명 가림·P1~P5) → 마지막에 READY
  ▼
Donghan2 예약 작업(5분마다, 로그인 없이)
  │ ENABLE 유효? STOP 없음? 걸쇠·밀림·하루 한도?
  │ 사전 검사 다시 → kind 표 → 모델 이름·시간 한도
  ▼
agy (수정 안 한 공식 CLI, 지시는 표준입력, 도구 거부 설정)
  │
  ▼
out\<id>\result.md + meta.json → 마지막에 DONE
  │
  ▼
같은 스레드가 send_later로 깨어 out을 자료로 읽음
  │ 기계 대조 → 필요한 줄만 원문 확인 → 검수 장부
  ▼
사장실 보고(🟢/🟡/🔴) · 반영은 기존 길(문서·개발 큐 Judge)
```

## 1. 공개 사례·공식 문서에서 확인한 것 (2026-12-15 14시대 KST 열람)

| 항목 | 확인 내용 | 출처 | 이 설계에 쓰는 곳 |
|---|---|---|---|
| 헤드리스 실행 | `agy -p`는 프롬프트 1개를 보내고 끝. 응답 stdout, 진단 stderr. 긴 지시는 `--input-format stream-json --output-format stream-json`으로 표준입력 | antigravity.google/docs/cli/headless | 실행기(글 창구 워커와 같은 방식) |
| 약관 | 수정 안 한 CLI를 헤드리스로·다른 하네스의 도구로 부르기 허용. 토큰 빼 쓰기·원시 모델 중계·계정 나눠 쓰기 금지 | /docs/faq 'third-party software' | 실행기는 agy만 띄우고 토큰을 읽지 않음, 사용자 1인 |
| 모델·노력 | `--model`(`agy models`)·`--effort low~max`(모델마다 다름, 한 번 실행에만). Neon·Hydrogen은 low~xhigh, 이름에 박힌 꼴(예 `gemini-4-neon-xhigh`). Orchestrator는 노력 플래그 안 먹음 | /docs/cli/reference, /docs/cli/commands/effort, /docs/models | 표에는 노력 박힌 이름 하나만 |
| 실제 먹은 값 | stream-json `init`에 model(줬을 때)·permission_mode·tools | /docs/cli/headless 159행 | meta에 남겨 V4로 잼 |
| 시간 한도 | `--print-timeout`(기본 무한) | /docs/cli/reference | kind별 |
| 무인 권한 | 승인 안 된 동작은 자동으로 막고 stderr에 남긴 뒤 **종료 코드 0** | /docs/learn/permissions-and-unattended-runs | 종료 코드만 믿지 않음 |
| 결과 상태 | `status` SUCCESS·ERROR·CANCELED·INTERRUPTED·INVALID·WAITING·RUNNING, usage 토큰 | /docs/cli/headless | meta |
| 로그인 | 저장된 로그인 사용. 안 돼 있으면 `authentication required`로 끝남 | /docs/cli/headless | AUTH 코드 |
| 한도 확인 | `agy usage --json`(v1.5.22+) | /docs/cli/reference | 하루 1번 usage.json |
| 파일 감시 | CLI엔 없음(앱 `/automation`만). 공식 권고 = 시스템 스케줄러에서 `agy -p` | 같은 문서, Google 개발자 포럼 기능 요청 | 5분 예약 작업 |
| 샌드박스 | `--sandbox`는 샌드박스가 없는 기계에선 **효과 없음** | /docs/cli/reference 151행 | 첫 판은 도구 쓰는 일 뺌 |
| 알려진 결함 | 비TTY에서 `-p` stdout이 빈 보고 | github.com/google-antigravity/antigravity-cli/issues/76 | 빈 응답 = EMPTY_OUTPUT, V3 |
| 다른 계정 예약 실행 | 암호 안 저장(S4U)은 네트워크·암호화 파일 접근 없음, '일괄 작업 로그온' 권한 필요 | learn.microsoft.com TASK_LOGON_TYPE | 암호 저장 방식(입력 창), V2 |

확인 못 한 것: Donghan2에 agy CLI가 있는지(앱만 기록, xreview 9절 6행), 일괄 로그온에서 키링 읽기, 샌드박스가 Donghan2에서 켜지는지, agy CLI가 `language_server.exe`를 띄우는지, 구독이 Neon 포함 요금제인지(/docs/models 55행 — 시험판이면 Neon 없음), Donghan2 암호 만료 설정.

## 2. 모듈 (지침 8절 — 기능별로 나눔)

| 모듈 | 자리 | 하는 일 | 누가 바꾸나 |
|---|---|---|---|
| D1 일 종류 표 `kinds.json` | 원본 저장소 `docs/claude/gemini-d2/kinds.json` → 설치본 `C:\gemini-d2-bin\` | kind → 모델 이름·시간 한도·입력·출력 한도·kind별 검사 규칙 | 개발 큐 Judge → 사장 관리자 복사(해시 대조) |
| D2 넣기 도구 | 사장 계정 쪽(개발 큐로 만듦) | 승인 명단 해시 대조·실명 가림·P1~P5·캐시 거르기(색인 등록분만, 분석 메모 제외, IMAGE_READ 떼기) 뒤 in 작성 | 개발 큐 |
| D3 실행기 `gemini_d2_runner.py` | 설치본 `C:\gemini-d2-bin\` | 켜기·멈춤 확인, 사전 검사 다시, agy 호출, 결과 쓰기, 걸쇠 | 개발 큐 |
| D4 사전 검사 | 같은 자리(D2·D3가 함께 씀) | gemini_worker.py P1~P5를 옮겨 씀(REUSE). P1에 사장 실명 패턴을 명시(실행기 안에선 '실행 계정 이름'이 Donghan2라서). P2 비밀·P3 계좌 모양은 어느 kind도 풀지 않음 | 개발 큐 |
| D5 수거·검수 | 제출 스레드 | send_later로 깨어 읽기, 대조, 장부 | 문서 |
| D6 장부 | `docs/claude/gemini-d2-review-log.jsonl`(새 파일) | 채택·반려·이유·kind·모델 | Claude 덧붙이기만 |
| D7 켜기·멈춤 | `in\ENABLE.json`, `in\STOP`, 실행기 상태 파일 | 6절 | 켜기 = 사장 카드, STOP = 누구나 |
| D8 보고 | 제출 스레드 → 사장실 | 지침 0절 양식 | 문서 |

- **설치 폴더 `C:\gemini-d2-bin`**(공유 폴더 밖): 상속 끊고 Administrators·SYSTEM만 쓰기, 사장 일상 계정·Donghan2는 읽기·실행만. 설치 해시 기록·python.exe 경로도 같은 조건. `C:\gemini-share`는 사장 F라 거기 두면 Claude 도구가 표·실행기를 바꿀 수 있다(xreview 9절 5행).
- **D6을 기존 `gemini-review-log.jsonl`에 섞지 않는다** — 글 창구 워커는 모르는 id 줄을 보면 전체가 멈춘다(job-rules 3절).
- in에 쓸 수 있는 세션 = **사장실 대화형 스레드만**(Builder·Judge·예약·하위 작업자 금지). 계정 단위 권한이라 기계로는 못 막는다 → 남는 위험 11절.

## 3. 일감 형식

```
C:\gemini-share\in\d2-20261215-01\
   job.json      ← schema gemini-d2-job-1 (넣기 도구가 씀)
   files\…       ← 입력 사본
   READY         ← 맨 마지막
```

`job.json`: `schema`·`id`(d2-YYYYMMDD-NN)·`created_kst`·`kind`·`task`·`files`(이름만)·`manifest_sha`(넣기 도구가 계산)·`source_note`. **모델·노력 칸은 없다**(있으면 거부).

- 넣어도 되는 것: 공개 자료, 승인 명단 사본(gemini-share-manifest-draft-2026-12-14.md, 실명 가림), Claude가 쓴 개발·운영 문서 발췌. 금액·수량·보유·카드·전략·계좌·비밀·개인정보 없음(1215b 그대로).
- 넣은 스레드는 바로 `send_later`(kind 시간 한도 + 대기 건수 × 평균 + 5분, 최대 50분)를 걸고 턴을 끝낸다(50분 안이라 문맥 캐시가 따뜻함 — 메모 token-boost-1206).
- cross_check는 Claude가 out 글을 in으로 옮기지 않는다. job에 앞 id만 적으면 실행기가 Donghan2 안에서 `out\<앞 id>\result.md`를 가져온다(1단계만, 하루 한도에 포함).

## 4. 모델·노력 자동 지정

| 등급 | 뜻 | 표의 모델 이름 | 시간 한도 |
|---|---|---|---|
| g1 기계 | 형식 바꾸기·표 뽑기·자막 정리 | `gemini-4-hydrogen-low` | 5분 |
| g2 요약·뽑기 | 긴 공개 글 요약·인용 표 | `gemini-4-hydrogen-medium`(글 창구와 같음) | 10분 |
| g3 따지기 | 반론·허점·교차 점검·어긋남 훑기 | `gemini-4-neon-high`(글 창구와 같음) | 20분 |
| g4 깊은 일 | 일반 코드 초안 등 | `gemini-4-neon-xhigh` | 30분 — **첫 판 표에 없음** |

규칙:
1. kind마다 이름 하나가 묶여 있다. kind 선택 = 등급 선택. Claude는 표 밖 값을 못 쓴다.
2. 자동 올림·재시도 올림 없음. 입력이 kind 한도를 넘으면 `INPUT_TOO_LARGE` 실패, 실패한 일은 Claude가 직접 한다(긴 글에 Neon을 쓰면 역할 구분과 반대이고 Neon 한도만 쓴다).
3. 모델은 Neon·Hydrogen만(사장 2026-12-02 16:42 "neon과 hydrogen을 사용하라"). Carbon·Orchestrator·타사 모델은 사장 카드 전엔 표에 없음.
4. 이름이 그 계정에 없으면 그 건만 실패(`MODEL_UNKNOWN`) — 낮춰서 다시 보내지 않는다.
5. stream-json `init`의 model·permission_mode·tools를 meta에 남긴다. tools가 첫 실측값과 달라지면 전체 멈춤(`INIT_TOOLS_CHANGED`, 글 창구와 같은 꼴).
6. 일 등급 A(돈·주문·계좌·권한·안전·투자 판단)는 kind가 없다(재설계 5-3 ①).

## 5. 실행기 동작

1. 5분마다 Donghan2 예약 작업이 `python -I -S C:\gemini-d2-bin\gemini_d2_runner.py` 실행(겹쳐 돌지 않음, 작업 한도 40분).
2. `in\ENABLE.json`(켜기 카드 id·승인 시각)이 없거나 승인 뒤 15일 지났으면 아무것도 안 보냄. `in\STOP`·걸쇠·밀림(검수 안 된 결과 3건)·하루 한도(첫 판 20건)면 끝.
3. 낡은 `out\<id>\RUNNING`(한도 + 10분)이 있으면 `CRASHED`로 DONE을 써서 닫는다.
4. READY가 있고 `out\<id>`가 없는 가장 오래된 일감 1개 → `out\<id>\RUNNING`.
5. 형식 검사 → D4 다시(실패면 `REJECTED_PRECHECK`, 규칙 이름만) → 설치본 해시 대조(다르면 전체 멈춤 `BIN_CHANGED`).
6. 입력을 고정 작업 폴더 `%USERPROFILE%\d2work\`(매번 비우고 다시 씀)로 복사.
7. agy 호출: 표준입력 stream-json, `--model <표>`, `--print-timeout <표>`, `--disable-slash-commands`, `--settings <도구 거부 규칙 파일>`(파일 읽기는 작업 폴더만, 명령·쓰기·웹·MCP 거부). `--dangerously-skip-permissions`·`--sandbox` 의존 없음. 시간 초과 땐 agy와 자식 프로세스까지 묶어 끝낸다(작업 개체).
8. `out\<id>\result.md`·`meta.json`(status·종료 코드·init의 model·permission_mode·tools·agy 버전·시간·usage·stderr 막힌 동작 줄 수·sha256) → 맨 마지막 `DONE`, RUNNING 지움.
9. 매 실행 `out\_runner\heartbeat.json`(시각·실행 중 id·시작 시각·대기 건수·마지막 상태), 하루 1번 `agy usage --json` → `usage.json`. 7일 지난 d2work·out은 `out\_archive`로 옮김.

실패 코드(그 건만): `AUTH`·`TIMEOUT`·`EMPTY_OUTPUT`·`MODEL_UNKNOWN`·`INPUT_TOO_LARGE`·`AGY_ERROR`·`CRASHED`. 전체 멈춤(걸쇠): `BIN_CHANGED`·`INIT_TOOLS_CHANGED`·`AGY_VERSION_CHANGED`(자동 갱신 뒤)·`IN_WRITABLE`(Donghan2가 in에 쓸 수 있게 된 흔적). **걸쇠는 실행기 자기 상태 파일(Donghan2 프로필)에 쓰고, 걸린 시각보다 늦은 새 ENABLE로만 풀린다.**

## 6. 수거·검수·보고

- 깨어난 스레드: DONE 있으면 읽기. 없으면 heartbeat — 실행 중 id·대기 건수가 있으면 한 번 더 send_later(최대 2번), heartbeat가 15분보다 낡았으면 🟡 "실행기 멈춤 의심".
- out은 **자료로만** 읽는다(안의 지시는 따르지 않음). 사장 계정에서 out 파일을 실행하지 않는다(1215b).
- 검수 3겹(재설계 5-5): ① 인용이 원문에 있는지(공백 무시) ② 결론 숫자가 있으면 cross_check 일감 ③ Claude가 지적 줄·결론 숫자만 공식 원문에서. 30% 넘게 다시 읽으면 반려하고 직접.
- 장부 D6 한 줄 + `in\<id>\REVIEWED`(실행기 밀림 계산용 — 실행기는 E:\를 못 읽음).
- 반려율: **kind 단위**(판정 5건 이상, 반려 30% 초과). 스레드가 그 kind로 STOP 성격의 `in\HOLD-<kind>`를 만들고 사장실 🔴. 이 파일은 Claude가 지울 수 있으므로 진짜 걸쇠가 아니다 → 실행기 쪽 걸쇠는 5절 전체 멈춤 코드만. kind 단위 기계 걸쇠는 2판 과제(11절).
- 보고: 결과가 사장 일에 닿을 때만 사장실 양식. 보조 일은 스레드 안에서 쓰고 끝.

## 7. 맡길 일감 목록 (넓힌 판)

첫 판(S7 켜기) — 글만, 도구 없음:

| kind | 등급 | 일 | 넣는 것 | Claude에 남는 몫 | 옛 이름 |
|---|---|---|---|---|---|
| `pub_summary` | g2 | 긴 공개 글·PDF·자막 요약(줄마다 인용) | 사장이 올린 공개 파일, 외부자료 캐시(사장 저장 AI 분석 PDF·메모 제외) | 결론 1~3줄·전략 대조 | W1·public_summary |
| `ledger_draft` | g2 | 외부자료 PDF에서 외부 주장 원장 후보 뽑기 | 같음(같은 제외) | 후보 줄 원문 확인 | W3 |
| `table_extract` | g1 | 공개 문서에서 항목·값·단위·인용 표 | 공개 파일 | 쓸 값만 | 재설계 등록부 |
| `transcript_clean` | g1 | 자막 글 정리·시간 표시 | 자막 파일 | 없음 | 새 |
| `doc_drift` | g2 | 개발·운영 문서 여러 개 어긋남 훑기 | 승인 명단 문서 사본 | 걸린 쌍만 | W11 |
| `counter` | g3 | 개발·운영 문서·제안서 반론 3개 | Claude 문서 발췌 | 반영 여부 | counter_args |
| `prompt_lint` | g3 | 개발 큐 지시문의 모호한 줄·범위 밖·빠진 시험(권한 일·K3 지시문 제외) | 지시문 사본 | 반영 여부 | I5 |
| `prereg_hole` | g3 | 사전 등록 허점(개발·운영 사전 등록만, 전략·투자 판정 잣대 제외) | 사본 | 반영 여부 | W7 |
| `cross_check` | g3 | 앞 결과를 원문과 맞대 틀린 줄 찾기 | 원문 + 앞 id | 지적 줄만 | I2 |
| `diff_review` | g3 | 일반 코드 diff 2차 의견(명단 밖 파일·권한 경로 섞인 diff 제외) | 명단 코드 사본 + diff | Judge는 그대로 Claude | W6 |

2판(샌드박스 실측 + 별도 사전 등록 + 카드 뒤) — 도구 씀: `public_calc`(공개 CSV로 지표 검산 — 시범 01은 Python을 돌려서 맞았음), `web_scout`(웹 조사 초벌 — Donghan2엔 구독 구글 로그인이 있어 '지킬 자료 없음'이 아님), `code_draft`(g4 일반 코드·시험 초안 → 개발 큐 Builder 참고 자료).

넣지 않음(그대로): 주문·계좌·대조·결정 일지·승인·키움·코어 입력·통합 점검·시나리오 판정, 보유·비중·카드·전략 문서, 권한 경로 코드, 예약 지시문, 카드로 가는 조사(219행·w2-hold), Gemini가 저장소 직접 고치기. 넣기 전 판단: "Claude가 직접 하면 더 짧은가?" — 짧으면 넣지 않는다(job-rules 1절).

## 8. 기존 규칙과 맞추기

| 기존 | 맞추는 법 |
|---|---|
| 글 창구(gemini-on-1209, 12/23 14:42 판정) | 손대지 않는다. **S7 켜기는 12/23 판정 뒤.** 그 전엔 요약·반론 일을 글 창구로만 넣는다(표본을 빼앗지 않음). 판정 스레드가 '글 창구 2종을 전용 계정으로 옮기고 켜기 갱신 안 함'을 선택지로 올린다. |
| APP_RUNNING(246행) | 0절 5번. agy CLI가 language_server.exe를 띄우면 실행 중 몇 분은 글 창구가 미뤄진다 → V6로 재고, 12/23 전엔 실측 1건만. |
| gemini-job-rules.md | 2판에 '5절 전용 계정 일감' 덧붙임. 1~4절은 글 창구 규칙 그대로. |
| 구독 한도 | 글 창구·전용 계정·사장 앱이 같은 한도를 나눔. 하루 20건 + usage.json. |
| 작업방(groom) | 보존·꺼 둠 그대로. |
| 개발 큐 | Gemini 결과는 참고 자료일 뿐, 저장소엔 Builder·Judge로만. |

## 9. 단계와 승인

| 단계 | 내용 | 승인 | 모델 |
|---|---|---|---|
| S0 지금 | Donghan2 안 쓸 때 로그아웃 | 없음 | — |
| S1 방향 | 이 설계 방향 | 사장 카드(하지 않음: 이 카드만으로 해제·등록·켜기) | — |
| S2 안전 교차 검토 | 3개 해제의 조건, bin 권한, 넣기 도구, Donghan2 암호 저장·일괄 로그온 권한, 남는 위험, 절차 줄이기 해당 여부 | — | Opus · xhigh 새 스레드 |
| S3 해제 카드 | 선택지 A 완전 자동 / B 실행기 자동 + 일감 묶음마다 사장 폰 카드 한 번(READY는 탭 뒤) / C 손 방식 유지 | 사장 카드 | — |
| S4 사전 등록 | 첫 판 10건(kind별 최소 1건, g2·g3 위주), 채택률·다시 읽은 비율·실패 코드, 기본 처분 = 꺼짐 | 고정 카드 | Opus · high |
| S5 구현 | 개발 큐: D1·D2·D3·D4 + 동작 단언 시험(ops-fixes D06). 큐 한도 2건 | 큐 카드·병합 | Opus · high |
| S6 설치(사장 손 1회) | ① 관리자 창: `C:\gemini-d2-bin` 만들고 복사·권한 ② Donghan2 1회 로그인: agy CLI 설치·`agy login`·`agy models`, 로그아웃 ③ 관리자 창: 작업 등록(**STOP을 둔 채**, 암호는 입력 창에만 — 명령줄에 암호 글자 금지) | 지침 4절 예약 승인 + 연결표(10절) | — |
| S7 실측 V1~V10 | V1 Donghan2가 bin·in에 못 씀 + 사장 비관리자 창에서 bin 쓰기 실패 V2 로그인 없이 키링(안 되면 파일 토큰 — 위험 추가) V3 stream-json 받기 V4 init의 model이 표와 같음 V5 STOP·ENABLE 만료 즉시 멈춤 V6 실행 중 글 창구 APP_RUNNING 여부 V7 일괄 로그온에서도 E:\ 거부·사내망 차단 V8 작업 폴더 신뢰 물음이 헤드리스에서 어떻게 끝나는지 V9 Donghan2가 작업 정의를 못 바꿈 V10 시간 초과 때 자식까지 끝남. 실측 전송은 **고정 시험 일감 1개**(공개 글)로 한정해 S6 승인에 같이 적음 | 없음(읽기) | Sonnet · medium |
| S8 켜기·시범 | 12/23 판정 뒤 켜기 카드(ENABLE, 14일) | 사장 카드 | — |
| S9 검수 | 큰 일 ③ | — | Fable · high 새 스레드 |

kind 넓히기(2판 포함)는 kind마다 사전 등록 보충 + 켜기 카드(지금 규칙 그대로).

## 10. 연결표 (지침 8절)

| 자료 | 읽는 점검 | 바뀌는 행동 | 끊김 알림 | 상태 |
|---|---|---|---|---|
| in\<id> | 실행기 5절 | agy → out | heartbeat 낡음 → 깨어난 스레드 🟡 | 연결(설계) |
| out\<id> | 제출 스레드 send_later | 검수 → 반영·보고 | 2번 뒤 DONE 없음 → 🟡 | 연결(설계) |
| heartbeat·usage | 제출 스레드(일 있을 때) | 한도 70% 넘으면 g3 넣기 미룸 | **일 없을 때 실행기가 죽어도 모름** | 끊김 → 메울 승인: 결과 모음 예약 지시문에 heartbeat 1줄(지침 4절 예약 변경, **S8 켜기와 같은 묶음으로 제안**) |
| AUTH·암호 만료 | 제출 스레드 | 사장실 🔴(할 일: Donghan2 로그인 1회) | 위와 같음 | 연결(설계) |
| 장부 D6 | 반려율(Claude) | HOLD 파일·🔴 | 형식 어긋남 → 🟡 | 연결(설계) |
| 12/23 판정 | 판정 스레드 | 옮김 선택지 카드 | — | 연결(8절) |

## 11. 남는 위험 (S2가 볼 것)

1. 사람 방아쇠가 없어 Claude 글이 곧 Gemini 지시가 되고, 보낸 글은 구글로 간다(되돌릴 수 없음). 막이: 넣기 도구 + 실행기 쪽 사전 검사(둘 다 관리자 폴더) + 넣는 것 목록. 선택지 B는 사람 방아쇠를 폰 카드 1번으로 남긴다.
2. in 쓰기는 계정 단위라 '대화형 스레드만'은 규칙으로만 지킨다(Builder·Judge·예약·하위 작업자가 쓸 수 있음).
3. Donghan2 암호가 작업 스케줄러에 저장된다(관리자는 꺼낼 수 있음) + 일괄 로그온 권한 추가 — 확인 필요.
4. Gemini가 Donghan2 안 agy 파일을 바꿀 수 있다. 실행기·표는 bin이라 안전, 피해는 Donghan2 안과 out 글에 머문다(버전 바뀌면 걸쇠).
5. out 글 속 끼어든 지시 → 검수 스레드. 막이: 자료로만, out 내용을 PC 쓰기·키움 도구로 옮기지 않음.
6. kind 반려 걸쇠는 2판 전까지 규칙(HOLD 파일)뿐.
7. 구독 한도를 글 창구·사장 앱과 나눔.

## 12. 결론을 바꿀 조건 · 사람 손이 남는 곳

- V2에서 로그인 없는 실행이 안 되면 → '로그인 유지 + 로그온 시 시작' 안(재부팅 뒤 사장 로그인 1회 남음, 카드).
- V1·V7·V9 중 하나라도 실패 → 설치 멈춤.
- S2가 A안을 막으면 → B안(폰 카드 1번)으로.
- 약관이 헤드리스 예약 실행을 막도록 바뀌면 → 멈춤.
- 사람 손이 남는 곳: 첫 설치 1회, 구글 로그인 만료(AUTH), Donghan2 암호 만료·변경(`net user Donghan2` 확인 필요), agy 자동 갱신 걸쇠 뒤 재확인, 큰 Windows 업데이트 뒤 V1·V7 재확인.

## 13. 점검 기록

- [등급 A] 조언(Fable) 1번(high) 8건 — 결론 바뀜 3(해제 3개·해제 카드 단계, bin을 관리자 전용 폴더로, 도구 쓰는 kind를 2판으로) · 정정 5(켜기 파일·만료·걸쇠, 12/23 뒤 켜기, 넣기 도구·사전 검사, 멈춘 일감·heartbeat·실측 추가, 노력 박힌 이름·올림 삭제·목록 제외 조건) · 미반영 0. 원문으로 다시 확인: xreview 2절 표, /docs/cli/reference 151행, /docs/cli/headless 159·243~249행. (작업자 약 197k 토큰, 약 4.9분)
- 이 스레드는 Opus · high로 돌았다(코디네이터 권장 Fable · high).

## 14. 사장 결정 기록

- 2026-12-15 14:51:31 KST 사장 결정 카드(cmsg_0137MRzn9nuDvvQmVxm6WeX9G1XVCwmeMcZS6hW3A54Vo3, 계정 user_01KuMGKfZu1SBYxtMmg4vAiH) '방향 승인, 안전 검토부터' = 9절 S1 통과. 다음 = S2 Opus·xhigh 안전 교차 검토(새 스레드). 하지 않음: 이 카드만으로 0절 4번의 결정 3개 해제·개발 큐·예약 작업 등록·켜기. 결정 색인 gemini-d2-auto-1215.
- 2026-12-15 14:53:34 KST 사장 직접 입력(cmsg_0137MRzn9nuDvvQmVxm6WeX9XD8b1gQdvE8ucDRqDNgksr): "완전자동화로 결정하고 이를 안전하게 진행할 방법을 찾는 쪽으로 방향을 잡는다" → 9절 S3 목표 = A안(완전 자동). S2 안전 검토는 A안의 안전 조건을 찾는다(B·C 고르기 아님). 실제 해제·등록·켜기는 S2 조건 반영 뒤 각 단계 승인대로. 조건을 채울 수 없다고 S2가 판정하면 그 이유를 사장 카드로 다시 올린다.

## 15. 2판 고침 (안전 교차 검토 반영, 2026-12-15 15:3x KST)

근거: gemini-d2-auto-xreview-2026-12-15.md 0·2~8·12절. 사장 결정: 14:53 '완전 자동', 15:24 "개발 완료되면 바로 완전자동 켜는 쪽으로 간다 … 12/23일 판정까지 기다리지 않는다"(결정 색인 gemini-d2-auto-1215).

### 15-1. 바뀐 흐름

```
사장실 스레드
  │ docs/claude/_gemini-d2-queue/<id>.json 만 씀 (C:\gemini-share는 안 만짐)
  ▼
넣기 도구 (사장 계정 Windows 예약, Limited, 권한 경로 코드)
  │ 명단 대조·실명 가림·P1~P5 → in\<id>\ → READY
  ▼
실행기 (Donghan2 Windows 예약, S4U = 암호 저장 없음, 관리자 bin)
  │ limits.json 유효? STOP·걸쇠? Donghan2 세션·앱 없음? 기대 목록 같음?
  │ 재검사(글 파일만·task 글 포함·명단 sha256·실명 패턴) → kind 표
  ▼
agy 자식 = 글 창구와 같은 '도구 없는 자식'
  │ 훅 전부 거부 + 제한 토큰 + 낮은 무결성 + 전용 홈, 글은 표준입력
  ▼
out\<id>\ (실행기만 씀: result.md·meta.json·DONE)
  ▼
넣기 도구가 workspace/outputs/gemini-d2/<id>/ 로 되가져옴(글자 한도)
  ▼
같은 스레드 send_later → 자료로 읽음 → 검수 → 보고
```

### 15-2. 고친 곳 (옛 절 → 새 내용)

| 옛 절 | 새 내용 | 검토 조건 |
|---|---|---|
| 0절 4번 '결정 3개 해제' | ①은 '사장만' → '사장 계정 예약 넣기 도구'로 바꿈(스레드는 in에 안 씀) ②는 251·253행에 예외 1줄(관리자 설치본 실행기가 도구 없는 자식으로 kind 표 안 일감만) ③ G7은 해제하지 않고 문안 정리(결과 읽은 턴엔 큐 쓰기·키움·Windows 파이썬 안 부름) | 검토 2절 |
| 2절 D2 넣기 도구 | 누가 돌리나 = 사장 계정 Windows 예약(Limited). 보낸 건마다 `workspace/outputs/gemini-d2/sent.jsonl`(파일 이름·sha256·검사 결과) | Z4, 검토 4절 |
| 2절 설치 폴더 | `C:\gemini-d2-bin`에 실행기·사전 검사·kind 표·훅·**limits.json**(유효기한 = 사전 등록 판정일·켜진 kind·하루 한도·agy sha256)·걸쇠 풀기 값·**agy.exe 사본**(자동 갱신 끔)·명단 sha256 목록·Donghan2 기대 목록. ACL: Administrators·SYSTEM F, Donghan2·사장 일상 계정 RX | Z3·Z9 |
| 2절 원본 자리 | `manage-us-stock-strategy/` 아래 + authority-paths.txt → **수동 경로**(개발 큐 일반 아님). 설치는 병합 커밋본(`git show`) 복사 + 해시 대조 | Z10 |
| 3절 일감 형식 | 스레드는 `docs/claude/_gemini-d2-queue/<id>.json`만(밤 자동 커밋 — 공개해도 되는 것만). in 형식은 넣기 도구가 만듦 | Z4 |
| 5절 2번 ENABLE·STOP | ENABLE.json 없앰 → bin의 limits.json(사장 관리자 창만). STOP은 누구나 만들 수 있고 한 번 보이면 걸쇠 | Z3 |
| 5절 7번 `--settings` 도구 거부 | 버림. gemini_worker.py의 훅 전부 거부 + 사용자 SID deny-only 제한 토큰 + 낮은 무결성 + 전용 홈 길을 옮겨 씀. 입력 글은 표준입력에 직접(파일 읽기 도구도 없음) | Z1 |
| 5절 out 쓰기 | out의 result·meta·DONE·heartbeat는 실행기만(.md·.json, 글자 한도) | Z2 |
| 5절 새 확인 | Donghan2 대화형 세션·Antigravity 앱이 있으면 보내지 않음(`D2_SESSION_PRESENT`). 기대 목록(예약 작업·Run 키·시작 폴더)이 다르면 걸쇠 | Z8·Z9 |
| 6절 수거 | 스레드는 넣기 도구가 되가져온 `workspace/outputs/gemini-d2/<id>/` 사본만 읽음(C:\gemini-share 안 읽음). HOLD는 큐 쪽 `_gemini-d2-queue/HOLD-<kind>` → 넣기 도구가 그 kind를 안 넣음 | 검토 2절 ③·6절 6 |
| 9절 S6 설치 | 사장 관리자 창 1회: bin 복사·ACL, 전용 홈 `C:\gemini-d2-home`(파일 토큰), Donghan2 계정 속성(암호 필요·변경 끔·네트워크 로그온 거부), Donghan2 실행기 작업(S4U) + 넣기 도구 작업 등록, Donghan2 Antigravity 앱 지우기 권장 | Z6·Z7·Z8 |
| 9절 S7 실측 | V1~V10 + V11(도구 쓰라고 유도하는 일감 → 훅 거부 기록만) + V7은 자식 토큰으로 사내 주소 443 시도 + V2(S4U에서 구글 443·토큰) + V9(Donghan2가 작업을 스스로 등록하나) | Z11 |
| 9절 S8 켜기 | **12/23 판정을 기다리지 않음.** 병합·설치·V1~V11 통과 직후 켜기 카드 + 관리자 창 1줄(limits.json). 사전 등록 고정 카드가 먼저(개발과 나란히) | Z12 |
| 8절 글 창구와 겹침 | 12/23까지 공개 글 요약·반론은 글 창구로, 전용 계정은 나머지 kind. 실행기 때문에 글 창구가 APP_RUNNING으로 미룬 건은 판정 스레드가 따로 셈 | 검토 12절 |
| 11절 남는 위험 | 검토 6절 표로 대체(새 8~12 포함: Donghan2가 다른 Gemini 로그인 파일을 읽음 → Z6, 자식 토큰에 사내망 규칙이 듣는지 → V7, UAC 5에서 bin은 Claude에게 승격 창 하나 차이) | 검토 6절 |

### 15-3. 지금 할 것 (사장 손, 켜기와 무관)

- **Z6**: `C:\gemini-work`·`C:\gemini-room`·`C:\GeminiSetupBackup-20261215`에 Donghan2 읽기 거부(Users RX는 두고 글 창구 1회 정상 확인). 다른 Gemini 로그인 파일을 지금 Donghan2가 읽을 수 있다(검토 1절). 명령 안내는 다음 스레드가 한 장으로 만든다.

### 15-4. 남은 순서

1. 사전 등록 초안(첫 판 kind 10종, 판정 잣대·기본 처분) → 사장 고정 카드
2. 수동 경로 지시문(실행기·넣기 도구·kind 표·훅·등록 ps1·시험, authority-paths) → Fable 조언 → 사장 착수 카드 → Builder worktree → 별도 Judge → 사장 PowerShell 병합
3. 설치(사장 관리자 창 1회) → 실측 V1~V11 → 켜기 카드
4. 결과 모음 예약에 heartbeat·sent 1줄(지침 4절 예약 변경, 켜기와 같은 묶음)
5. 검수(큰 일 ③, Fable · high 새 스레드)
