---
id: ceo-view-builder-prompt
title: "회사 운영 대시보드 자료를 관제판에서 통째로 다시 뽑는 스크립트를 저장소에 넣기 — ceo_view_extract.py + 시험 — ceo-view"
date: 2026-12-01
class: "general(읽기 전용 표시 도구 1개와 그 시험. 코어·정책·주문·예약 경로와 무관). 개발 큐 general: Builder → Judge → READY_TO_MERGE면 dev-merge"
source: "사장 결정 ceo-view-1201 2026-12-01 09:14:04 KST(사장실 스레드, active-decisions.md 83행) '사장 전용 회사 운영 대시보드가 따로 있었으면'. 설계 docs/claude/ceo-view-design-2026-12-01.md 4·11·12절. 시범판은 사장실 스레드가 Library에서 돌려 2026-12-01 09:27 KST 첫 화면을 게시함(sha256 ae742f8bd98fc5400166fc35cf223eaf5f2a283e479d482229ec61ec91b96e13, 아래 '시범판 원문'과 같음). 다시 뽑는 절차 docs/claude/ceo-view-refresh.md"
authority: "권한 표지 줄 변경 없음 · 키움 호출 없음 · 정책·상태·일지·원장·카드·예약 지시문 쓰기 없음 · 비밀 파일 읽지 않음 · 네트워크 없음"
---

## 목표
- 아래 '시범판 원문'을 저장소 스크립트 `manage-us-stock-strategy/scripts/ceo_view_extract.py`로 넣고, 동작을 고정하는 시험을 붙인다.
- 동작(입력 읽기·출력 JSON 모양·필드 이름·가림 규칙·종료 코드·표준 출력 `OK rows=… open=… out=…`)은 시범판과 **같게** 둔다. 새 기능을 넣지 않는다.
- 바꿔도 되는 것은 둘뿐: ① 저장소 scripts/ 관례대로 파일을 ASCII로 — ASCII가 아닌 글자 전부(한글·`₩`·`…`)를 `\uXXXX` 이스케이프로 바꾼다. 정규식의 `r` 접두사는 그대로 둔다(re가 `\uXXXX`를 해석). ② docstring의 Design 줄에 이 지시문 id를 더함.
- 같은 입력에서 `rows` 전체와 meta 앞 4개 값은 시범판과 같아야 한다. meta의 sha256·코드 본문 2개는 파일이 바뀌므로 달라진다.

## 바꿀 파일 (이 3개만)
- manage-us-stock-strategy/scripts/ceo_view_extract.py (새 파일)
- manage-us-stock-strategy/tests/test_ceo_view_extract.py (새 파일)
- docs/claude/ceo-view-report.md (새 파일, LF, 보고)

## 먼저 읽을 것 (고치지 않는다)
- docs/claude/ceo-view-design-2026-12-01.md 4절·11절 · docs/claude/ceo-view-refresh.md 2절(이 스크립트를 누가 어떻게 돌리는지)
- docs/claude/dev-dashboard-protocol.md 3절 '사장 보기 칸'(line·result·resultTag·recheckDate·recheckWhat 뜻)
- manage-us-stock-strategy/tests/test_event_calendar.py 1~30행(시험이 scripts를 sys.path에 넣는 관례)

## 지켜야 할 것
1. 허용 파일 3개 밖은 손대지 않는다.
2. 스크립트는 `--out` 한 파일만 쓴다. 저장소·관제판·네트워크·키움·하위 프로세스를 쓰지 않는다. `auto_core` 등 다른 저장소 모듈을 불러오지 않는다(표준 라이브러리만).
3. 시험은 임시 폴더의 가짜 작업 파일만 쓴다. 실제 관제판 내용·회사 자료를 시험에 넣지 않는다. 시험 자료에 실제 잔고·수량·계좌 값을 쓰지 않는다(가림 시험용 숫자는 지어낸 값).
4. git은 status·diff·log만. commit·push·병합 없음.
5. 판단이 안 되면 BLOCKED.md(첫 줄 = 이유)를 쓰고 멈춘다.

