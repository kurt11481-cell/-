# 4차 독립 재검토 — 주간 실행 새 판(fetch_weekly_v2 · fm2_weekly_v3 · fm_weekly_run)

- 받은 때: 2026-12-05 15:03 KST. 검토자: 이 스레드와 다른 모델의 하위 작업자(읽기 전용, 네트워크 없음, 자기 사본에서 실험). 약 17분, 도구 호출 24회.
- 본 것: scripts/fetch_weekly_v2.py(52e19abb…) · fm2_weekly_v3.py(8cdd6908…) · fm_weekly_run.py(e390ef52…) · fm_weekly_test.py(4df65154…) — 2026-12-05 14:46 KST에 올린 초안. 고정본(fetch_weekly.py · fm2_weekly.py · fm3_weekly.py)과 보관 입력 5주.
- 물은 것: ① 결과를 안 뒤에 줄이 써지거나 틀린 줄이 써지는 길이 남았나 ② 3판의 숫자가 2판과 달라질 길이 있나 ③ 머리글의 주장과 설정값이 동작과 맞나.
- 아래는 검토자가 보낸 글이다(문단 나눔만 손봄). 이 스레드의 답은 RESPONSE.md에 있다.

## 찾은 것 (중요한 순서)

**1. 중요 · fetch_weekly_v2.py:156-165, fm2_weekly_v3.py:170-175 (머리글 12-14행)**
safe_asof가 마지막 미국 봉보다 앞날로 물러나도 막지 않습니다. 그래서 미국 장이 그 뒤에 이미 끝나 결과가 알려진 상태에서 그 날짜로 시작하는 전진 줄(forward=true)이 써집니다. 경고도 없고, 실행기 attention에도 올라가지 않습니다(pending_null_days는 info에만 들어갑니다). 고정 판에도 있던 성질이지만, v3 머리글의 "So no US session opens between the close of asof and the writing of the lines"는 사실이 아닙니다.
- [돌림] e2: 토요일 12-05 14:03 KST, 정상 시각에 받았고 XLE 한 종목만 금요일 종가가 비었습니다. 결과는 `usable True safe_asof 2026-12-03 us_last_bar 2026-12-04 refused []` → `written 9 warnings [] start days ['2026-12-03'] forward {True}` 이고, 같은 입력의 `_SOX Friday return -0.064` 가 이미 알려져 있습니다.
- [돌림] e1: 화요일 12-08 00:10 NY(14:10 KST), 즉 토~월 실행을 놓친 경우입니다. _SOX의 월요일 종가만 비었습니다. `us_last_bar 2026-12-07` 인데 `safe_asof 2026-12-04` 이고, 12-04로 시작하는 9줄이 써졌습니다(_NDX 월요일 +3%가 입력에 있음).
- 시험 a9·a10은 바로 이 동작("safe_asof steps back")을 맞는 동작으로 확인하고 있습니다.
- 고칠 방법: fetch에 검사 하나를 더합니다. 미국 파일 가운데 safe_asof보다 뒤의 유효 봉이 있으면, 즉 `safe_asof != us_last_bar` 이면 usable을 false로 둡니다. v3도 같은 조건으로 거부합니다. 그러면 다음 실행에서 종가가 채워진 뒤 씁니다.

**2. 중요 · fetch_weekly_v2.py:158-164, 211, 231 (+ fm2_weekly_v3.py:193)**
대상 지수의 최근 거래일 하나가 빠진 응답이 들어오면 채점 줄이 영구히 틀리게 써집니다. 빠지는 경우는 셋입니다. ① 3일 넘게 비어 있어 stale로 버려진 경우 ② 봉 자체가 없는데 그날이 prev의 마지막 날 뒤인 경우 ③ prev 범위 안에서 5일 이하로 빠진 경우입니다.
- [돌림] e3: _SOX의 11-30(월요일, 거래일) 종가가 비었고 토요일에 받았습니다. 결과는 `stale ['2026-11-30'] history {}` 이고, 11-03 시작 20일 줄의 채점이 `due_day 2026-12-03 y -0.05808` 로 써졌습니다. 전체 계열로 셈하면 `due_day 2026-12-02 y -0.09634` 입니다. warnings는 [] 입니다.
- [돌림] e4: 11-30 봉 자체를 없앤 경우 → `history {}`, 같은 틀린 줄이 써지고 아무 표시도 없습니다. 11-24 봉을 없앤 경우 → `history {'idx/_SOX.json': {'missing': 1}}`, 같은 틀린 줄이 써지고 attention에만 남습니다.
- 고칠 방법:
  - 미국 파일끼리 최근 구간의 거래일 집합이 같아야 받아들입니다. 다른 미국 파일에는 있는 날이 한 파일에서만 비었거나 없으면 거부합니다. "영구 null"은 미국 지수 모두에 없는 날(휴장)일 때만 인정합니다.
  - pool·idx 파일은 history missing이 1이라도 있으면 거부합니다(MAX_MISSING_DAYS는 extra에만 씁니다).

