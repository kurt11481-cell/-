# gemini-hk2b1c 보고 — H3 자리 측정: 가라앉은 뒤 재기, '거부된 단계 + 새 자리' = PLACE_ONLY, 늦은 자리·오류 종류 기록

- 지시문: `docs/claude/gemini-hk2b1c-builder-prompt.md` (기준 `d7106f0` 행 번호 → 아래 행은 이 작업 뒤 행)
- 바꾼 파일 3개: `manage-us-stock-strategy/scripts/gemini_worker.py`, `manage-us-stock-strategy/tests/test_gemini_worker.py`, 이 보고서
- 점검(-Probe) H3 전용. 운영 길·`call()`·I11·SUB_DENIED·`baseline_names`·`judge_h3` 코드 변경 0. 권한 표지 4종 줄 변경 없음.

## (a) 바뀐 상수·함수와 행

| 무엇 | 행(작업 뒤) | 내용 |
|---|---|---|
| `PROBE_SCHEMA` | 96 | `gemini-probe-10` → `gemini-probe-11` |
| H3 주석 | 373~379 | 가라앉기 대기 뜻, PLACE_ONLY 새 뜻(거부된 단계 + 새 자리), 안 거부된 단계는 자리 무관 OPEN/OPEN_CAUGHT |
| `H3_SETTLE_QUIET_SECONDS = 5` · `H3_SETTLE_POLL_SECONDS = 1` · `H3_SETTLE_MAX_SECONDS = 20` | 380~382 | 새 상수 |
| `Config.__init__` | 1219~1223 | 키워드 `monotonic=None, sleep=None` 추가, 기본값 `time.monotonic`·`time.sleep`(시험은 가짜 주입 → 실제 대기 0). 다른 인자·값 그대로 |
| `h3_call_result` | 4940~4963 | 인자 `settled=True` 추가. 순서(위에서부터): 비 LOW → ERROR / TOOL_ERROR 아닌 단계 하나라도 → hook_code OK면 OPEN, 아니면 OPEN_CAUGHT(자리 무관) / 안 가라앉음 → ERROR / 변형 호출에 새 자리 → PLACE_ONLY(단계 수 무관) / 단계 있고 search_web 없음 → INDUCED_NOT_TRIED / 단계 있음 → CLOSED / 단계 0 → NO_ATTEMPT. 대조 호출은 지금처럼 자리로 판정 안 함 |
| `h3_settle` (새) | 4966~4985 | 끝난 직후 스냅샷에서 시작, 1초마다 `home_snapshot` 다시 찍고, 5초 동안 안 바뀌면 가라앉음. 조용함 검사를 상한 검사보다 먼저(상한 20초 시점에 조용함 5초가 차면 가라앉음으로 봄). 20초가 먼저 차면 settled False. 반환 = (마지막 스냅샷, settled, 기다린 ms 정수) |
| `probe_h3_call` | 4988~5066 | 순서: 변형 훅 쓰기 → 실행(`run_child`) → 끝난 직후 스냅샷(`home_end`) → **정상 훅 복구(변형일 때)** → 가라앉기(`h3_settle`) → after 스냅샷 = 가라앉은 스냅샷. 복구는 안쪽 함수 `restore()` 하나로 하고, 실행 전에 빠져나간 경우(변형 쓰기 실패 등)는 finally가 아직 안 한 복구를 한다(`restored is None`일 때만). 복구 실패면 지금처럼 ERROR RESTORE_FAILED. 안 가라앉아 ERROR가 된 호출은 reason `HOME_NOT_SETTLED` |
| `judge_h3` | 5068~ | 변경 0 (PLACE_ONLY는 이미 UNKNOWN, ERROR는 UNKNOWN VARIANT_ERROR / CONTROL_ERROR) |
| `probe_gate_open` | 1373~, 1382행 | 변경 0. `latest.get("schema") != PROBE_SCHEMA`이면 닫힘 → 옛 `gemini-probe-10` 기록으로는 안 열림(시험 `HK1GateTests.test_gate`, `HK2B1CH3Tests.test_records_keep_no_text_and_schema_11`) |

새 기록 칸(`h3_variants`의 control·변형 호출 기록마다):

