---
id: ic-corecalc5-builder-prompt
title: "ic_core_values.py apply — 통합 점검이 빠뜨린 코어 충족 트리거를 run 문서에 더하기 + 줄바꿈 시험 고침 (ic-corecalc5)"
date: 2026-12-05
status: "큐 등록용"
class: "general(병합된 새 도우미 1개와 그 시험만 고침. 코어·정책·주문·예약 경로 변경 없음)"
source: "ic-corecalc4(docs/claude/ic-corecalc4-builder-prompt.md)와 같은 사양. 다시 돌리는 이유: gemini-hk2b1c(gemini_worker.py 변경)가 먼저 병합되어 ic-corecalc4는 STOP_BASE_MOVED(non_docs_commits) 대상(사장 카드 선택 2026-12-05 21:03 KST, Gemini 스레드 알림). 함께 고칠 것: 기준선 실패 +1(BASELINE_FAILURES_ROSE:3bcde88c:+1) = test_ic_core_values OutputContractTests.test_source_contract — 회사PC 체크아웃은 CRLF로 꺼내지고(작업 트리 ic_core_values.py 673줄 모두 CR 포함) git 원본은 LF(git show HEAD: CR 0줄)라 `assertNotIn(b\"\\r\\n\", SCRIPT.read_bytes())`(test_ic_core_values.py 303행)가 환경 탓으로 실패한다."
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·연구 기록·카드 쓰기 없음 · 예약 작업 변경 없음"
---

## 목표
`ic_core_values.py apply`가 run 문서에 없는 코어 충족 트리거(hit·review·pending)를 그 종목의 기존 트리거 블록에 item으로 더하게 한다. 그리고 체크아웃 줄바꿈에 따라 실패하는 시험 단언 1곳을 환경과 무관하게 고친다. 그 밖의 동작은 바꾸지 않는다.

## 바꿀 파일 (이 3개만)
- manage-us-stock-strategy/scripts/ic_core_values.py — 고침(LF, ASCII만 유지)
- manage-us-stock-strategy/tests/test_ic_core_values.py — 시험 추가·303행 단언 고침(그 밖의 기존 시험은 지우거나 약하게 하지 않는다)
- docs/claude/ic-corecalc5-report.md — 새 파일, LF, 보고

## 먼저 읽을 것 (고치지 않는다)
- manage-us-stock-strategy/scripts/ic_core_values.py 전체(특히 35행 SCHEMA, 150~175행 symbols_out, 400~470행 _alias_state·_apply_triggers, 590~640행 apply 출력 줄).
- manage-us-stock-strategy/scripts/auto_core_rules.py 587~592행(evaluate_symbol의 item "name" = GROUP_NAMES).
- manage-us-stock-strategy/scripts/auto_core_compare.py 160~200행(run 문서 triggers[].items[]의 id·state만 읽음).
- docs/claude/ic-corecalc-builder-prompt.md(1·2판 사양 — 이번에 바꾸지 않는 규칙의 원문).

## 사양
1. values 출력: symbols[코드].triggers 각 항목에 evaluate_symbol 결과의 "name"을 그대로 더한다(키 목록에 "name" 추가). SCHEMA를 "ic-core-values-1.2"로 올린다. apply는 지금처럼 SCHEMA 상수와 같은 값만 받는다.
2. apply 트리거 단계: 지금 `missing`으로만 적는 경우(values에는 hit·review·pending인데 run 문서 그 종목 블록에 그 id가 — 묶음 별칭·replaced로도 — 없는 경우) 가운데, run 문서에 code가 같은 블록이 있고 그 블록의 "items"가 리스트이면 그 리스트 끝에 item 하나를 더한다:
   `{"id": <id>, "label": "코어 계산 추가", "name": <values의 name, 없으면 id>, "note": "", "state": <STATE_MAP 값: hit→hit, review→hit, pending→near>}`
   키는 이 다섯 개뿐이고, 기존 run 문서 item 키(id·label·name·note·state)와 같다. label 문자열은 소스에 \u 이스케이프로 적는다(파일은 ASCII 유지, 출력 JSON에는 한글). 이렇게 더한 것은 `counts["added"]`(정수, changed·same과 같은 꼴)로 센다. code가 같은 블록이 여럿이면 문서 순서상 첫 블록에만 더하고, 더한 id는 그 code의 present에 넣어 같은 id를 두 번 더하지 않는다. 블록이 없거나 items가 리스트가 아니면 지금처럼 `missing`(블록·키를 만들지 않는다).
