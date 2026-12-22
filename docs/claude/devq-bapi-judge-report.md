# devq-bapi 독립 Judge 보고 (읽기 전용)

- 날짜: 2026-12-22 KST. Judge 세션은 Builder와 다른 회사PC Remote Control 세션(읽기 전용, 파일 수정·커밋 없음). 이 파일은 사장실 스레드가 Judge 답을 그대로 옮겨 적은 것이다.
- 지시문: docs/claude/devq-bapi-judge-prompt.md sha256 3670657992290eebe811e9313929e1c2d768556457c4884ab5d19dd250e553c6 (일치 확인).
- 대상: 기준 30484972156739b114a6a3f68be95ee7c8d4b74e → 브랜치 worktree-devq-bapi 776b241a5ccf29e602ce2a98c2ea55e2b1b98c81 (커밋 7d972dc, 776b241). Builder worktree E:\사업\##금동한\코덱스저장소\.claude\worktrees\devq-bapi.
- 착수 승인: 카드 cmsg_0137MRzn9nuDvvQmVxm6WeX97GnR4KXJqcCAykFrrXHW3k 선택지 A 2026-12-22 02:05:44 KST (devq-bapi-proposal-2026-12-22.md 8절). 776b241 커밋은 사장이 회사PC PowerShell에서 직접 입력(2026-12-22 07:29 KST).
- 시험은 Builder worktree(776b241, 깨끗한 상태)에서 지시문의 세 줄로만 돌렸고, 돌린 뒤 git status도 비어 있다. 본 checkout은 바꾸지 않았다.

