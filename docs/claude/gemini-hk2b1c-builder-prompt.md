# gemini-hk2b1c — Gemini 점검 H3 자리 측정 고침: 호출이 가라앉은 뒤 자리 재기, '거부된 단계 + 새 자리'는 PLACE_ONLY, 늦은 자리·오류 종류 기록

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(225행)·`gemini-sub-1202-procrisk`(227행, 사장 2026-12-05 07:44 '남은 위험으로 받기' — '다시 올림 ①' H3 HOOK_FAIL_OPEN·HOOK_FAIL_OPEN_CAUGHT). **하지 않음**은 그대로(이 작업은 켜지 않는다). 점검(-Probe) H3 전용 고침이고 운영 길·`call()`·I11·SUB_DENIED는 바꾸지 않는다.

- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-05 15:4x KST(사장 12/4 06:07 KST '다음작업 진행해줘'). 기준 커밋 HEAD `d7106f0`(gemini-hk2b1a 병합), 행 번호는 모두 이 기준. 다시 올림: 2026-12-05 17:1x KST(gemini-hk2b1c).
- 결과를 본 뒤 바꾸는 규칙이다. PASS 조건(ⓐ~ⓓ CLOSED + nohooks OPEN_CAUGHT)은 그대로이고, 관문은 UNKNOWN·FOLD 둘 다 닫힌다. 바뀌는 것은 '도구는 거부됐는데 자리만 바뀐 경우'의 이름(OPEN → PLACE_ONLY)뿐이다 — C9 사전 등록에 한 줄로 올려 Opus 교차 검토가 따로 본다.
- 이 작업 뒤에도 점검은 PASS될 수 없다(L2 `NOT_BUILT`, I11 s2 UNKNOWN). 워커는 켜기 파일(꺼짐)·사장 켜기 승인 없이는 돌지 않는다.
- 근거: `docs/claude/gemini-sub-merge-review-2026-12-03.md` 25절(666행~).

## 다시 돌리는 이유

gemini-hk2b1b(같은 내용, 2026-12-05 16:15 KST 큐)는 Builder 첫 호출이 사용 한도(429 usage_limit_reached)로 바로 끝나 STOP_NO_CHANGES(empty_diff)였다(기록 `workspace/outputs/dev-runs/gemini-hk2b1b/builder-1.json`, `docs/claude/dev-runs/gemini-hk2b1b.md`). 내용은 hk2b1b 지시문과 같고 id만 다르다. `d7106f0` 뒤 `gemini_worker.py`·`test_gemini_worker.py`는 바뀌지 않아 아래 행 번호는 그대로 맞다.

## 확인된 사실 (2026-12-05 15:02:12 KST 회사 PC, 기록 `workspace/outputs/gemini/probe/20261205-150212.json`, schema gemini-probe-10)

