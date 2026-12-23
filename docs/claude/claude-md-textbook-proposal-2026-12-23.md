---
id: claude-md-textbook-proposal-2026-12-23
type: proposal
status: "①~⑤ 착수 승인됨(2026-12-23 07:37:27 KST 사장 직접 입력 '5곳 오늘 착수', 12/23 하루 1회, 9절). Builder·Judge PASS(07:44 KST) 뒤 사장 PowerShell로 병합 끝(a51a09e, 09:09 KST). ⑥은 12/31 재검토 뒤 1/6부터(00:58:11 카드)"
as_of: 2026-12-23 01:2x KST
source: "사장 직접 입력 2026-12-23 00:13:05 KST — '…claude-code-best-practice.git 이 도구를 설치 적용해서 고칠 곳을 제안해줘, 특히 claude.md / … 우리도 지속적으로 이 도구를 모니터링하고 이 교과서를 반영하게 해줘'"
summary: "Claude Code 교과서(shanraisshan 저장소)와 공식 문서로 우리 CLAUDE.md를 대조한 결과. 고칠 곳 6곳(지금 문장·바꿀 문장·이유), 손대지 않을 곳, 매달 살펴보는 방법과 대조 기준."
consumers: "사장 결정 카드(이 스레드) · 다음 CLAUDE.md 개정 지시문(수동 경로) · 관제판 작업 textbook-monthly-1223(4·5절을 매달 읽고 5절 표를 고침)"
authority: "order_authority=false · quantity_authority=none. 이 문서는 승인이 아니다"
---

# Claude Code 교과서로 본 CLAUDE.md 고칠 곳

**부딪히거나 이어지는 결정**(active-decisions.md)
- harness-light-1221(281행): CLAUDE.md 줄이기(S2)는 아직 미승인이다. 아래 6곳은 S2 전체가 아니라 사실이 어긋난 줄만 고치는 작은 묶음이라 따로 승인이 필요하다. S2의 지키는 방법(조건 하나하나 대조, 역방향 대조, V5 문구는 따로, CRLF)은 그대로 쓴다.
- model-effort-reset 185행 · opus56-playbook 86행 · dev-duty 설계 18·151행: 모두 "다음 CLAUDE.md 개정 묶음"으로 미뤄 둔 줄이 있다. 이 문서가 그 묶음의 초안이다(②·④가 그 줄이고, '검사 횟수 줄'은 2절에서 넣지 않는 쪽으로 본다). 먼저 미뤘던 token-floor-1207(251행)은 12/08에 이미 반영됐다(커밋 2a6367a).
- authority-order-1222(290행): 권한 작업 순서는 recon-dt2(1/3까지) → 지수 3배 규칙(1/4) → 매수 주문표 2장 고침(buy-joint-order-1223, 12/23 00:54 더함) → 헬륨이다. 이 고침은 그 순서를 바꾸거나 앞지르지 않는다(0절 4번).
- duet-q4-recon(154행, 2026-11-04 사장 카드 'a 유지'): 27행 "Transition until T1 recording is switched on" 문구 정리는 **하지 않기로 닫혔다**. 다시 볼 조건이 오지 않아 이번에도 올리지 않는다.
- sc-1022 S4(37행)와 llm-wiki-1202(215행): CLAUDE.md의 다른 고침(창구 S4 반영 4곳, 114행 삭제)은 duet-k1 몫으로 기다린다. 이번 6곳과 줄이 겹치지 않고, 여기서 함께 하지 않는다. S4는 보호 경로를 '카드가 아니라 사장 직접 입력만'으로 정했고, 카드가 직접 입력과 같다고 본 예외(btn-approval)는 권한·한도 변경에만 적혀 있다(approval-venue-table 14행). 카드로 착수한 tools 선례(217행)도 있지만, 같은 CLAUDE.md 고침인 token-floor-1207은 사장 직접 입력으로 갔다(251행). 그래서 이번 착수도 **사장이 이 스레드에 직접 친 한 줄**로 받는다.
- D3 동결(106행): 새 규칙·문서·예약을 늘리지 않는다. 6곳은 새 규칙 0개이고, 살펴보기는 새 예약 없이 관제판 작업 1개로 한다.
- orch-1210(280행)·dev-duty-1222(284행)·model-effort-1222(286행)의 '하지 않음: CLAUDE.md 변경'은 각 결정의 범위를 그은 말이라, 고치려면 이번처럼 새 사장 결정이 있어야 한다.

## 0. 결론

