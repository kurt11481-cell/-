---
id: entry-slot-a-fix2-builder-prompt
title: "새 종목 첫 매수 5% 자리 (가): 고침 2 Builder"
date: 2027-01-01
class: "K3 수동 경로. 회사PC worktree Builder → 별도 읽기 전용 Judge → 병합은 사장 PowerShell"
source: "docs/claude/entry-slot-a-fix1-judge-report.md(2027-01-01, VERDICT: FAIL, 7번)의 '병합 전 필수' 1건. 착수 승인은 docs/claude/active-decisions.md의 `entry-slot-a-fix2-start-<MMDD>` 행(당일 KST 1회, 고치기와 별도 검사까지)"
authority: "정책 파일 무변경(꺼진 채) · 예약·알림 지시문·지수 3배 코드 무변경 · 키움 호출 없음 · 상태·원장·일지·대시보드 쓰기 없음 · auto_core 실행 없음"
---

앞 지시문 `entry-slot-a-builder-prompt.md`의 3·4·7절과 `entry-slot-a-fix1-builder-prompt.md`의 2절 **②~⑤**는 그대로 살아 있다. **고침 1의 2절 ①(먼저 적힌 칸 잇기)과 첫 지시문 3절 B7의 이어받기(가장 새 `entry` 칸, 못 읽으면 오늘 멈춤)는 이 글 2절로 갈아 끼운다.** 다르면 이 글을 따른다.

## 0. 시작 확인 (하나라도 다르면 시작하지 말고 `BLOCKED`)
1. 결정 색인에 **오늘(KST)** 날짜의 `entry-slot-a-fix2-start-<MMDD>` 행(사장 카드의 시각 포함)이 있다.
2. 커밋 전 문서는 **본 저장소 절대 경로** `E:\사업\##금동한\코덱스저장소\docs\claude\`에서 읽고 시작 글의 sha256과 맞춘다.
3. worktree `E:\사업\##금동한\코덱스저장소\.claude\worktrees\entry-slot-a`, 브랜치 `worktree-entry-slot-a`의 끝이 `99be5ad8037795aa8f1987e7d4f19ab2f58799dc`이고 깨끗하다. 여기서 일한다. 들어갈 수 없으면 새 worktree에서 같은 커밋으로 `git switch -c worktree-entry-slot-a-fix2 99be5ad8…`만 하고 보고에 적는다. 본 저장소의 끝이 나아갔어도 rebase·merge하지 않는다.
4. 첫 지시문 0절 3번 표의 blob이 본 저장소 끝에서도 그대로다. 정책의 `portfolio_exposure_policy` 안에 `entry_rules` 구역이 없다.

먼저 읽을 것: CLAUDE.md(Hard safety · Change classes · Working rules) · 고침 1 Judge 보고 · 아래 patch · `auto_core_decide.py`의 `decide`·`_no_new_session`·`_rerun`·`evaluate_session`의 entry-slot 자리·`_settle`.

## 1. 바꿀 파일 (이 표 밖은 고치지 않음)
| 파일 | 무엇 |
|---|---|
| scripts/auto_core_decide.py | 멈춤 파일을 적고 읽는 곳, 고침 1의 칸 잇기 지우기 |
| scripts/auto_core_entry.py | `stopped_before` 지우기 |
| references/auto-core-decision.md | 문장 셋(기록만이 적는 것, 멈춤 파일, 못 적은 날) |
| docs/claude/t2rc-oracle.py | `slot_now`의 앞 멈춤 읽기, `entry_compare`의 저장 확인 |
| docs/claude/t2rc-check-run.ps1 | 16행 고정 해시 값 하나 |
| tests/test_auto_core_entry.py | 3절 |
| docs/claude/entry-slot-a-report.md | 끝에 '고침 2' 절 하나. 앞의 글은 고치지 않음 |

**출발점(정답이 아님)**: `docs/claude/entry-slot-a/fix2.patch.txt`. 진짜 `99be5ad8`의 파일(blob 6개 대조)에서 만들었으므로 `git apply --check <절대 경로>` 뒤 `git apply <절대 경로>`로 들어가야 한다. 안 들어가면 `git apply --reject <절대 경로>`로 넣고 `.rej`에 남은 덩이만 손으로 옮긴 뒤 `.rej`를 지우고 까닭을 적는다. **e43과 고침 1 ⑤의 알림 글은 그대로 남긴다.** 한 줄씩 읽고 2절과 맞춘다. 다르게 한 줄도 까닭을 적는다.

