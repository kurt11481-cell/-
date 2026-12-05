---
id: ic-corecalc-1205-review
title: "ic-corecalc-1205 설계·개발 큐 지시문 초안 독립 검수 (큰 일 ③)"
date: "2026-12-05"
status: "조건부 통과 — 방향(안 B)·주문 영향 없음은 통과, 큐 등록 전 지시문 고칠 것 5건(필수) + 설계 보완 4건"
authority: "읽기·문서만. 코드·큐·예약·정책·상태 변경 없음"
consumers: "② 구현 스레드(Opus) — 지시문을 고쳐 큐에 올리기 전에 이 문서 2절 필수 5건을 반영 · 설계 스레드 · 사장(보고 한 줄)"
source: "조정자 지시(2026-12-05 10:36 KST, 검수 스레드 '통합 점검 코어 계산 설계 검수') · 검수 대상 a5f0c38"
---

# ic-corecalc-1205 독립 검수 (2026-12-05 KST)

## 1. 결론
- **조건부 통과.** 안 B 방향, '주문 영향 없음' 근거, dev-run 블록 형식은 원문으로 확인했다. 다만 지시문 초안대로 만들면 **코어와 값이 어긋나거나 통합 점검의 공식 사실 판정을 덮어쓰는 곳**이 있어, 큐 등록 전에 2절 5건을 고친다.
- 고친 뒤 다시 검수할 필요는 없다(Judge 확인 항목에 넣으면 Judge가 본다). 설계 보완 4건(3절)은 ② 구현의 규칙 파일·로더 새 판 제안 때 반영한다.

## 2. 큐 등록 전 고칠 것 (필수)
| # | 무엇 | 원문 근거 | 고치는 법 |
|---|---|---|---|
| F1 | **공식 사실 트리거(C7±)를 상태 덮어쓰기에서 빼야 함.** state_lines는 evaluate_symbol의 triggers 전부를 싣는데, evaluate_symbol은 C7-·C7+도 계산한다(facts 인자). 06:40 도우미는 지난 기록 사실만 넣으므로, apply가 통합 점검이 오늘 새 공식 사실로 판정한 C7 상태를 덮어쓴다. 설계 4-2절 4번('C7±는 LLM이 계속')과 지시문 apply 규칙('공식 사실 id는 건드리지 않음')이 서로 어긋난다 | auto_core_rules.py 83·94행(C7 묶음 good_news_drop·bad_news_rise), 555~556행(evaluate_symbol 안 raw_c7) | state_lines와 apply에서 묶음 good_news_drop·bad_news_rise에 속한 트리거(공통 C7±와 그 묶음을 대신하는 카드 트리거)를 뺀다. 시험 1개 추가: C7 hit가 든 run 문서에 apply해도 그 칸이 그대로 |
| F2 | **T1 격리 종목 처리 누락.** decide는 T1 result.json의 steps.bars.isolated 종목을 ISOLATED로 바꿔 판정한다. 지시문 values 명령은 이걸 읽지 않아, 격리된 날 그 종목을 도우미는 OK로 계산 → 코어와 다른 값이 대시보드에 나간다 | auto_core_decide.py 183~207행(t1_isolated), 657·669~673행 | values가 `workspace/outputs/auto-core/<날>/result.json`을 읽어 `auto_core_decide.t1_isolated`를 같은 인자로 부르고, 해당 종목 봉을 decide와 같은 모양(status ISOLATED, errors [T1_BARS_ISOLATED])으로 바꾼다. result.json이 없으면 FAIL(T1_RESULT_MISSING). 시험 1개 추가 |
| F3 | **분할 기록 인자 누락.** load_symbol은 corporate_actions가 필수 인자이고 decide는 `load_corporate_actions(closes_root, sessions)`를 넘긴다. 지시문 values 절은 이를 적지 않았다(SOXX 3:1 분할 11/05가 창 안에 있음) | auto_core_bars.py 171행, auto_core_decide.py 658행, run_portfolio_exposure_review.py 365행 | values 절에 `run_portfolio_exposure_review.load_corporate_actions(closes_root, sorted(calendar["sessions"]))`를 load_symbol에 넘긴다고 적는다. sectors도 decide 652~653행 식 그대로라고 적는다 |
| F4 | **apply가 다루는 범위가 state_lines와 안 맞음.** state_lines에 RREC·RREC:코드·M6 줄이 있는데 apply 규칙은 (코드, 트리거 id)만 말한다. 이대로면 충격 관문·매수 요건 ④⑤는 LLM이 손으로 옮겨 적어 실수 지점이 남는다(설계 1절 '손 못 댐'과 다름) | auto_core_compare.py 273~296행(run.shock open·rg 비교), 225~245행(buyReq 칸 비교) | 둘 중 하나로 명시: (가) apply가 run 문서 shock.open·rg와 buyReq ④⑤ 칸도 덮어쓴다 + 시험, 또는 (나) 이번엔 트리거만 덮고 RREC·M6 줄은 apply가 '대조만'(다르면 needs 한 줄) — 권장 (가) |
| F5 | **compare 예외가 그날 주문표 전체를 막는 길.** compare.json 스키마 검사가 실패하면 DecideFailure로 decide 전체가 FAIL(주문표 없음, 매도 포함). apply가 바꾼 run 문서가 compare에 들어가므로 '주문 영향 없음'은 'apply 출력이 compare를 깨지 않는다'는 조건부다 | auto_core_decide.py 781~785행 | apply는 기존 상태 어휘(hit·near·none·unk)와 기존 키만 쓰고 새 키를 만들지 않는다고 못 박는다. 시험: apply 출력 run 문서를 가짜 decision과 함께 `auto_core_compare.compare`에 넣어 예외 없음·스키마 통과·가격 트리거 B7 0 |