1. **설치할 것은 없다.** 이 저장소는 프로그램이 아니라 읽는 교과서다. 원문이 스스로 그렇게 적는다: README '사용법' "Read this repo as a course, not as a workflow or skill", CLAUDE.md "reference implementation rather than an application codebase". 쓰는 법도 "팁 목록을 네 프로젝트에 대 보고 고칠 곳을 제안받아라, 특히 CLAUDE.md"이다(README 523행). 이번 일이 그 방법 그대로다.
2. **우리 CLAUDE.md는 크게는 합격**이다. 162줄로 기준(200줄 아래)을 지키고, 시험 명령·압축 지침·문서 가리키기가 있고, 꼭 지킬 금지는 대부분 설정(deny 29줄)과 주문 차단 훅이 막는다.
3. **고칠 곳은 6곳**이다. 5곳은 지나간 상태나 빈칸을 지금 사실에 맞추는 것이고, 1곳(시나리오 줄)은 끝난 이야기를 덜어내는 것이다. 권한·한도·승인 방법은 한 글자도 바뀌지 않는다.
4. **시점은 2027-01-06부터 첫 빈 개발 자리에 한 번에**를 권한다. 까닭은 셋이다. ㉠ 지금은 진행 중 개발이 3건으로 꽉 찼다(관제판 active 3건, 상한은 CLAUDE.md:140). ㉡ ⑥은 12/31 시나리오 재검토 결과를 봐야 글자가 정해진다. ㉢ 한 번에 하면 사장이 PowerShell에 붙여 넣는 일이 1번이다. 어긋난 줄 때문에 잘못 안내한 기록은 찾지 못했다.
   - 권한 자리(동시 1건)와의 관계: CLAUDE.md:152는 '권한·한도 변경'과 '보호 경로(CLAUDE.md 등)'를 나눠 적고, 같은 종류였던 token-floor-1207도 '권한·한도·승인 장소 변경 없음'으로 처리됐다. 반대로 11/03 문서(duet-q4-recon-draft 29·35행)는 CLAUDE.md 문구 고침이 권한 자리를 쓴다고 적었다. 두 기록이 어긋나므로, 착수 카드에서 '권한 자리를 쓰지 않는 문구 고침'으로 볼지 함께 묻는다. 쓴다고 정하면 이미 정해진 순서(authority-order-1222 · buy-joint-order-1223, 헬륨까지) 뒤로 가고 1/6 권장은 없어진다. 그보다 앞에 넣으려면 순서를 바꾸는 사장 결정이 따로 있어야 한다.
5. **살펴보기는 매달 한 번**이면 된다. 저장소는 90일에 커밋 935번이 쌓였지만 팁 내용이 달라진 것은 3줄뿐이었다(4절 실측).

## 1. 고칠 곳 6곳

원문은 회사PC CLAUDE.md(sha256 0b584d37…, 25,257바이트). 고친 사본과 비교본은 /mnt/project-files/bp-textbook-1223/draft/에 있다(회사PC 원본은 그대로).

### ① 3~8행 주문표 상태 — 지나간 상태 (확신 높음)
- 지금: `While decision_mode is compare (until the user's "켜"), tickets are labeled 비교 중 and are not entered.`
- 바꿀 문장: `Read the current decision_mode from workspace/policies/auto_core.json (switched to apply on 2026-11-18); while it is compare (until the user's "켜"), tickets are labeled 비교 중 and are not entered.`
- 이유: 사장이 11/18 16:05에 'T2 켜'를 쳤고(커밋 e095f2e) 지금 값은 apply다(auto_core.json 12행). 지금 문장은 아직 안 켠 것처럼 읽혀, 새 세션이 "아직 입력하지 마세요"라고 잘못 안내할 수 있다. 'compare면 사장이 켤 때까지 입력하지 않는다'는 안전 조건은 그대로 남기고, 지금 값은 파일에서 읽게 해서, 나중에 값이 바뀌어도 이 문장이 틀린 말이 되지 않게 한다.
- 근거: 공식 memory.md '오래된·서로 다른 지시를 정기적으로 지워라', 공식 prompt-audit의 '저장소가 앞서간 지시'.

### ② 148~149행 추론 노력 — 지금 쓰는 모델이 빠짐 (확신 높음)
- 지금: `… on Fable 5.1+, Opus 5.5, Sonnet 5.5 and Haiku 5.5 …`
- 바꿀 문장: `… on Fable 5.1+, Opus 5.5+, Sonnet 5.5+ and Haiku 5.5 …`
- 이유: 우리는 Opus 5.6·Sonnet 5.6을 쓰는데, 글자대로 읽으면 노력을 바꿀 때 재시작해야 한다. 공식 문서는 "Opus 5.5 and later, Sonnet 5.5 and later"다(prompt-caching.md 108행, 12/23 다시 확인).

### ③ 104~107행 키움 승인 고정 — 은퇴한 제도의 이력 (확신 높음)
- 지금: `Kiwoom acceptance pin: retired by redesign T1 (merged 510961a). … has status RETIRED and is kept as the list of formerly pinned files. Editing one of them no longer invalidates an acceptance; instead every auto-core run records …` (4줄)
- 바꿀 문장: `Guarded core files: every auto-core run records the git commit SHA and dirty paths, and in apply mode an uncommitted edit to a guarded file (the list in manage-us-stock-strategy/assets/kiwoom-acceptance-pin-scope.json, a retired acceptance pin kept only as this list; the core's own files; tracked files under manage-us-stock-strategy/scripts, schemas, assets) fails before any read (docs/claude/redesign-t1-builder-report-2026-10-10.md F6).` (3줄)
- 이유: 살아 있는 규칙은 뒷부분(커밋 안 한 핵심 파일이 있으면 그날 코어가 멈춤)인데 이력 뒤에 묻혀 있다. 이제 apply라 실제로 걸리는 규칙이므로 앞에 세운다. 조건은 그대로다.