## 2. 고칠 것: 멈춤을 결정 기록에 싣지 않고, 찾는 즉시 따로 적는다
**왜**: 멈춘 날은 지금 `decision.json` 안에만 있어서 그 파일을 덮거나, 안 쓰거나, 못 읽는 길마다 구멍이 난다. 고침 1 Judge가 찾은 길(휴장 아침 → 새 미국장 없음) 말고도 넷이 더 있었다: 같은 날 재실행 결과가 달라 따로 둔 실행(`_rerun`) · 일지를 쓴 뒤 `decision.json`을 쓰기 전에 꺼진 실행 · 깨졌다가 되살린 앞날 파일 · 겹쳐 돈 두 실행. 길마다 막지 않고 모양을 바꾼다.

- **적기**: 자리의 그날 칸을 만든 바로 다음, 이 실행의 다른 어떤 일보다 먼저, 멈춘 날이 실행일이고 앞에서 안 적혔으면 `<실행일 폴더>/entry-stop.json`을 쓴다. 켬과 기록만 둘 다. 끔이면 아무 파일도 안 생긴다. 첫 지시문 A1의 '칸만 더함'은 '칸과 멈춤 파일만 더함'으로 읽는다.
- **읽기**: 멈춘 날 = 실행일까지(실행일 포함) 그 파일이 있는 가장 늦은 날짜 폴더의 이름. 파일 안의 글은 읽지 않으므로 깨져도 된다. 날짜가 아닌 폴더와 실행일 뒤 폴더는 세지 않는다. 읽는 때는 연구 기록을 기다린 뒤, `evaluate_session`을 부르기 바로 앞이다(기다리는 동안 다른 실행이 적은 멈춤도 셈). 앞 결정 파일의 `entry` 칸은 더는 읽지 않으므로, 그 칸이 망가진 것만으로 매수를 닫지 않는다.
- **지우지 않기**: 어떤 실행도 이 파일을 바꾸거나 지우지 않는다. 다시 여는 길은 전과 같이 정책의 `resume_after` 하나다.
- **못 적어도** 그 실행은 멈추지 않는다(첫 지시문 B9: 모듈 때문에 팔기가 사라지면 안 됨). 그날 칸은 이미 멈춤이라 새 1배 종목 매수는 닫히고, 팔기·자리 종목이 아닌 더 사기·3배는 그 밖이 같은 날과 같다. 칸의 `problems`에 `STOP_NOT_SAVED`를 적어 `ENTRY_SLOT` 알림을 낸다(기록만에서도). 끝나는 길마다 한 번 더 적어 본다: `_finish` 맨 앞, 그리고 `_finish`를 안 지나는 두 길('같은 결정이라 그냥 끝남'과 `_rerun`) 바로 앞.
- **고침 1에서 지우는 것**: `_earlier_today`, 먼저 적힌 칸(`kept`)과 `KEPT_CELL_UNREADABLE`, `_settle`에서 먼저 적힌 칸을 잇는 줄, `stopped_before`. 일찍 끝난 실행의 기록에는 이제 먼저 실행의 `entry` 칸이 없다. 실패한 실행이 스스로 만든 칸은 전처럼 남긴다.
- **대조**: 코어 함수를 부르지 않고 폴더 이름을 스스로 읽는다. 앞 멈춤은 실행일 **전** 폴더만 본다(그날 것은 스스로 셈함. 그래서 종가가 고쳐진 날 이어받은 멈춤은 전처럼 어긋남이 된다. 막는 쪽이라 그대로 둔다). 스스로 셈한 멈춤이 실행일인데 그 파일이 없으면 어긋남이다.
- **닫히는 예외**: 고침 1 2절 ①의 '끔으로 바꿔 끝까지 돈 실행은 그날 멈춤을 잃는다'와 '그날 결정 파일이 통째로 안 읽히면 잃는다'는 이제 없다. 보고에 적는다.
- 바꾸지 않는 것: 끔에서 모든 것, 상태·알림·`facts_seen`·`alert_states`, 칸의 모양(스키마), 멈춤을 판단하는 셈(`slot_state`, `broken`), 5% 자르기.
- 남는 한계(보고에 적음): 두 번 다 못 적은 날은 알림과 대조 어긋남만 남고 멈춤은 이어지지 않는다(그날 안에 다시 돌리면 됨. 그때 `problems`가 달라 '기록된 결정과 다름' 알림이 한 번 더 날 수 있음). 칸을 다 만들기 전에 꺼진 실행은 멈춤을 찾은 것으로 세지 않는다. 그 파일이나 날짜 폴더를 사람이 지우면 멈춤도 사라진다(결정 기록을 지우는 것과 같음).

