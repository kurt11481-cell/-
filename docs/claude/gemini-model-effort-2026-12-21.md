# Gemini 모델·노력별 성능·토큰 효율 분석과 분배 3판 — 헬륨 포함 (gemini-helium-1221, 2026-12-21 KST)

- 사장 원문: 2026-12-21 15:23 KST "gemini 모델 헬륨이 새로 출시됐어 / 헬륨을 포함한 모델과 노력에 따른 성능과 토큰 사용 효율을 분석하고 제미나이에게 맡길 작업을 다시 정리하여 제미나이 작업넣기에 반영하라".
- 쓴 곳: 사장실 회사PC 스레드 'Gemini 헬륨 포함 모델별 분담 다시 짜기'(Opus 5.5 · high). 일 등급 B(설계). 권한 경로(모델 이름·kind 표·코드)를 바꾸는 줄은 A라 이 문서는 바꾸지 않고 6절 제안으로 넘긴다.
- 이어 쓰는 문서(다시 짜지 않음): 분배 2판 `gemini-work-allocation-v2-2026-12-06.md`(결정 `gemini-alloc-1206`), 확대안 `gemini-expand-ops-2026-12-21.md`(`gemini-expand-1221`), 2번째 창 사전 등록 `gemini-d2-prereg-2026-12-21.md`(`gemini-d2-prereg2-1221`).
- 부딪히는 결정(active-decisions 'gemini' 검색, 2026-12-21 15시대 KST): `gemini-d2-prereg2-1221`(263행 — 하지 않음: 창 안 limits 다시 쓰기, 창 안 feeder·common·gemini_worker·llm_pilot_common·kind 표 병합) · `gemini-expand-1221`(262행 — Neon 하루 3건 상한 해제, '실제 일만'·G7 유지) · `gemini-d2-auto-1215`(259행 — kind 표는 관리자 전용, 모델·노력 고정) · `gemini-masterplan-1216`(260행 — 단계마다 따로 카드). **이 문서는 네 결정의 '하지 않음'을 풀지 않는다.** 창 안에서 바꾸는 것은 5절(코디네이터 일감 고르기 규칙)과 지시 틀 한 줄(5-4)뿐이다.
- 사장 카드 2026-12-21 15:03 KST '다른 종류로 돌리기'(스레드 'Gemini 긴 글 담당 새 시범 준비', 결정 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX9NeN79LbZ4ZWm5xEQH8FgAk 선택지 0): 이 창에서 Hydrogen `ledger_draft`는 더 넣지 않고 Neon 3종을 넣는다. 이 문서도 그대로 따른다. (이 카드 줄은 결정 색인에 아직 없음 — 확인 필요, 7절.)

## 0. 결론

1. **헬륨(Helium)은 12/18 나온 Hydrogen의 후속 '빠른 실무' 모델이다.** Antigravity 선택표에 Low·Medium·High(기본)·Extra(=xhigh) 네 단계로 있고 모든 플랜에서 쓴다. Google 발표로는 같은 값(입력 100만 토큰당 $1.50·출력 $7.50, Hydrogen과 같음)에, 기본(High)에서 Hydrogen 최고 점수와 같은 지능을 **출력 토큰 40% 넘게 적게** 쓰고, xhigh에서 Hydrogen보다 지능 지수 55 대 50·코딩 턴 최대 2배 빠름·긴 문맥(GraphWalks) 86.8% 대 58.5%·지어낸 주장 '거의 절반'이다. 모두 Google 자체 수치이고 **요약·인용 뽑기 시험 수치는 없다**(확인 필요).
2. **우리 실측 7건에서 Gemini 쪽 출력은 대부분 '생각 토큰'이다.** Hydrogen-medium 원장 초안 6건은 건당 4.3천~1.25만 토큰(생각 = 출력의 62~87%, 합계의 27~42%), 15~36초. Neon-high 교차 점검 1건은 3.1만 토큰(생각 = 출력의 92%, 합계의 69%), 151초 — 토큰 수로는 Hydrogen 건의 약 2.5~7배(kind·입력이 다른 1건 비교라 어림). 플랜 한도는 '일의 양에 비례'라고만 적혀 있어(모델별 배율 비공개), **Neon-high 1건이 한도를 몇 배 쓰는지는 확인 필요**다.
3. **지금 반려의 원인은 모델이 아니라 검수 셈법이다.** 원장 초안은 인용 16개가 모두 원문과 맞아도 줄마다 원문을 맞춰 보느라 다시 읽은 비율이 100%가 되어 반려됐다(검수 장부 7행). 헬륨으로 바꿔도 '넓게 셈 + 30% 반려' 규칙에서는 같은 일이 생긴다. **헬륨을 쓰는 다음 창은 검수 앞단 기계 대조(S3)나 셈법 고침과 묶여야 하고, 그러면 반영률로는 '헬륨 효과'를 따로 가르지 못한다** — 헬륨 효과는 같은 kind·같은 틀의 meta 토큰·시간으로만 견준다.
4. **분배 3판(4절):** 긴 글·표·자막 일(Hydrogen 4종)은 다음 창에서 헬륨으로 옮기는 안을 준비한다 — 노력 이름표는 지금과 같게(medium·low), 첫 창은 `ledger_draft` 하나만 옮긴다(헬륨 4종은 한 계열로 같이 멈추므로). 따지는 일(Neon 3종 + 판 1에서 뺀 3종)은 Neon-high 그대로. 헬륨을 Neon 대신 코드 diff에 쓰는 비교는 그 다음 창 후보로만 둔다.
5. **지금 반영한 것(창 안, 승인 없음):** 코디네이터 Neon 일감 고르기 규칙 1판(5절 — 고르는 순서·넣기 전 점검 10개·기록, job-rules 5절에 가리킴 한 줄), `diff_review-v1.md` 큐 파일 꼴에 빠져 있던 `source_note` 한 줄(5-4 — 오늘 15:25 KST d2-20261221-02가 이것 때문에 P5_SOURCE_NOTE로 거절됨).
6. **다음 창 헬륨 전환은 권한 경로다**(6절): `gemini_d2_common.py` 76행 모델 이름 규칙이 `gemini-4-(hydrogen|neon)-…`만 받아 헬륨 이름은 지금 코드에서 kind 표 읽기부터 실패한다. 창 안에서는 문서 준비만 하고, 이름 실측·코드(K3 수동 경로)·재등록·V 재측정·고정·켜기 카드는 1/4 14:27 뒤다. 그 사이 며칠은 Neon까지 꺼져 있다. 지금 카드는 '문서 준비를 시작할지' 하나만 묻는다.