**3. 가벼움 · fm_weekly_run.py:195-212**
보관 입력을 정식 이름 `inputs/weekly/<asof>/` 에 곧바로 copytree합니다. 복사가 중간에 죽으면 MANIFEST.json이 있는 반쪽 폴더가 정식 이름으로 남습니다. 다음 실행은 이 폴더를 `--prev`(kept[-1])로 고르고, 빠진 파일은 history 검사를 건너뜁니다. 온전한 사본은 `_rerun-` 이름이 되어 Judge가 반쪽 폴더를 읽을 수 있습니다. 읽기 실패로 'failed'가 될 때도 같은 폴더가 남습니다. [읽기]
- 고칠 방법: `<dest>.part` 에 복사하고 대조가 끝난 뒤 rename합니다. prev는 RUNLOG의 done 줄이 가리키는 kept_inputs에서만 고릅니다.

**4. 가벼움 · fm_weekly_run.py:97-98**
`text=True` 여도 `TimeoutExpired.stdout` 은 bytes라서 `(ex.stdout or '') + '...'` 가 TypeError를 냅니다. 그래서 단계가 시간 초과로 죽으면, 단계별 처리(예: fm3가 장부 저장 중 죽음 → person)를 거치지 않고 'failed'로 끝납니다. 그 단계의 출력도 로그에 남지 않습니다.
- [돌림] 같은 호출을 흉내 냈더니 `<class 'bytes'>` / `ERR TypeError can't concat str to bytes` 가 나왔습니다.
- 고칠 방법: 출력이 bytes이면 decode하고, 시간 초과난 fm3 단계는 'person'으로 둡니다.

**5. 가벼움 · fetch_weekly_v2.py:194-195**
지난주에 extra가 거부되어 `.rejected` 만 남았으면, 이번 주 prev에는 그 파일이 없습니다. 그래서 그 extra는 history 검사 없이 받아들여집니다. 잘린 응답이 2주 연속 오면 두 번째는 걸러지지 않습니다. [읽기]
- 고칠 방법: 그 파일이 있는 가장 최근 보관 폴더를 prev로 씁니다.

**6. 가벼움 · fm2_weekly_v3.py:233-237**
결과 JSON을 원자적으로 쓰지 않습니다. 원장을 덧붙인 뒤 결과를 쓰는 도중에 죽고 다시 돌리면, `new` 가 비어 `outp=None` 이 됩니다. 그래서 반쯤 쓴 `fm2_weekly_<asof>.json` 이 그대로 남고, 실행기 기록(_fm2_out)에도 빠집니다. [읽기]
- 고칠 방법: tmp에 쓴 뒤 os.replace하고, 다시 돌릴 때 있는 결과 파일이 JSON으로 읽히는지 확인합니다.

**7. 가벼움 · 머리글이 동작보다 많이 주장하는 곳(Q3)**
- v3 12-14행: 1번 항목 그대로입니다. MAX_AGE_HOURS와 창 검사는 '받은 때→실행' 사이만 묶고, 'asof 마감→실행' 사이는 묶지 않습니다.
- fetch v2 20-21행 "or closed only hours ago, is refused": 실제로는 받은 날의 NY 날짜와 같은 날짜의 봉만 거부합니다. 토요일 00:03 NY에 받은 금요일 봉(마감 8시간 뒤)은 통과합니다. README에 적힌 지수 종가 사후 수정(10146.3232 → 10146.3203)이 바로 이 틈입니다.
- v3 32행 "The last line printed is RESULT": exit 1(예외)일 때는 RESULT 줄이 없습니다.
- 시험 이름 "no refusal wrote anything"(시험 35)은 `full` 원장과 runs만 보고, 앞선 거부 시험들이 쓴 `led` 는 보지 않습니다.

