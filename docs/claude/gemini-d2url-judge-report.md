# gemini-d2url 독립 Judge 보고 (2026-12-16, 읽기 전용)

대상: worktree `.claude/worktrees/gemini-d2url`, 브랜치 `worktree-gemini-d2url`, 커밋 `2a16e86`, 기준 `6095cc7`.
지시문: docs/claude/gemini-d2url-judge-prompt.md, docs/claude/gemini-d2url-builder-prompt.md (본 저장소, 읽기만).
Judge는 Builder와 다른 세션이다. 코드·시험을 고치지 않았고 커밋하지 않았다. ps1·스케줄러·agy·icacls·`python -c`는 실행하지 않았다.

## 판정표

| # | 항목 | 판정 | 근거 |
|---|---|---|---|
| 1 | U1: P3_NARROW만 빠질 수 있음, 다른 규칙은 원래 글, 넓은 검사 변경 0 | PASS | gemini_d2_common.py:514 `gw.precheck_text(ctx.worker_cfg, wide, narrow)`는 그대로 둠. :515-516에서 `P3_NARROW`가 있고 `gw.has_account_shape(strip_web_urls(narrow), True)`가 거짓일 때만 `rules.discard("P3_NARROW")`. P1·P2·P3_WIDE·P4·실명 낱말(:519-522)·크기·이름·kind·manifest는 원래 `narrow`/`wide`를 씀. gemini_worker.py:3044-3045에서 P3_NARROW는 `has_account_shape(narrow_text, True)` 하나에서만 나오므로, 재확인 조건과 원래 조건이 같은 함수이다. docstring :6-7, :481-483은 실제 동작과 맞음 |
| 2 | U2: 정규식이 지시문과 같고, 토큰이 줄을 넘거나 문장부호 뒤 숫자를 삼키는 길 0 | PASS | :84-86 `WEB_URL_RE` 패턴 글자가 지시문 U2 문자열과 같음(scratch 대조 `regex_equal True`). `re.IGNORECASE`. 문자 집합에 `\s`·`,;:()[]'"*@!$`·한글이 없으므로 줄바꿈(`\n`·`\r`·U+2028)과 문장부호에서 토큰이 끝남(아래 7 반례표). 시간 확인: 6만 칸 병적 입력 0.013초 이하 |
| 3 | U3: ⓐ~ⓙ 존재·통과, 지운 시험·skip 0 | PASS | test_gemini_d2.py:279-336. ⓐ test_url_digits_pass_narrow, ⓐ2 test_url_digits_pass_wrapped_and_upper, ⓐ3 test_url_digits_runner_sends(SUCCESS, 호출 1회), ⓑ~ⓖ test_digits_outside_url_still_refused(15 subTest, 지시문 글 모두 있음), ⓗ test_url_in_task_still_wide, ⓘ test_realname_inside_url_still_p1(42행 `Gildong`), ⓙ test_key_shape_inside_url_still_p2. diff는 더하기만(지운 줄 0), skip 0 |
| 4 | 범위 | PASS | `git diff 6095cc7 --stat` = gemini_d2_common.py, test_gemini_d2.py, gemini-d2url-report.md 3개뿐. gemini_worker.py·runner·feeder·kinds·limits·ps1·authority-paths 변경 0. gemini_d2_common.py는 승인 명단(docs/claude/gemini-share-manifest-draft-2026-12-14.md) 표에 없음(파일 grep 0건) → 해시 고정 대상 아님. (authority-paths.txt:85에 들어 있어 수동 경로가 맞음) |
| 5 | 시험 다섯 명령 직접 실행 OK, 소스 ASCII | PASS | 아래 '시험' 절(Judge가 직접 실행). 바뀐 소스·시험의 더한 줄에 비ASCII 0(`grep -P '[^\x00-\x7F]'` 0건). 시험의 한글은 `계좌` escape |
| 6 | 절대 안전 | PASS | diff에 `open(`·`.env`·키움·주문·계좌·정책·상태·일지·원장 경로 0. 새 코드는 정규식 치환과 규칙 하나 빼기뿐. 보내는 글·meta·sent.jsonl은 바뀌지 않음(사본만 검사) |
| 7 | 반례 직접 만들기(주소 밖 계좌번호 꼴이 통과하는 글) | PASS | 아래 반례표. 주소 밖 숫자가 통과한 글 0건 |
| 8 | 실행기와 넣기 도구가 같은 `recheck` | PASS | gemini_d2_runner.py:591 `dc.recheck(job, files(+previous.md), recheck_context(rt, now), kinds)`, gemini_d2_feeder.py:416 `dc.recheck(packet, files, dc.RecheckContext(...), kinds)`. 고친 자리는 `dc.recheck` 안 하나뿐이라 두 쪽 판정 규칙이 같음. 넣기 도구는 실명 가림(masked) 뒤 글을 검사하고 그 글을 보내므로 실행기도 같은 글을 받음 |
| 9 | 새 위험 | 권고(아래) | 1~8 위반 아님 |