| 항목 | 판정 | 근거 |
|---|---|---|
| 1 허용 파일 9개·줄바꿈·ASCII | PASS | git diff --name-only 결과 9개뿐. 기존 파일은 기준·끝 모두 LF만(dev-run.ps1·devpipe.py·sdk_agent.py·README·시험). 새 ps1도 저장소 LF라 기존 ps1과 같음. dev-run.ps1·devq-api-probe.ps1·sdk_agent.py는 ASCII, BOM 없음 |
| 2 빌더 켜기 파일 false·HEAD만·Judge 파일 그대로 | PASS | builder-route.json = {"builder_enabled": false, "approved_ref": "", "approved_kst": ""}. devpipe.py:1483 read_builder_route_config는 git show HEAD:만 읽고 키 집합·bool·정규식이 틀리면 config_invalid 또는 builder_disabled. read_route_config·API_ROUTE_KEYS·devq-api-route.json diff 없음 |
| 3 상한 90·31일·fail closed·옛 줄 | PASS | devpipe.py:124~126 상수. spend_slots(1537)는 (id, attempt, role) 짝, actual 우선 없으면 reserve, 슬롯 시각 = reserve. window_spend(1555)는 now−31일 이후만. 장부 예외 → cap. role 없는 옛 줄은 judge |
| 4 날짜 닫힘·옛 달 표시 | PASS | api_common_gate(1562) closed_today 다음 closed_month. write_closed_today(1749) KST YYYY-MM-DD. route-fallback·builder-after 모두 이 함수 |
| 5 builder api 조건·실패 시 구독 명령 그대로 | PASS | pick_route(1582): 켜기 파일 → 공통 문 → 바닥 3 → 12+8+3 미만 builder_reserve → api 12.00. Start-Builder는 경로·reserve 실패 시 Start-BuilderSubscription. 구독 명령 줄은 함수 이름과 worktreeArgument 두 줄만 바뀜 |
| 6 키 처리 | PASS | dev-run.ps1:29·probe.ps1 시작부에서 세 이름 지움. 키는 $keyEnv → 그 ProcessStartInfo 하나에만, 바로 Clear. $env:INVESTV2·set 줄 없음. cli_env 하나(sdk_agent.py:213)에 키 3개, probe만 +DEVQ_KEY_PROBE. settings env 있으면 SDK 안 부름(274). Judge env 그대로 |
| 7 SDK builder 옵션 = 구독 명령 | PASS | agent_options(222): acceptEdits·permission-prompts none·도구 7개·strict MCP·project·모델/노력/턴·worktree는 인자 있을 때만. 허용·금지 목록을 dev-run.ps1과 글자까지 대조하는 시험(test_dev_pipeline_api_route.py:1584~1585). 다른 곳(preset·예산·env·stderr)은 보고서 (d)에 이유, 권한을 넓히지 않음 |
| 8 builder-after 분기 | PASS | builder_after_decision(1803)·cmd_builder_after(2406): 키 hits>0 또는 envelope 없음 → stop_key / 1회차 worktree 없음 → stop_worktree / 거절은 턴과 상관없이 날짜 닫힘 / 오류·턴≤1·깨끗 → fallback / 예산 상한·턴≤1 변경 있음·일하던 중 거절 → continue(max(10,…)) / 그 밖 ok. fallback_decision diff 없음. 같은 attempt를 API로 다시 띄우는 길 없음 |
| 9 키 값 찾기·장부 짝 | PASS | scan_for_key(360)·tree_targets(334): envelope·stderr·도구 결과, diff +줄, ls-files -o(--exclude-standard 없음) 각 1MB. 개수만 기록. 정규식은 key_pattern_hits에만. 시험 1687·1709·1727행. probe 줄(devq-api-probe, 0)이 ID_RE·장부 검사 통과 |
| 10 probe | PASS | probe_options는 같은 agent_options(sonnet·low·Bash/PowerShell·허용 2개·6턴·$1·devq-probe-시각). tool_result_state 줄 단위 판정. 판정은 도구 결과로만. probe.ps1에 켜기 파일 글자 없음 |
| 11 run 폴더 기록·builder_routes | PASS | RECORD_ORDER(devpipe.py:101) 그대로. 이어 돌기 출력 builder-N.json, API 출력 builder-N.api.json. continue-N.md는 run 폴더와 worktree 둘 다(write_into). result.json에 builder_routes만 더함(2635) |
| 12 바꾸지 않는 것 | PASS | authority-paths.txt·builder-rules.md·judge-prompt.md·requirements-sdk.txt·devq-api-route.json·dev-merge.ps1·dev-queue.ps1 diff 없음. parse_judge_envelope·builder_envelope_summary hunk 없음. 수정 회차 흐름 그대로 |
| 13 무관·보고서 | PASS(메모 1) | 권한 표지·키움 + 줄 없음. (a)~(f) 있음. 단 (a)의 stat은 7d972dc 숫자이고 끝 커밋은 시험 1300·dev-run 109·2364+/144−(보고서 제외) — 동작과 무관 |
| X1 Get-WorktreeArgument | PASS | 기준 `if ($NewWorktree) { $worktreeArgument = ' --worktree ' + $Id }`과 새 함수 반환값의 효과가 같음(dev-run.ps1:356~359). 구독 명령 줄 나머지는 바이트까지 그대로(시험 1882~1894가 CRLF까지 대조). 호출은 Start-BuilderSubscription:423·Start-BuilderApi:446 두 곳뿐, $true는 1회차(636)에서만. ' --worktree ' + $Id 글자 1번 단언 그대로 통과 → 보호가 줄지 않음 |
| X2 test_repository_switch_is_off | PASS(기준에서도 실패) | 시험(api_route.py:284)은 작업 트리 devq-api-route.json == OFF를 단언. git show 3048497의 파일은 judge_enabled true(2026-11-25 16:19:52 KST 승인, 커밋 63f3819). 이 diff에서 시험 줄은 문맥만 → 이 작업과 무관한 기존 실패 |
| X3 보고서 (b) = 실제 출력 | PASS | Judge 실행: api_route `Ran 109 tests in 124.560s / FAILED (failures=1)`(같은 1건) · key_absent `Ran 1 test in 0.000s / OK (skipped=1)` · test_dev_pipeline `Ran 174 tests in 233.112s / OK`. 개수·결과 줄이 보고서와 같고 초만 다름 |

- 선택 보강(막지 않음): (가) Get-WorktreeArgument 호출이 2번뿐임을 단언하는 줄 1개. (나) API Builder가 시간 초과로 끊기면 sdk_agent가 죽어 키 값 찾기를 못 하고 run은 TIMEOUT으로 멈춤 — 지시문에 없는 경우, 켜기 전 검토 거리.
- 검토 완결: 원문 확인 15/15 · 내장 재검토 0회(판정만) · 미해결 0 · 자료 시점 2026-12-22 KST 776b241 · 바뀔 조건: 병합 전에 브랜치에 새 커밋이 생기면 다시 판정.

VERDICT: PASS