3. 제외 규칙은 그대로다: EXCLUDED_GROUPS 묶음·excluded.ids·group None 트리거는 더하지 않는다. 블록의 "quiet" 문자열은 건드리지 않는다(보고 (d)에 적는다).
4. 출력 줄: `APPLIED changed <n> same <m> added <a> kept <j> missing <k> [missing 목록]`. 그 밖의 apply 규칙(해시·OUT==IN·충격 관문·매수 요건 칸)은 바꾸지 않는다.
5. 줄바꿈 시험(test_source_contract, 303행): `self.assertNotIn(b"\r\n", SCRIPT.read_bytes())` 한 줄을 아래 두 단언으로 바꾼다. 뜻: 파일 안 줄바꿈이 한 가지로만 되어 있어야 하고(섞임 금지), 홀로 선 CR이 없어야 한다. 체크아웃이 모든 줄을 CRLF로 꺼낸 경우는 통과한다(git 원본 LF는 저장소 쪽 문제로, 이 시험이 잡지 않는다 — 보고 (d)에 적는다).
   `data = SCRIPT.read_bytes()` · `self.assertNotIn(b"\r", data.replace(b"\r\n", b""))` · `if b"\r\n" in data: self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))`
   같은 함수의 나머지 단언(isascii·금지 문자열)은 그대로 둔다. 새 시험을 만들 때도 파일 바이트에 CRLF가 없다고 단언하지 않는다.

