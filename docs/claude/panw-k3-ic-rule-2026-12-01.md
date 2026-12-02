# 통합 점검 규칙 v3.12.22 — 상품 승인 목록에 PANW 추가 (panw-k3 후속)

- 날짜: 2026-12-01 KST
- 근거: 사장 직접 입력 "PANW 신규 매수 상품 승인(K3) 진행해" 2026-11-28 15:17:27 KST, 착수 카드 2026-12-01 09:14:25 KST, 정책 병합 커밋 2a7bd9d 10:34:12 KST(docs/claude/panw-k3-proposal-2026-11-28.md, panw-k3-judge-report.md PASS), 사장 직접 입력 "지금 통합 점검 목록에 넣어줘" 2026-12-01 10:43 KST(내일 코어 확인 전에 넣기).
- 상태: 적용 2026-12-01 10:53 KST(사장 직접 입력 10:46:50 → 비서실 교체, 아래 '적용 기록'). 남은 확인: 12/02 06:40 첫 실행.

## 왜

자동 운영 코어(auto_core_tickets.py 61행 APPROVED_BUY)는 2a7bd9d부터 PANW를 신규 매수 승인 상품으로 본다. 통합 점검 규칙 134행 상품 승인 목록에는 아직 없어서, 그대로 두면 아침 점검 표의 PANW 행 ②가 "막힘 — 상품 승인 없음"으로 나와 코어와 어긋난다.

## 바꾸는 것 (두 파일, 그 밖은 그대로)

1. 규칙 파일 새 판 docs/claude/integrated-check-prompt-v3.12.22-2026-12-01.txt
   - v3.12.21과 다른 곳은 134행 한 곳 + 1행 머리말: `PLTR·CRWD(2026-11-20 사장 결정 swing-k3-1120, 정책 커밋 3815698)` 뒤에 `·PANW(2026-11-28 사장 결정 panw-k3-1128, 정책 커밋 2a7bd9d)` 추가.
   - 줄 수 407 그대로(로더의 줄 번호 구간 54~157·161~173·174~175·176~331·332·334~400·401~407 그대로).
   - sha256(LF, CR 없음) 2ef53443bb15210376e8e58be2dd720ee84ddddef67e651d9864e765dd7f7c6d, 152,617 B.
2. 로더(예약 지시문) docs/claude/scheduled-prompts/pending-panw-k3-ic-1201/integrated-check-daily.txt
   - v3.12.21-L+R2와 다른 줄은 1·4·14·20·34·54·56행뿐: 1행 맨 앞 v3.12.22-L+R2 판 설명, 규칙 파일 경로 6곳 v3.12.21→v3.12.22, 1단계 해시 f4b12861…→2ef53443….
   - build·finalize·fix1 구간은 한 글자도 바뀌지 않음(줄 대조).
   - sha256 ec95cacbcd7c256f48a836039b39638d163fdfacb9bb88221dd046d36e4acb58, 44,207 B, 끝 줄바꿈 없음(v3.12.21과 같은 모양).
   - 되돌리기용 옛 판 보관: 같은 폴더 integrated-check-daily-v3.12.21.txt (09969adb…).

## 확인한 것

- 규칙 파일 안에서 상품 승인 목록이 적힌 곳은 134행 한 곳뿐(1행은 판 이력, 4행은 개요, 161·165·324행은 '상품 승인 없음' 문구만 씀). 선례 v3.12.19(swing-k3-1120)와 같은 방식.
- ④ M6 비교 카드: m6-relative-comparison-7stock-2026-11-28.md에 PANW 14회 → grep 기준 통과(코어와 같음).
- 바뀌지 않는 것: 판정 기준·노출 관문·알림 조건·쓰기 범위·이름·일정(화~토 06:40)·모델·폴더·자동 승인.
- 지금은 전 종목 ⑤ R-REC1(회복 관문)로 새 매수가 막혀 있어 이 변경으로 바로 매수 검토가 열리지 않는다. PANW ①은 실적일 기록 빈칸(EARNINGS_DATE_UNVERIFIED)으로 따로 '확인 필요'가 나올 수 있다(별건).
- 독립 검토: 선례와 같은 목록 한 칸 추가라 따로 받지 않았다. 줄 대조(python)로 바뀐 줄만 확인.