```
지금 (12/21, 창 2 진행 중 ~ 1/4 14:27)
  모델 이름·kind 표·넣기 쪽 코드: 손대지 않음
  코디네이터 Neon 공급 규칙 1판 + diff_review 틀 source_note 고침  ← 지금
  (사장 카드로 고르면) 사전 등록 3판 초안·실측 절차 문서만
        │
        ▼
1/4 14:27 판정 (코디네이터가 엶)
        │
        ▼
창 사이 (며칠, Neon도 꺼짐)
  ① 헬륨 이름 실측(전용 계정, 사장 손)  ② 사전 등록 3판 확정
  ③ Fable 조언 → Opus 교차 검토  ④ K3 수동 경로: common 이름 규칙·kind 표·시험
  ⑤ 재등록·V 재측정(도구 조각 병합과 한 번에)  ⑥ 고정 카드 → 켜기 카드 → 사장 limits
        │
        ▼
다음 창 14일: 헬륨(긴 글) + Neon(따지는 일)
```

## 1. 공개 자료 — 모델·노력 표 (2026-12-21 15시대 KST 열람)

출처: [A] https://antigravity.google/docs/models · [P] https://antigravity.google/docs/plans · [F] https://antigravity.google/docs/faq · [AB] https://antigravity.google/blog/gemini-helium-in-google-antigravity · [G] https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/ · [D] https://docs.cloud.google.com/gemini/platform/models/guides/gemini-helium(앞 약 4만 자만 글자 그대로 읽음, 나머지는 요약본 — 표시 [D요약]) · [9] https://9to5google.com/2026/12/18/gemini-helium/ · [T] https://thenextweb.com/news/gemini-helium-replaces-hydrogen-google

### 1-1. Antigravity 모델 선택표 [A]

| 모델 | 노력 단계(굵게 = 기본) | 문맥 | 플랜 | 성격(공식 문구 요지) |
|---|---|---|---|---|
| Gemini Helium (New) | Low · Medium · **High** · Extra | 최대 512K(API는 1M [G][D요약]) | 전 플랜 | 빠르고 효율 높은 실행용·잦은 코딩·병렬 하위 작업자 |
| Gemini Hydrogen | Low · **Medium** · High · Extra | 확인 필요(앞 메모 12/6: API 1M) | 전 플랜 | — |
| Gemini Neon (New) | Low · **Medium** · High · Extra | 최대 512K | Pro·Ultra·Enterprise | (Orchestrator 계획자 기본) |
| Gemini Carbon (New) | Low · **Medium** · High | 확인 필요 | Pro·Ultra·Enterprise | (Orchestrator 계획자 선택지) |
| Argon, 3.8/3.7/3.6 Flash, 3.1 Pro | — | — | Enterprise만 | — |

- 'Extra' = Antigravity CLI의 `xhigh`. CLI 예시 이름: `gemini-4-neon-xhigh`, `gemini-helium-xhigh` [A]. **헬륨 이름에는 '4'가 없다**(Google이 이름 체계를 줄임 [9][T]). 그래서 헬륨의 CLI 이름은 `gemini-helium-<low|medium|high|xhigh>`로 보이나, low·medium·high 꼴은 문서에 예시가 없다 — 확인 필요(6절 ①에서 실측).
- API에는 `minimal` 단계가 더 있다 [G][9][D요약]. Antigravity 선택표에는 없다.
- Orchestrator: 계획자(Neon 기본·Carbon·Claude Opus 5.5) + 실행자(Hydrogen 기본·Helium·Neon·Claude Sonnet 5.5). "계획자 혼자보다 빠르고 토큰을 덜 쓴다"(수치 없음) [A].

### 1-2. 헬륨 대 Hydrogen 수치 (Google·제휴사 발표, 우리 확인 0건)