## 시험 (test_ceo_view_extract.py, 예: `CeoViewExtractTests`)
- (가) 모양: 임시 `<in>/tasks/a.json`·`b.json`(+`meta/board.json`)으로 `main(["--in",…,"--out",…,"--now","2026-12-01T09:00:00+09:00"])` → 0을 돌려주고, 출력에 `rows`(id 순)·`meta` 라벨 6개(시범판 순서)가 있다. `meta`의 sha256 값이 스크립트 파일 실제 sha256과 같다. tasks 폴더가 비면 2.
- (나) 문서 감싸기: 작업 파일이 `{"data": {...}, "version": n}` 모양이어도 같은 행이 나온다.
- (다) 줄기: `line`이 다섯 줄 중 하나면 그대로·lineSet true. 없거나 엉뚱하면 stream 대응표(policy·cards·strategy→전략, recon→실행, external→눈, system→체력, 그 밖→체력)·lineSet false.
- (라) 끝난 날: status done이고 doneAt 있으면 그 날짜·doneAtGuess false, doneAt 없으면 updatedAt 날짜·doneAtGuess true. 열린 작업은 doneAt null이고 ask·next가 나오며, 끝난 작업은 ask·next null.
- (마) 가림(지어낸 값): `$1,234.56`·`3만원`·`잔고 9,876.5`·`수량 12`·`150주` → `[금액]`/`[수량]`/`[숫자]`로 바뀐다. `20주`·`52주 신고가`·`2026`년·`v3.12.17`·`cmsg_01ABC123`·커밋 해시 `0bd3dee`·`12건`·`3단계`는 그대로 남는다.
- (바) resultTag가 세 값(기대대로·다름·아직 모름) 밖이면 null. recheckDate는 날짜만.
- (사) 위생(ast·소스): 파일이 ASCII, 최상위에 표준 라이브러리 import만, `open(`의 쓰기 모드는 `a.out` 한 곳뿐, `subprocess`·`socket`·`urllib`·`requests` 없음.
- Builder 시험 명령(이 글자 그대로): `python -m unittest discover -s manage-us-stock-strategy/tests -p "test_ceo_view_extract*.py"`. 전체 시험은 돌리지 않는다.

## 보고 docs/claude/ceo-view-report.md
- (a) 새 파일 2개 줄 수·시범판과 다른 점(ASCII 이스케이프 외 없어야 함) · (b) 시험 결과 마지막 3줄 · `git diff --stat`
- (c) 병합 뒤 할 일(사장실이 함): 새 파일을 Library에 놓고 **그 Library 사본의** sha256을 ceo-view-refresh.md 1절에 적음(작업 폴더 사본은 줄바꿈 때문에 다를 수 있음). 대시보드 meta의 sha 줄도 다음 뽑기부터 그 값.
- (d) 확인 필요: 가림 규칙은 글자 규칙이라 새 표기(예: 다른 통화 기호)를 놓칠 수 있다.
- 수량·금액·URL·권한 표지 문자열을 적지 않는다.

## 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 — 선 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| ceo-view.json(rows·meta) — 관제판 tasks 사본, 금액·수량 가림 | 사장실 코디네이터(그날 첫 답 전)·관제판을 바꾼 대화형 세션(끝날 때)이 클라우드 셸에서 실행 — `docs/claude/ceo-view-refresh.md:14-15`, 실행 순서 `ceo-view-refresh.md:26-38`, 사장 결정 `docs/claude/ceo-view-design-2026-12-01.md:208`. 예약 없음 | 회사 운영 대시보드의 자료 칸 `datasets/ops` 1개가 읽음(`ceo-view-refresh.md:10`). 화면 칸 구성은 `ceo-view-design-2026-12-01.md:100-106`(1판 이름 — 줄기 수는 `docs/claude/dev-dashboard-protocol.md:50`의 5개가 현행) | 표시만 — 사장이 회사 흐름을 한 장에서 봄. 결정·주문·관제판 쓰기 없음(`docs/claude/active-decisions.md:83` ceo-view-1201 '하지 않음') | 뽑지 않으면 화면 머리에 '낡음'(24시간) — `ceo-view-refresh.md:17`·`ceo-view-design-2026-12-01.md:209`. 뽑기 실패는 코디네이터 첫 답 1줄 — `ceo-view-refresh.md:38` | 연결(대화형 세션 손). 자동 갱신은 끊김 — `ceo-view-design-2026-12-01.md:212`(3단계 예약 변경 승인으로 메움, 이번 범위 밖) |
| 관제판 사장 보기 칸(line·result·resultTag·recheckDate·recheckWhat) | 작업을 바꾸는 대화형 세션 — `docs/claude/dev-dashboard-protocol.md:47-53`(칸 뜻)·`:65`(done 때 채움) | 이 스크립트 `manage-us-stock-strategy/scripts/ceo_view_extract.py`의 `row()`가 행으로 옮김(이번 diff 안) | 위와 같음 | 결과 칸이 빈 끝난 일은 화면 '끝난 일'에 경고 표시(화면 문구는 대시보드 페이지 안, 저장소 원문 행 없음 — 확인 필요). 4주 판정이 채움 80%를 셈 — `ceo-view-design-2026-12-01.md:166-169` | 연결 |