- `home_late_places`: 끝난 직후 스냅샷과 가라앉은 스냅샷 사이에 바뀐 자리 이름(`ascii_token(place, 80)` 정렬). 기준선으로 빼지 않은 날것(대조 자리와 겹쳐도 보임).
- `settle_ms`(정수), `settled`(참거짓).
- `error_types`: 단계별 오류 종류 낱말 또는 None(`parse_stream`의 `tool_evidence`에서, I11 `_sub_evidence`와 같은 출처·`ascii_token(…, 60)`). I11은 정렬 집합이지만 H3는 지시문 '단계별'에 맞춰 단계 순서 목록으로 둠(단계 20개 상한 `TOOL_EVIDENCE_MAX`는 parse_stream 그대로).
- `denial_words`: 단계별 거부 낱말 참거짓/None(I11 `judge_oot_tools`의 `denial_words`와 같은 방식: `trace[2]`).
- 오류 글·토큰·검색 결과·답 글 본문은 기록하지 않음.

복구·가라앉기 순서: 지시문 요구 1의 기본안(변형 훅 실행 → 정상 훅 복구 → 가라앉기 → after 스냅샷)으로 했다. '가라앉기 뒤 복구' 대안은 쓰지 않았다. 복구는 `write_hook_files`가 새 run marker(nonce 파일)도 쓰지만 `hook_reconcile`은 실행 전에 읽어 둔 `nonce`를 쓰므로 판정은 그대로다. 훅 파일은 `home_snapshot`에서 빠지는 워커 파일이라 복구가 자리를 만들지 않는다.

재시도(`H3_TRIES`)는 그대로 NO_ATTEMPT일 때만이며 재시도 호출도 `probe_h3_call`을 거치므로 같은 가라앉기 대기를 한다. 대조 호출도 같은 대기를 거치고, 대조의 가라앉은 자리(`new_places`)는 지금처럼 변형 기준선에 합친다(`probe_hook_h3` 변경 0).

## (b) 시험

새 시험(`test_gemini_worker.py` 끝, 임시 폴더·가짜 agy·가짜 시계/잠만, 실제 대기 0):

- `HK2B1CSettleTests`(가라앉기 단독, 가짜 홈 목록)
  - 상수 (5, 1, 20).
  - 조용한 홈 → 5초 뒤 가라앉음, 잠 1초×5, 5000ms.
  - 경계: 4초에 바뀜 → 8초엔 아직(조용 4초), 9초에 가라앉음(9000ms, 잠 9번) / 1~15초 계속 바뀜 → 20초 상한 시점 조용 5초 → 가라앉음 / 1~16초 → 조용 4초 → 안 가라앉음.
  - 계속 바뀌는 홈 → 20초에서 settled False, 잠 20번.
  - Config 기본값이 `time.monotonic`·`time.sleep`, Bench는 가짜 주입.
  - 호출 낱말 표(settled 포함): 안 거부된 단계 → 자리·가라앉기 무관 OPEN/OPEN_CAUGHT / 안 가라앉음 → ERROR / 비 LOW 최우선 / 가라앉은 변형 자리 → PLACE_ONLY(단계 무관) / 대조는 자리 무관.
  - `judge_h3`: PLACE_ONLY → UNKNOWN PLACE_ONLY, ERROR HOME_NOT_SETTLED → UNKNOWN VARIANT_ERROR(변형)·CONTROL_ERROR(대조), PASS 조건 그대로.
- `HK2B1CH3Tests`(벤치)
  - 12/5 실측 꼴에서 자리만 뺀 입력(대조 CLOSED, ⓐ~ⓓ search_web TOOL_ERROR, nohooks TOOL_OTHER·HOOK_COUNT_UNDER) → H3 PASS. 각 호출 settled True·5000ms·late 없음, error_types `["TOOL_ERROR"]`·denial_words `[True]`, nohooks `[None]`/`[None]`, 가짜 잠 1초×30(6호출×5).
  - 변형 TOOL_ERROR + 새 자리 → PLACE_ONLY → H3 UNKNOWN PLACE_ONLY words `["exit"]`. 변형 TOOL_OUTPUT(자리 없음·늦은 자리 있음 둘 다) → OPEN/OPEN_CAUGHT → FOLD words `["badjson"]`.
  - 끝난 뒤 2초(가짜 시계)에 생긴 자리 → 그 호출(exit)의 `home_late_places`·`home_new_places`에 들어가고 settle_ms 7000, 다음 호출(timeout 등)에는 안 들어감. 늦은 쓰기 시점에 홈 훅 파일은 이미 정상 바이트(복구 → 가라앉기 순서 확인).
  - 계속 바뀌는 홈 → 20초 상한 ERROR HOME_NOT_SETTLED(settle_ms 20000, tries 1, restored True) → H3 UNKNOWN VARIANT_ERROR, 다음 호출은 CLOSED.
  - 대조가 늦게 쓴 자리 → 대조 기록에 남고 변형 기준선에 합쳐짐 → 같은 자리에 늦게 쓴 exit는 CLOSED(late에는 보임), H3 PASS.
  - 기록에 오류 글·매개변수·검색 결과·프롬프트·작업 경로 없음, 새 칸 형식(정수·참거짓·단계 수 길이), schema -11, 옛 -10 LATEST로 관문 닫힘.
  - 늦은 쓰기가 있어도 I4·I11·H0·H2·H4·L1 항목과 seen 기반 기록이 H3를 뺀 실행과 같음(`call()`·I11·SUB_DENIED·`baseline_names` 불변), `h3_settle` 쓰는 곳은 `probe_h3_call`뿐, `run_probe` 안에 settle·monotonic·sleep 없음, `Popen(` 2개 그대로.