| 항목 | 헬륨 | Hydrogen | 노력 | 출처 |
|---|---|---|---|---|
| AA 지능 지수 v5.1 | 55 | 50 | xhigh | [AB][G] |
| 기본 단계 지능 | Hydrogen 최고 점수와 같음, 출력 토큰 40% 넘게 적음 | — | High(기본) | [AB][G] |
| 실사용 코딩 비용 | 20~30% 낮음(추정치) | — | medium | [G][9] |
| 코딩 턴 속도 | 최대 2배 빠름 | — | xhigh | [AB][G] |
| 같은 파일 다시 읽기 | 54% 줄음 | — | — | [AB][G] |
| 지어낸 주장 | '거의 절반' (수치 없음, 내부 평가) | — | — | [G] |
| 긴 문맥 GraphWalks(256K~1M) | 86.8% | 58.5% | 확인 필요 | [G][9] |
| HLE-Diamond | 64.7% | 58.8% | xhigh | [G][9] (Neon은 앞 분배 2판 1절 인용 71.3%) |
| 간접 프롬프트 주입 성공률 | 1.3% | 3.7% | — | [G] |
| SWE-sweep(Antigravity CLI, 병렬 하위) | 18.9% | 13.5% | xhigh | [AB][G][9] |
| 값(100만 토큰당) | 입력 $1.50 · 출력 $7.50 | 같음 | — | [G][9][T] |

- 없는 것(확인 필요): 요약·추출·인용 정확도 시험, 초당 토큰, 노력 단계별 토큰 수표, Neon·Carbon 값.
- 출력 토큰에는 생각 토큰이 들어간다 [D요약]. 그래서 '출력 40% 적음'은 대부분 생각 토큰이 줄어드는 몫으로 읽힌다(추정).
- 'Helium 기본(High) = Hydrogen 최고(xhigh)와 같은 지능'은 **Hydrogen xhigh와 견준 말**이다. 우리가 쓰는 Hydrogen-medium과 같은 값으로 견주려면 헬륨도 medium이 맞다(4·6절).

### 1-3. Hydrogen 은퇴 여부

- Gemini 앱(AI Pro·Ultra)에서는 헬륨이 Hydrogen을 **대체**한다 [9][T].
- Antigravity 선택표·API 문서에는 Hydrogen이 그대로 있고(API GA), **어느 제품에도 중단 날짜가 없다** [A][D]. 옛 이름(`gemini-4-hydrogen-medium` 등)이 계속 될지·별칭이 될지는 어느 쪽에도 없다 — 확인 필요.
- 우리 실측: 12/21 14:40 KST d2-20261221-01이 `gemini-4-hydrogen-medium`으로 정상 실행(meta `init_model` 같음). 헬륨 출시(12/18) 뒤에도 옛 이름은 오늘 기준 돈다.

### 1-4. 플랜 한도 [P]

- Pro(유료): 5시간마다 채워지는 높은 한도 + 주간 한도. Gemini 모델은 '공유 Gemini 한도' 안에서 쓴다. 사용 화면은 'Gemini 모델'과 'Claude 모델' 두 통으로 보인다 [A].
- 모델·노력별 한도 소비 배율: **적혀 있지 않음.** "한도는 에이전트가 한 일의 양에 비례, 복잡한 일일수록 많이 씀"만 있다. 숫자 한도도 비공개(앞 메모 12/16과 같음).
- 개인 API 키(BYOK)를 넣으면 대화가 플랜 대신 API 값으로 청구된다. 우리 Gemini API 직접 호출 안은 사장이 접었다(결정 notool-a, 313행) — 다시 제안하지 않는다.

## 2. 우리 실측 (전용 계정 실행기 meta.json·검수 장부, 2026-12-21 15시대 KST 읽기)

| id | kind · 모델 | 입력 토큰 | 출력(그중 생각) | 합계 | 걸린 시간 | 결과 글자 | 검수 | 다시 읽은 % |
|---|---|---|---|---|---|---|---|---|
| d2-20261216-02 | ledger_draft · hydrogen-medium | 2,900 | 1,548 (1,340 · 87%) | 4,448 | 16초 | 357 | 반려 | 100 |
| -03 | 〃 | 2,952 | 1,386 (1,166 · 84%) | 4,338 | 15초 | 343 | 반려 | 100 |
| -04 | 〃 | 3,101 | 2,643 (1,975 · 75%) | 5,744 | 19초 | 1,165 | 반영 | 100 |
| -05 | 〃 | 4,633 | 6,280 (3,993 · 64%) | 10,913 | 31초 | 4,634 | 반영 | 30 |
| -06 | 〃 | 5,758 | 6,761 (4,215 · 62%) | 12,519 | 36초 | 4,411 | 반영 | 40 |
| d2-20261221-01 | 〃 (틀 v2) | 4,770 | 6,176 (4,633 · 75%) | 10,946 | 30초 | 2,524 | 반려 | 100 |
| d2-20261216-07 | cross_check · neon-high | 7,860 | 23,007 (21,189 · 92%) | 30,867 | 151초 | 3,225 | 반영 | 40 |

- 출처: `workspace/outputs/gemini-d2/jobs/<id>/meta.json`의 `usage`·`started_kst`·`ended_kst`·`result_chars`, `docs/claude/gemini-d2-review-log.jsonl` 1~7행.
- 반영률은 모델별 두 값으로 적는다(입력 규칙 문서 80~84행): **Hydrogen** 적힌 대로 3/6 · 30% 규칙대로 1/6(05만). **Neon** 적힌 대로 1/1 · 30% 규칙대로 0/1. (앞 창 02~06·07은 이번 창 셈 밖 — 사전 등록 2판 1절.)
- 결과 1천 글자당 Gemini 토큰: Hydrogen 2.4천~12.6천(그림 글 02·03 빼면 2.4천~4.9천), Neon 9.6천.
- 생각 토큰 비중: 출력 기준 Hydrogen 62~87%·Neon 92%, 합계 기준 Hydrogen 27~42%·Neon 69%, API 값(입력 1.5·출력 7.5) 가중으로는 대략 절반 이상(어림).
- Claude 쪽 토큰(발췌 쓰기·검수·다시 읽기)은 meta에 없다 — 사전 등록 P6 방법으로 재야 안다(확인 필요). 앞 판 결론 '12/30까지 Claude 토큰은 줄지 않는다'(확대안 0절 4번)는 그대로다.

