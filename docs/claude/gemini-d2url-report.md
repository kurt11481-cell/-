# gemini-d2url Builder 보고 (2026-12-16)

기준: codex/master-recovery-expansion `6095cc7`, worktree `.claude/worktrees/gemini-d2url`, 브랜치 `worktree-gemini-d2url`.
지시문: docs/claude/gemini-d2url-builder-prompt.md (본 저장소, 읽기만).

## (a) 고친 자리

- U1 `manage-us-stock-strategy/scripts/gemini_d2_common.py:515-516` — `recheck`에서 `gw.precheck_text` 뒤, `P3_NARROW`가 있을 때만 `gw.has_account_shape(strip_web_urls(narrow), True)`로 다시 보고 거짓이면 `P3_NARROW`만 뺀다. 다른 규칙(P1·P2·P3_WIDE·P4·실명 낱말·크기·이름·kind·manifest)과 넓은 검사(task·excerpt)는 원래 글 그대로.
- U1 docstring: 모듈 머리 `:6-7`, `recheck` docstring `:481-483` (P3_NARROW 재확인 문장 덧붙임).
- U1 함수 `strip_web_urls` `:469-471` (토큰을 빈칸 하나로 바꾼 사본을 돌려줌; 보내는 글·meta·sent.jsonl은 건드리지 않음).
- U2 정규식 상수 `WEB_URL_RE` `:81-86` — 지시문 글자 그대로, `re.IGNORECASE`. 소스 ASCII, 주석 영어.
- U3 `manage-us-stock-strategy/tests/test_gemini_d2.py:279-336` (F2RecheckTests 안, 기존 도우미 `check`·`put_in`·`run` 사용). 기존 단언(257행 부근 `number 123456789012` → P3_NARROW 포함) 지우거나 바꾼 것 없음, skip 없음.

## (b) 새 시험 (F2RecheckTests)

| 시험 | 덮는 항목 |
|---|---|
| test_url_digits_pass_narrow | ⓐ fmkorea 주소 한 줄 → P3_NARROW 없음(규칙 0개) |
| test_url_digits_pass_wrapped_and_upper | ⓐ2 `<…>`, `[t](…)`, 대문자 HTTPS |
| test_url_digits_runner_sends | ⓐ3 put_in → run → SUCCESS, 가짜 agy 호출 1회 |
| test_digits_outside_url_still_refused | ⓑ ⓒ ⓓ ⓔ ⓕ ⓖ (15개 subTest, 모두 P3_NARROW 있음) |
| test_url_in_task_still_wide | ⓗ task 속 주소 → P3_WIDE |
| test_realname_inside_url_still_p1 | ⓘ 주소 안 실명 낱말 → P1_NARROW 있음, P3_NARROW 없음 |
| test_key_shape_inside_url_still_p2 | ⓙ 주소 안 P2 키 꼴 → P2_NARROW 있음, P3_NARROW 없음 |

## (c) 시험 다섯 명령 (worktree 루트, 직접 실행 출력)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 98 tests in 45.714s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
Ran 631 tests in 723.906s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
Ran 15 tests in 30.441s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 231.706s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 1.122s
OK
```

(test_gemini_worker.py는 첫 실행에서 출력 끝을 잘라 요약 줄이 안 보여, 같은 명령을 한 번 더 돌려 요약 줄을 받았다. 위 줄이 그 두 번째 실행의 출력이다. 첫 실행도 종료 코드 0.)

## (d) git diff 6095cc7 --stat

```
 docs/claude/gemini-d2url-report.md                 | 64 ++++++++++++++++++++++
 .../scripts/gemini_d2_common.py                    | 21 ++++++-
 manage-us-stock-strategy/tests/test_gemini_d2.py   | 59 ++++++++++++++++++++
 3 files changed, 142 insertions(+), 2 deletions(-)
```

## (e) ⓙ에 쓴 P2 원소

- `gw.P2_KEY_SHAPES`에서 주소 꼬리 글자(`A-Z a-z 0-9 - . _ ~ / ? # & = % +`)만으로 된 원소를 시험 안에서 걸러 그 첫 원소(튜플 0번)를 썼다. 이유: 주소 토큰 안에 들어가야 "주소 안이라도 P2는 원래 글로 본다"를 확인할 수 있고, 값을 시험에 적지 않고 상수에서 고르므로 상수가 바뀌어도 시험이 따라간다. 조건에 맞는 원소가 있어 대체 경로(주소 뒤 빈칸)는 쓰지 않았다.

## 범위·안전

- 바꾼 파일: gemini_d2_common.py, test_gemini_d2.py, 이 보고서. gemini_worker.py·runner·feeder·kinds·limits·ps1·authority-paths 변경 없음.
- ps1·스케줄러·icacls·agy·`python -c` 실행 없음. 키움·주문·계좌·정책·상태·일지·원장 접근 없음. 비밀 파일 경로를 여는 새 코드 없음.
