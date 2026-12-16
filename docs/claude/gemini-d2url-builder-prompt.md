---
id: gemini-d2url-builder-prompt
title: "gemini-d2 재검사 — 공개 파일 속 http(s) 웹 주소 숫자를 계좌 모양(P3 좁은) 검사에서 빼기 — gemini-d2url"
date: 2026-12-16
class: "authority(안전 검사 규칙), 수동 경로(CLAUDE.md 152~155행 Manual route). 사장 착수 카드(같은 날 1회) 뒤 Builder worktree → 별도 읽기 전용 Judge → 사장 PowerShell 병합 → 사장 관리자 창 재등록. Builder는 ps1·작업 스케줄러·icacls·agy를 실행하지 않는다."
source: "2026-12-16 16:30:01 KST 넣기 로그 'REJECTED d2-20261216-01_P3_NARROW'(캐시 글 끝 에펨코리아 주소의 document_srl 11자리) · 사장 16:38 '그거 계좌번호 아니야'·16:39 '고치는 개발 진행해줘' · gemini_d2_common.py recheck 462~506행(499행 gw.precheck_text) · gemini_worker.py has_account_shape 3003~3025행·_DIGIT_RUN 1107행 · 안전 교차 검토 docs/claude/gemini-d2-auto-xreview-2026-12-15.md 93행"
authority: "권한 표지 4종 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드 쓰기 없음 · agy 실행 없음 · Windows 작업·계정·ACL 변경 없음 · gemini_worker.py 수정 없음"
---

## 원인

```
캐시 글(.md) 끝 줄: https://www.fmkorea.com/index.php?mid=stock&document_srl=10490169180&...
  ↓ recheck(gemini_d2_common.py 494행) — 파일 글은 좁은 검사
gw.precheck_text → has_account_shape(narrow, True): 8자리 이상 숫자 줄 → P3_NARROW
  ↓
넣기 도구 REJECTED (보냄 0). 사이트 글 번호일 뿐 계좌번호 아님(사장 확인)
```

## 기준

- worktree `gemini-d2url`, 브랜치 `worktree-gemini-d2url`, 기준 = 본 저장소 codex/master-recovery-expansion `6095cc704ef3bb0c15d59c3f8a2054c2ad797cd3`. 이 지시문은 본 저장소 경로에서 읽기만 한다(커밋 전일 수 있음).

## 고칠 것 (이 목록 밖은 고치지 않는다)

### U1 recheck — P3_NARROW만 주소 숫자 빼고 다시 보기
- `gemini_d2_common.py` `recheck`: 지금처럼 `gw.precheck_text(ctx.worker_cfg, wide, narrow)`를 부른 뒤, 결과에 `P3_NARROW`가 있으면 `narrow`에서 U2 웹 주소 토큰을 빈칸 하나로 바꾼 글로 `gw.has_account_shape(<바꾼 글>, True)`를 다시 부른다. 거짓이면 `P3_NARROW`만 뺀다. 참이면 그대로 둔다.
- 다른 규칙(P1_WIDE·P1_NARROW·P2_*·P3_WIDE·P4_WIDE·실명 낱말·크기·이름·kind·manifest)은 **원래 글**(주소 포함)로 본다. 넓은 검사(task·excerpt)는 바꾸지 않는다 — task에 주소 숫자가 있으면 지금처럼 `P3_WIDE`.
- 함수 하나(예: `strip_web_urls(text)`)와 정규식 상수 하나로 둔다. 소스는 ASCII만(주석 영어). 모듈 머리 docstring(6행)과 `recheck` docstring(465~466행)의 "precheck_text as it is" 뜻 문장을 사실대로 고친다(P3_NARROW 재확인 한 줄 덧붙임).

### U2 웹 주소 토큰 꼴 (좁게 고정, 이 글자 그대로)
- 정규식(대소문자 무시): `https?://(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}(?::[0-9]{1,5})?(?![A-Za-z0-9-])(?:[/?#][A-Za-z0-9\-._~/?#&=%+]*)?`
- 뜻: 스킴 + 글자가 든 도메인 이름(마지막 칸이 알파벳 → IP 주소는 토큰 아님) + 선택 포트(바로 뒤에 글자·숫자가 붙으면 토큰 아님) + `/`·`?`·`#`로 시작하는 꼬리. 꼬리 글자는 `A-Z a-z 0-9 - . _ ~ / ? # & = %` `+`뿐이다. 쉼표·세미콜론·콜론·괄호·대괄호·따옴표·`* @ ! $`·한글·빈칸에서 토큰이 끝난다(그 뒤 숫자는 주소 밖).
- `www.`로 시작하지만 `http`가 없는 글, `//host/…`, `file://`, `ftp://`는 토큰이 아니다.
- 토큰은 빈칸 하나로 바꾼다(양쪽 숫자가 이어 붙지 않게). 바꾸는 것은 P3_NARROW 재확인용 사본뿐이다. 보내는 글·meta·sent.jsonl에는 아무것도 더하거나 빼지 않는다(결과 칸 늘리지 않음).