## 3. 분석 — 무엇이 효율을 정하나

```
Gemini 일 1건의 값
   │
   ├ Gemini 쪽 비용 = 생각 토큰이 62~92% → 노력 단계·모델이 크게 바꿈 (헬륨이 줄이는 몫)
   │
   ├ Claude 쪽 비용 = 발췌 쓰기 + 결과 읽기 + 원문 다시 읽기 → 모델이 거의 못 바꿈
   │        └ 다시 읽기가 30%를 넘으면 반려 → 지금 반려의 주원인
   │
   └ 반영 = 결과가 실제 문서·코드에 쓰임 → 모델 품질 + 일 고르기가 정함
```

1. **Gemini 쪽(한도):** 같은 원장 초안에서 Hydrogen-medium은 건당 약 0.4만~1.25만 토큰. Neon-high는 따지는 일에 생각 토큰을 2만 넘게 쓴다. 한도가 '일의 양에 비례'라면 Neon-high 1건 ≈ Hydrogen 2.5~7건 몫(토큰 수 기준 어림, kind·입력이 다른 1건, 모델별 배율 비공개). 사장 앱과 한도를 같이 쓰므로(분배 2판 4절) Neon 일은 고를 때 '반영될 자리가 있는 것'만 넣는 것이 맞다(5절 우선순위의 근거).
2. **헬륨이 바꾸는 몫:** '출력 40% 넘게 적음'은 헬륨 High 대 Hydrogen xhigh 값이다. 우리 medium끼리의 기대치로 쓸 수 있는 공개 수치는 Google 추정 '비용 20~30% 낮음'(코딩 일, medium)뿐이고 우리 일에서는 재지 않았다 → 긴 글 일의 Gemini 한도 소비가 줄 가능성이 있다(확인 필요). 긴 문맥 점수(86.8 대 58.5)와 '같은 파일 다시 읽기 54% 줄음'은 긴 원문 요약·뽑기에 유리한 쪽이다. 다만 요약·인용 시험이 없어 **우리 일에서의 품질 차이는 다음 창 실측으로만 안다.**
3. **헬륨이 못 바꾸는 몫(가장 큼):** 원장 초안은 '원문 문장을 그대로 베껴 쪽 번호와 함께' 내게 되어 있어, 검수자가 인용을 하나씩 원문에서 찾으면 쪽 거의 전부를 열게 된다(장부 01 = 인용 16개 모두 일치, 8쪽 다 읽음 → 100% → 반려). 넓게 셈(사전 등록 2판 4절 (가), 사장 고정)에서는 모델이 아무리 정확해도 반려된다. → **기계 인용 대조(S3 `gemini_d2_verify.py`, 확대안 3절)나 셈법 고침이 같이 있어야** 반영이 생긴다. 셈법 고침(기계로 맞춘 인용 쪽을 빼기)은 오늘 14:23 사장이 고르지 않은 '좁게 셈'(사전 등록 2판 4절 (나), '앞 창보다 느슨')과 같은 방향이라, 고르려면 고정 카드에 그 점을 적는다.
4. **노력 단계:** 우리 긴 글 일은 판단이 적은 뽑기·줄이기다. 지금 이름표(Hydrogen medium·low)와 같은 단계로 헬륨을 쓰고, High·xhigh는 쓰지 않는다(문서 층 훑기 `doc_drift`도 medium 후보) — 발표의 '기본 High' 이득은 Hydrogen xhigh와 견준 값이라 우리 medium 대비로는 토큰이 늘 수 있다(추정). Neon은 따지는 일이라 high 유지. Neon-medium으로 낮춰 한도를 아끼는 안은 실측 1건뿐이라 근거가 없다 — 다음 다음 창 후보.

## 4. Gemini에 맡길 일 — 분배 3판 (2판 표를 이어 씀)

| 2판 # | 일 | kind | 지금 창(~1/4 14:27) | 다음 창 안(6절, 카드 필요) | Claude에 남는 몫 |
|---|---|---|---|---|---|
| W1·W3 | 외부 긴 글·PDF 원장 후보 | `ledger_draft` | 켜졌으나 **넣지 않음**(사장 15:03 카드) | **헬륨-medium**(다음 창 첫 kind) + S3 기계 대조 또는 셈법 고침 | 원장 후보 줄만 원문 확인 |
| W1 | 공개 글 요약 | `pub_summary` | 뺌(HOLD) | 헬륨-medium, ledger_draft 창 뒤 합류(틀·G1 문턱 새로) | 결론 1~3줄·전략 대조 |
| — | 공개 표 뽑기·자막 다듬기 | `table_extract`·`transcript_clean` | 뺌(`_gemini-public` 폴더 없음) | 헬륨-low, 폴더가 생긴 뒤 합류 | 표 숫자 일부 원문 확인 |
| W11 | 문서 층 어긋남 1차 훑기 | `doc_drift` | 판 1에서 뺌 | 헬륨-medium 후보(긴 문맥 유리) — 계획 10절 ⑤ 사장 결정 뒤 | 걸린 줄만 확인 |
| W6 | 병합 전 코드 diff 2차 의견 | `diff_review` | **넣음 1순위**(5절) | Neon-high 그대로 | Builder·Judge는 Claude(CLAUDE.md) |
| W4·W7 | 제안서·설계 문서 반론 | `counter` | **넣음 2순위**, 12/23 14:42:30부터 | Neon-high 그대로 | 반영 여부 판단 |
| — | 앞 Gemini 결과 교차 점검 | `cross_check` | **넣음 3순위** | Neon-high 그대로 | — |
| W7 | 사전 등록 구멍·지시문 점검 | `prereg_hole`·`prompt_lint` | 뺌 | Neon-high, 계획 10절 ⑤ 사장 결정 뒤 | — |
| W8 | 웹 조사 초벌 | `web_scout` | 이 창 밖 | 도구 조각(1/4 뒤 병합) 뒤 | 결론 URL 확인 |
| — | 공개 계산·코드 초안 | `public_calc`·`code_draft` | 뺌 | 12-3 재고정 뒤 | — |

