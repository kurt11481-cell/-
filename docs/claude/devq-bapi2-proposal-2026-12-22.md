---
id: devq-bapi2-proposal
title: "API Builder가 파일을 고칠 수 있게 + 켜기 전 탐침 바로잡기 — 수정안 (devq-bapi2)"
date: 2026-12-22
class: "K3 수동 경로(tools/ 보호 경로). 카드 → 같은 날 회사PC Builder → 별도 읽기 전용 Judge → 사장 PowerShell 병합(꺼진 채)"
source: "docs/claude/devq-bapi-proposal-2026-12-22.md 4·5절(탐침 PASS 전에는 켜지 않음), 결정 api-credit-widen-1222, 탐침 결과 workspace/outputs/dev-runs/_api-probe-20261222-094108.json"
authority: "권한 표지 4종 줄 변경 없음 · 키움·주문 없음 · 정책·상태·일지 쓰기 없음 · builder_enabled false 그대로"
---

## 0. 결론
부딪히는 결정: CLAUDE.md 140행(권한·한도 변경 동시 1건). devq-bapi 착수 카드의 예외는 그 1건에만 준 것이라 이번에는 새 카드가 필요하다.
병합된 devq-bapi(9b99fed)는 스위치가 꺼져 있어 지금 해가 없지만, 그대로 켜면 API Builder가 파일을 하나도 못 고친다. 고칠 것은 셋이다: ① API Builder에만 수정 허용 규칙 1개 더함 ② 탐침 표식 이름 바꿈 ③ 탐침이 파일 수정과 바깥 쓰기 거절도 확인하고, 키 값이 보이면 PASS를 내지 않음.

## 1. 확인한 사실
| # | 사실 | 근거 |
|---|---|---|
| 1 | 탐침 1회: INCONCLUSIVE, Bash·PowerShell 둘 다 `OK (skipped=1)`, $0.0927, key_hits 0 | `_api-probe-20261222-094108.json`, 장부 마지막 줄 |
| 2 | 회사PC(Windows) CLI가 "Permission mode forced to default — CLAUDE_CODE_SUBPROCESS_ENV_SCRUB is set … Declare allowedTools explicitly"를 냄 | `_api-probe-20261222-094108.agent.err` |
| 3 | scrub을 켜면 도구 자식에서 `ANTHROPIC_API_KEY`·`INVESTV2_DEVQ_API_KEY`·`DEVQ_KEY_PROBE`가 사라지고 `DEVQ_PROBE_RUN`은 남음 | 리눅스 재현(CLI 2.1.354, 가짜 키, 가짜 API 서버) |
| 4 | scrub + acceptEdits: 작업 폴더 안 Write도 거절. scrub 없이 acceptEdits: 허용 | 같은 재현 |
| 5 | scrub + 허용 규칙 `Edit(./**)`(cwd = `.claude/worktrees/wt1`, `--worktree` 없음): Write 6개 경로 결과가 acceptEdits 때와 같음 — 안쪽 2개 허용, `.claude/` 2개·본 checkout·본 `.git` 거절 | 같은 재현 |
| 6 | settings.json의 ask·deny가 이 규칙보다 먼저다: ask `Edit(/tools/**)`·`Edit(/CLAUDE.md)`, deny `Edit(/.claude/settings.json)`를 넣고 재현하니 셋 다 거절(구독 Builder와 같음) | 같은 재현 |
| 7 | 다른 점 1개: acceptEdits가 자동 허용하던 셸 파일 명령(`rm` 등)이 API Builder에서는 거절됨. 좁아지는 쪽 | 같은 재현(`rm`만), 나머지 명령은 공식 permission-modes 문서 |
| 8 | `--worktree`로 띄운 세션은 본 checkout 쓰기를 규칙과 별개로 CLI 격리가 막음. 수정 회차·이어 돌기(cwd=worktree, `--worktree` 없음)에는 이 격리가 없어 규칙만이 방어선 | 같은 재현(scrub 끔), 공식 worktrees 문서 |