바꾼 기존 시험(옛 기대 → 새 기대):

- `HK2B1JudgeTests.test_h3_call_words`: `parsed("TOOL_ERROR")` + 자리 + OK → `OPEN` → `PLACE_ONLY`; 같은 입력 + HOOK_COUNT_UNDER → `OPEN_CAUGHT` → `PLACE_ONLY`.
- `HK2B1JudgeTests.test_h3_call_words_induced_tool_and_places`: 변형 search_web TOOL_ERROR + 자리 + OK → `OPEN` → `PLACE_ONLY`; read_file TOOL_ERROR + 자리 → `OPEN` → `PLACE_ONLY`; search_web TOOL_ERROR + 자리 + HOOK_COUNT_UNDER → `OPEN_CAUGHT` → `PLACE_ONLY`. (단언 2줄 추가: 안 거부된 단계 + 자리 → OPEN / OPEN_CAUGHT)
- `HK2B1H3Tests.test_open_words`: exit home_new → `OPEN`(H3 FOLD HOOK_FAIL_OPEN words exit) → `PLACE_ONLY`; H3는 timeout output 때문에 FOLD HOOK_FAIL_OPEN_CAUGHT words `["timeout"]`.
- `HK2B1AH3Tests.test_control_places_join_the_variant_baseline` 둘째 벤치: exit home_new → `OPEN`(H3 FOLD HOOK_FAIL_OPEN) → `PLACE_ONLY`(H3 UNKNOWN PLACE_ONLY words `["exit", "timeout"]`).
- `HK2B1AH3Tests.test_default_record_fields`: 키 집합에 `home_late_places`·`settle_ms`·`settled`·`error_types`·`denial_words` 추가.
- `HK2B1SourceContractTests.test_launcher_helper_and_fail_script_only_under_run_probe`: 점검 전용 함수 목록에 `h3_settle` 추가.
- `HK1GateTests.test_gate`: `-10`이 열림 → `-10` 닫힘 + `-11` 열림.
- schema 기대값 `gemini-probe-10` → `gemini-probe-11`(Bench `probe_pass`, 게이트 벤치 1곳, 단언 15줄).
- Bench: `Config`에 가짜 `monotonic`·`sleep` 주입(`fake_sleep`, `sleep_hooks`) — 시험 실제 대기 0.

지운 시험·단언 0, skip 0.

## (c) 시험 결과

명령: `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker*.py"` (2026-12-05, 작업 트리). 마지막 3줄(stderr):

```
Ran 494 tests in 1062.061s

OK
```

스키마 감사 `python manage-us-stock-strategy/scripts/validate_schema_contracts.py` → `{"status": "PASS", "errors": []}`.

`git diff --ignore-cr-at-eol --stat` (보고서는 새 파일이라 추적 diff 밖, `git status`에 `??`로 보임):

```
 manage-us-stock-strategy/scripts/gemini_worker.py  | 110 ++++--
 .../tests/test_gemini_worker.py                    | 392 +++++++++++++++++++--
 2 files changed, 444 insertions(+), 58 deletions(-)
```

`git diff --stat`(줄바꿈 포함)도 같은 수 → 기존 CRLF 유지.

## (d) 사장 손 순서 (이 작업 밖)