넘기지 않는 것(2판·계획 4절·14-3 F12 그대로): 주문·계좌·대조·결정 일지·승인·키움, 코어 입력·통합 점검·시나리오 판정, 투자 판단, 보유·비중·카드·전략 문서, 예약 지시문, 사전 등록 고정, 관심 명단·발굴 조사, 사장이 저장한 AI 분석 PDF·메모. 결과는 계속 자료 등급(투자 근거·승인 아님).

헬륨을 Neon 자리(diff_review)에 쓰는 비교: 헬륨은 코딩 점수가 오른 모델이지만 diff_review의 값은 '다른 모델 계열의 두 번째 눈'과 깊이 따지기다. 다음 창에서는 바꾸지 않고(한 번에 한 가지), 그 다음 창에 A/B 후보로만 둔다.

## 5. 지금 반영 — 코디네이터 일감 고르기 규칙 1판 (창 2 안, 승인 없음)

근거: 사장 카드 15:03 '다른 종류로 돌리기' · `gemini-visibility-1221`(261행 — Neon 일감은 '그날 끝낸 문서·코드 변경에만', 하지 않음 '건수 채우기용 일감') · `gemini-expand-1221`(262행 — 상한 해제, 실제 일만·G7 유지) · 사전 등록 2판 2·4절. 이 규칙은 **건수·kind·모델·검수 셈·limits를 바꾸지 않고**, 무엇을 어떤 순서로 고르고 넣기 전에 무엇을 보는지만 정한다. 결과를 보기 전에 정한 규칙이다(결과를 보고 고르지 않는다).
- **1판 고정 시각: 2026-12-21 16시대 KST(이 창 첫 Neon 결과를 읽기 전).** 15:21 KST Neon 일감 스레드 규칙은 이 1판이 대신한다. 뒤에 고칠 때는 거절 규칙·한도처럼 결과 밖 이유로만 판을 올리고 판정 스레드에 알린다.
- **2판(2026-12-22, 결정 `gemini-ops-loop-1222`): `gemini-pick-rules-v2-2026-12-22.md`.** 아래 5-1~5-4는 그대로 유효하고, 2판이 넘길 자리(누가·언제 넣는지)·점검 11(주간 한도 바닥)·넣은 뒤 이어받기를 더한다. 5-2의 2·3번 낱말·숫자 꼴은 `gemini-d2share-1221` 뒤 규칙(`gemini-job-rules.md` 5절 '공유 범위 고침' 줄)이 맞다. 판을 올린 이유는 절차 빈자리·한도·끊김(결과 밖 이유)이다.

### 5-1. 고르는 순서 (그날 끝난 실제 일에서)

1. `diff_review` — 개발 큐·수동 경로에서 **그날 Judge가 끝났고 아직 병합 전**인 변경 중, 붙일 승인 명단 `scripts/*.py` 파일의 지금 sha256이 승인 명단 표(`docs/claude/gemini-share-manifest-draft-2026-12-14.md`) 값과 같은 것. Neon 결과를 병합 카드 전에 볼 수 있어 반영될 자리가 가장 크다. 병합된 파일은 sha가 표와 달라 `MANIFEST_SHA`로 거절된다(`gemini_d2_feeder.py` 313행·`gemini_d2_common.py` 534행). 권한 경로·보호 경로·예약 지시문 diff는 대상 밖(틀 v1 머리 줄). **그날 해당 변경이 없으면 diff_review는 넣지 않는다**(지난 변경분으로 채우지 않음 — 261행).
2. `counter` — **12/23 14:42:30 KST 뒤**, 그날 마무리 중인 B급 이상 개발·운영 제안서·설계서(투자 판단·권한·K3·예약 지시문·사전 등록 고정 문서 제외)의 결론·근거·바뀔 조건·되돌리기 줄 발췌. **문서를 확정하기 전에** 넣어야 반영될 수 있다(결과는 보통 10~20분 — 5분 넣기 주기 + 실행 약 2.5분, 실측 1건).
3. `cross_check` — 앞 Gemini 결과(SUCCESS) 중 보낸 본문이 3,000자 이상인 것만(Neon 일감 스레드 규칙 그대로).
- Hydrogen `ledger_draft`: 이 창에서는 넣지 않는다(15:03 카드). 사장이 다시 고르면 사전 등록 2판 15절 순서대로만.
- 같은 날 한 종류에 후보가 여럿이면 **끝난 시각이 이른 것부터**. 반영 가능성으로 골라 내지 않는다.

### 5-2. 넣기 전 점검 (하나라도 걸리면 고쳐서 새 id로, 고칠 수 없으면 건너뛰고 답글에 이유)