## Judge 확인 항목
1. diff가 허용 파일 3개뿐이다. 스크립트가 시범판과 동작이 같다(차이는 ASCII 이스케이프·docstring 한 줄).
2. 스크립트가 `--out` 밖에 쓰지 않고, 네트워크·하위 프로세스·저장소 모듈 불러오기가 없다. 파일이 ASCII다.
3. 시험이 임시 폴더만 쓰고 (가)~(사)를 덮는다. 시험 자료에 실제 계좌 값이 없다.
4. 새 실패 0. 보고서 (a)~(d) 있음.
5. 연결표 ②③⑤의 원문 행 대조(적힌 파일:줄을 읽어 칸 내용과 맞는지).

```dev-run
{"task_id": "ceo-view", "class": "general", "builder_model": "opus", "builder_effort": "high", "max_turns": 40, "builder_timeout_min": 25, "allowed_paths": ["manage-us-stock-strategy/scripts/ceo_view_extract.py", "manage-us-stock-strategy/tests/test_ceo_view_extract.py", "docs/claude/ceo-view-report.md"], "target_tests": ["test_ceo_view_extract*.py"], "commit_message": "feat(ceo-view): add read-only ceo_view_extract.py that rebuilds the CEO operations dashboard data from a dev-board dump, with masking tests (ceo-view)"}
```

## 조언 기록
- 조언(Fable) 8건 — 결론 바뀜 3(연결표 ②③⑤ 파일:줄, ③ 칸 근거, Judge 5번·인용 문서 함께 커밋) · 정정 4(ASCII 범위·출력 같음 범위·refresh 충돌 때 새 자산 지우기·sha 기준 사본) · 확인 필요 1(refresh 승인 창 — refresh 0절에 적음) · 미반영 1(board.json `data` 감싸기: 실제 out_dir 저장본은 감싸지 않음, 시범 화면 meta '관제판 마지막 갱신' = 2026-11-27T16:45 정상) (120k 토큰, 2분 16초). 이 기록은 ceo-view-refresh.md에도 해당.

## 시범판 원문 (Library 사본, sha256 ae742f8bd98fc5400166fc35cf223eaf5f2a283e479d482229ec61ec91b96e13)

````python
#!/usr/bin/env python3
"""ceo_view_extract.py - rebuild the CEO company-operations dashboard data file from the dev board.

Input : a folder written by ArtifactData list/out_dir of the dev board
        (<in>/tasks/<id>.json, optional <in>/meta/board.json).
Output: one JSON file {rows, meta} for the Dashboard artifact dataset "ops".
Read only. Writes only --out. No network, no repo reads, no broker access.
Money amounts, share counts and other bare numbers >= 100 in free text are masked as [금액] / [수량] / [숫자].
Design: docs/claude/ceo-view-design-2026-12-01.md sections 4 and 11.
"""
import argparse, datetime as dt, glob, hashlib, json, os, re, sys

LINES = ["실행", "전략", "배움", "체력", "눈"]
# fallback when a task has no `line` yet (older done tasks): machine stream -> line
STREAM_TO_LINE = {"policy": "전략", "recon": "실행", "cards": "전략",
                  "strategy": "전략", "external": "눈", "system": "체력"}
TAGS = ["기대대로", "다름", "아직 모름"]
OPEN = {"active", "waiting", "decision", "blocked", "planned", "paused", "scheduled"}
KST = dt.timezone(dt.timedelta(hours=9))

MONEY = [
    re.compile(r"[$₩]\s?\d[\d,]*(?:\.\d+)?"),
    re.compile(r"\d[\d,]*(?:\.\d+)?\s?(?:만원|억원|억|원|달러|USD|KRW)(?![가-힣])"),
]
SHARES = re.compile(r"(?<![\d.])(\d{2,}(?:,\d{3})*)\s?주(?!\s?(?:신고가|신저가|동안|하한|미달|뒤|창|빈도|일몰|넘게|간|차|마다|째))")
QTY = re.compile(r"수량\s?\d[\d,]*")
MONEYWORD = re.compile(r"(잔액|잔고|평가액|주문가능액|예수금|고점|금액|정산|원금)\s?[:=]?\s?\d[\d,]*(?:\.\d+)?")
# any other bare number >= 100 (balances, prices, share counts) except years, versions and counted units
BIGNUM = re.compile(r"(?<![A-Za-z0-9_.,:/-])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d{3,}(?:\.\d+)?)(?![\d.,:/-]?\d)(?![A-Za-z_])(?!\s?(?:건|개|행|자|세션|일|년|월|%|분|초|시|번|회|줄|쪽|바이트|B\b|KB|MB|원|종목|명|차|단계|판|호|장|쌍|줄기|줄로))")