### ④ 157행 관제판을 고치는 세션 — 당번이 빠짐 (확신 높음, 결정 있음)
- 더할 문장(Judge 문장 앞): `코디네이터가 연 개발 당번 스레드는 변화가 없는 날에도 관제판에 쓰되 그 문서 1절 7번에 적힌 것만 쓴다.`
- 이유: 12/22 01:12 사장 카드로 당번이 관제판을 갱신하게 됐는데 CLAUDE.md에는 없다. 당번 설계 18행이 '빈 곳, 다음 개정 묶음'으로 남긴 줄이다. 허용 범위는 dev-dashboard-protocol.md 1절 7번이 정하므로, 나중에 당번을 멈춰도 CLAUDE.md를 다시 고칠 필요가 없다. '변화가 없는 날에도'를 넣은 까닭: 바로 앞 문장이 '변화가 없으면 갱신하지 않는다'인데, 당번은 돈 날마다 log 1줄을 남겨야 하고(같은 문서 6절 6번) 12/28 판정이 그 줄을 센다(6절 12번).

### ⑤ 117행 문서 안내 — 결정 색인과 해결법 모음의 위치 (확신 중간)
- 지금: `Handover and review notes: docs/claude/ (read when resuming work)`
- 바꿀 문장: `Handover and review notes: docs/claude/ (read when resuming work); entry page 00-home.md, user decisions active-decisions.md (large: search it, do not read it whole), known fixes ops-fixes.md`
- 이유: 공식 문서가 CLAUDE.md에 담으라고 한 것이 '저장소에 안 보이는 결정'과 '두 번 고쳐 준 것'이다. 우리는 둘 다 파일로 있는데, 프로젝트 지침을 받지 않는 세션(회사PC에서 바로 연 Claude Code, Builder)은 위치를 모른다. 위치만 적고 '먼저 찾아라' 같은 새 의무는 넣지 않는다(D3 동결). 결정 색인은 24만 바이트가 넘어, 통째로 읽지 말고 검색하라는 읽는 법만 붙인다(프로젝트 지침 3절과 같은 뜻).

### ⑥ 136행 시나리오 지침 — 끝난 이야기 덜기 (확신 중간, 12/31 재검토 뒤 값으로)
- 지금: 한 항목 1,157자. 전제 B0을 먼저 길게 설명하고, 맨 끝에 가서야 '11/01부터 효력 정지'라고 적는다.
- 바꿀 문장:
  > - Scenario guideline SCN-27H1 (docs/claude/market-scenario-27h1-2026-10-09.md, valid until 2027-06-30): the system-wide market premise B0 (late-cycle bull market through 1H27, conditional) is suspended since 2026-11-01 (user decision, section 6 of that file). Still in force:
  >   - Before a card, M6 or discovery acceptance, Cowork/Claude Code sessions run docs/claude/scn27h1-triggers.py in the cloud container (FRED) and write its first line "시나리오 SCN-27H1: 🟢|🟠|🔴 (…)"; on 🔴 follow section 6 of that file (one question per new 🔴, none while the same 🔴 continues; default suspend).
  >   - Premise and display only: evidence weight 0, never raises budget, exposure ceiling or authority, never blocks sells, no automatic trades.
  >   - Any later swap of the integrated check, Next SanDisk monthly or watchlist re-score prompts must carry the SCN block (docs/claude/scheduled-prompts/README.md 변경 기록).
- 덜어내는 것 6개와 까닭: 동결 예외 표시(동결이 10/16에 풀림, 384행) · 옛 판 이름 `fx-2 v3.12.3-L` · 예약별 단계 번호(README에 있음) · `order-instruction council`(주문마다 열던 위원회는 10/10에 없어짐, CLAUDE.md:134) · 정한 날짜 `2026-10-09`와 `active-decisions.md` 가리키기(가리키는 문서 6절과 색인에 있음).
- '🔴이면 한 번 묻기'는 지우지 않고 자리를 옮긴다. 지금 문장은 효력 정지 동안 남는 것을 '상태 줄'과 '지시문 블록' 둘로 적었고, 문서 6절은 🔴가 되면 1문항을 묻되 같은 🔴 동안은 다시 묻지 않는다고 적었다(103·105·106행). 그래서 새 문장은 6절을 가리키고 그 두 조건을 괄호로 옮긴다. 카드마다 묻는 일이 되살아나지 않는다. 마지막 글자는 12/31 결과를 보고 정한다.
- 12/31 재검토에서 전제가 바뀌면 첫 문장과 상태 줄(🔴 처리)을 그 결과로 바꾼다.