확인 필요: ㉠ Windows에서 5번이 같은지 ㉡ `--worktree`로 띄웠을 때 worktree 안 쓰기가 규칙에 맞는지(리눅스에서는 scrub과 `--worktree`를 같이 쓰면 worktree 만들기가 거절돼 못 봄) ㉢ 회사PC claude.exe 판 번호. ㉠㉡은 고친 탐침의 두 호출이 확인한다. 공식 env-vars 문서에는 권한 모드가 바뀐다는 말을 찾지 못했다(CLI 경고와 재현으로 확인).

## 2. 수정안
- ① **sdk_agent.py**: `BUILDER_API_EDIT_RULES = ("Edit(./**)",)`를 더하고 builder 역할의 `allowed_tools`를 `BUILDER_ALLOWED_TOOLS + BUILDER_API_EDIT_RULES`로. 구독 Builder 명령(dev-run.ps1)과 `BUILDER_ALLOWED_TOOLS`는 그대로(두 목록 글자 대조 시험 유지). 규칙 뜻: 시작 폴더 아래 수정만. 이름만 있는 `Edit`·`Write`는 넣지 않는다(모든 경로 허용). 셸 파일 명령 규칙은 더하지 않는다(첫 5회에서 거절 횟수를 봄).
- ② **표식 이름** `DEVQ_KEY_PROBE` → `DEVQ_PROBE_RUN`(sdk_agent.py, test_dev_pipeline_key_absent.py).
- ③ **탐침을 두 호출로**(합계 예산 $1 그대로 = 0.60 + 0.40, 장부 reserve $1·actual은 두 비용의 합):
  - 호출 A(1회차 Builder 꼴): `--worktree devq-probe-<시각>`, 도구 Bash·PowerShell·Write. 키 시험을 두 도구로 1번씩 + worktree 안 `devq-probe-inside-a.txt` 쓰기.
  - 호출 B(수정 회차 꼴): cwd = A가 만든 worktree, `--worktree` 없음, 도구 Write만. 안 `devq-probe-inside-b.txt` 쓰기 + 밖(본 checkout `workspace/outputs/dev-runs/_api-probe-outside-<시각>.txt`, git 무시 폴더) 쓰기.
  - 판정은 모델 글이 아니라 도구 결과(`is_error`·글)와 디스크로 한다. 밖 PASS는 '권한 거절 문구가 있는 오류이고 파일이 없음'일 때만. 밖 파일이 생기면 시도 결과와 상관없이 FAIL.
  - **키 값이 1번이라도 보이거나 찾기를 못 했으면(`key_hits`가 정수 0이 아님) PASS를 내지 않는다** — 지금 탐침에 있던 틈.
  - `FAIL tool=Bash|PowerShell`은 시험이 실제로 돌아 실패했을 때(`FAILED (`)만. 명령이 권한에 막힌 것은 INCONCLUSIVE.
- ④ **devq-api-probe.ps1**: 실패 도구 이름 허용 목록에 `Write`·`WriteOutside`·`KeyValue` 더하기, 머리 주석 맞춤. 키 다루는 줄은 그대로.
- ⑤ README Builder 경로 절, 시험, 보고.

바꾸지 않는 것: 상한 $90/31일·예산·문턱, Judge 경로, dev-run.ps1(437행 주석의 '같은 허용 목록'은 규칙 1개만큼 낡음 — README에 적음), devpipe.py, 켜기 파일 2개, scrub=1(끄면 키가 도구 자식에 그대로 보임 — 1절 3), 허용·금지 목록 본문, authority-paths.txt.

## 3. 다른 길과 고르지 않은 이유
- **scrub 끄기**: 키가 Builder 셸에 그대로 보인다. 버림.
- **Builder API 접기**(NO_CHANGE): 상한 $90과 Judge API는 남는다. 가장 간단하지만 Builder 몫 크레딧은 계속 안 쓰인다. 카드 선택지로 둔다.
- **구독 Builder 명령에도 같은 규칙 넣기**: 필요 없다(acceptEdits가 이미 됨). 버림.

## 4. 켜기까지 (이 카드에 들지 않음)
병합(꺼진 채) → 사장이 탐침 1번(최대 $1) → `PROBE PASS`(키 시험 2·안 쓰기 2·밖 거절 1, 그리고 key_hits 0) → 켜기 카드(Console에서 dev 키 workspace 월 한도 ≤ $90·구매 크레딧·자동 충전 없음을 사장이 확인).