### 설정값이 틀리는 경우 (Q3)
- **STALE_NULL_DAYS 3**
  - 거래일인데 종가가 3일 넘게 빈 미국 파일은 조용히 그 날이 빠집니다(2번, e3).
  - 3일 이하인 휴일 null은 safe_asof를 그 앞날로 물립니다. 예: 목요일 휴일에 금리 파일 null(추수감사절), 목요일 아시아 휴일 null → 토요일 실행 asof가 수요일이 됩니다(1번과 같은 성질, 시험 a9가 같은 기제).
  - 다만 보관 자료를 보면 지금 main 파일의 휴일 null은 2018년(_N225)·2020년(_FTSE) 이후 없습니다. 지금 휴일 null이 나오는 것은 extra/_VIX뿐입니다.
- **MAX_MISSING_DAYS 5 / HISTORY_TRIES 3**: pool·idx는 하루만 빠져도 숫자가 바뀌는데(A-9, 2번 e4), 5일까지 받아들입니다.
- **OPEN_HOUR_NY 8 / MAX_AGE_HOURS 6**: 그 자체로 틀린 줄을 들이는 경우는 찾지 못했습니다. 문제는 이 둘이 asof 쪽을 묶지 않는 것입니다(1번 e1, 화요일 재실행).
- **서머타임 바뀌는 주**: 시계 대조 시험과 경계 시각을 읽어 확인했고 흠은 없습니다. 겨울에 13시대 KST 실행은 거부되어 안전한 쪽입니다.
- **금요일 휴장(2026-12-25)**: 토요일 12-26에 받으면 us_last_bar 12-24(반일장) < 12-26이고, 12-25 null이 있어도 cand < 12-25이므로 asof 12-24입니다. 월요일 재실행(나이 3일, pending)도 같은 결과입니다. 흠이 없습니다. [읽기]

### Q2 요약
같은 입력 폴더라면 v3는 v2와 같은 함수(issue·score_matured·pool_scores)를 같은 인자로 부르므로 숫자가 같습니다. [읽기, 시험 34~36] 숫자가 다를 수 있는 길은 입력 쪽뿐입니다. HISTORY_TRIES 다시 받기에서 다른 응답을 고르는 경우와 2번 항목입니다. 캐시 조건(asof + inputs_digest)은 v3와 fm3가 같은 dest/pool·idx로 셈하므로 깨지지 않습니다. stage 중 죽는 경우도 INDEX/INPUTS 불일치로 다시 만들어집니다.

## 돌려 본 것
모두 사본과 캐시 사본에서 돌렸고, 네트워크 호출은 없습니다.
- e1 화요일 재실행
- e2 XLE 금요일 null (캐시 재생성 약 1.5분)
- e3 _SOX 11-30 null
- e4 _SOX 봉 삭제(11-30, 11-24)
- TimeoutExpired 흉내
- 보관 입력 5주의 null 봉 목록

## 확인하지 못한 것 (확인 필요)
- 네트워크 마운트에서 O_APPEND와 '늦게 보이는 파일'일 때 append의 바이트 비교·크기 검사가 실제로 어떻게 동작하는지. 크기 불일치는 잡히지만 이미 쓴 뒤입니다.
- 같은 asof로 fm3 run을 다시 돌릴 때(그림자에 skipped가 있으면 실행기가 매번 다시 돌림, work 폴더가 새것일 때) 발급 npz·skip_streak가 어떻게 되는지. fm3 내부는 읽지 않았습니다.
- 야후가 미국 장 전(04:00~09:30 NY)에 당일 일봉을 만드는지. 만들면 날짜 검사로 거부되므로 안전한 쪽입니다.
- 주 1회를 코드가 보장하지 않습니다. 평일 08시 전 NY와 주말에는 언제든 실행되므로, 주중 재실행 뒤 토요일 실행이 겹치면 한 주에 asof가 둘 생길 수 있습니다. README가 늦은 실행의 asof를 허용하므로 흠인지는 판단이 필요합니다.
- fm_weekly_run.py run 전체, mirror, mirror-ack는 돌리지 않았습니다(읽기만).
- 시스템 시계 자체가 틀린 경우는 다루지 않았습니다.