## 3. 시험
- patch에 든 것: e37(정지 스위치·계좌 대조 실패 두 번, 끔으로 바꾼 실행, 떨어짐이 없어진 실행) · e41(가장 늦은 날, 뒤 날짜와 베낀 폴더는 안 셈) · e44(휴장 아침 → 되살림 → 새 미국장 없음, 켬·기록만·끔) · e45(뒤에서 실패, 일지 뒤 꺼짐, 결과가 달라 따로 둔 실행) · e46(못 적어도 팔기가 그대로, 알림, 끝나는 길마다 한 번 더, 끝내 없으면 대조 어긋남. 켬·기록만) · e47(기다리는 동안 다른 실행이 적은 멈춤) · e48(깨진 판의 날에 찾은 멈춤도 적힘, 그날 멈춤은 대조가 스스로 셈, 기록만에서도 파일을 물음) · e29(앞 기록과 멈춤 파일이 어떤 글이든) · e13·e21·e28·e34는 새 모양에 맞춤. e42는 지움(먼저 적힌 칸이 없어짐).
- 코드를 고치기 전에 시험 파일만 먼저 넣으면 새 이름이 없어 통째로 안 열린다. 이것 하나만 적고, 힘은 깨기로 본다.
- 시험 명령·때·비교 방법은 첫 지시문 6절 그대로. '앞'은 `99be5ad8`이다(고침 1 Judge·Builder 보고의 이름 목록과 같으면 다시 재지 않아도 된다). 대조를 고쳤으므로 `test_t2rc_isolate`·`test_t2rc_eq_none`을 꼭 함께 돌린다. **새 실패 0**(지운 e42와 이름이 바뀐 시험은 따로 적음). 이 시험 파일 말고 다른 기존 시험은 고치지 않는다.
- 일부러 깨기: 저장소 밖 임시 폴더에 `docs/claude/entry-slot-a/break_list.py`를 복사하고 `break_list_fix1.patch.txt`, `break_list_fix2.patch.txt`를 그 폴더에서 `git apply <절대 경로>`로 차례로 얹는다(둘 다 `a/break_list.py` 길, LF). sha256은 `28fdca911c0440c3c0b071f2677c3a8ffdc6a74f043de56b68711cd09ad85372` 다음 `10001ef1a656d5c423a5195bf1315e450475456173c1ade89c82a4345e4501be`. 70개 모두 `CAUGHT`, 끝 줄 `not caught: 0`(나눠 돌리면 끝 줄마다).
- `real_days.py`: 기준 `6cc251c`와 새 커밋으로 끔·기록만 `different days: 0`, 켬의 고른 날이 앞과 같음. 이 도구는 날짜 폴더에 쓰지 않으므로 끔의 파일 없음은 e44로 본다. 멈춤이 걸린 날에서 `stop_file`이 없어 오류가 나면, 이 도구의 저장소 밖 사본에서 88행 `entry_carry`에 `"stop_file": <임시 폴더의 파일>`을 더해 돌리고 그렇게 했다고 적는다.
- 끔에서 기준 대조와 새 대조의 결과 파일 비교는 고침 1 지시문 3절 끝 줄 그대로(매수·매도 주문표가 있는 날 포함).

## 4. 끝내기
커밋 1개를 **더한다**(앞 커밋을 고치지 않음). 제목 예: `fix(auto-core): the slot's stop is saved the moment it is found (entry-slot-a)`. worktree 깨끗.
마지막 답: 커밋 전체 해시와 부모 · worktree 경로 · 바뀐 파일 · 시험 앞뒤 표 · 깨기 끝 줄 · real_days 끝 줄 · 끔에서 결과 파일 비교 · t2rc-oracle.py LF sha256과 16행 값 · 보고 sha256 · patch에서 바꾼 줄과 까닭 · 남은 걱정. 마지막 줄은 `BUILDER_STATUS: DONE` 또는 `BUILDER_STATUS: BLOCKED`.

---
기록
- [등급 A] 조언(Opus, high) 2회 9건 — 결론 바뀜 6 · 정정 3 · 미반영 0 (447,407토큰, 24분 1초). 첫 조언의 4건은 길마다 막지 않고 모양을 바꿔 함께 닫았다.
- [등급 A] 같은 문제 2번 실패 뒤 새 스레드 검토(Opus, xhigh) 6건 — 필수 2(못 적은 날 팔기까지 사라짐 · patch 얹는 법) · 함께 3 · 적기만 1 모두 반영. 보고 `/mnt/project-files/panw-fix-1230/fix-2/review-xhigh.md`.
- 시제품은 컨테이너의 부분 사본(바뀌는 파일 6개는 진짜 `99be5ad8`과 blob이 같음)에서만 시험했다. 저장소 전체 시험과 real_days는 Builder가 처음 돌린다.