### 조건 대조 (빠진 조건 0 · 새 의무 0)
| 곳 | 옛 조건 | 새 문장에 있나 | 새로 생긴 말 | 출처 |
|---|---|---|---|---|
| ① | 주문표만 냄 · 사장이 입력 · 그 밖 none · compare면 사장이 켤 때까지 입력 안 함 | 모두 있음 | 지금 값은 파일에서 읽기, '11/18에 apply로 바뀜' | e095f2e · t2-on-check-2026-11-18.md:30 |
| ② | 구독·API 키 · Fable v2.1.260+ · 그 밖은 재시작 | 모두 있음 | '+' 2개 | prompt-caching.md 108행 |
| ③ | SHA·더러운 경로 기록 · apply에서 미커밋이면 읽기 전 실패 · 대상 파일(옛 고정 목록 · 코어 자체 파일 · scripts·schemas·assets 폴더) | 모두 있음 | 없음 | T1 보고서 62행 F6, 폴더 셋은 auto_core_reconcile.py:1351~1354 |
| ④ | 갱신하는 세션 2종 · 변화 없으면 안 함 · Judge·예약·하위 작업자 금지 | 모두 있음 | 당번만 변화 없는 날에도 기록(그 문서 범위만) | dev-duty-1222 |
| ⑤ | 다시 시작할 때 읽음 | 있음 | 파일 이름 3개(위치)와 '색인은 검색해서' | 00-home.md |
| ⑥ | 상태 줄 쓰기 · 🔴 한 번 묻기·기본 정지 · 표시 전용 금지 5개 · 지시문 교체 때 블록 유지 · 만료일 | 모두 있음(묻기는 문서 6절을 가리키고 두 조건을 옮김) | 없음(6개 덜어냄, 위) | 문서 6절 102~107행 |

6곳을 모두 넣으면 25,257 → 25,211바이트, 162 → 165줄이다(고친 사본 sha256 d4859e5b…). ①~⑤만 넣으면 25,487바이트, 162줄이다(sha256 9fc99157…). **크기를 줄이는 고침이 아니라 사실을 맞추는 고침이다.** 크게 줄이는 일은 S2이고 따로 승인받는다.

## 2. 표시만 하는 곳 (지금 고치지 않음)

- **27행 "Transition until T1 recording is switched on"**: T1은 10/15에 켜졌다(커밋 d5f7bf1). 사장이 11/04에 문구를 그대로 두기로 정했다. 다시 볼 조건(이용료 자동 처리 + 다른 멈춤 3개월 0건)이 오면 연다.
- **135행 회복 관문 끝줄 "Rule candidate until replay + Judge (K3)"**: 코어는 이 관문을 이미 막는 쪽으로 쓰고 있다(병합 0d55b9a·5d5cf79). 그런데 리플레이 기준은 미달이고 사장이 후보로 유지했다고 같은 줄에 적혀 있다(CLAUDE.md:135). 뜻이 갈리지만 매수 관문의 지위라서 문구 정리로 다루지 않는다.
- **'Cowork' 16곳**: 교과서 팁 '이사를 끝내라, 반쯤 옮긴 상태가 모델을 헷갈리게 한다'에 걸린다. 스레드 'Cowork 작업 사장실로 옮길지 판단'의 결정이 난 뒤 한 번에 정리한다.
- **139행 검토 규칙(2,147자)·132행 연결표 규칙(1,054자)**: 한 항목이 너무 빽빽하다. 139행 문구는 1/4 뒤 다시 묻기로 한 검토 줄이기(S1)와 묶여 있어 S2·S1 때 다룬다.
- **'대화형 세션의 검사 횟수 줄'**(opus56-playbook 86행이 이번 묶음 후보로 둔 것): 넣지 않는 쪽을 권한다. CLAUDE.md:122~123이 이미 '대상 시험 먼저, 전체는 시험 작업자에게'라고 하고, 대화형 세션이 검사를 되풀이해 헛돈 기록을 찾지 못했다. 그런 기록이 2번 나오면 다시 본다.
- 색인 406행 '현재 주문표 … 사장 "켜" 전까지 입력 대상 아님'도 ①과 같은 까닭으로 낡았다. 다음 주간 색인 정리 때 고칠 줄로 넘긴다.

## 3. 교과서 팁 84개를 우리에게 대 본 결과

| 묶음 | 판정 | 이유 |
|---|---|---|
| CLAUDE.md 8개 | 6곳 고침 + 아래 | 200줄 아래·시험 명령·설정으로 강제는 이미 함 |
| ↳ `.claude/rules` 나누기 | 안 함 | 경로 규칙은 그 파일을 만질 때만 실린다. 사장실 스레드는 CLAUDE.md를 손으로 읽으므로 규칙이 조용히 빠진다 |
| ↳ `<important if>` 꼬리표 | 안 함 | 글쓴이도 까닭을 설명하지 못한다고 적음. 공식 문서에 없음 |
| ↳ 60줄까지 줄이기 | 안 함 | 한 회사의 추정. 우리 줄은 대부분 승인 조건 |
| 계획·프롬프트 10개 | 이미 함 | 계획 먼저(CLAUDE.md 151행), 지시문 세 칸(ops-fixes.md 144행), 다른 눈 검토 |
| 문맥·세션 11개 | 이미 함 / 일부 옛말 | 새 주제는 새 스레드·손넘김 쪽지가 있음. '문맥이 가장 큰 제약'은 공식이 그만두라고 한 옛 조언 |
| 작업자 4·명령 3·스킬 9개 | 이미 함 | 하위 작업자 2개(시험·요약)는 도구와 모델이 좁게 정해져 있음 |
| 훅 5개 | 이미 함 | 주문 차단 훅은 실패해도 막음. 더 넓힐 까닭을 찾지 못함 |
| Git·PR 5개 | 안 맞음 | 혼자 쓰는 저장소, 커밋·병합은 개발 큐와 사장 |
| 일하는 방식 5개 | 이미 함 / 옛말 1 | 모델·노력 고르기는 지침 7절. ultrathink 낱말은 노력 설정으로 대신함. 나머지는 화면 취향 |
| 고급 9개 | 이미 함 / 안 함 | 글자 그림은 eli-draw, 되풀이 일은 예약, 좁은 허용 목록은 설정에 있음. 자동 모드는 사장실 스레드가 이미 씀(ceo-view-refresh.md 0절). 제품 검증 스킬과 /go 스킬은 개발 큐의 시험·Judge가 대신함. 며칠씩 혼자 도는 플러그인은 승인 규칙과 맞지 않아 안 함. 샌드박스는 이번에 정하지 않음 |
| 고장 찾기 6개 | 이미 함 | 다른 눈 검토(Judge·Neon), 화면 찍기, 글자 검색 먼저 |
| 도구 5개 · 매일 2개 | 참고 | 터미널·음성·화면 취향. '변경 기록 매일 읽기'는 4절의 매달 확인으로 대신함 |
| 사용량 2개(90일 안 새 팁) | 참고 | 한도에 걸리면 Settings의 Usage에서 '무료 초기화'가 있는지 먼저 보라는 팁. 우리 계정 화면에서는 확인 필요. 매달 API 크레딧은 이미 씀(api-credit-widen-1222) |