### U3 시험 (`tests/test_gemini_d2.py` F2RecheckTests 236행 부근, 기존 도우미 `check` 242행·`put_in` 121행·`run` 140행)
P3_NARROW 없음(통과):
- ⓐ 공개 파일에 `https://www.fmkorea.com/index.php?mid=stock&document_srl=10490169180&search_keyword=x` 한 줄.
- ⓐ2 같은 주소를 `<…>`로 감쌈, `[t](…)` 마크다운 링크, 대문자 `HTTPS://WWW.FMKOREA.COM/10490169180`.
- ⓐ3 실행기 길: 주소 든 파일 일감을 `put_in` → `run()` → `SUCCESS`, 가짜 agy 호출 1회.
P3_NARROW 있음(그대로 거부):
- ⓑ 같은 11자리가 주소 밖(`document 10490169180`).
- ⓒ 주소 뒤 빈칸·탭·줄바꿈 다음 12자리, 주소 뒤 빈칸 다음 `110-123-456789`.
- ⓓ 주소 뒤 한글이 붙고 이어 8자리(`https://a.com/x계좌12345678`). 시험 소스에서 한글은 `계좌` escape, 파일 바이트는 `"…".encode("utf-8")`.
- ⓔ IP 주소(`http://10.0.0.1/12345678901`).
- ⓕ 스킴 없는 `www.fmkorea.com/10490169180`, `ftp://a.com/10490169180`.
- ⓖ 문장부호로 붙은 주소 밖 숫자: `https://a.com/x,12345678901,abc`, `[link](https://a.com/x)12345678901`, `(https://a.com/x)110-123-456789`, `https://a.com/x;acct=12345678901`, `https://a.com12345678901`, `https://a.com:12345678`.
다른 규칙은 그대로:
- ⓗ task에 ⓐ 주소 → `P3_WIDE` 있음(일감 거부).
- ⓘ 주소 안 실명 낱말: `https://a.com/Gildong/10490169180` → `P1_NARROW` 있음, `P3_NARROW` 없음(시험 실명 낱말 42행 중 빈칸 없는 낱말).
- ⓙ 주소 안 P2 키 꼴: `gw.P2_KEY_SHAPES`에서 주소 글자만으로 된 원소를 골라 주소에 넣음 → `P2_NARROW` 있음, `P3_NARROW` 없음. 그런 원소가 없으면 보고 (e)에 그렇다고 적고 이 시험은 빼지 않고 원소 하나를 주소 바로 뒤 빈칸 다음에 두어 `P2_NARROW`만 확인.
- 기존 257행 단언(`number 123456789012` → P3_NARROW)은 그대로. 기존 단언은 지우지 않는다(바꿔야 하면 반대 뜻으로 다시 씀).

## 하지 않는 것
- `gemini_worker.py`(글 창구) 수정, `has_account_shape`·`_DIGIT_RUN` 수정, kind 표·limits·등록 ps1·실행기 흐름 변경.
- ps1·스케줄러·icacls·agy 실행, `python -c`, 시험 지우기·skip.

## 시험 (worktree 루트에서 글자 그대로, 모두 OK)

```
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_d2.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_worker.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_gemini_sub4d.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_dev_pipeline.py"
python -m unittest discover -s manage-us-stock-strategy/tests -p "test_language_contract.py"
```

## 보고 (worktree `docs/claude/gemini-d2url-report.md`)
(a) U1~U3 고친 자리(파일:행) (b) 새 시험 이름 (c) 시험 다섯 명령 결과 줄(직접 실행 출력 그대로, '예상'·'미실행' 문장 금지) (d) `git diff 6095cc7 --stat` 출력 그대로 (e) ⓙ에 쓴 P2 원소(이름만, 값은 적지 않음)와 고른 이유. 해시 값은 적지 않는다. 커밋 1개(ASCII, 200자 이내, `fix(gemini-d2): recheck ignores digits inside http(s) web addresses for the narrow account-shape rule only (gemini-d2url)` 꼴).

## Judge 확인 항목
1. U1: P3_NARROW만 재확인으로 빠질 수 있고, 다른 규칙은 원래 글로 판정. 넓은 검사 변경 0.
2. U2: 정규식이 지시문 글자와 같음. '주소 밖' = U2 토큰에 들지 않은 글자. 토큰이 줄을 넘거나 문장부호 뒤 숫자를 삼키는 길 0.
3. U3: ⓐ~ⓙ 존재·통과, 지운 시험·skip 0.
4. 범위: `git diff 6095cc7 --stat`이 gemini_d2_common.py·test_gemini_d2.py·보고서 밖 0. gemini_worker.py·runner·feeder·kinds·limits·ps1·authority-paths 변경 0. gemini_d2_common.py가 승인 명단(manifest 29행) 해시 고정 대상이 아닌지 확인.
5. 시험 다섯 명령 직접 실행 OK. 소스 ASCII.
6. 절대 안전: 주문·키움·계좌·정책·상태·일지·원장 접근 0, 비밀·토큰 파일 경로를 여는 새 코드 0.

## 재검토 기록
- 조언 기록: docs/claude/gemini-d2url-proposal-2026-12-16.md 5절.