## 7. 반례 시도 (scratchpad 스크립트, 시험 파일에 더하지 않음)

`gw.has_account_shape(dc.strip_web_urls(text), True)`로 본 결과(= 고친 recheck의 P3_NARROW 판정). 'orig'는 고치기 전 판정.

| 글 | orig | 고친 뒤 | 뜻 |
|---|---|---|---|
| 주소 뒤 NBSP·폭 없는 빈칸(U+200B)·전각 빈칸·U+2028·`\r` 다음 11자리 | 거부 | 거부 | 토큰 끝남 |
| 주소 뒤 `' " * @ ! $ \| \ ^ ` { < >` 다음 11자리 | 거부 | 거부 | 토큰 끝남 |
| `12345678https://a.com/x`, 숫자 뒤 빈칸 다음 주소 | 거부 | 거부 | 앞 숫자 보존 |
| 주소 두 개 뒤 11자리 | 거부 | 거부 | |
| 주소 뒤 `1101-2345-6789`, `2026-12-16-12345678` | 거부 | 거부 | 하이픈 묶음 보존 |
| `https://a.com:123456/x` | 통과 | 통과 | 원래도 6자리(계좌 꼴 아님) |
| `https://a.c0m/…`, `https://localhost/…`, `hxxps://`, `https:/a.com/` + 11자리 | 거부 | 거부 | 토큰 아님 |
| 주소 뒤 전각 숫자 `１` 다음 11자리 | 거부 | 거부 | 토큰 끝남 |

결론: 주소 **밖**(U2 토큰에 들지 않은 글자)의 계좌번호 꼴이 통과하는 글 0건. 논리 근거: 토큰은 `h`로 시작하고, 꼬리 글자에 숫자와 `-`가 들어 있어 토큰은 숫자·`-`가 아닌 글자에서만 끝난다. 그래서 `_DIGIT_RUN`(gemini_worker.py:1107 `[0-9]+(?:-[0-9]+)*`)이 잡는 숫자 묶음은 토큰과 완전히 겹치거나 완전히 밖에 있고, 밖의 묶음은 빈칸 하나로 바뀐 사본에도 글자 그대로 남는다.

## 9. 권고 (FAIL 아님)

- R1 대소문자 무시(`re.IGNORECASE`)가 유니코드 모드라서 `[A-Za-z]`가 Kelvin 기호(U+212A)·긴 s(U+017F)·점 없는 i(U+0131)·점 있는 I(U+0130)도 받는다. 예: `https://a.com/x` + U+212A + `12345678901`, `http` + U+017F + `://a.com/12345678901`은 토큰 안으로 들어가 통과한다. 정의상 '주소 안'이라 7 위반은 아니지만, 지시문 U2 '뜻'(꼬리 글자는 ASCII 목록뿐)과 어긋난다. 다음 고침 때 `re.IGNORECASE | re.ASCII`로 좁히기를 권한다(지시문 글자 변경이라 같은 수동 경로).
- R2 설계상 남는 위험: 주소 **안** 숫자는 계좌 꼴 검사에서 빠진다. `https://a.com/x?acct=12345678901`, `https://a.com/x%2012345678901`, `https://12345678901.com/`은 통과한다. 공개 파일(캐시·공개 자료)만 대상이고 사장이 받아들인 범위(16:38 '그거 계좌번호 아니야')이지만, 앞으로 넣기 로그에서 P3_NARROW가 빠진 건수를 세어 보기를 권한다.
- R3 IP 주소(`http://10.0.0.1/…`)·스킴 없는 주소·`ftp://`는 그대로 거부된다. 이런 공개 글이 또 막히면 같은 방식으로 따로 판단한다(지금은 고치지 않음이 맞음).

## 시험 (Judge 직접 실행, worktree 루트)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
Ran 98 tests in 48.309s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
Ran 15 tests in 35.581s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
Ran 2 tests in 0.023s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
Ran 174 tests in 266.325s
OK
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
Ran 631 tests in 753.901s
OK
```

검토 완결: 원문 확인 9/9 · 내장 재검토 0회(Judge 자체가 독립 검토) · 미해결 0 (권고 3건) · 자료 시점 2026-12-16 KST 커밋 2a16e86 · 바뀔 조건: 주소 밖 계좌 꼴 숫자가 통과하는 반례가 나오거나, gemini_worker.precheck_text의 P3_NARROW 조건이 has_account_shape 밖으로 늘면 다시 본다.

VERDICT: PASS