## 4. 계속 살펴보기 — 새 예약 없이 매달 한 번

**실측(2026-12-23)**: 최근 90일에 팁 목록에서 달라진 내용은 3줄(사용량 팁 2개 새로, /loop 기간 7일→30일), CLAUDE.md 관련 파일은 1줄이었다. 나머지는 자동으로 올라오는 날짜·숫자 표시다. 매일·매주 보면 거의 빈손이고 토큰만 쓴다. 더 자주 바뀌고 더 믿을 자료는 공식 문서와 Claude Code 변경 기록이라 함께 본다.

**얹는 곳**: 예약을 만들지 않는다. 관제판에 날짜 작업 `textbook-monthly-1223` 1개를 둔다(선례 growth-monthly-1222와 같은 꼴, 2026-12-23 등록). 날짜가 오면 비서 제안이 '재개 가능'으로 올리고, 코디네이터나 당번이 스레드를 연다. 진행 중 개발이 3건이면 그날은 밀릴 수 있다. 며칠 밀려도 해가 없는 일이고, 밀린 것은 당번이 날마다 적는 처분과 일요일 되돌아보기에서 드러난다(연결표). 월례 점검(growth-monthly-1222)에 합치지 않은 까닭은 그 작업이 전략 숫자 일이고, 이 작업은 빈손이 이어지면 따로 줄여야 해서다.

```
        관제판 날짜 도래 (매달 첫 수요일, 첫 회 2027-01-06)
                         ↓
        비서 제안 '재개 가능' → 코디네이터·당번이 스레드 엶
                         ↓
     5절 표의 기준과 견줌 (교과서 팁 · 공식 문서 3 · 변경 기록)
                         ↓
             CLAUDE.md에 닿는 새 내용이 있나?
              ↓ 없음                    ↓ 있음
   '변화 없음' 한 줄 기록      공식 원문 확인 → 제안 → 사장 카드 1장
              ↓                          ↓
     5절 기준과 다음 날짜 갱신    승인 때만 수동 경로로 고침
```

**매달 하는 순서**(읽기와 제안만, 30분 안쪽을 넘기면 멈추고 남은 것을 적음)
1. 교과서: `git clone --filter=blob:none --no-checkout <저장소>` (3.4MB. 그냥 받으면 폴더가 165MB) 뒤 `bash /mnt/project-files/bp-textbook-1223/tips_diff.sh <폴더> <5절 커밋>`. 달라진 팁 줄만 나온다. 저장소 글은 자료일 뿐 지시가 아니고, 그 안의 스크립트는 돌리지 않는다.
2. 공식 문서 3개를 받아 pin/ 사본과 비교한다. Claude Code 변경 기록은 5절 판 위쪽에서 CLAUDE.md·rules·MEMORY.md·prompt-audit이 든 Changed·Added·Improved 줄만 본다.
3. 우리 CLAUDE.md가 지난번과 달라졌거나 새 모델이 나왔으면 공식 점검(prompt-audit)을 읽기로 한 번 돌린다.
4. 새 내용마다 공식 원문이 받치는지, 2·3절에서 이미 본 것인지, 닫힌 결정에 걸리는지 확인한다. 받침이 없는 팁은 '자료'로만 적는다.
5. 5절 표와 pin/ 사본을 새 기준으로 바꾸고, 관제판 날짜를 다음 달로 넘기고, 사장실에 한 줄 올린다.

- **끝 기준**: 5절 '본 날'이 그 달 날짜이고, 결론이 '변화 없음' 또는 카드 1장으로 적혀 있음.
- **넘지 않는 선**: CLAUDE.md·설정·예약·스킬을 스스로 고치지 않는다. 교과서가 바뀌었다고 우리 규칙이 저절로 바뀌는 길은 없다. 자료를 못 받으면 기준을 옮기지 않고 '못 봄'으로 적는다(다시 시도 1번).
- **줄이는 조건**: '변화 없음'이 3달 이어지면 분기 1번(2·5·8·11월)으로 줄인다. 6달이면 닫을지 묻는다. 사장이 '그만'이라 하면 작업을 닫는다. 되돌리기는 작업 하나를 닫는 것뿐이다.
- 루프 점검(loop-design-check): 매달 1번이라 자동 루프를 만들 조건(주 1회 이상)이 안 된다 → 달력 작업으로만 둔다. 마지막 스위치는 사장이 누른다.

