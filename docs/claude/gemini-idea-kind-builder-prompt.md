---
id: gemini-idea-kind-builder-prompt
title: "아이디어 종류 idea와 그 문지기 — gemini-idea-kind-0102 Builder"
date: 2027-01-02
class: "권한 경로(authority-paths.txt 85~92행) 수동 경로. 회사PC worktree Builder → 별도 읽기 전용 Judge → 병합은 사장 PowerShell. 개발 큐에 넣지 않음"
source: "docs/claude/gemini-idea-kind-2027-01-02.md 4판 3-가·7절. 착수 승인은 그 문서 13절 기록(당일 KST 1회, 만들기와 별도 검사까지)"
status: "초안. 13절에 착수 승인 줄이 없으면 시작하지 않는다"
authority: "주문·키움·계좌·정책·상태·일지·원장·예약·대시보드 무변경 · agy 실행 없음 · Windows 작업·계정·폴더 권한·한도 파일 무변경 · 큐와 HOLD·STOP 파일 무변경"
---

## 0. 시작 확인 (하나라도 다르면 시작하지 말고 `BLOCKED`)

1. 설계 13절에 **오늘(KST)** 착수 승인 줄(카드 id·선택지·계정·시각)이 있다.
2. 커밋 전 문서는 **본 저장소 절대 경로** `E:\사업\##금동한\코덱스저장소\docs\claude\`에서 읽기만 한다. 시작 글의 sha256과 맞춘다.
3. 기준 커밋 = 시작할 때 `codex/master-recovery-expansion`의 끝. 아래 blob(앞 12자리)이 같아야 한다.

| 파일(manage-us-stock-strategy/) | blob | 고침 |
|---|---|---|
| scripts/gemini_d2_common.py | 927bc68c3e46 | 함 |
| scripts/gemini_d2_feeder.py | 4e63a2cd1a55 | 함 |
| scripts/gemini_d2_runner.py | 508a1c711e77 | 함 |
| assets/gemini-d2-kinds.json | 0bf5c7efcb14 | 한 줄 더함 |
| assets/gemini-d2-limits.example.json | 0ba2ec12f22e | 안 함 |
| tests/test_gemini_d2.py | cfbf666e1387 | 시험 더함, 기존 단언은 1곳만 |
| scripts/register_gemini_d2_tasks.ps1 | 4b220c33d417 | 안 함 |
| scripts/gemini_worker.py | a31cccc6d713 | 안 함 |
| scripts/llm_pilot_common.py | 6f7e282516fc | 안 함 |

4. worktree `gemini-idea-kind`, 브랜치 `worktree-gemini-idea-kind`. 다른 worktree(entry-slot-a·recon-gap·gemini-d2he)는 건드리지 않는다.
5. 06:00~06:40과 07:35~08:45(KST)에는 시험을 돌리지 않는다.

먼저 읽을 것: CLAUDE.md(Hard safety · Change classes · Working rules) · 설계 3-가·4·7절 · 고칠 파일 셋 전체.

## 1. 목표와 원본

창이 열려 있고 실행기가 멀쩡할 때만, 전문 읽기를 지난 `idea` 글이 한 번에 하나씩 나간다. 다른 종류 열 개의 동작은 글자까지 지금과 같다. 규칙의 원본은 설계 3-가와 7절이고 이 글은 그것을 코드 자리로 옮긴 것이다. 문지기의 차례와 세부 값(상수 이름, 칸 이름, 로그 이름)은 이 글을 따른다. 그 밖에 뜻이 다르면 멈추고 보고한다.

소스는 ASCII만(주석 영어, 한글은 `\u` 글자로). 아래에 없는 것은 고치지 않는다.

## 2. 고칠 것

### C1 `gemini_d2_common.py`
- 상수: `IDEA_KIND="idea"`, `IDEA_WINDOW_MAX=40`, `IDEA_BACKLOG_MAX=2`, `IDEA_ZERO_STREAK=4`, `IDEA_FAIL_STREAK=2`, `IDEA_QUEUE_MAX_AGE_HOURS=48`, `IDEA_FUTURE_HOURS=1`, `IDEA_IN_FLIGHT_HOURS=49`, `JOB_MAX_AGE_HOURS=48`, `FUTURE_MINUTES=5`, `WINDOW_DAYS_MIN=14`, `WINDOW_DAYS_MAX=92`, `IDEA_READS_REL`(`docs/claude/gemini-idea-reads.jsonl`), `IDEA_READ_SCHEMA="gemini-idea-read-1"`, `EXPECT_DIFF_NAME="expect-diff.json"`, `CHANNEL_NAME="channel.json"`.
- `hold_group`: `idea`면 모델과 상관없이 `"ideas"`. 나머지는 그대로.
- `LIMITS_KEYS`에 `window_days`. `check_limits`: 안 써도 되는 칸은 `trial_ids`와 `window_days` 둘. 지금 검사들의 차례와 까닭 이름은 그대로 두고, `listed`와 `trials`를 다 본 뒤 창 시각을 보기 전에 더한다: `kinds`에 `idea`가 있으면 `kinds == ["idea"]`, `trial_ids`가 비었음, `window_days`가 bool이 아닌 정수 14~92, `expires − approved`가 그 일수 이하여야 하고 `idea`가 없으면 `window_days` 칸이 없어야 한다. 어기면 `LIMITS_SCHEMA`. 돌려주는 dict는 그대로 두고 `window_days`(없으면 None)만 더한다. 보기 파일은 지금처럼 `LIMITS_EMPTY`.
- `trial_window`는 **고치지 않는다**(늘 14일. 다른 종류의 반려 셈이 이것을 쓴다). 새 함수 `idea_window(limits_obj)` → `(시작, 만료)`: 시작 = 만료 − `window_days`. 만료나 `window_days`가 없거나 틀리면 None. 40건 셈과 `channel.json`의 창 시작에만 쓴다.
- `idea_text_sha(task, excerpt)` = `sha256((task + "\n" + excerpt).encode("utf-8"))`. 정규화하지 않는다.
- `idea_rules(job)` → 규칙 이름 집합. `recheck`가 `kind == "idea"`일 때만 더한다. `task + "\n" + excerpt`의 **NFKC 글과 그것의 `fold_text` 사본 둘 다**에서 본다. 하나라도 걸리면 그 이름을 낸다.

| 이름 | 꼴 |
|---|---|
| `IDEA_SYMBOL` · `IDEA_AMOUNT` · `IDEA_DATE` | 견본 `docs/claude/gemini-idea-kind/idea_rules_ascii.py`의 `OK`·`SYMBOL`·`N`·`M`·`AMOUNT`·`BIG`·`LENGTH`·`DATE`와 `rules()`를 **글자 그대로** 옮긴다(이름 앞에 `IDEA_`를 붙이는 것만 다름). 읽기 쉬운 한글판은 같은 폴더 `idea_rules.py` |
| `IDEA_EXTRA` | `files`가 비어 있지 않음, `prev_id`가 있음, `source_note`에 빈칸 아닌 글자 |

  견본의 네 묶음(`BAD` 79 모두 걸림 · `GOOD` 62 모두 지나감 · `GOOD_BUT_CAUGHT` 1 걸림 · `BAD_BUT_PASSES` 26 지나감)을 시험에 글자 그대로 옮긴다. 식을 고쳐야 할 까닭을 찾으면 고치지 말고 보고서 (g)에 적는다.

### C2 `gemini_d2_feeder.py`
- `REST_OK`는 그대로.
- **문지기** `idea_gate(...)`를 만든다. `idea` 후보마다 아래 차례로 보고 처음 걸린 하나를 쓴다. 다른 종류는 이 함수를 지나지 않는다.

**한 글의 차례(`idea`만):** `check_packet` → 걸리면 지금처럼 REJECTED로 끝냄(단 표 1번에 걸리면 먼저 기다림) → 문지기 표 1~12 → `recheck`(기계 검사 포함, 걸리면 지금처럼 REJECTED) → 번호 예약 검사 → 쓰기. 문지기에서 예외가 나면 그 글만 기다림으로 두고(로그 `IDEA_GATE_ERROR`와 예외 이름) 다음 후보로 간다. 한 글의 잘못이 넣기 도구 전체를 멈추게 하지 않는다.

| 차례 | 이름 | 무엇 |
|---|---|---|
| 1 기다림 | `IDEA_SENT_BAD` | `sent.jsonl`에 JSON 객체가 아닌 줄이 있음(빈 줄은 건너뜀) · `jobs\d2-*\sent\job.json`이 있는데 `sent.jsonl`이 없거나 그 번호의 SENT 줄이 없음 · 그 줄에 `text_sha256`이 없는데 사본을 못 읽음 · 이 글의 `share_in\<번호>`가 이미 있음 |
| 2 끝냄 | `IDEA_TOO_OLD` | `created_kst`를 못 읽음 · 48시간 넘게 앞 · 1시간 넘게 뒤 |
| 3 끝냄 | `IDEA_READ_FAIL` | 장부가 바르고, 이 지문의 FAIL 줄이 하나라도 있음(번호 상관없음) |
| 4 끝냄 | `IDEA_DUPLICATE` | 같은 지문으로 나간 번호가 두 개 이상, 또는 하나인데 그 meta의 `status`가 SUCCESS |
| 5 기다림 | `HOLD_FILE`·`HOLD_IDEA_FAIL`·`HOLD_IDEA`·`IDEA_BACKLOG` | `holds()`가 준 것 |
| 6 기다림 | `WINDOW_CLOSED` | `check_limits(limits.json, kinds, now)`가 까닭을 돌려줌 · `kinds`에 `idea` 없음 |
| 7 기다림 | `RUNNER_NOT_READY` | 신호가 없거나 못 읽음 · 30분 넘게 낡음 · 5분 넘게 미래 · `latches`가 목록이 아니거나 비지 않음 · 끝 상태가 `REST_OK`에 없음 · `share_in\STOP`이 있음(파일이든 폴더든) |
| 8 기다림 | `IDEA_META_UNSAFE` | 승인 시각 뒤의 `idea` 답 기록이 아래 안전 칸에 걸림 |
| 9 기다림 | `IDEA_READS_BAD` | 장부에 꼴이 틀린 줄. 바른 줄 = 설계 G2의 다섯 칸(`schema`·`id`·`sha256`·`read_kst`·`verdict`)이 정확히 있고 `schema`가 맞고 `id`가 `ID_RE`, `sha256`이 소문자 64자, `read_kst`가 초까지, `verdict`가 PASS나 FAIL. BOM·모르는 칸·빠진 칸·UTF-8 아님은 틀린 것. 빈 줄은 건너뛰고, 파일이 없으면 줄 0개 |
| 10 기다림 | `IDEA_READ_MISSING` | 이 번호와 지문이 함께 든 PASS 줄이 없음 |
| 11 기다림 | `IDEA_IN_FLIGHT` | SENT인 `idea`에 돌아온 meta가 없고, 보낸 지 49시간이 안 됐거나(시각을 못 읽으면 걸림) `share_out\<번호>`나 `share_out\_archive\<번호>`가 있음 |
| 12 기다림 | `IDEA_WINDOW_CAP` | 창 시작 뒤 보낸 `idea`가 40건 이상(창을 못 읽으면 모두 셈) |

- **안전 칸:** SUCCESS면 `tool_ran`이 False가 아님 · `latched`가 None이 아님 · `integrity_state`가 LOW 아님 · `hook_status`가 OK 아님 · `settings_after_ok`나 `agent_after_ok`가 True 아님 · `job_new_files`가 빈 목록 아님. SUCCESS가 아니면 `tool_ran`이 True · `latched`가 None이 아님 · `settings_after_ok`나 `agent_after_ok`가 False · `integrity_state`가 None도 LOW도 아님. 로그 이름 `IDEA_META_UNSAFE`에 번호를 붙인다.
- **이미 나간 글의 지문** = SENT 줄의 `text_sha256` ∪ 보낸 사본의 `task`·`excerpt`로 셈한 지문(종류 상관없음, 번호로 합침). 지난 창의 아이디어 글은 `counter`로 나갔고 그 칸이 없다.
- **쓰는 차례(`idea`만):** SENT 줄(`text_sha256` 포함) → `share_in`과 `jobs\<번호>\sent`의 파일 → `READY`. 줄을 못 적으면 아무 파일도 쓰지 않는다. 다른 종류의 차례와 줄은 지금 그대로.
- 끝 상태 = 신호의 `phase`가 `end`면 `state`, `start`면 `last_state`(시작 신호의 `state`는 늘 `RUNNING`이고 `REST_OK`에 들어 있으므로 쓰지 않는다). 그 밖의 `phase`는 준비 안 된 것이다. `last_state`가 없으면(옛 실행기) 준비 안 된 것으로 본다.
- '끝냄'은 `sent.jsonl`에 지금의 REJECTED 줄과 같은 꼴(`precheck`에 그 이름)로 적고 그 실행을 끝낸다. '기다림'은 로그 한 줄만 남기고 다음 후보로 간다(뒤의 다른 종류를 막지 않음).
- **`holds()`**: 새 값(승인 시각, 보낸 줄)은 **기본값이 있는 키워드 인자로만** 더한다(기존 시험이 인자 5개와 `window=`로 부름). 창·신호·장부 까닭은 `holds()`에 넣지 않고 문지기에만 둔다(기존 시험 1934행이 결과 전체를 견줌). `idea`에는 30% 규칙 둘(`HOLD_MODEL`·`HOLD_KIND`)과 `BACKLOG_MAX`를 쓰지 않는다. 대신
  - 확인 안 한 SUCCESS 2건 이상 = `IDEA_BACKLOG`(창과 상관없이 모두 셈).
  - 승인 시각(`approved_kst`) 뒤에 끝난 SUCCESS를 끝난 차례(같으면 번호)로 놓고, 마지막 4건이 모두 REJECT면 `HOLD_IDEA`. 확인 안 한 것은 72시간 안이면 빼고, 지났으면 REJECT로 센다. 승인 시각을 못 읽으면 모두 센다.
  - 같은 구간에서 끝난 `idea`(모든 상태)의 마지막 2건이 모두 SUCCESS가 아니면 `HOLD_IDEA_FAIL`. 어느 번호가 `idea`인지는 `sent.jsonl`의 SENT 줄 `kind`로 안다(`META_INVALID`에는 `kind`도 시각도 없다). `ended_kst`가 없거나 못 읽으면 실패로 세고, 차례와 '승인 뒤'는 보낸 시각으로 정한다(그것도 못 읽으면 셈에 넣고 맨 뒤).
  - 차례: `HOLD_FILE` → `HOLD_IDEA_FAIL` → `HOLD_IDEA` → `IDEA_BACKLOG`.
  - 다른 종류가 받는 값은 `idea` 결과가 있든 없든 지금과 같다.
- **`channel.json`**: 실행이 어떻게 끝나든(큐 `STOP`, 잘못된 검수 장부 포함) 마지막에 `workspace/outputs/gemini-d2/channel.json`을 쓴다. 쓰기가 실패해도 종료 코드는 0이고 로그 한 줄. 칸: `schema`("gemini-d2-channel-1") · `kst` · `window`{start_kst, expires_kst, approved_kst, kinds, reason(`OPEN` 또는 `check_limits` 까닭)} · `runner`{kst, state(위의 끝 상태), latches} · `stop`{queue, share_in} · `idea`{hold, meta_unsafe, sent_in_window, unreviewed. `meta_unsafe` = 표 8번에 걸렸는지 true/false(다른 까닭이 먼저 걸려도 늘 적음, 셈하지 못했으면 null). `hold` = 글 하나와 상관없는 까닭(표 1번의 장부 쪽, 5~9·11·12번)을 **큐가 비어 있어도** 표 차례로 보아 처음 걸린 이름, 없으면 null} · `expect_diff`{kst, added, removed}(이름만, 파일이 없으면 null. 실행 글은 옮기지 않음). `expect-diff.json`은 전용 계정이 쓴 파일이다: 링크 아님, 16KB 이하, schema와 꼴, 목록마다 20개·이름마다 120자 이하를 모두 지나지 못하면 문자열 `unreadable`. `STOP`·검수 장부 불량·종류 표 불량·예외로 일찍 끝나 셈하지 못한 칸은 null로 두고 `idea.hold`에 그 끝난 이름(`QUEUE_STOP`·`UNSAFE_LEAK`·`REVIEW_LOG_INVALID`·`KINDS_INVALID`·`FEEDER_EXCEPTION`)을 적는다. 글 내용·지문·카드 번호는 적지 않는다.

### C3 `gemini_d2_runner.py`
- **시작 신호**: `run_once`의 첫 `write_heartbeat`에 지금 걸쇠와 `last_state`를 넣는다. `last_state` = 앞 신호의 `phase`가 `end`면 그 `state`, 그 밖(앞 신호 없음, 못 읽음, `start`로 끝남)은 `UNKNOWN`. 걸쇠 칸은 승인 시각보다 늦은 걸쇠다(한도가 없거나 비었거나 만료되어 승인 시각을 모르면 적힌 걸쇠를 모두). 한도 파일이 **있는데** JSON 객체로 안 읽힘 · 걸쇠 파일이 `LATCH_FILE_BAD` · 읽다 예외, 이 셋이면 `UNREADABLE`을 더한다. 지금 `error_latches`처럼 못 읽었을 때 빈 목록을 주지 않는다(`error_latches` 자체는 그대로 둔다). 끝 신호는 지금 꼴 그대로(칸을 더하지 않음).
- **48시간**: `in_candidates`가 `job.json`의 `feeder_kst`를 읽어 지금보다 48시간 **넘게** 앞이거나 5분 **넘게** 뒤면 뺀다. 못 읽으면 후보로 둔다. `share_out\_archive\<번호>`가 있어도 뺀다. 시각은 `rt.clock()`. 모든 종류. `--preflight`에 `too_old=<수>` 한 줄.
- **보내기 앞 다시 보기**: `_run_body`의 `daily_usage` 뒤 걸쇠를 다시 보는 자리에서 `share_in\STOP`이 있으면 `STOP_SEEN` 걸쇠를 걸고 `LATCHED`로, 한도를 `rt.clock()`의 새 시각으로 다시 읽어 `check_limits`가 까닭을 주면 그 까닭으로, 까닭은 없지만 돌려준 내용이 `gates`가 읽은 것과 하나라도 다르면 `LIMITS_CHANGED`로 끝낸다(걸쇠 아님, 다음 실행이 처음부터 본다). 어느 쪽이든 아무것도 보내지 않는다. 모든 종류.
- **`expect-diff.json`**: `EXPECT_CHANGED` 걸쇠를 건 **뒤에** `share_out\_runner\expect-diff.json`을 쓴다. 대조에 쓴 바로 그 목록으로 만든다(두 번 읽지 않음). 칸: `schema`("gemini-d2-expect-diff-1") · `kst` · `added`·`removed`(목록 이름 → 이름 20개까지, 이름은 120자까지, 늘 바뀌는 알림 작업과 `transient_ok`는 뺌) · `commands`(새로 생긴 Run·RunOnce 이름 → 값 200자까지). 값은 나중에 다시 읽지 않는다: `default_observe`가 Run·RunOnce의 이름과 값을 **한 번에** 읽어 네 목록은 지금 그대로 두고 값은 새 열쇠 `commands`에 담는다(`compare_expect`는 네 목록만 보므로 그대로). `check_expect`가 돌려주는 값은 그대로 두고 본 것을 `rt`에 남겨 쓴다. `commands`가 없거나 글자가 아니면 이름만 적는다. `Runtime`에 새 인자는 더하지 않는다. 이름과 값 모두 진짜 이름 낱말(`dc.mask_words`), 계정 번호(`S-1-…`), `\Users\<이름>`을 가린다. 어디서 예외가 나도 로그 한 줄만 남기고 걸쇠와 끝 상태는 그대로다.
- `compare_expect`의 판단, 걸쇠 열 가지, `gates`의 차례는 바꾸지 않는다.

### C4 자료 파일
- `gemini-d2-kinds.json` 끝에 한 줄: `{"kind": "idea", "grade": "g3", "model": "gemini-4-neon-high", "time_limit_min": 20, "print_timeout": "20m", "hard_timeout_s": 1500, "max_output_chars": 8000, "places": [], "prev_id": false, "starred": false, "input": "일반형 질문 글(사실·숫자·종목 없음)"}`. 앞 열 줄은 바이트 그대로(쉼표 하나만 더함).
- `gemini-d2-limits.example.json`은 고치지 않는다.

### C5 시험 `tests/test_gemini_d2.py` (`F12SourceTests` 앞에 새 클래스들)

기존 단언은 `test_kind_table_matches_prereg_section_one`의 기대 표에 `idea` 한 줄을 더하는 것만 바꾼다. 다른 것을 바꿔야 하면 멈추고 보고한다. 새 시험은 아래를 모두 덮는다(7절 번호).

| 묶음 | 시험할 것 | 7절 |
|---|---|---|
| ⓐ 종류·한도 | `idea` 값 · `["idea"]`에 `window_days` 없음·13·93·"90"·True → 닫힘, 14·92 → 열림 · `["idea","counter"]`·`trial_ids` 있음 → 닫힘 · `idea` 없이 `window_days`만 → 닫힘 · 그 칸도 `idea`도 없으면 지금과 같음 · 만료−승인이 딱 그 일수/1초 넘음 · 창 시작이 승인 시각을 다시 써도 안 움직임 · `idea` 창에서 나머지 열 종류는 모두 `KIND_NOT_ENABLED` | 안전 3 |
| ⓑ 기계 검사 | 견본 네 묶음을 **넣기 도구로 한 번, `in`에 바로 둔 꾸러미로 실행기에 한 번**(실행기는 agy를 부르지 않음) · 전각·닮은 글자·보이지 않는 글자를 섞은 `NVDA`·`30%` · `IDEA_EXTRA` 셋 · 다른 종류는 같은 글이 지금처럼 통과 | 안전 2 |
| ⓒ 문지기 | 표 1~12 하나씩과 차례(여럿이 겹칠 때) · 전문 읽기 여섯(PASS 없음, 지문 다름, 읽은 뒤 고침, FAIL 뒤 PASS, 다른 번호의 PASS, 장부 깨짐) → `in`에 아무것도 안 생김 · 기다림은 번호를 안 태우고 풀리면 나감 · 기다리는 `idea`와 `task`가 글자가 아닌 `idea` 뒤의 다른 종류 글은 나감 · 48시간 되면 끝남 | 완료 2, 안전 1·5 |
| ⓓ 같은 글 | SUCCESS 뒤 새 번호 → 끝냄 · 실패 뒤 한 번은 나가고 세 번째는 끝냄 · 49시간 답 없음 뒤 한 번은 나감(`share_out`에 폴더가 있으면 안 나감) · **답이 보관함(`_archive`)에만 있음 → 49시간이 지나도 새 번호로 안 나감** · **보낸 줄 뒤·파일 쓰는 도중·`READY` 바로 앞에서 죽음** → 다시 안 나감 · `sent.jsonl` 깨진 줄·없음 · 지문 칸이 없는 옛 `counter` 글과 같은 글 → 끝냄 | 완료 2, 안전 8 |
| ⓔ 신호 | 30분 0초와 1초 · 5분 넘게 미래 · 걸쇠가 있는 실행기의 시작 신호에 걸쇠가 있음 · 걸쇠·한도를 못 읽으면 `UNREADABLE` · 직전 실행이 도중에 죽음(`start` → `start`) → `UNKNOWN` · `last_state` 없는 옛 시작 신호 · 한도 파일이 깨짐 · 걸쇠 파일이 깨짐 · 쉬는 상태 일곱 가지(`D2_APP_RUNNING`·`WRONG_ACCOUNT`·`EXPECT_MISSING`·`EXPECT_UNKNOWN`·`LATCHED`·`ERROR`·`LOCKED`) · 만료 시각 앞뒤 1초 → 모두 문지기가 맞게 막음 | 안전 5 |
| ⓕ 멈춤 셈 | 0개 3번은 안 멈춤·4번 멈춤·중간 ADOPT로 끊김 · 72시간 앞뒤의 확인 안 한 답 · 승인 시각을 새로 쓰면 0부터 · 실패 2번 · **`META_INVALID` 두 번 → `HOLD_IDEA_FAIL`** · 안전 칸 하나씩 → `IDEA_META_UNSAFE`, 새 승인으로 풀림 · `idea` 반려 20건이 `counter`를 안 멈춤, `counter` 반려가 `idea`를 안 멈춤 · **`idea` 결과를 섞기 전과 뒤에 다른 열 종류의 `holds()` 값이 똑같음(`window_days`가 든 한도에서도)** | 완료 3, 안전 4·9 |
| ⓖ 48시간 | 8일 전 일감의 결과 폴더가 보관함으로 옮겨져도 후보에 안 뜸 · 시각은 새것인데 보관함에 결과가 있음 · 딱 48시간/1초 넘음 · 5분 넘게 미래 · 멈춘 동안 넣은 일감이 다시 켠 뒤 안 나감 · `feeder_kst`를 못 읽으면 꼴 검사에서 거절 · 사용량을 읽는 사이 `STOP`이 생김·한도가 지워짐·만료됨·agy 지문 칸이 바뀜 → agy를 부르지 않음 | 완료 2, 안전 5 |
| ⓗ 까닭 적기 | 네 목록 각각의 더함·뺌 · 이름과 실행 글의 가림 셋 · 20개·120자·200자 · 쓰기 실패·레지스트리 읽기 실패에도 걸쇠가 먼저 걸려 있음 · `expect-diff`가 링크·16KB 넘음·꼴 틀림 → `unreadable` · `channel.json`이 `STOP`·장부 오류·예외에서도 써지고 실행 글이 없음 · 큐가 비어도 `idea.hold`가 나옴(`IDEA_META_UNSAFE`·`RUNNER_NOT_READY`) · 창이 닫혀 다른 까닭이 먼저 걸려도 `meta_unsafe`가 true | 완료 4, 안전 4 |

## 3. 하지 않는 것
- `gemini_worker.py`·`llm_pilot_common.py`·`gemini-d2-limits.example.json`·모든 ps1·`docs/claude/scheduled-prompts/`·`authority-paths.txt` 고치기, 리팩터링, 모델 이름 규칙(헬륨 몫) 고치기.
- ps1·스케줄러·icacls·agy·진짜 넣기 도구와 실행기 돌리기, `C:\gemini-*` 읽기·쓰기, 큐·HOLD·STOP 파일 만들기·지우기, `python -c`, 시험 지우기·skip, 병합·push.

## 4. 시험 (worktree 루트에서 글자 그대로, 고치기 전에 한 번 재고, 고친 뒤 새 실패 0)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2_box.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_test_only_scheduler_control_plane.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
```

실패하면 실패한 것만 다시 돌리며 고치고, 끝에 일곱 명령을 한 번 모두 돌린다.

## 5. 보고 (worktree `docs/claude/gemini-idea-kind-report.md`)
(a) 기준 커밋과 C1~C5 고친 자리(파일:행) (b) 시험 이름과 ⓐ~ⓗ 대응 (c) 일곱 명령의 앞·뒤 결과 줄 그대로(고치기 전에 이미 실패하는 것이 있으면 이름을 적고 계속하되, 고친 뒤 새로 실패하는 것은 0이어야 함) (d) `git diff <기준> --stat` 그대로 (e) 바꾼 기존 단언 (f) 설계나 이 글과 다르게 한 것과 까닭(없으면 '없음') (g) 남은 걱정. 커밋 1개(ASCII, 200자 이내): `feat(gemini-d2): idea kind with its own gate, holds, 48h job age limit, window_days and expect-diff record (gemini-idea-kind-0102)`. 모델 이름·계정 이름·계좌 숫자를 적지 않는다.