## 내일 코어 확인 전에 넣는 위험

12/2 06:15 코어가 병합 뒤 처음으로 PANW를 승인 상품으로 계산하는데, 통합 점검(06:40)이 그보다 먼저 확인되지 않은 채 PANW ②를 '통과'로 적게 된다. 코어에 문제가 있으면(예: 등록부 해시 경고) 통합 점검 표만 보고 PANW가 정상처럼 보일 수 있다. 다만 ⑤ R-REC1로 매수 검토는 막혀 있고, 코어 경고는 코어 결과 알림에 따로 뜨므로 영향은 표시 한 칸이다. 문제가 보이면 아래 되돌리기로 하루 안에 돌린다.

## 적용 순서

1. 사장 직접 입력 `예약 작업 변경 승인: 보유·관심 종목 통합 점검`.
2. 회사PC 비서실(Cowork) 대화에 한 줄: "trig_01YWzNq847nJfNgDUnnukBqP 지시문을 docs/claude/scheduled-prompts/pending-panw-k3-ic-1201/integrated-check-daily.txt로 교체, 이름·일정·모델·폴더 그대로" → PC 승인 창 허용.
3. 교체 뒤 저장소 scheduled-prompts/integrated-check-daily.txt를 같은 파일(ec95cacb…)로 바꾸고 README 행·변경 기록 갱신.
4. 12/2 06:40 실행에서 1단계 RULES MATCH(2ef53443), PANW 행 ② 상품 승인 칸이 '없음'으로 막히지 않는지 확인.

## 되돌리기

docs/claude/scheduled-prompts/pending-panw-k3-ic-1201/integrated-check-daily-v3.12.21.txt (sha256 09969adb…, v3.12.21-L+R2)로 교체(같은 승인 경로). 규칙 파일 v3.12.21(f4b12861…)은 그대로 남아 있다.

## 사장 결정

- 2026-12-01 10:46:50 KST 사장 직접 입력(사장실 스레드 '사이버 보안 주도주 후보 미리 찾기', 메시지 cmsg_0137MRzn9nuDvvQmVxm6WeX9Vx8DwtJHWe5kmTCL1mM3k3, 계정 user_01KuMGKfZu1SBYxtMmg4vAiH): `예약 작업 변경 승인: 보유·관심 종목 통합 점검` — 바로 앞 제안(이 문서, 로더 ec95cacb…) 1건, 그날 1회. 교체는 회사PC 비서실 대화에서(스레드 update_trigger는 needs_device_approval 선례로 시도하지 않음).

## 적용 기록 (2026-12-01)

- 10:53 KST 사장 직접 입력(10:46) 뒤 비서실이 trig_01YWzNq847nJfNgDUnnukBqP 지시문 교체 — 응답 "prompt re-signed by 금동한"(updated_at 01:53:19Z). 이름·일정·모델·폴더 그대로.
- 적용 순서 3: 보관본 scheduled-prompts/integrated-check-daily.txt = ec95cacb…(build·finalize·fix1 MATCH), README 행·변경 기록 갱신. 규칙 파일 v3.12.22 LF 해시 2ef53443… 재확인.
- 확인 필요: 지시문 바이트 대조(응답 본문 눈 대조만; 11:1x 사장실 스레드 get_trigger로 updated_at 01:53:19Z·머리 판 v3.12.22-L+R2·규칙 경로 v3.12.22·1단계 해시 2ef53443 줄 다시 확인) · 12/02 06:40 첫 실행 1단계 MATCH 2ef53443 · PANW 행 ② 상품 승인 칸.

- 첫 실행 확인(2026-12-02 08:0x KST, 사장실 스레드): 06:15 코어 result OK·warnings 0, decision 매수 요건 PANW ② 통과(상품 승인), ① 막힘 EARNINGS_DATE_UNVERIFIED(실적일 별건 — earn-feed-1201 스레드 담당). 06:40 통합 점검 연구 기록 2026-12-02 PANW ② '통과 (상품 승인 PANW 2026-11-28 …)' — 코어와 같음. 그날 로더는 v3.12.23-L+R2(earn-feed-1201, 33f8f81)로 이미 바뀌었고 규칙 파일 v3.12.22는 그대로라, v3.12.22 로더 바이트 대조는 더 하지 않는다.