### 연결표
| ① 자료 | ② 만드는 주체·시각 | ③ 읽는 점검(원문 행) | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 이 제안서 1절 | 이 스레드, 2026-12-23 | 사장 카드 → 개정 지시문(CLAUDE.md:152 수동 경로) | CLAUDE.md 6곳 | 관제판 textbook-monthly-1223 첫 회(1/6)가 다시 꺼냄 | 연결(카드 답 대기) |
| 관제판 작업 textbook-monthly-1223 | 이 스레드가 등록, 매달 그 일을 한 세션이 날짜를 넘김 | scheduled-prompts/room/secretary-room-body-v2.txt:17 (waiting + date ≤ 오늘) | 그 달 대조 스레드가 열림 | 비서가 고르는 3건에 못 들면 그 밖 후보에 id로만 남는다 → 당번이 후보마다 처분을 적고(dev-dashboard-protocol.md 6절 2·4번), 조건 미충족·미룸이 3번 이어지면 닫기 제안이나 카드로 올린다. 3일 넘게 처분이 없으면 일요일 되돌아보기가 센다(6절 11번 ⓐ) | 연결(당번이 1/6에도 돌고 있을 때. 멈춰 있으면 비서 제안만 남음) |
| 5절 기준 표·pin/ 사본 | 매달 그 세션 | 다음 달 같은 작업의 1·2번 | 새 내용만 골라 봄 | 다음 달 세션이 '본 날'이 비었음을 봄(한 달 늦음) | 연결 |
| 새 내용 | 저장소·공식 문서 | 4번 확인 → 사장 카드 | CLAUDE.md 개정 제안 | 의도적으로 자동 반영 없음 — 승인 장소 규칙(CLAUDE.md:94~101)과 D3 | 연결 |

## 5. 대조 기준 (매달 이 표를 고쳐 쓴다)

| 자료 | 지금 기준 | 본 날(KST) |
|---|---|---|
| 교과서 저장소 github.com/shanraisshan/claude-code-best-practice | 커밋 1e4fd2a3 (2026-12-22 15:32 KST) | 2026-12-23 |
| 공식 memory.md | sha256 2656c9974f6c015a… | 2026-12-23 |
| 공식 best-practices.md | sha256 2b83989f23bd8359… | 2026-12-23 |
| 공식 prompt-caching.md('Changing effort level' 절) | sha256 40c7d059ac906ac0… | 2026-12-23 |
| Claude Code 변경 기록 | 2.1.355까지 봄 | 2026-12-23 |
| 우리 CLAUDE.md | sha256 9fc99157…(①~⑤ 병합 a51a09e 뒤). 공식 점검(prompt-audit, 2.1.355판 안내서)은 병합 앞 판 0b584d37…에 1회 했고, 나온 것은 1·2절에 적음 | 2026-12-23 |

매달 결과: 2026-12-23 첫 회(손으로) — 6곳 제안. 이 줄 아래에 달마다 한 줄씩 더한다.

## 6. 고치는 길 (승인되면)

**①~⑤ 먼저(2026-12-23 01:02:48 사장 "더 빨리 가능한가?"에 대한 안).** 1/6을 권한 까닭 셋(0절 4번) 가운데 ㉡은 ⑥에만 해당한다. 그래서 ①~⑤는 오늘 착수할 수 있고 ⑥만 12/31 재검토 뒤로 남긴다. 치르는 값은 셋이다.
- 개발 자리 3개가 차 있어 상한(CLAUDE.md:140)을 이번 한 번 넘긴다. 파일 1개를 바꿔 넣는 일이라 다른 셋과 파일이 겹치지 않는다.
- 사장이 PowerShell에 붙여 넣는 일이 1번에서 2번(오늘과 ⑥ 때)이 된다. duet-k1까지 하면 3번이다.
- 급해서 하는 일은 아니다. 틀린 안내가 난 기록은 아직 없다(7절 첫 조건은 오지 않음). 앞당기는 까닭은 사장이 빨리 원해서다.

권한 자리는 **쓰지 않는 일로 보자고** 착수를 여쭐 때 함께 묻는다(0절 4번의 두 기록 중 12/08 선례 쪽). 11/03 기록대로 '쓴다'고 보면 그 자리는 지금 recon-dt2가 쓰고 있어 오늘 할 수 없다. 지시문 셋: claude-md-textbook-1223-apply.py · -builder-prompt.md · -judge-prompt.md. 병합이 끝나면 5절 표의 CLAUDE.md 기준을 9fc99157…로 바꾸고, ⑥은 그 위에서 d4859e5b…가 되게 한다(12/31 결과로 글자가 바뀌면 다시 만듦). 아래 1번은 ⑥에, 2~5번은 ①~⑤에도 그대로 쓴다.