def _big(m):
    v = m.group(1)
    if re.fullmatch(r"20\d\d", v):
        return v
    return "[숫자]"


def mask(s):
    if not isinstance(s, str):
        return None
    for rx in MONEY:
        s = rx.sub("[금액]", s)
    s = SHARES.sub(lambda m: "[수량]" if int(m.group(1).replace(",", "")) >= 30 else m.group(0), s)
    s = QTY.sub("수량 [수량]", s)
    s = MONEYWORD.sub(lambda m: m.group(1) + " [금액]", s)
    s = BIGNUM.sub(_big, s)
    return s


def cut(s, n):
    s = mask(s)
    if s is None:
        return None
    s = " ".join(s.split())
    return s if len(s) <= n else s[: n - 1] + "…"


def day(v):
    if not isinstance(v, str) or len(v) < 10:
        return None
    try:
        return dt.date.fromisoformat(v[:10]).isoformat()
    except ValueError:
        return None


def row(tid, t):
    status = t.get("status") or "?"
    line = t.get("line") if t.get("line") in LINES else None
    r = t.get("resume") if isinstance(t.get("resume"), dict) else {}
    tag = t.get("resultTag") if t.get("resultTag") in TAGS else None
    is_open = status in OPEN
    return {
        "id": tid,
        "name": cut(t.get("plain") or t.get("title") or tid, 160),
        "title": cut(t.get("title"), 160),
        "why": cut(t.get("why"), 320),
        "status": status,
        "open": is_open,
        "line": line or STREAM_TO_LINE.get(t.get("stream") or "", "체력"),
        "lineSet": bool(line),
        "stream": t.get("stream"),
        "doneAt": (day(t.get("doneAt")) or day(t.get("updatedAt"))) if status == "done" else None,
        "doneAtGuess": status == "done" and not day(t.get("doneAt")),
        "updatedAt": day(t.get("updatedAt")),
        "deadline": day(t.get("deadline")),
        "ask": cut(t.get("ask"), 200) if is_open else None,
        "next": cut(t.get("next"), 240) if is_open else None,
        "resumeType": r.get("type"),
        "resumeDate": day(r.get("date")),
        "resumeAfter": ",".join(r.get("after") or []) or None,
        "doc": t.get("doc") if isinstance(t.get("doc"), str) and len(t.get("doc")) < 200 else None,
        "result": cut(t.get("result"), 240) if t.get("resultTag") or t.get("result") else None,
        "resultTag": tag,
        "recheckDate": day(t.get("recheckDate")),
        "recheckWhat": cut(t.get("recheckWhat"), 200),
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--now", help="KST ISO time of the board read (default: now)")
    a = ap.parse_args(argv)
    files = sorted(glob.glob(os.path.join(a.inp, "tasks", "*.json")))
    if not files:
        print("NO_TASKS: " + a.inp, file=sys.stderr)
        return 2
    rows = []
    for f in files:
        with open(f, encoding="utf-8") as fh:
            t = json.load(fh)
        t = t.get("data", t) if isinstance(t.get("data"), dict) else t
        rows.append(row(os.path.basename(f)[:-5], t))
    rows.sort(key=lambda x: x["id"])
    board = {}
    bp = os.path.join(a.inp, "meta", "board.json")
    if os.path.exists(bp):
        with open(bp, encoding="utf-8") as fh:
            board = json.load(fh)
    now = a.now or dt.datetime.now(KST).replace(microsecond=0).isoformat()
    with open(os.path.abspath(__file__), "rb") as fh:
        code = fh.read()
    meta = [
        {"label": "기준 시각(KST)", "value": now},
        {"label": "관제판 마지막 갱신", "value": board.get("updatedAt") or "확인 필요"},
        {"label": "작업 수", "value": str(len(rows))},
        {"label": "열린 일", "value": str(sum(r["open"] for r in rows))},
        {"label": "뽑은 스크립트 sha256", "value": hashlib.sha256(code).hexdigest()},
        {"label": "ceo_view_extract.py", "value": code.decode("utf-8"), "type": "code", "lang": "python"},
    ]
    out = {"rows": rows, "meta": meta}
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    print("OK rows=%d open=%d out=%s" % (len(rows), sum(r["open"] for r in rows), a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
````