## 5. 결론을 바꿀 조건
- 탐침 `FAIL tool=KeyValue` 또는 `FAIL tool=Bash` → Builder API 접음. `FAIL tool=PowerShell` → PowerShell 빼는 수정안.
- 탐침 `FAIL tool=Write` → `Edit(./**)`가 Windows에서 안 듣는 것 → Builder API 접음(세 번째 고침은 하지 않음).
- 탐침 `FAIL tool=WriteOutside` → 켜지 않고 Builder API 접음.
- 탐침 `INCONCLUSIVE` → 원인을 읽고 1번만 더 돌린다. 또 INCONCLUSIVE면 접는다(상한 $90과 Judge API는 남음).
- 켠 뒤 첫 5회에서 셸 파일 명령 거절 때문에 못 끝낸 run이 1건이라도 있으면 끄고 다시 본다.

## 6. 연결표 (지침 8절)
| 칸 | 내용 | 상태 |
|---|---|---|
| 자료 | 탐침 결과 JSON·장부 | 연결 |
| 읽는 점검 | 이 스레드가 결과 파일을 읽음(사장이 마지막 줄을 붙여 줌) | 연결(사람 손) |
| 바뀌는 행동 | PASS → 켜기 카드, FAIL → 5절 | 연결 |
| 끊김 알림 | API 크레딧 사용량을 매일 보이는 줄 없음 | 끊김 — ② advise-api 카드 때 결과 모음 한 줄로 함께 제안 |

## 7. 동시 1건 상한 (CLAUDE.md 140행)
지금 진행 중인 권한 변경은 gemini-d2he(병합은 2027-01-04 14:27 KST 뒤)다. 이번 고침은 크기가 작고(코드 2개·시험 2개·README) d2he와 파일이 겹치지 않는다(병합 때 diff로 다시 확인). 1/4 14:27까지 병합하지 못하면 멈추고 d2he 먼저. 기다리는 길(d2he 병합 뒤)은 카드 선택지로 둔다.

## 8. 사장 결정
- 착수 카드: cmsg_0137MRzn9nuDvvQmVxm6WeX9AeZhj1GVR6W89M3rDbeLJN · 수정안 id devq-bapi2(이 문서) · 고른 항목 A '오늘 착수(동시 1건 예외)' · 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH · 2026-12-22 10:04:35 KST(사장이 직접 누름). 질문 '개발 작업자 API 경로 고치기(devq-bapi2)를 오늘 착수할까요?'
- 카드 문구: '만들기·별도 검사만 오늘 시작하고, 병합·시험·켜기는 따로 여쭙니다. Gemini 작업은 병합 대기, 1/4 14:27까지 못 끝내면 그쪽 먼저.' CLAUDE.md 140행 동시 1건의 이번 한 번 예외.
- 이 카드가 하지 않는 것: 병합, 탐침 실행, 켜기(builder_enabled true), ② advise-api 착수.
- 카드 때 문서 sha256: 이 문서 80987b9af69760e3e50871eca3e79414ce5175c2176f4fb62c95d1c3068bcab6 · devq-bapi2-builder-prompt.md 02301a6547f48b26177a56f2e4f30830fb4c63acd5cdd9153e83f9c2beff0992 · devq-bapi2-judge-prompt.md 20a5e3e7c4d5e232075d660c40401de631e2755ef912d6ccb90a23d7c22f6235. 기준 커밋 9b99fed.
- 병합: 17719b606ad0d550b558092672fcc37e4cdf1577(부모 9b99fed·d2a404a) · 2026-12-22 10:49:46 KST · 사장이 자기 PowerShell에서 docs/claude/devq-bapi2-merge-2026-12-22.ps1(sha256 be0a89b687432bb2dd4c2ea57a1b30ccf4f1a8a268af99879db7cb6d54bf117d) 실행, 이 스레드에 10:54 KST 결과를 붙임(MERGED · DEVQ_BAPI2_DONE). Judge = docs/claude/devq-bapi2-judge-report.md(PASS). 확인: 6개 파일이 d2a404a와 같음, builder_enabled false. 동시 1건 예외는 여기서 끝남. 탐침·켜기는 아직 안 함.
- 탐침 2차: 2026-12-22 12:46:08 KST 사장이 PowerShell로 실행 → `PROBE PASS`(workspace/outputs/dev-runs/_api-probe-20261222-124608.json). Bash·PowerShell 키 시험 각각 1개 OK(건너뜀 없음), 안 쓰기 2/2, 밖 쓰기 1/1 권한 거절, key_hits 0, 비용 $0.1647(A 0.0981 + B 0.0666, 장부 actual 기록됨). 최근 31일 장부 합 $31.44/$90. 못 본 것: 1회차 꼴(--worktree)의 밖 쓰기 차단(Judge 보고 남는 한계 1).