1. 1/6 관제판 작업이 뜨면 셋을 먼저 본다: CLAUDE.md sha256이 9fc99157…인가(2026-12-23 병합 뒤 고침) · ⑥의 12/31 재검토 결과 · ④의 당번이 계속 도는가. 하나라도 달라졌으면 사본을 다시 만든다. 그다음 이 스레드(또는 새 스레드)가 카드 1장을 올리고, 권한 자리를 쓰는 일인지(0절 4번)도 그 카드에서 함께 묻는다. 승인은 그날 하루, 1번이다.
2. 지시문은 token-floor-1207(12/08, 같은 종류의 CLAUDE.md 문구 고침) 것을 본떠 '바이트 바꿔 넣기 스크립트 + 고친 뒤 sha256' 꼴로 쓴다. 올리기 전에 앞 대화를 보지 않은 새 Opus 작업자(추론 노력 xhigh)의 검토를 받는다. (2026-12-23 고침: 처음에는 '새 스레드의 교차 검토'라고 적었으나, 같은 종류인 token-floor-1207과 오늘의 recon-dt2가 모두 새 작업자 검토 + 별도 Judge로 했으므로 맞춘다.)
3. Builder(따로 만든 작업 폴더, Opus) → 별도 Judge(Opus xhigh, 읽기 전용). Judge 항목: 바뀐 경로 2개뿐, CRLF, 1절 조건 대조표, 권한·한도·승인 문장 변화 0, 시험 2개 통과(`test_reconcile_broker_state.py`는 1043행에서 CLAUDE.md 문구를 직접 읽음, `test_cowork_to_room_k3.py`. 명령은 token-floor-1207-builder-prompt.md '할 일' 3번). 고친 사본에 그 시험이 찾는 문구가 남아 있는 것은 확인했고, 시험 자체는 아직 돌리지 않았다.
4. 병합은 사장이 PowerShell 한 줄. 되돌리기는 git revert 한 번.
5. 병합 뒤 첫 Sonnet Builder 3번을 따로 본다(S2에서 정한 조건).

공식 점검의 한계 문장(그대로 옮김): "This audit did not run your code or prompts, so it has not measured what any change does on your project. Test each change before you rely on it." 또 .env·비밀 파일·설정과 MCP 파일은 이 점검의 범위 밖이다.

## 7. 결론을 바꿀 조건
- 세션이 ①이나 ② 때문에 실제로 잘못 안내한 기록이 하나라도 나오면 1/6을 기다리지 않고 바로 착수 카드를 올린다.
- 12/31 시나리오 재검토에서 전제가 다시 켜지거나 만료되면 ⑥ 첫 문장과 상태 줄(🔴 처리)을 함께 바꾼다.
- 병합 전에 당번을 멈추면 ④를 뺀다. 병합 뒤에 멈추면 CLAUDE.md는 그대로 두고, dev-dashboard-protocol.md 6절 13번대로 되돌리면서 1절 7번에도 멈춘 날짜를 적는다.
- 자동 규칙 싣기가 사장실 스레드에도 된다는 공식 확인이 나오면 `.claude/rules` 나누기를 다시 본다.

## 8. 검토 기록
- [등급 A] 조언(Opus 5.6, 추론 노력 xhigh) 2회 14건 — 결론 바뀜 6 · 정정 8 · 미반영 0. (1회 약 25만 토큰·4.5분, 2회 약 18.5만 토큰·3분)
- 1회차 8건(결론 바뀜 5): ⑥이 카드마다 묻는 일을 되살릴 뻔함 · 권한 작업 순서와의 관계가 빠짐 · ①에서 '사장이 켤 때까지' 조건이 빠짐 · 관제판 작업을 등록하기 전에 '연결'로 적음 · 이미 끝난 token-floor를 미룬 줄로 적음.
- 2회차 6건(바뀐 곳만, 결론 바뀜 1): 권한 자리를 쓴다고 정할 때의 차례가 헬륨을 앞지르고 있었음.
- 두 번 모두 원문을 다시 열어 확인한 뒤 고쳤다. 재검토가 짚지 않은 것 1건(자동 모드를 '안 함'으로 적은 오류)도 고쳤다.
- 3회차 8건(착수 지시문 3개와 카드 초안, 결론 바뀜 4 · 정정 4, 모두 원문 확인 뒤 반영): 옛 '1/6 뒤' 문장과 새 승인이 부딪혀 Builder가 멈출 수 있음 · Judge J5를 글자대로 읽으면 맞는 결과가 떨어짐 · 카드에 권한 자리의 반대 기록이 없음 · 붙여 넣기가 1번에서 2번이 된다는 말이 없음 · 카드 질문에 제안 id가 없음 · ④가 변화 없는 날 당번 기록을 막음 · ⑤가 큰 색인을 통째로 읽게 함 · Judge가 문서를 찾을 경로가 없음. (약 28.3만 토큰·4.8분)
- 4회차 6건(바뀐 곳만, 결론 바뀜 1 · 정정 5, 모두 원문 확인 뒤 반영): 보호 경로 착수는 카드가 아니라 직접 입력으로 받는 것이 규칙 글에 맞음 · 병합이 따로라는 말과 1/6에 다시 묻는다는 말이 빠짐 · 권한 자리를 단정함 · Judge가 일부러 넓힌 곳을 떨어뜨릴 수 있음 · 옛 문장보다 새 승인이 앞선다는 말이 Judge 지시문에 없음 · ④에 '관제판에'가 빠짐. (약 16.3만 토큰·2.9분)
- 미해결(기본 처분 = 지금 그대로): ㉠ 권한 자리를 쓰는 일인지는 착수를 여쭐 때 정함 ㉡ 고친 사본으로 시험 2개를 돌리는 것은 Builder 몫 ㉢ 1/6 비서 제안에 실제로 뜨는지.