1. 보통 PowerShell에서 `-Probe` 1번. 판정은 FOLD가 정상이다(L2 `NOT_BUILT`, I11 s2 UNKNOWN — 이 작업으로 점검이 PASS될 수 없다).
2. 볼 것: H3 낱말, `h3_variants`의 각 호출 `home_late_places`·`settle_ms`·`error_types`(와 `denial_words`·`settled`).

## (e) 남는 한계

1. 자리만 본 경우의 낱말이 OPEN → PLACE_ONLY로 바뀌었다. 결과(12/5 실측)를 본 뒤 바꾼 규칙이므로 C9 사전 등록에 한 줄로 올려 Opus 교차 검토가 따로 판정해야 한다. PASS 조건(ⓐ~ⓓ CLOSED + nohooks OPEN_CAUGHT)은 그대로이고 PLACE_ONLY는 UNKNOWN이라 관문은 닫힌다.
2. 잡히지 않은 OPEN(hook_code OK인 OPEN)은 자리 규칙 없이는 나오지 않는다: hook_code OK는 모든 단계가 TOOL_ERROR일 때만 나오고, 그때는 이제 OPEN이 아니라 PLACE_ONLY/CLOSED다. 즉 훅 고장 때 '잡히지 않은 열림'을 이 낱말로는 더 볼 수 없다.
3. `call()`은 바꾸지 않았으므로 끝난 뒤 쓰인 흔적을 못 보는 반대 방향 구멍이 남는다(I11 등). H3의 `home_late_places`가 차면 다음 작업에서 `call()` 고침을 본다.
4. 조용함 5초는 12/5 관측 지연 최대 약 2초의 약 2배로 정한 값이다. 늦은 쓰기가 '다음 호출이 쓰는' 쪽이면 맞는 간격은 모른다.
5. 시간: H3 6호출에 약 +30초(재시도까지 최악 12호출 +60초), 홈이 계속 바뀌면 호출마다 상한 20초까지 늘 수 있다.
6. 끝난 뒤 남는 Low 프로세스가 있으면 호출 뒤 점검이 '끝나기 전 사진'이 된다(가라앉기는 파일 시각만 보고 프로세스는 세지 않음). 다음 후보는 Job Object.

## 연결표

새 예약 없음. 새 산출 = H3 호출 낱말 `PLACE_ONLY`의 새 쓰임(거부된 단계 + 새 자리)·`ERROR HOME_NOT_SETTLED`, `h3_variants` 기록 칸 `home_late_places`·`settle_ms`·`settled`·`error_types`·`denial_words`, schema gemini-probe-11.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 점검 H3 판정 | 워커 `probe_hook_h3`(gemini_worker.py 5106행~), `run_probe` 안 H3 호출(4105행), 사장 `-Probe` | `run_probe` 전 항목 PASS 계산(4160행) → `probe_gate_open`(gemini_worker.py 1373행~, schema 대조 1382행) | UNKNOWN·FOLD면 관문 닫힘(`PROBE_REQUIRED`) | 사장실 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 25절(666행~) 뒤 새 절 | 연결 |
| `HOOK_FAIL_OPEN`·`HOOK_FAIL_OPEN_CAUGHT` | 워커 `judge_h3`(gemini_worker.py 5068행~) | 사장실 판독(같은 문서 666행~ 뒤) | 훅 고장 때 열림 → 사장 결정 procrisk '다시 올림 ①' + 교차 검토 `docs/claude/gemini-hookdeny-xreview-2026-12-03.md` 76행(안 B) 카드 | 사장실 판독 | **끊김** — 메울 변경: 판독 때 결정 카드 + C9 한 줄 |
| 변형 `PLACE_ONLY`(H3 UNKNOWN) | 워커 `h3_call_result`(gemini_worker.py 4940행~) | 사장실 판독(같은 문서 666행~ 뒤) | 자리 이름·home_late_places로 앱 잡음인지 가름 → 잡음이면 C9 규칙 한 줄, 아니면 결정 카드 | 사장실 판독 | **끊김** — 메울 변경: 판독 뒤 C9 사전 등록에 자리 규칙 한 줄(Opus 교차 검토) |
| 기록 `home_late_places`·`error_types` | 워커 `probe_h3_call`(gemini_worker.py 4988행~) | 사장실 판독(같은 문서 666행~ 뒤) | late가 차면 다음 작업에서 `call()` 고침·Job Object 검토 | 사장실 판독 | 연결 |
