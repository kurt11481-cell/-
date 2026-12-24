---
id: builder-blocked-diagnosis-2026-10-26
type: audit
status: current (읽기 전용 진단, 설정·훅 수정 0건, dev-run 실행 0건)
as_of: 2026-10-26 11:10 KST
summary: "t2rc-eqnone3 Builder 막힘 원인 — 훅이 아니라 Builder 허용 목록과 지시문의 충돌일 가능성이 높다(훅 가설은 미확인). 수정안 2개와 훅 제거안 비교."
authority: "order_authority=false · quantity_authority=none"
---

# 결론
1. **훅 가설은 증거로 확정되지 않았다. 증거가 가리키는 쪽은 Builder 허용 목록이다.** 막힌 두 명령은 키움 표지가 없고, 허용 목록에 없는 명령이라 `--permission-prompts none`에서 거부된 것으로 읽힌다.
2. **지시문이 허용 목록으로 할 수 없는 일(sha256 직접 계산)을 요구했다.** eqnone3 지시문 14·18행. 그래서 Builder가 파일을 고치지 않고 멈췄다.
3. **다른 개발 큐도 막히나:** `python -m unittest *`, `git status/diff/log`만 쓰는 일반 작업은 영향 없음(추정). 해시·스크립트 실행·임의 셸이 필요한 지시문은 같은 이유로 막힌다.
4. **훅을 빼도 이 막힘은 안 풀린다**(원인이 훅이 아니라면). 아래 비교 참고.

# 증거
| 사실 | 원문 |
|---|---|
| Builder 거부 2건: ① `cd ... && for ...; python - <<'E' ...hashlib...; git status; ls` ② PowerShell `[IO.File]::ReadAllBytes ... SHA256` | workspace/outputs/dev-runs/t2rc-eqnone3/builder-1.json `permission_denials` |
| Builder 허용 목록은 `python -m unittest *`, 스키마 검증 1개, `git status/diff/log`뿐. 그 밖은 "ask"가 되고 `--permission-prompts none`이라 거부 | tools/dev-run.ps1 47~56행, 339~342행 |
| 두 거부 명령은 훅 표지(kiwoomcli, overseas orders, ust2000x, /api/us/ordr, --confirm)를 포함하지 않음 | .claude/hooks/kiwoom_order_block.py 25~35행 |
| Builder 최종 문장: "승인 창이 없어 Bash·PowerShell 실행이 거부" → 승인 거부 문구이지 훅 오류 문구가 아님 | builder-1.json `result` |
| 지시문이 해시 계산을 요구 | docs/claude/t2rc-eqnone3-builder-prompt.md 14·18행 |
| eqnone2는 훅 병합 전 기준(6937036)이고 같은 종류 거부 1건이 있었지만 통과 | dev-runs/t2rc-eqnone2/builder-1.json, run.json |
| 훅 병합 이후 개발 큐 실행은 eqnone3 한 번뿐 | git log (c9c0877 22:50 KST 이후) |

# 확인 필요 (남은 불확실)
- **훅이 Builder의 다른 Bash를 막았는지**: `permission_denials`에 훅 거절이 기록되는지 확인하지 못했다. Builder 대화 기록(C:\Users\금동한\.claude\projects 아래)은 허용 폴더 밖이라 읽지 못했다.
- **eqnone2가 해시를 어떻게 얻었는지**: 보고서가 main에 없어 확인하지 못했다.
- 판별 시험(사장 터미널에서만 가능): 해시 계산이 없는 아주 작은 일반 작업(`python -m unittest`만 쓰는 1줄 변경)을 큐에 올려 통과하면 훅은 무죄, 막히면 훅이 범인.

# 훅을 만든 원래 이유
키움 CLI는 `--confirm`이 있으면 미국주식 주문을 **실제로 전송**한다. CLI 자체에는 막는 코드가 없고 앱 스위치(`KIWOOM_MCP_ALLOW_ORDERS`)도 CLI에는 듣지 않는다. 그래서 deny 몇 줄과 훅이 셸 쪽 마지막 방어선이다. 원문: docs/claude/kiwoom-overseas-order-guard-2026-10-25.md 13·16~18행, docs/claude/kiwoom-order-block-review-2026-10-25.md 결론 3.
"예전에도 잘 운영했다"는 맞다. 다만 그 구멍은 사고가 난 적이 없을 뿐 10-25 코드 확인에서 처음 발견됐다.

# 안 비교
| | 안 A. 지시문만 고침(권장) | 안 B. 훅 제거(예전 방식) |
|---|---|---|
| 바꾸는 것 | eqnone3 지시문 한 곳: "해시를 직접 계산하지 말고, 해시 일치 시험을 먼저 쓰고 `python -m unittest`로 돌려 나온 실제 값을 16행에 넣는다"(허용 명령만 사용). settings·훅 변경 0 | `.claude/settings.json`에서 hooks 블록 삭제. deny 3줄은 유지 |
| 키움 주문을 막는 것 | 지금과 같음: 앱 스위치 0(MCP만), deny `overseas orders` 2줄과 `kiwoom_order_*` 2줄, 훅, 지침 | 앱 스위치 0, deny 몇 줄, 지침. **CLI `--confirm`·국내 주문·`kiwoomcli` 직접 호출은 deny에 없어 막는 장치가 없음** |
| 개발 큐 | 해시가 필요한 작업도 통과(허용 명령만 사용). 훅이 범인이면 여전히 막힘 | 훅이 범인이면 풀림. 허용 목록 문제면 **그대로 막힘** |
| 되돌리는 법 | 지시문 파일 git revert | `git revert`로 settings.json만 복원. 단 설정 변경은 CLAUDE.md상 사장 승인·K3 절차 필요 |
| 약해지나 | 아니오 | **예.** 안전 장치 약화라 K3 대상 |

# 권고
1. 안 A로 eqnone3를 다시 올린다(내가 지시문만 새로 써 `t2rc-eqnone4` 제안으로 낸다. 큐 실행·병합은 사장 몫).
2. 그 결과가 또 거부로 막히면 그때 훅 가설이 맞는 것이니 안 B(또는 훅의 matcher에서 Builder 경로 제외)를 K3로 검토한다.
3. 안 B는 지금 하지 않는다. 원인이 훅이 아닐 가능성이 높은데 안전 장치만 약해진다.

# 결정 요청
`안 A로 진행` 이라고 이 스레드에 치면 지시문 초안(t2rc-eqnone4)을 만든다. 약화 방향(안 B)은 별도 K3 안건이다.