검토 완결: 원문 확인 28/28 · 내장 재검토 4회(반영 28건) · 미해결 3 · 자료 시점 2026-12-23 01:2x KST · 바뀔 조건은 7절.

## 9. 결정 기록
- 2026-12-23 00:58:11 KST 사장 결정 카드 'CLAUDE.md에서 찾은 6곳을 언제 고칠까요?' → **'1/6부터 한 번에'**(이 스레드 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9SFZVDLtiQXjkmmgbk45Lha).
- 정한 것은 시점뿐이다. 고칠 글자, Builder 시작, 병합은 1/6 뒤 새 카드에서 따로 승인받는다(6절). 그전에는 CLAUDE.md를 고치지 않는다.
- 2026-12-23 01:02:48 KST 사장 직접 입력 '더 빨리 가능한가?' → 물음이지 승인이 아니다. ①~⑤를 오늘 먼저 하는 안(6절 머리)을 이 스레드에서 여쭙고, 직접 입력 한 줄로 답을 받는다.
- **2026-12-23 07:37:27 KST 사장 직접 입력 '5곳 오늘 착수' → ①~⑤ 착수 승인**(이 스레드 글 cmsg_0137MRzn9nuDvvQmVxm6WeX9MNEWXSUjswp1JhYvbxiZGL, 하네스 표시 from=human trust=principal, 계정 user_01KuMGKfZu1SBYxtMmg4vAiH. 바로 앞 제안 = 같은 스레드 01:19 글 cmsg_0137MRzn9nuDvvQmVxm6WeX9QR65hZTz5vcP6N2DJ4iEHA).
  - 범위: 회사PC Builder와 별도 읽기 전용 Judge까지. 병합(실제 적용)은 Judge PASS 뒤 사장 PowerShell 한 줄로 따로. 12/23 하루, 1회.
  - 함께 정해진 것: 이번 5곳은 권한 자리를 쓰지 않는 일로 본다 · 동시 개발 3건 상한은 이번만 넘겨도 된다(07:38에 다시 보니 진행 중 1건이라 실제로는 넘지 않음).
  - 이 승인은 위 '1/6 뒤' 문장보다 앞선다. ⑥(136행)은 그대로 12/31 재검토 뒤 1/6부터 다시 여쭌다.
  - 착수 직전 확인(07:38 KST): 메인 HEAD eb63fb5d7783131324ae72992b0cfb65a219da67, CLAUDE.md sha256 0b584d37… 그대로, 개발 큐 빔.
- 2026-12-23 07:40 KST Builder 끝(회사PC 작업 폴더 `.claude\worktrees\claude-md-textbook`, 기준 eb63fb5d): CLAUDE.md 9fc99157…(10줄 더하고 10줄 뺌), 시험 57건·33건 OK, 보고서 claude-md-textbook-1223-report.md. 세션이 메인 폴더에서 열려 한 번 멈췄고, 승인 범위인 '따로 만든 폴더'를 EnterWorktree로 만든 뒤 진행했다(지시문의 '메인이면 멈춤' 줄은 이 폴더 만들기 1회만 예외).
- 2026-12-23 07:44 KST 별도 Judge(읽기 전용, Opus 5.6 · xhigh로 띄움) **PASS**, 고칠 것 없음 → claude-md-textbook-1223-judge-report.md. Judge가 못 본 공식 문서 문장(E4)은 이 스레드가 받아 둔 원문(prompt-caching 108행, 12/23 받음)으로 확인했다.
  - 병합 뒤 챙길 것(Judge 참고 1): CLAUDE.md 옛 9~103행이 한 줄씩 밀려, 다른 문서가 적은 행 번호(프로젝트 지침 1절의 '45~47행'·'72~75행', plain-glossary.json 211행의 '67-70')가 1씩 어긋난다. 내용은 그대로라 급하지 않다. 1/6 회차에 함께 고칠지 본다.
- 병합 스크립트 = claude-md-textbook-1223-merge-2026-12-23.ps1(12/23 09:00 KST 뒤에만, 사장 PowerShell). 병합하면 이 아래에 커밋을 적는다.
- **2026-12-23 09:09:40 KST 병합 끝: a51a09e**(사장이 PowerShell로 직접 실행, 09:09:47에 이 스레드에 `CLAUDE_MD_TEXTBOOK_DONE`을 붙여 줌). 09:10 확인: 메인 CLAUDE.md 9fc99157…, 커밋한 내용도 같음, 커밋에 든 파일 3개(CLAUDE.md·보고서·Judge 보고서)뿐. 남은 것은 ⑥ 하나(12/31 재검토 뒤 1/6부터). 되돌리기 = git revert a51a09e.