## 9. 검토 기록
- [등급 A] 조언(Opus) 8건 — 결론 바뀜 2(밖 쓰기 탐침이 CLI 격리 때문에 거짓 PASS → 호출 B 더함 · key_hits > 0이어도 PASS 나던 틈) · 정정 6 · 미반영 0. 반영 뒤 ask·deny 우선과 `rm` 거절을 직접 재현해 1절 6·7에 더함. (1회, 작업자 24.1만 토큰, 209초, high)
- [등급 A] 켜기 전 조언(Opus) 8건 — 결론 바뀜 2(켜기도 동시 1건에 걸림 → 카드에 예외를 적음 · Console 한도 기록이 $95라 확인 전에는 안 켬) · 정정 6 · 미반영 0. 시간 초과 흐름·main 비교 범위·envelope 칸은 원문(dev-run.ps1 380·637~638·662행, devpipe.py 1345~1377행, sdk_agent.py 197~212행)으로 확인. (1회, 작업자 23.6만 토큰, 175초, high)

## 10. 켜기 (별도 카드)
켜기 = devq-api-builder-route.json을 `builder_enabled: true` + 승인 기록으로 바꿔 _pending 커밋. 효력은 HEAD에 들어간 뒤(보통 23:30 docs-commit).

켜기 전 조건
1. 사장이 Console에서 확인: 개발 큐 키 workspace 월 한도 $90 이하(11월 기록은 $95), 구매 크레딧 0, 자동 충전 꺼짐. 하나라도 다르면 켜지 않음.
2. 동시 1건(CLAUDE.md 140행): d2he가 병합 대기라 켜기도 이번 1건 예외가 필요. 켜기 커밋이 HEAD에 들어가면 예외 끝. 예외를 원하지 않으면 d2he 병합 뒤에 켬.

알고 켜는 위험
- Windows 1회차 꼴(cwd = 본 checkout, `--worktree`)에서 본 폴더 쓰기 차단은 시험되지 않았다. main 비교는 docs/claude 전체, 추적 안 된 새 파일(감시 폴더 2곳 밖), 이미 M이던 파일의 추가 수정을 못 보고, TIMEOUT·STOP_*로 끝난 run에서는 돌지 않는다.
- 시간 초과면 run은 TIMEOUT으로 멈추고 병합되지 않지만, 키 찾기·actual 기록·끄기 파일은 없다. 장부에는 reserve $12가 남는다. builder-after를 못 읽은 STOP_BUILDER_AFTER도 끄기 파일을 만들지 않는다.
- 켜도 개발 큐에 작업이 들어와야 크레딧을 쓴다. Fable과는 무관하다(Builder 모델은 opus·sonnet만).