## 3. 설계 보완 (② 구현의 새 판 제안 때)
1. **'확인 필요' ① 상태 줄 전달 방식 → 파일 올리기 권장.** 3천 자를 LLM이 옮겨 치면 해시 불일치가 잦아 덮어쓰기가 자주 빠진다. 로더가 device_bash에서 도우미 표준 출력을 `workspace/outputs/ic-core-values/<DAY>/values.json`으로 돌려 담고(도우미 자신은 여전히 쓰기 없음) device_stage_files로 클라우드에 올려 apply한다. 규칙 파일의 '어떤 파일도 쓰지 않는다'에 연구 기록처럼 이 한 경로 예외를 로더에 적는다. 남는 파일은 첫 실행 확인·H1 근거로도 쓴다. 해시 검사와 실행은 같은 python 과정에서 같은 바이트로 한다(검사 뒤 파일이 바뀌는 틈 없애기).
2. **'확인 필요' ② 뺄 키움 호출(규칙 파일 v3.12.24 50·57~59행 대조).** 뺄 것: 2) 지난 세션 종가·지표용 `overseas candles stock-daily` pages 3, 판정용 `overseas candles stock-minute`(로더 50행 ③ pages 3). 남길 것: 1) 잔고·현금 3종·미체결, 종가 확정 표시용 `overseas quotes info`, dailyVsRegular 대조용 최근 세션 일봉 1건(pages 1). 최종 목록은 ② 구현이 규칙 파일 새 판 diff로 확정 — 이 목록은 검수 의견.
3. **H1-2 표본 수 하한.** 도우미는 등록부·관심 명단·M6·R-REC1 문서·정책을 지금 작업 트리에서 읽으므로, 11-19 이후 카드 수락·갱신이 잦아 '입력 바뀜'으로 빠지는 날이 많을 수 있다. 통과 기준에 '비교한 날 5일 이상'을 더하고, 못 채우면 `--repo`에 그날 commit_sha 시점 사본(git show로 만든 임시 사본)을 넣어 다시 비교한다. 그래도 5일 미만이면 기본 처분 NO_CHANGE.
4. **연결표에 빠진 소비자 1건.** docs/claude/swing_shadow_ledger.py 50·167행이 장부 줄마다 통합 점검 보관본(integrated-check-daily.txt)의 sha256을 찍는다. 보관본을 바꾸기 직전 `--new-lines`를 돌려 신호 줄을 먼저 붙인다(선례 swing-widen-proposal-2026-11-19.md 66행). 8절 4번 앞에 한 줄 추가.
- 참고(필수 아님): 4-3절처럼 '차이 = 진짜 이상'이 되면 지금 길(next_action 문구, 폰 알림 없음)이 약하다. 첫 2주 동안 가격 항목 B7은 사장실 아침 요약에서 따로 세는 것을 ② 구현이 검토.