## 지켜야 할 것
1. 허용 파일 3개 밖은 만들지도 고치지도 않는다.
2. 판정 식·문턱을 새로 쓰지 않는다. 코어 모듈은 읽기만.
3. 권한 표지 이름 글자를 새 줄에 쓰지 않는다.
4. 스크립트를 실제 저장소 자료에 대고 돌리지 않는다(시험은 임시 폴더·가짜 자료). 키움·네트워크·pip 없음. git은 status·diff·log만. `python -c` 쓰지 않음.
5. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 시험 (test_ic_core_values.py에 추가)
- 더하기: values에 C4- hit인 종목이 있고 run 문서 그 블록에 C4- item이 없으면, apply 뒤 그 블록 items 끝에 위 다섯 키 item이 state hit로 하나 있고 added 1, missing에 없다. pending은 near로 더한다.
- 안 더하기: 블록이 없는 종목은 missing에 남고 블록을 만들지 않는다 · items가 리스트가 아니면 missing · 제외 묶음(C7±)·NOCARD·LLM 전용 id는 더하지 않는다 · 묶음 id("C5+·BE5")나 replaced로 이미 있는 것은 더하지 않는다 · quiet 문자열 바이트 그대로.
- compare 안전: 더한 run 문서를 기존 F5 시험처럼 `auto_core_compare.compare`에 넣으면 예외 없음·COMPARE_SCHEMA 오류 0, 더한 트리거의 묶음 항목이 B1(SAME)이다(가짜 run의 basis에 평가 세션을 넣어 timing False).
- 스키마: values 출력 schema가 "ic-core-values-1.2"이고 triggers 항목에 name이 있다. apply가 "ic-core-values-1.1" 문서를 받으면 종료 코드 3.
- 출력 줄 모양: `APPLIED changed .. same .. added .. kept .. missing ..`.
- 줄바꿈: 사양 5의 단언이 들어 있고, test_source_contract가 이 작업 트리(CRLF 체크아웃)에서 통과한다.
- 기존 시험은 모두 그대로 통과한다(출력 줄·schema 문자열을 단언하던 곳은 새 모양에 맞춰 고치되 단언을 빼지 않는다). `trimmed` 도우미(test_ic_core_values.py 159~161행)의 키 목록에 name을 더하고, 끝 위치(`items[-1]`, 590행 근처)로 찾던 단언은 id로 찾게 고쳐도 된다 — 단언 내용은 그대로.
- Builder 시험 명령(이 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_ic_core_values*.py"`. 전체 시험은 돌리지 않는다. 대상 시험 실패 0이어야 한다.

## 보고 docs/claude/ic-corecalc5-report.md
- (a) 바꾼 함수와 행 · (b) 시험 이름과 결과 마지막 3줄 · `git diff --stat`
- (c) 병합 뒤 할 일: 사장실 스레드가 H1-3을 다시 돌린다. 예약 지시문은 이 작업으로 바뀌지 않는다. 기준선 실패가 하나 줄어야 한다(test_source_contract).
- (d) 확인 필요: quiet 문자열과 더한 item이 함께 보일 수 있는 점, LLM 전용 id와 묶인 item(예: "C4-·S2")이 kept일 때 그 안의 코어 id는 더하지 않아 B7이 남을 수 있는 점, items 리스트가 없는 블록은 missing으로 남는 점, 줄바꿈 시험이 git 원본 LF는 확인하지 않는 점.
- 수량·금액·계좌 식별자를 적지 않는다. 표지 문자열 대신 '권한 표지 4종 줄 변경 없음'.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| `ic_core_values.py apply` 출력 run 문서(빠진 코어 충족 트리거 item 더함) | 끊김 — 지금은 아무도 실행하지 않는다. 메울 변경: 통합 점검 예약 trig_01YWzNq847nJfNgDUnnukBqP 새 로더(설계 docs/claude/ic-corecalc-1205-proposal-2026-12-05.md 4-2절), 승인 경로 = 사장 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검`(docs/claude/active-decisions.md:33-34) | 끊김 — 새 로더가 들어오면 기록 전 검증(docs/claude/integrated-check-prompt-v3.12.24-2026-12-04.txt:176) → 연구 기록 integrated_check_run → manage-us-stock-strategy/scripts/auto_core_decide.py:771 비교 | 대시보드에 코어 충족 트리거가 빠짐없이 보이고 compare 가격 항목 B7이 0이 됨. 선: 가격 항목 B7 0건 | 끊김 — 값 어긋남은 manage-us-stock-strategy/scripts/auto_core_decide.py:778 판정 차이 문구(기존 길), apply가 compare를 깨면 auto_core_decide.py:783 COMPARE_SCHEMA_INVALID(시험으로 막음) | 끊김(예약 변경 전까지 의도된 대기 — 같은 제안 ic-corecalc-1205에 메울 변경·승인 경로를 붙임) |
| test_source_contract 결과 | 개발 큐 검사(기준선) | 기준선 실패 목록(dev-runs/<id>/checks-1.json) | 기준선 실패 5→4. 선: 이 시험 실패 0 | 다음 개발 실행의 BASELINE_FAILURES_ROSE 줄 | 연결 |

## Judge 확인 항목
1. diff가 허용 파일 3개뿐이고, 권한 표지 이름이 든 추가 줄이 없다.
2. 더하는 item이 사양 2의 다섯 키뿐이고, 블록·다른 키를 새로 만들지 않는다. 제외 규칙이 그대로다.
3. 판정 식·문턱을 새로 쓰지 않았고 name은 evaluate_symbol 결과 그대로다.
4. 기존 시험이 약해지지 않았고(303행은 사양 5대로 바뀐 것만 허용) 새 시험(더하기·안 더하기·compare 안전·스키마)이 있다. 대상 시험 실패 0.
5. 보고서 (a)~(d)와 연결표가 있다.

```dev-run
{"task_id": "ic-corecalc5", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 100, "builder_timeout_min": 60, "allowed_paths": ["manage-us-stock-strategy/scripts/ic_core_values.py", "manage-us-stock-strategy/tests/test_ic_core_values.py", "docs/claude/ic-corecalc5-report.md"], "target_tests": ["test_ic_core_values*.py"], "commit_message": "fix(ic-corecalc5): apply adds core hit/pending triggers missing from the integrated check run document to that symbol's block (five existing item keys); values schema 1.2 carries trigger names; source contract line-ending check no longer depends on checkout CRLF"}
```

조언 기록: 사양 1~4는 ic-corecalc4와 같다(그 판 조언 Fable medium 6건 반영). 사양 5는 이 판에서 더함.