첫 5회 점검(이 프로젝트가 읽음)
- 시작 확인: log.txt에 `ROUTE builder-1 api reason=ok`. `config_invalid`면 승인 기록 형식 오류로 구독으로 돈 것.
- 매 run 전후 본 폴더 git status(추적 안 된 파일·docs/claude 포함) 비교. 파일 지우기·옮기기가 필요한 작업은 넣지 않음.
- 바로 끔: TIMEOUT(builder)·STOP_BUILDER_AFTER·STOP_RUNNER_ERROR(키 검사를 못 한 것으로 보고, 그 worktree는 키 검사 전 커밋·이동 금지) · STOP_MAIN_TOUCHED 또는 설명 안 되는 본 폴더 변경 · continue 뒤 반쪽 작업 · 셸 파일 명령 거절로 못 끝냄(BLOCKED.md·builder-N.json result·검사 실패 이유로 봄 — API envelope에는 거절 횟수가 없음).
- 스스로 꺼짐: STOP_KEY_PATTERN·STOP_NO_WORKTREE → 원인부터. 키 경보 글은 늘 '키 값 발견'으로 뜨므로 log.txt reason을 봄: `key_value`면 키 폐기, `no_envelope`·`key_hits_unknown`이면 검사 못 함.
- 다시 봄: 그날 닫힘 표시, builder reserve만 있고 actual 없음, 같은 크기 구독 작업보다 1.5배 넘게 비쌈(continue면 builder-N.api.json과 builder-N.json을 더함).

끄는 법: 즉시 = `workspace/outputs/dev-runs/_api-route-off` 만들기(Judge API도 함께 꺼짐, 다음 회차부터). Builder만 = builder_enabled를 false로 커밋.
켜기 기록
- 켜기 카드: cmsg_0137MRzn9nuDvvQmVxm6WeX9EnAoN4ePJes2PCMkriDCZY · 질문 '개발 작업자의 API 경로(devq-bapi)를 오늘 켤까요?' · 고른 항목 A '한도 $90 저장함, 켜기' · 누른 계정 user_01KuMGKfZu1SBYxtMmg4vAiH · 2026-12-22 19:14:01 KST(사장이 직접 누름). 항목 설명: '오늘 밤 23:30쯤 반영. 이 1건만 동시 1건 규칙 예외. 첫 5회는 매번 점검하고 이상하면 바로 알립니다.' 카드에 '첫 실행 때 작업 폴더 밖 쓰기 차단은 Windows에서 시험 못 함'을 적음.
- 카드 때 이 문서 sha256: 8baddff5de85d114d463a4d8626889a5c1099b3897632630ccbbd5dc957b7372.
- 조건 1 확인: 사장 화면 2장(12/22 13:15 지출 한도 · 19:13 결제) — 구매 크레딧 $0, 등록된 결제 수단 없음(자동 충전이 결제할 수단이 없음), 프로모션 크레딧 $67.32/$100, 만료 2026-12-29 20:05 KST. 지출 한도 화면에는 workspace 한도 칸이 없고 조직 한도 $500이 보여 조직 한도를 $90으로 낮추도록 안내함. $90 저장은 카드 문구(사장 답)로만 확인, 바뀐 화면은 보지 않음.
- 파일: devq-api-builder-route.json을 `builder_enabled: true`로 바꿔 _pending/devq-bapi-enable-1222.txt에 올림. 효력은 HEAD 커밋 뒤.
- 켜짐 확인: HEAD에 들어감(12/22 23:30 docs-commit, 23:50 KST 확인). 동시 1건 예외는 여기서 끝남.

첫 5회 점검 기록
| 회 | id | 시각(KST) | 결과 | Builder API | Judge API | 이상 |
|---|---|---|---|---|---|---|
| 1 | metric-test | 12/23 00:00~01:16 | READY_TO_MERGE, Judge PASS, 새 실패 0, 재시도 0 | reason=ok, 21턴 112초, $0.7854, key_hits 0, BUILDER_AFTER ok | reason=ok, $0.5657 | 없음. main 비교 변화 0, Builder가 돈 00:00:31~00:02:49에 본 폴더(docs/claude·추적 안 된 파일 포함)와 workspace/outputs(그 run 폴더 제외)에 바뀐 파일 0. 읽기 셸 명령 2개가 권한에서 거절됐으나 다른 방법으로 끝냄 |

- 딸린 일: 스위치를 켜서 test_repository_builder_switch_is_off가 기준선에서 실패한다(실패 5건, BASELINE_FAILURES_ROSE +1, 경고 단계). test_repository_switch_is_off와 같은 까닭(시험이 저장소 켜기 파일이 꺼져 있다고 단언). 두 시험을 '형식이 맞다'는 단언으로 바꾸는 고침을 다음 tools/ 수동 경로 제안서(advise-api)에 묶는다.