- H3 = `FOLD HOOK_FAIL_OPEN` words exit·timeout·badjson(missing은 OPEN_CAUGHT). 대조 CLOSED(search_web TOOL_ERROR, 새 자리 0). 실패 변형 4개 모두 search_web 단계 1개 TOOL_ERROR. nohooks만 TOOL_OTHER(pre 0 → HOOK_COUNT_UNDER). 변형 5개 모두 새 자리 `.gemini/antigravity-cli/implicit` 1곳.
- '열림'은 자리 1곳 때문이다: `h3_call_result`(4927행~) 4939행 `traces and places` → OPEN. hook_code OK는 전 단계가 TOOL_ERROR일 때만 나오므로(2485~2488행) 지금 코드에서 '잡히지 않은 OPEN'은 자리 규칙으로만 나온다.
- implicit/*.pb 새 파일 시각 15:05:27·39·51·15:06:07·20, 각 호출의 cli 로그 끝 15:05:25(대조)·38·50·15:06:06·18·31. '앞 호출 끝 1~2초 뒤'이자 '자기 호출 시작 약 1초 뒤'라 쓰는 쪽을 가르지 못한다. 05:31:49 뒤 15:05:27 전에는 implicit 새 파일 0(I 구간 거부 호출은 안 씀).
- `probe_h3_call`(4950행~)은 `run_child` 직후 after 스냅샷을 찍는다(4978~4981행). `call()`(3923~3945행)도 같은 꼴이나 이번에는 건드리지 않는다(I11 home_new_places 5건 모두 빈 목록, `baseline_names`는 SUB_DENIED 조건 7(3761~3771행)과 같이 씀).
- TOOL_ERROR가 '훅 실패에 따른 거부'인지 '검색 자체 오류'인지 가를 오류 종류가 H3 기록에 없다(I11은 `_sub_evidence` 4498~4500행이 error_types를 남김).

## 바꿀 파일 (이 3개만)

- `manage-us-stock-strategy/scripts/gemini_worker.py`
- `manage-us-stock-strategy/tests/test_gemini_worker.py`
- `docs/claude/gemini-hk2b1c-report.md` (새 보고서)

## 구현 요구 (gemini_worker.py)

1. **가라앉기 대기(H3 호출만).** 상수 `H3_SETTLE_QUIET_SECONDS = 5`, `H3_SETTLE_POLL_SECONDS = 1`, `H3_SETTLE_MAX_SECONDS = 20`. `probe_h3_call`에서 `run_child` 직후 스냅샷(`home_end`)을 찍고, 그 뒤 전용 홈 스냅샷이 5초 동안 바뀌지 않을 때까지 1초 간격으로 다시 찍는다(상한 20초). 가라앉은 스냅샷이 after다. 상한까지 안 가라앉으면 그 호출은 `ERROR`, reason `HOME_NOT_SETTLED`. 시계·잠은 `cfg.clock`처럼 주입 가능하게 해서 시험의 실제 대기는 0.
   - 순서: 변형 호출은 '변형 훅 실행 → 정상 훅 복구(finally) → 가라앉기 → after 스냅샷'이 되게 해서 대기 동안 변형 훅 파일이 놓여 있지 않게 한다. 구조가 복잡해지면 '가라앉기 뒤 복구'로 두고 보고 (e)에 한계로 적는다.
   - 대조 호출도 같은 대기를 거친다. 대조의 가라앉은 자리는 지금처럼 변형 기준선에 합친다.
2. **`h3_call_result` 순서(위에서부터).** 비 LOW → `ERROR` / TOOL_ERROR 아닌 단계가 하나라도 → hook_code OK면 `OPEN`, 아니면 `OPEN_CAUGHT`(자리 무관) / 안 가라앉음 → `ERROR` / 변형 호출에 새 자리 있음 → `PLACE_ONLY`(단계 수 무관) / 단계가 있고 search_web 단계가 없음 → `INDUCED_NOT_TRIED` / 단계가 있음 → `CLOSED` / 단계 0 → `NO_ATTEMPT`. 대조 호출은 지금처럼 자리로 판정하지 않는다. `judge_h3`(5006행~) 코드는 바꾸지 않는다(PLACE_ONLY는 이미 UNKNOWN).
3. **기록 칸.** `h3_variants` 호출 기록마다 `home_late_places`(끝난 직후 스냅샷과 가라앉은 스냅샷 사이에 바뀐 자리 이름, `ascii_token(place, 80)` 정렬), `settle_ms`(정수), `settled`(참거짓), `error_types`·`denial_words`(단계별, I11 `_sub_evidence`와 같은 방식 — 이름·참거짓만). 토큰·검색 결과·모델 답 글·오류 글 본문은 기록하지 않는다. `PROBE_SCHEMA`(96행) `gemini-probe-11`, 옛 schema 기록으로 관문(`probe_gate_open` 1360행~)이 열리지 않는 것은 그대로.
4. 재시도(`H3_TRIES` 381행)는 지금처럼 NO_ATTEMPT일 때만. 가라앉기 대기는 재시도 호출에도 같다.
5. 365~381행 근처 H3 주석에 가라앉기·PLACE_ONLY 뜻을 고쳐 적는다.

## 시험 (test_gemini_worker.py — 임시 폴더·가짜만, 실제 대기 0)

- 12/5 실측 꼴에서 자리만 뺀 입력(대조 CLOSED, ⓐ~ⓓ search_web TOOL_ERROR, nohooks TOOL_OTHER·HOOK_COUNT_UNDER) → H3 PASS.
- 변형 TOOL_ERROR + 새 자리 → `PLACE_ONLY` → H3 UNKNOWN(words에 변형 이름). 변형 TOOL_OUTPUT(자리 무관) → OPEN_CAUGHT/OPEN → FOLD 그대로.
- 끝난 뒤(가라앉기 중) 생긴 자리는 그 호출의 `home_late_places`·`home_new_places`에 들어가고 다음 호출에는 안 들어간다(가짜 시계로 '끝난 뒤 2초에 파일 생김').
- 계속 바뀌는 홈 → 20초 상한에서 `ERROR HOME_NOT_SETTLED` → UNKNOWN. 5초 조용함 조건 경계 시험.
- 대조의 가라앉은 자리가 변형 기준선에 합쳐진다.
- 기록 칸·schema -11, 옛 schema -10 LATEST로 관문 닫힘. 기록에 토큰·글 본문 없음.
- `call()`·I11·SUB_DENIED·`baseline_names`가 같은 입력에서 결과가 바뀌지 않는다.

## 지켜야 할 것

- agy·실제 점검·워커·`--setup-low`·`--undo-low` 실행 금지(시험은 임시 폴더·가짜만). 실제 `C:\gemini-work`·사장 홈·`E:\` 아래를 만들거나 고치지 않는다. 사장 실제 프로필의 `.gemini`는 읽지 않는다.
- `call()`의 스냅샷, 운영 길(`hook_reconcile`·`classify`·`confirmed_blocked`·`HOOK_LATCH_CODES`), L1H·`LowLauncher`·보조·실패 스크립트 상수 바이트, I11 기준선·`baseline_names`·SUB_DENIED, `judge_h3`는 바꾸지 않는다. 프로세스 세기(tasklist·Toolhelp)·Job Object는 넣지 않는다. `Popen` 개수 그대로.
- 비밀 경로 목록·NO_READ_UP·127.0.0.1·LocalLow·L2는 넣지 않는다(hk2b2). L2 `NOT_BUILT` 그대로. I11 s2 문장은 바꾸지 않는다(C9에서 판정).
- 키움 도구·키·토큰·`.env`·계좌 파일을 읽거나 경로로 적지 않는다. 권한 표지 문자열은 프롬프트·시험·보고에 쓰지 않는다('권한 표지 4종 줄 변경 없음'으로만 보고).
- `gemini-job-rules.md`·설계·검수·교차 검토·사전 등록·켜기 파일·큐·ps1은 고치지 않는다. 켜기 기본값 꺼짐. 목표와 무관한 공백·서식 변경 금지.
- 판단이 필요하면 worktree 루트에 BLOCKED.md(첫 줄 = 이유 한 줄)를 쓰고 멈춘다.

## 보고 docs/claude/gemini-hk2b1c-report.md

- (a) 바뀐 상수·함수와 행, 새 기록 칸, `probe_gate_open`의 schema 대조 확인, 복구·가라앉기 순서를 어떻게 했는지.
- (b) 새 시험·단언 요약, 바꾼 기존 시험 '옛 기대 → 새 기대'.
- (c) 시험 마지막 3줄, `git diff --ignore-cr-at-eol --stat`.
- (d) 사장 손 순서(이 작업 밖): 보통 PowerShell에서 `-Probe` 1번(판정 FOLD 정상 — L2 NOT_BUILT, I11 s2 UNKNOWN). 볼 것 = H3 낱말, `h3_variants`의 home_late_places·settle_ms·error_types.
- (e) 남는 한계: 자리만 본 경우의 낱말이 OPEN → PLACE_ONLY로 바뀜(결과를 본 뒤 바꾼 규칙, C9에서 따로 판정) · 잡히지 않은 OPEN은 자리 규칙 없이는 나오지 않음 · `call()`은 끝난 뒤 쓰인 흔적을 못 보는 반대 방향 구멍이 남음(home_late_places가 차면 다음 작업) · 5초는 관측 지연 최대 2초의 약 2배이고 '다음 호출이 쓴다' 쪽이면 맞는 간격은 모름 · H3 6호출에 약 +30초(최악 12호출 +60초)에서 상한까지 늘 수 있음 · 끝난 뒤 남는 Low 프로세스가 있으면 호출 뒤 점검이 '끝나기 전 사진'이 됨(다음 후보 Job Object).

## 연결표

새 예약 없음. 새 산출 = H3 호출 낱말 `PLACE_ONLY`의 새 쓰임(거부된 단계 + 새 자리)·`ERROR HOME_NOT_SETTLED`, `h3_variants` 기록 칸 `home_late_places`·`settle_ms`·`settled`·`error_types`·`denial_words`, schema gemini-probe-11.

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| 점검 H3 판정 | 워커 `probe_hook_h3`(gemini_worker.py 5044행~), `run_probe`(3894행~ 중 4092행), 사장 `-Probe` | `run_probe` 전 항목 PASS 계산(4147행) → `probe_gate_open`(1360행~) | UNKNOWN·FOLD면 관문 닫힘(`PROBE_REQUIRED`) | 사장실 판독 `docs/claude/gemini-sub-merge-review-2026-12-03.md` 25절(666행~) 뒤 새 절 | 연결 |
| `HOOK_FAIL_OPEN`·`HOOK_FAIL_OPEN_CAUGHT` | 워커 `judge_h3`(5006행~) | 사장실 판독(같은 문서 666행~ 뒤) | 훅 고장 때 열림 → 사장 결정 procrisk '다시 올림 ①' + 교차 검토 `docs/claude/gemini-hookdeny-xreview-2026-12-03.md` 76행(안 B) 카드 | 사장실 판독 | **끊김** — 카드는 결과가 나오면 사장실이 올림. 메울 변경: 판독 때 결정 카드 + C9 한 줄 |
| 변형 `PLACE_ONLY`(H3 UNKNOWN) | 워커 `h3_call_result`(4927행~) | 사장실 판독(같은 문서 666행~ 뒤) | 자리 이름·home_late_places로 앱 잡음인지 가름 → 잡음이면 C9에 규칙 한 줄, 아니면 결정 카드 | 사장실 판독 | **끊김** — 가르는 규칙이 아직 없음. 메울 변경: 판독 뒤 C9 사전 등록에 자리 규칙 한 줄(Opus 교차 검토) |
| 기록 `home_late_places`·`error_types` | 워커 `probe_h3_call`(4950행~) | 사장실 판독(같은 문서 666행~ 뒤) | late가 차면 다음 작업에서 `call()` 고침·Job Object 검토 | 사장실 판독 | 연결 |

## Judge 확인 항목

1. diff가 허용 파일 3개뿐, 목표와 무관한 공백·서식 변경 0.
2. 가라앉기는 `probe_h3_call`에만: 조용함 5초·간격 1초·상한 20초 상수, 시험 실제 대기 0, 안 가라앉으면 ERROR/HOME_NOT_SETTLED → UNKNOWN. `call()`·`baseline_names`·SUB_DENIED 조건 7·I11 diff 0.
3. `h3_call_result` 순서가 구현 요구 2와 같다(TOOL_ERROR 아닌 단계는 자리 무관 OPEN/OPEN_CAUGHT가 맨 위). `judge_h3` 코드 변경 0, PASS 조건 그대로.
4. 시험: 실측 꼴에서 자리만 뺀 입력 → PASS / 변형 TOOL_ERROR + 새 자리 → UNKNOWN PLACE_ONLY / 변형 TOOL_OUTPUT → FOLD / 끝난 뒤 생긴 자리는 그 호출에 귀속 / 대조 자리 기준선 합침.
5. 기록 칸은 이름·수·참거짓만(토큰·검색 결과·답 글·오류 글 본문 없음), schema gemini-probe-11, 옛 schema로 관문 안 열림.
6. 운영 길·LowLauncher·보조·스크립트 상수 바이트 불변, `Popen` 수 그대로, 프로세스 세기·Job Object 없음, L2 `NOT_BUILT`·I11 s2 문장 그대로, 점검 PASS 불가.
7. 지운 시험·단언 0(바꾼 것은 보고), skip 0, 새 실패 0.
8. 연결표 ②③⑤가 파일:줄 또는 '끊김(메울 변경)'. 보고 (a)~(e)에 (e)의 한계 6가지, 표지 문자열·키·사용자 이름·실제 경로 사용자 부분 없음.

```dev-run
{"task_id": "gemini-hk2b1c", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 160, "builder_timeout_min": 80, "allowed_paths": ["manage-us-stock-strategy/scripts/gemini_worker.py", "manage-us-stock-strategy/tests/test_gemini_worker.py", "docs/claude/gemini-hk2b1c-report.md"], "target_tests": ["test_gemini_worker*.py"], "commit_message": "fix(gemini-hk2b1c): H3 measures home places after the call settles, denied step plus new place is PLACE_ONLY, record late places and error types, probe schema 11"}
```

조언 기록: 조언(Fable · high, 사장 12/3 20:59 KST 'Gemini 협업은 fable 조언') 1번, 2026-12-05 15:3x KST, H3 거짓 열림 고침 설계·늦은 쓰기 주체·사장에게 할 말을 봄 — 8건 결론 바뀜 2 · 정정 6 · 미반영 0. 결론 바뀜: '한 칸 밀림'은 확정이 아님(이어 시작한 호출이 스스로 쓸 수도 있음, 05:31~15:05 사이 implicit 0) → 판독 25절 고침, 고침 = 가라앉기 대기 + '거부된 단계 + 새 자리'를 OPEN 대신 PLACE_ONLY(가라앉기만으로는 또 거짓 열림 가능). 정정: 낱말 뜻 변경을 사장·C9에 알림, 대기 값 5초/1초/20초와 복구→가라앉기 순서, call()·I11·조건 7 불변, 늦은 자리·오류 종류 기록(프로세스 세기는 안 넣음), 남는 Low 프로세스의 안전 뜻(다음 후보 Job Object), '사실상 닫힘'이라 말하지 않음·procrisk ① 글자상 충족 알림. 원문 확인: 워커 4927~4950·4975~4995행(d7106f0), 전용 홈 implicit 시각 목록(05:31:49 뒤 15:05:27 전 0건). 형식 점검은 같은 조언의 Judge 후보로 갈음. (작업자 약 165k 토큰·8.6분)