## 4. 통과한 것 (원문 확인)
- **주문 영향 없음**: integrated_check_run을 읽는 코드는 auto_core_inputs.py 283·289·333·351행과 auto_core_decide.py 635·771행뿐(git grep, *.py — 그 밖은 시험 파일·문서). 771행 compare는 evaluate_session(748~764행)으로 주문표를 만든 뒤 돌고, compare 결과는 decision["compare"]·next_action 문구(777~780행)·compare.json에만 쓰인다. 단 F5의 예외 길은 조건으로 붙인다.
- **같은 인자**: 지시문 3번 rrec1 인자(benchmark·candidate·ev3·damage·research_sessions·rg2_series·card_accepted_on·계좌 portfolio_accepted_on)가 shock_of(1135~1151행)와 같다. evaluate_symbol 인자도 judge(1077~1083행)와 같다. series를 status OK·분할 의심 없음 종목만 만드는 것도 1064~1066행과 같다. research_sessions에 평가 세션을 더하는 가정은 출력에 assumed_today_record로 드러나고 보고 (d)에 적게 되어 있다.
- **dev-run 블록**: devpipe.py parse_prompt_block로 실제 파싱 OK(키 9개·ASCII·commit_message 158자·allowed_paths 보호 경로 아님·시험 무늬 맞음). 시험 명령 글자가 builder-rules 형식과 같다. 새 파일 이름이 auto_core*·test_auto_core* 무늬를 피한다.
- **지시문 커밋 함정**: 지시문은 a5f0c38에 이미 커밋되어 있다. ② 구현이 고치면 HEAD와 달라져 `PROMPT_DIFFERS_FROM_HEAD`로 멈춘다(devpipe.py 1653~1660행). → 고친 뒤 **새** `_pending/ic-corecalc-prompt-<날짜>.txt`를 만들고 커밋이 된 뒤(23:30 또는 dev-queue 앞 commit-docs) 큐 파일을 올린다. id ic-corecalc는 아직 안 돌았으니 그대로 써도 된다.
- **연결표**: ②③⑤ 칸 원문 행이 있고, 끊김 칸마다 메울 변경과 승인 경로(사장 직접 입력)가 붙어 있다. 3절 4번만 더한다.
- **H1 기준**: 기대 차이를 먼저 적었고, 실패 시 NO_CHANGE 기본 처분이 있다. 3절 3번만 더한다.

검토 완결: 원문 확인 — CLAUDE.md 전문 · 00-home.md · active-decisions 230·231행 · 설계안 전문 · 지시문 초안 전문 · auto_core_decide.py 15~30·169~207·520~735·740~800·990~1006·1028~1160행 · auto_core_rules.py 83·94·531~571행 · auto_core_compare.py 175~296행 · auto_core.py 189~200행 · auto_core_bars.py 171행 · run_portfolio_exposure_review.py 365행 · devpipe.py 459~519·1645~1672행(블록 실제 파싱) · swing_shadow_ledger.py 5~14·148~170행 · 규칙 파일 v3.12.24 50~62·170~180행 · 로더 58~62행 / 내장 재검토 0회(이 스레드 자체가 ③ 독립 검수) / 미해결 0(확인 필요 2건은 3절 의견, 확정은 ② 구현) / 자료 시점 2026-12-05 c61a221 / 바뀔 조건: ② 구현이 F1~F5 중 하나라도 코어 코드 근거로 반박하면 그 항목만 다시 본다.