| # | 점검 | 근거 |
|---|---|---|
| 1 | `files`가 있으면 `source_note`가 비어 있지 않다(diff_review는 '승인 명단 저장소 스크립트 사본, 공개 코드' 같은 한 줄) | `gemini_d2_common.py` 442~443행 — 12/21 15:25 d2-20261221-02 거절 원인 |
| 2 | task·excerpt에 `counter-v1.md` 7행 목록 전부 없음: `##` 제목 표시, 실행 계정 이름, `E:\`·`C:\Users\`·저장소 경로 조각, `.env`·`token=`·`api_key`·키 모양, `cmsg_`·`user_01`·`chan_`·`session_`, 낱말 `fc_ord`·`portfolio_state`·`decision_journal`·`LATEST_DECISION`·`broker`·`reconcile`·주문표·평단·보유·예수금·현금·대조 → 다른 말로. 사장 이름·스레드 이름·계좌·금액·관심 명단도 넣지 않음 | job-rules 2절 표, `counter-v1.md` 7~8행 |
| 3 | 8자리 이상 숫자(날짜 제외)·하이픈 묶음 숫자 없음 — 커밋 해시 조각·sha 조각도 뺀다 | 같음 |
| 4 | task 글은 틀(v1)을 한 글자도 바꾸지 않음 | 틀 머리 줄 |
| 5 | id `d2-YYYYMMDD-NN`, NN 01~89, **sent.jsonl에 없는 번호**(거절된 번호도 다시 못 씀) | job-rules 5절 |
| 6 | `counter`는 12/23 14:42:30 KST 뒤(전이면 KIND_NOT_YET, id 버려짐) | `gemini_d2_common.py` 121~122행 |
| 7 | 모델·노력·시간 키 없음, `max_output_chars` ≤ 표 상한(8000) | QUEUE_MODEL_KEY |
| 8 | task+excerpt UTF-8 24KB 안 | INPUT_TOO_LARGE |
| 9 | 검수 안 된 Neon SUCCESS가 3건이면 넣지 않음(BACKLOG_HOLD로 멈춤) — 먼저 검수 | feeder |
| 10 | `place: manifest` 파일은 지금 sha256 = 승인 명단 표 값(병합된 파일은 이 창에서 못 붙임) | feeder 313행·common 534행 |

### 5-3. 넣은 뒤

- G7: 큐를 쓴 턴에는 결과를 읽지 않고, 결과를 읽은 턴에는 큐를 쓰지 않는다.
- 검수 72시간 안, 끝난 순서대로 한 줄씩, 줄 사이에 넣기 도구가 한 번(5분) 돈 뒤 다음 줄, `reread_pct`는 넓게 셈(사전 등록 2판 4절).
- Neon이 `HOLD_MODEL`로 멈추면 창 끝까지 그대로 둔다(HOLD를 비키는 손질 금지 — 사전 등록 2판 5절).
- 답글 한 줄: `id`·kind·고른 순서 번호(5-1)·건너뛴 후보와 이유.
- 1/4 판정에 Neon 5건 이상이 있어야 판정된다(J1 모델별). 넣을 실제 일이 없는 날은 넣지 않는다(채우기용 일 금지 — 분배 2판 4절).

### 5-4. 지시 틀 고침 (이 스레드가 함)

- `gemini-templates/diff_review-v1.md` 큐 파일 꼴에 `"source_note"` 줄을 더하고, 낡은 머리 줄('12/30까지·하루 최대 3건')을 이 문서 5절 가리킴으로 고쳤다(2026-12-21, 고침 전·후 sha256은 9절). task 글은 그대로라 판 번호를 올리지 않는다(틀 머리 줄 'task 글을 바꾸면 새 판'). 옛 꼴로 SENT된 diff_review는 0건(02는 거절, 03은 같은 이유로 거절될 것으로 봄). `cross_check-v1.md`는 이미 있음, `counter`는 붙이는 파일(files)이 없는 kind라 필요 없음.
- 창 안에서 해도 되는 근거: 틀은 263행 금지 목록(feeder·common·gemini_worker·llm_pilot_common·kind 표)과 권한 경로 목록(authority-paths 84~92행)에 없고, 사전 등록 2판이 sha로 묶은 틀은 `ledger_draft`뿐이다(83행).
- `gemini-job-rules.md` 5절에 이 규칙을 가리키는 한 줄을 더했다.

## 6. 다음 창 헬륨 전환 제안 (1/4 14:27 판정 뒤 — 권한 경로, 지금은 하지 않음)

### 6-1. 바꿔야 하는 곳 (원문 확인)

| 곳 | 지금 | 바꿀 것 | 경로 |
|---|---|---|---|
| `manage-us-stock-strategy/scripts/gemini_d2_common.py` 76행 `MODEL_RE` | `^gemini-4-(hydrogen\|neon)-(low\|medium\|high\|xhigh)$` | 헬륨 이름 허용. 계열은 이름 있는 묶음으로 뽑아 `helium`이 따로 나오게(231행 `model_family` = 정규식 첫 묶음 — 꼴만 바꾸면 계열이 None이 되어 멈춤 셈이 한 묶음으로 합쳐질 수 있음) | 권한 경로(`tools/dev_pipeline/authority-paths.txt` 85행) → K3 수동 경로 |
| `manage-us-stock-strategy/assets/gemini-d2-kinds.json` | Hydrogen 4종 `gemini-4-hydrogen-medium/low` | 첫 창은 `ledger_draft`만 헬륨-medium. `pub_summary`(medium)·`table_extract`·`transcript_clean`(low)은 뒤 창 합류 | 권한 경로(89행), 300행 검사 때문에 위 코드와 같이 |
| `manage-us-stock-strategy/tests/test_gemini_d2.py` | — | 세 계열 `hold_group` 값, 옛 meta의 `gemini-4-hydrogen-*` 이름이 계속 Hydrogen으로 세어지는지 | 권한 경로(92행) |
| 실행기 재등록 | — | `register_gemini_d2_tasks.ps1` 재설치 → V1~V11 다시(사전 등록 판 1 12-2절). 도구 조각(gemini-d2tools) 병합·재등록과 같은 창 사이라 **한 번에 묶는다** | 사장 관리자 창 |
| `docs/claude/scheduled-prompts/room-digest/gemini_d2_line.py` 23·93~95행 | 같은 `MODEL_RE` → 헬륨 결과는 계열 `?` | 같은 고침 | 예약 지시문 해시로 묶인 파일 → 지침 4절 예약 변경. `gemini-visibility-1221` ③에 미뤄 둔 결과 모음 스크립트 고침과 한 번에 |
| `gemini_worker.py` 72행 `MODEL_BY_KIND`(글 창구) | Hydrogen·Neon | **이번 안에 넣지 않음**(글 창구는 따로 판정 — 12/23) | — |

### 6-2. 순서

1. 1/4 14:27 판정 스레드(코디네이터) — 창 2 닫기. `git log --since=<T>`로 넣기 쪽 파일 커밋 0 확인(사전 등록 2판 7절).
2. 헬륨 이름 실측: **창이 닫힌 뒤, 전용 계정(Donghan2)에서 사장 손으로** Antigravity 모델 목록에 `gemini-helium-medium`이 실제 이름인지 본다(공식 예시는 `-xhigh`뿐). 사장 계정에서 Gemini 앱·agy를 쓰지 않는다(결정 258행 하지 않음). 창 안에 전용 계정 앱을 열거나 갱신하면 실행기가 쉬거나 `AGY_CHANGED`로 멈춘다(runner 384~387행). 지금 설치본 agy sha가 12/16 값 그대로라(사전 등록 2판 67행) 설치본이 헬륨을 아는지도 확인 필요 — 모르면 agy 갱신 + V 재측정이 전제다.
3. 사전 등록 3판 초안(Opus · high): 노력 이름표는 같게(medium), J1~J6·30%·하루 20건 그대로, 그리고 3절 3번 고리 — ㉠ S3 기계 인용 대조를 먼저 붙이거나 ㉡ 기계로 맞춘 인용 쪽을 `reread_pct`에서 빼는 셈법 중 하나(사장 고정 카드 선택, ㉡은 오늘 고르지 않은 '좁게 셈'과 같은 방향임을 적음). 그래서 다음 창은 '헬륨 + 검수 셈' 묶음 판정이고, 헬륨 효과는 meta 토큰·시간으로만 견준다. 은퇴 셈('2번 연속 미달', 사전 등록 2판 108행)은 모델이 바뀌어도 `ledger_draft` 기준으로 이어 센다.
4. Fable 조언 → Opus 교차 검토(xhigh, 새 스레드).
5. K3 수동 경로: `MODEL_RE`·kind 표 고침 + 시험(헬륨 이름 통과·옛 이름 유지·계열별 HOLD 셈).
6. 재등록·V 재측정, agy sha 새로 잼.
7. 고정 카드 → 켜기 카드 → 사장 관리자 창 limits.

### 6-3. 이 안을 하지 않으면

- Hydrogen 옛 이름이 Antigravity에서 사라지는 날 긴 글 kind가 실행 실패(AGY_ERROR)로 바뀐다(날짜 비공개 — 확인 필요). 헬륨으로 옮기면 Hydrogen 은퇴 위험은 줄지만, 고정 이름이 바뀌는 위험은 어느 모델이든 남는다(7절).
- 그대로 두어도 돈·주문·안전에는 닿지 않는다(자료 등급 일).

## 7. 위험·결론을 바꿀 조건

- **창 안 agy 변경:** 실행기는 `agy.exe` sha가 limits 값과 다르면 `AGY_CHANGED` 걸쇠를 건다(`gemini_d2_runner.py` 384~386행). 창 안에서는 limits를 다시 쓰지 않으므로(사전 등록 2판 11절) **풀 길이 없고, 그 시점까지의 결과로 판정**한다. Antigravity 자동 업데이트가 1/4 전에 오면 창 2가 멈출 수 있다. 자동 업데이트를 미룰 수 있는지는 확인 필요. 멈추면 결과 모음 Gemini 줄·heartbeat에 보인다(안전 쪽).
- Hydrogen 옛 이름이 창 2 안에 사라지면: 이 창은 Hydrogen을 넣지 않으므로(15:03 카드) 영향 없음.
- **Neon 이름 변경:** 이 창의 전부인 `gemini-4-neon-high`도 Google이 '4'를 빼는 이름 체계로 옮기면(헬륨은 이미 '4' 없음 [9][T]) 실행 실패로 바뀐다. 날짜·별칭은 공개 자료에 없다 — 확인 필요. 1/4 판정 스레드가 [A] 선택표를 다시 본다.
- 다음 창 실측에서 헬륨도 G1 통과 글에서 반려 30% 초과(셈법 고친 뒤) → 원인이 모델·종류 쪽 → 긴 글 kind 은퇴 후보(마스터플랜 5-3).
- Google이 헬륨 요약·인용 정확도 수치를 내면 3절 2번을 다시 본다.
- 한도 화면에서 Neon-high가 사장 앱 사용을 막는 날이 생기면 → 5-1 3순위(`cross_check`)부터 뺀다.
- 결정 색인 확인: 15:03 카드('다른 종류로 돌리기', 2026-12-21 15:03 KST, 스레드 'Gemini 긴 글 담당 새 시범 준비')가 active-decisions에 행이 없다 — 그 스레드 몫이라 이 문서는 행을 쓰지 않고 코디네이터에게 알린다.

## 8. 연결표 (지침 8절)

| 자료 | 읽는 점검 | 바뀌는 행동 | 끊김 알림 | 상태 |
|---|---|---|---|---|
| 그날 끝난 개발·운영 일(Judge·병합·제안서) | 5-1 고르는 순서 | 코디네이터가 Neon 큐 파일을 씀 | 결과 모음 Gemini 줄 '보낸 0건' | 연결(코디네이터) |
| 큐 파일 | 5-2 넣기 전 점검 10개 | 거절 없이 SENT | 넣기 로그 REJECTED·결과 모음 | 연결 |
| 이 규칙 1판 | 코디네이터·넣는 스레드가 job-rules 5절 가리킴 줄로 찾음 | 고르는 순서·점검 | 없음 | 연결(가리킴 줄을 더한 뒤) |
| 헬륨 공개 자료 | 6-2 ② 이름 실측·③ 사전 등록 3판 | 다음 창 kind 표 모델 | 관제판 Gemini 작업 recheckDate(1/4) | 끊김 → 사장 카드로 준비를 고르면 1/4 판정 스레드 첫 글에 붙임 |
| Hydrogen 은퇴 소식 | 없음(정기 확인 없음) | 다음 창 서두름 | 없음 | 끊김 → 1/4 판정 스레드가 [A] 선택표를 한 번 다시 열어 봄(첫 글 목록에 넣음) |
| agy.exe sha | 실행기 매 실행 | 걸쇠·멈춤 | heartbeat latches → 🔴(job-rules 5절) | 연결 |

## 9. 기록

- 원문 대조: 분배 2판 전문, 확대안 전문, 사전 등록 2판 1~15절, job-rules 5절, kind 표, 지시 틀 4장, `gemini_d2_common.py` 76·225~240·300·425~450행, `gemini_d2_runner.py` 378~392행, `gemini_worker.py` 72·3090~3105행, authority-paths 85~92행, meta 7개, 검수 장부 7행, sent.jsonl 끝 4줄, 넣기 로그 12/21, active-decisions 256~263행.
- 틀 고침: `gemini-templates/diff_review-v1.md` 고침 전 sha256 d5d5ed796e47bd108a4ddc7943018ed319770afb58af3572b0e547d72f259db4 → 고침 뒤 8ff61d6571889e8f4f0fd8d9b6788213c57daef27d979b14fc20bf6bb09df535. `gemini-job-rules.md` 5절 가리킴 한 줄(고침 전 d6796dad…cba8c80 → 뒤 ef8ac9cd…43174).
- 공개 자료는 1절 출처 8곳(2026-12-21 15시대 KST). 커뮤니티 글(X·DEV)은 쓰지 않았다.
- [등급 B] 조언(Fable · high) 1번 8건 — 결론 바뀜 4(diff_review는 그날·병합 전·sha 일치만, 지난 변경분 채우기 삭제 — 261행 · 틀 고침 실제 적용 · 이름 실측을 창 뒤·전용 계정·사장 손으로 · '모델만 바꿈'을 '헬륨+검수 셈 묶음, 효과는 meta로만'으로) · 정정 4(카드 문안·창 사이 공백 · 6-1 시험 파일·계열 정규식·ledger_draft 하나부터 · 토큰 비중·범위·과장 · 1판 고정 시각·점검표 전체 목록·job-rules 가리킴) · 미반영 0. 원문 확인: active-decisions 258·261행, feeder 308~316행, common 118~123·528~538행, 매니페스트 문서 이름 common 38행. (작업자 약 18.5만 토큰, 약 5.5분)

## 10. 사장 결정 기록

| 카드 메시지 id | 제안 id | 고른 선택지 | 탭 계정 id | 탭 시각(KST) |
|---|---|---|---|---|
| cmsg_0137MRzn9nuDvvQmVxm6WeX9AdXe8Kna8cExQ3YFtuHfyd | gemini-helium-1221 | 0 '문서 준비만 시작' — 질문 '다음 창(1/4 판정 뒤)에 긴 글 담당을 헬륨으로 바꾸는 문서 준비를 시작할까요?'(선택지 1 '다음 창도 Hydrogen', 2 '1/4 판정 보고 정함') | user_01KuMGKfZu1SBYxtMmg4vAiH | 2026-12-21 15:43:49 |

- 뜻: 창 2 안에서는 사전 등록 3판 **초안**과 이름 확인 절차 문서만 쓴다 → `gemini-d2-prereg3-draft-2026-12-21.md`. 이름 실측·코드·재등록·고정·켜기는 1/4 14:27 뒤 각각 따로 카드.
- 하지 않음: 창 안 헬륨 사용·kind 표·넣기 쪽 코드 병합·limits 다시 쓰기, 창 안 전용 계정 Antigravity 열기·갱신, 사장 계정 agy 실행, 이 카드로 검수 셈법 정하기. 결정 색인 `gemini-helium-1221` 행.
