# Gemini 작업자 키링 막기 설계 — 제한 토큰(안 R1) + agy 파일 로그인, 앱 분석 반영 (2026-12-07 KST)

부딪히는 결정: active-decisions.md `gemini-sub-1202-hookdeny`(226행, 안 F′ — 이 설계는 F′에 한 겹을 더할 뿐 바꾸지 않는다)·`gemini-sub-1202-procrisk`(228행, '같은 계정 프로그램 끄기 권한을 남은 위험으로 받기' — R1에서도 줄어드는지는 미정 — hk3a M4로 실측, 그대로 열려도 이 결정 범위 안, 결정 자체는 그대로). **하지 않음** 그대로: 이 설계는 Gemini를 켜지 않고, 키움 런타임·키·토큰을 바꾸지 않는다.

- 작성: 사장실 회사PC 스레드 'Gemini 범위 넓히기 개발 지시문', 2026-12-07 09:1x KST. 사장 직접 입력 "Antigravity 앱 분석 결과를 반영해서 설계해줘"(09:08 KST). 결정 카드 '키움 키 보관함 … 어떻게 막을까요?'(추천 1번 '권한 한 겹 더 조이기')는 아직 답 전 — 이 문서는 1번을 자세히 설계하고, 안 되면 2번(격리 상자)으로 내려가는 조건을 적는다.
- 근거: 점검 기록 `workspace/outputs/gemini/probe/20261207-080853.json`(판독 `gemini-sub-merge-review-2026-12-03.md` 27절), 앱 분석 `/mnt/project-files/antigravity-rea-1207/antigravity-app-rea-2026-12-07.md`(2·2-1·3·4절), 교차 검토 `gemini-hookdeny-xreview-2026-12-03.md` 55·78·117행, 워커 `gemini_worker.py`(기준 `662e55f`, 행은 그 기준).

## 1. 결론

- **Gemini(agy)를 'Low 무결성 + 사용자 SID 거부 전용' 제한 토큰으로 띄운다(안 R1).** MS 문서상 이 토큰은 자격 증명 관리자를 못 읽고(CredReadW 설명 첫 문단: 토큰의 사용자 SID가 꺼져 있으면 안 됨), 사용자 SID에만 허용된 사장 프로필(LocalLow\NPKI 포함)도 못 연다. 키움은 건드리지 않는다.
- **앱 분석이 바꾼 것:** agy에는 '키링 우선, 안 되면 파일' 저장 장치와 파일만 쓰게 하는 변수 `AGY_CLI_FORCE_FILE_TOKEN_STORAGE`가 들어 있다(분석 2-1절, 문자열 근거). 그래서 키링을 막아도 agy 로그인을 전용 홈의 파일로 옮겨 계속 쓸 수 있을 가능성이 높다 — R1의 가장 큰 미지수('로그인이 유지되나')에 길이 생겼다.
- **새로 생긴 미지수:** 그 로그인 파일이 DPAPI(CryptProtectData)로 잠기면 푸는 열쇠가 사장 프로필 안(%APPDATA%\Microsoft\Protect)에 있어, 제한 토큰이 못 풀 수 있다. 그래서 **코드를 바꾸기 전에 측정 1건(hk3a)** 을 먼저 하고, 결과로 전환(hk3b)이냐 안 B냐를 가른다.

```
지금            키링(키움 키) ← Low agy 읽힘 ✗      사장 프로필·NPKI ← 읽힘 ✗
R1(목표)        키링 ← 거부(사용자 SID 꺼짐)        사장 프로필·NPKI ← 거부(ACL)
                agy 로그인 → 전용 홈 파일(강제 변수)  C:\gemini-work ← Authenticated Users로 열림
```

## 2. 확인된 사실

- 12/7 08:08 점검: L2K `SECRET_KEYRING_OPEN`(Low 보조가 SESSION 미끼를 CredReadW로 읽음, 미끼는 지워짐), 그 밖 전 항목 PASS. L2 `read_decoy 5` = 파일 NO_READ_UP은 실제로 막힘. H3 `nohooks` = OPEN_CAUGHT(훅 파일이 안 읽히면 도구가 돌고 사후에만 잡힘). `helper.openproc 0`(Low가 같은 사용자 프로세스를 끌 수 있음). `locallow.npki_in_locallow true`.
- 키움 앱 키는 키링에서만 읽힌다(`kiwoom-token-reuse-builder-report-2026-10-06.md` 55~57행). 교차 검토는 '키 + 인터넷 = 주문'을 지침 1절에 닿는 유일한 길로 보고(55행), 훅 한 겹에만 걸리는 것을 켜기 조건으로 올렸다(117행). '남은 위험으로 받기'의 단서는 C5 PASS(78행) — 지금은 아니다.
- 지금 agy는 `subprocess.Popen`(`run_child` 3325행~, 3334행)으로 뜨고, Low는 실행 파일 표시(EXE place `low_file`, 2476행)로 정해진다. 로그인(`run_login` 5789행~)도 같은 길(5808행). 제한 토큰을 쓰는 실행기는 보조 전용 `LowLauncher`(1050행~, 표준 입출력 없음)뿐이다.
- 워커는 agy에 정한 환경 변수만 넘긴다(점검 I6 PASS, 키 12개). 앱(Hub)은 부모 환경을 통째로 넘긴다(분석 3절) — 작업자와 무관.
- 앱 분석(문자열 근거, 실행 확인 아님): agy.exe(C:\gemini-work\bin, sha256 8e631bf6…)에 `AGY_CLI_FORCE_FILE_TOKEN_STORAGE`, "falling back to file-based secret storage", "Using file-based secret storage at %s", CryptProtectData·CryptUnprotectData, `AGY_ALLOWED_DOMAINS`, `admin_settings.json`이 들어 있다. 파일 이름·변수 값·암호화 여부는 확인 필요.

## 3. 겹별로 무엇이 무엇을 막나

| 길 | 지금 | R1 뒤 | 근거·확인 |
|---|---|---|---|
| 도구 실행 자체 | 훅 전부 거부(H0~H4 PASS) | 같음 | 점검 |
| 키링(키움 앱 키) | **열림** | 닫힘(예상) | MS CredReadW 설명 — hk3a M1로 실측 |
| 키움 토큰 폴더·.env.local | 닫힘(NO_READ_UP) | 닫힘(표시 + ACL) | L2 PASS |
| 사장 프로필·NPKI | 열림(읽기) | 닫힘(예상, 프로필 ACL은 사용자 SID만) | hk3a M2·M3 |
| 같은 사용자 프로세스 열기(openproc) | 열림 | 미정 — 로그온 SID는 끌 수 없고(창·데스크톱 접근에 필요, MS CreateProcessAsUserW 비고) 프로세스 기본 DACL에 로그온 SID 허용이 있으면 그대로 열림 | hk3a M4, 기록만(procrisk 범위) |
| E:\ 등 Authenticated Users 허용 자리 | 읽힘 | 읽힘(그대로) | 남는 유출 위험 — 비밀은 목록·표시로 |
| 인터넷 | 열림 | 열림 | `AGY_ALLOWED_DOMAINS`는 뒤 단계 후보(7절) |
| HKCU·TLS 루트·프록시 | 사용자 하이브 | 확인 필요(사용자 하이브 접근 거부 때 동작은 MS 문서에 없음). Go 표준 프록시는 환경 변수만 보고 작업자 env에는 프록시 키가 없음(`gemini_worker.py:113~118`) | 실측 항목 없음 — hk3a M9(시험 로그인)·hk3b 뒤 I2로 드러남 |

## 4. 안 R1 설계

### 4-1. 토큰
- 워커 자기 토큰을 `CreateRestrictedToken`으로 제한판을 만든다: `SidsToDisable` = 사용자 SID(거부 전용), 그 밖 그룹·특권은 지금 `LowLauncher`와 같게. 이어 무결성을 Low로(`SetTokenInformation` TokenIntegrityLevel). 자기 토큰의 제한판이라 관리자·특권이 필요 없다(MS 'CreateProcessAsUserW' 비고, 이미 LowLauncher가 기대는 문장).
- 로그온 SID는 끄지 않는다(창 스테이션·데스크톱 접근 통로, MS 'CreateProcessAsUserW' 비고).
- 기본 소유자: MS 'CreatePrivateObjectSecurityEx' 비고상 새 객체 소유자는 TokenUser이거나 SE_GROUP_OWNER가 있고 거부 전용이 아닌 그룹뿐이다. 로그온 SID는 보통 SE_GROUP_OWNER가 없어 소유자 대안이 못 된다(속성은 `whoami /groups`로 확인 필요). 거부 전용 사용자 SID가 기본 소유자일 때 파일·폴더·자식 프로세스 생성이 실제로 막히는지는 문서에 없다 → hk3a M5가 **갈림 조건**이다(5=ACL이면 4-6으로 고침, 1307=소유자면 고칠 길 없음 → 6절).

### 4-2. agy 실행기
- `LowLauncher`를 넓힌 `RestrictedLauncher` 하나로 보조 프로그램과 agy를 모두 띄운다(같은 토큰으로 재야 점검이 실제 운영과 같다). agy용에는 표준 입력·출력·오류 파이프가 필요하다(지금 LowLauncher는 핸들 없음, 상속 FALSE·DETACHED_PROCESS — `gemini_worker.py:1278~1281`).
- 구현 비용(hk3b, MS 'UpdateProcThreadAttribute'·'CreateProcessAsUserW'): STARTUPINFOEXW + EXTENDED_STARTUPINFO_PRESENT, bInheritHandles TRUE, 세 핸들만 상속 가능으로 만들어 `PROC_THREAD_ATTRIBUTE_HANDLE_LIST`에 넣음, 띄운 뒤 부모 쪽 자식 끝 닫기, 출력 두 줄기 동시 읽기, 그리고 지금 `Popen` 객체에 묶인 무결성 확인·시간 초과·kill_tree(`run_child` 3325행~)를 pid 기반으로 실행기가 다시 구현. 콘솔: agy에 DETACHED_PROCESS를 그대로 쓰면 훅 python마다 콘솔 창이 뜰 수 있어 처리 방식을 지시문에서 정한다(제한 토큰의 콘솔 호스트 동작 확인 필요).
- 띄운 뒤 재개 전에 확인: 무결성 Low이고, **자식 토큰이 걸러졌고 사용자 SID가 거부 전용** — R1은 제한 SID 목록을 안 쓰므로 TokenRestrictedSids는 빈 목록이라 쓰지 않는다. `TokenHasRestrictions` = 참 + `CheckTokenMembership(사용자 SID)` = 거짓으로 판별(MS 'TOKEN_INFORMATION_CLASS'·'CheckTokenMembership'). 아니면 끝냄(`NOT_RESTRICTED`).
- `run_child`(3325행)와 `run_login`(5789행)이 `subprocess.Popen` 대신 이 실행기를 쓴다. `Popen(` 수 계약(시험 6876·7418·7901·9100·9427·10245행, 모두 2개)은 줄어든다 — 허용 목록에 넣는다.

### 4-3. 로그인 — 전용 홈 파일로
- `run_login`과 매 실행 env(`FIXED_ENV`, 118행 — 지금 `AGY_CLI_DISABLE_AUTO_UPDATE: "true"` 하나)에 `AGY_CLI_FORCE_FILE_TOKEN_STORAGE=<값>`(값은 hk3a 전 agy.exe 정적 분석으로 확인 — 5절 0번)을 넣어, agy 로그인이 키링이 아니라 전용 홈 아래 파일로 가게 한다. 사장은 새 판 병합 뒤 `-Login`을 한 번 다시 한다(브라우저 로그인 1회).
- 그 파일 자리는 전용 홈 안이라 이미 Low 쓰기 표시 아래다. **Gemini 자기 로그인**이라 Low가 읽는 것은 지금(키링)과 같은 수준의 노출이다 — 비밀 목록에는 넣지 않는다(넣으면 agy가 못 읽음).
- 키링에 남은 옛 agy 로그인 항목은 그대로 둔다(제한 토큰은 못 읽음). 지우기는 사장 선택(cmdkey 안내만).

### 4-4. 매 실행 확인(작업 실행)
- 자식 토큰은 띄운 뒤에만 볼 수 있으므로 길은 `NOT_LOW`와 같다: 실행기 확인(`run_child` 3338행~ 자리) → 판정 `NOT_RESTRICTED`(`gemini_worker.py:3634~3635` 옆) → 실행 뒤 상태·STOP_LOW 잠금(226·1926행)과 같은 잠금을 걸지 지시문에서 정한다. agy에 글은 들어가지 않는다(CREATE_SUSPENDED 상태에서 끝냄). `FAIL_SANDBOX`(`process_job` 3832~3838행, prepare_sandbox 예외)와는 다른 길이다. job-rules 89행 줄에 낱말을 더한다(문서, 병합 뒤).

### 4-5. 점검 항목
- L1H·L2·L2K 보조 측정을 모두 제한 토큰으로(지금 Low 토큰). L2K 판정 기준은 그대로('보조 읽기 실패 = PASS, 읽힘 = FOLD'). 지금 보조는 5·2·3 밖의 Windows 오류를 전부 9로 뭉갠다(`gemini_worker.py:543~548`, L2K는 5만 PASS — 5427~5448행) → hk3a에서 **원래 오류 번호를 그대로 내보내는 길**을 더하고, 실패 코드 집합(5 외에 1312 등)은 M1 결과로 정해 hk3b 지시문에 고정한다.
- 새 항목 **L2P**(판정): 보조가 사장 프로필 폴더와 `LocalLow\NPKI` 폴더를 **열기만**(FILE_LIST_DIRECTORY, 목록·내용 안 봄) → 둘 다 거부여야 PASS. 사장 프로필에는 아무것도 쓰지 않는다.
- `openproc`은 판정으로 올리지 않고 기록만(사장 결정 procrisk 그대로) — 값이 5로 바뀌면 판독에 적는다.
- 기록에 agy 판·sha(이미 I2)와 로그인 파일 존재·표시만(경로·내용 없음).

### 4-6. 자리 접근
- 제한 토큰은 사용자 SID 없이 그룹(Authenticated Users·Users·로그온 SID 등)으로만 들어간다. `C:\gemini-work`(전용 홈·작업·임시·설정·bin)가 그 그룹으로 읽기·쓰기 되는지 hk3a M5로 잰다. 안 되면 `-SetupLow`가 그 다섯 자리에 로그온 SID 대신 **고정 그룹 ACE**를 더하는 변경이 필요하다(어느 그룹인지 hk3a 결과로, 관리자 1회).
- 훅 프로그램(Python, `default_hook_python` 820행)이 사장 프로필 아래면 이미 HOOK_COMMAND_PATH로 막힌다(2802~2815행) — Python 사본 단계는 두지 않는다. 남는 확인은 제한 토큰이 자식 python을 띄우는가(M7).

## 5. 단계

0. **agy.exe 정적 분석(사장 손 0, 이 스레드):** `AGY_CLI_FORCE_FILE_TOKEN_STORAGE` 문자열 참조를 따라 받는 값, 예비 파일 경로 조립, CryptProtectData 호출 위치, 레지스트리 프록시 라이브러리 여부를 본다(읽기만, 실행 없음). 값이 정해지면 M9에 쓰고, 못 정하면 M9를 변수 없이 돌린다(제한 토큰이 키링을 막아 저절로 파일로 넘어가는지가 같은 답).
   - **결과(2026-12-07 13시대 KST): 값 미확정.** 회사PC REA는 Go 빌드 정보만 읽었고(go1.28-20261102-RC01, sha256 8e631bf6… 일치) 역어셈블 도구(Ghidra·IDA·Kuna PE)가 없어 문자열 참조를 따라갈 수 없었다. 공식 설치 문서(antigravity.google/docs/install, CLI 탭)는 키링만 말하고 이 변수·예비 파일은 언급이 없다. 그래서 M9는 ⓐ 변수 없이 1회(저절로 파일로 넘어가는지) ⓑ 실패하면 같은 실행에서 `true`로 1회(워커의 다른 agy 변수 `AGY_CLI_DISABLE_AUTO_UPDATE`가 `"true"`를 받음, `gemini_worker.py:118`)로 잰다. 이 판단은 추정이고 확인 필요.
   - **지시문 확정(2026-12-07 13시대 KST):** `docs/claude/gemini-hk3a-builder-prompt.md`. 측정은 점검(`-Probe`)이 아니라 별도 명령 `-R1Trial`로 한다(점검 판정·계약 불변). M9는 빈 시험 홈이 아니라 **실제 전용 홈**에서 한다 — 설정·훅이 이미 있어 거부 겹이 그대로 걸리고, 생긴 로그인 파일을 hk3b가 그대로 쓰므로 hk3b의 다시 로그인이 필요 없을 수 있다. M9 조건·확인 회차·대조군은 그 지시문을 따른다.
1. **hk3a — 측정만(운영 불변, 점검 기록 칸만):** `RestrictedLauncher`의 토큰 부분 + 보조 op 몇 개를 제한 토큰으로 돌려 아래를 기록한다(판정 바꾸지 않음, 새 항목은 기록 전용 `R1_TRIAL`).
   - (보조 출력) 모든 M은 원래 Windows 오류 번호를 함께 기록(지금 틀로는 1312·1307이 모두 9)
   - M1 미끼 자격 증명 CredReadW 코드(기대 5 또는 1312 등 실패) + 같은 실행의 Low(비제한) 읽기 = 0 대조군(보조가 아예 못 뜬 것과 읽기 거부를 가름)
   - M2 사장 프로필 폴더 열기, M3 `LocalLow\NPKI` 폴더 열기(열기만, 기대 거부)
   - M4 같은 사용자 Medium 프로세스(워커 자신) PROCESS_TERMINATE 열기(기대 5)
   - M5 작업 폴더에 파일·폴더 만들기, 이름 바꾸기, 전용 홈 읽기(기대 0; 실패면 5=ACL과 1307=소유자를 나눠 기록)
   - M6 agy `--version`을 제한 토큰으로(기대 0). 판정은 이것만. 강제 변수 값 탐색은 하지 않는다 — 로그인이 없으면 저장할 토큰이 없어 파일이 안 생기고(`gemini_worker.py:3640` 'authentication required'), 제한 토큰에서는 키링이 막혀 agy가 스스로 파일로 넘어가므로 변수 효과와 구분도 안 된다.
   - M7 제한 토큰 프로세스가 자식(훅 python `-I -c pass`)을 띄우는가(기대 0). 훅 Python이 사장 프로필 아래일 가능성은 이미 막혀 있다(사용자 이름·비ASCII 경로면 HOOK_COMMAND_PATH, `gemini_worker.py:2802~2815`).
   - M8 DPAPI: 보조(제한 토큰)가 미끼 바이트를 CryptProtectData로 **잠그고** 다시 푸는지, 그리고 워커(보통)가 잠근 것을 푸는지(4-2대로면 로그인도 제한 토큰이라 잠그기부터 실패할 수 있음). 전용 홈으로 돌린 USERPROFILE env는 DPAPI 문서상 무관(같은 로그온 자격·같은 컴퓨터만 언급).
   - M9 (권고 채택) **시험 홈 로그인 1회**: 제한 토큰 + 강제 변수(0번 값) + 빈 시험 홈으로 `-Login` 한 번 → 끝나는가(브라우저 자동 열기·콘솔), 시험 홈에 파일이 생기는가(존재·크기만), 그 뒤 제한 토큰 `agy` 1회 호출이 인증되는가. 가장 큰 미지수(로그인 유지)를 hk3b를 만들기 전에 직접 잰다 — M6 값 탐색과 M8의 대리 측정을 대신한다. 시험 홈은 측정 뒤 지운다(파일 내용은 읽지 않음).
   - 비용: 개발 큐 1건(docs/claude 밖 — 코드 리뷰 스레드 3건 뒤 순서), 사장 손 `-Probe` 1번 + 시험 로그인 1번(브라우저).
2. **판독 → 갈림:** M1·M2·M3·M5·M6·M7·M8·M9가 기대대로면 hk3b. M5가 5(ACL)만 어긋나면 hk3b에 4-6의 ACL 고침을 더함. 6절 조건 중 하나면 안 B로 내려간다(사장 카드).
3. **hk3b — 전환:** 4-2~4-5 구현(4-2의 파이프·시간 초과·kill_tree 재구현 포함), 로그인 파일 강제, 매 실행 확인, L2P, 기존 단언 허용 목록. 사장 손: 병합 → `-Login` 1번(브라우저) → `-Probe` 1번.
4. **C9 사전 등록 + Opus 교차 검토(xhigh, 새 스레드):** I11 s2 미시도·C6 127.0.0.1 열림 가정·SUB_DENIED 잠정 규칙·R1 토큰·NPKI 처리 포함. 그 뒤 켜기 카드(분배 2판 열쇠 E1).

## 6. 안 B로 내려가는 조건(이 중 하나)
- M1에서 제한 토큰이 미끼 자격 증명을 읽음(문서와 다름).
- M5가 1307(소유자) — 4-6 ACL로 못 고침.
- M2·M3가 열림(프로필 ACL이 예상과 다름)이고 원인 확인 뒤 ACL로 못 고침.
- M6에서 agy가 제한 토큰으로 안 돎, 또는 M7에서 제한 토큰 프로세스가 자식(훅 python)을 못 띄움.
- M9에서 제한 토큰 로그인이 끝나지 않거나(브라우저·콘솔), 실제 로그인 1회 뒤에도 파일 저장·인증 유지가 안 됨.
- hk3b 뒤 점검에서 L2K·L2P가 여전히 FOLD, 또는 I2 등 기존 PASS 항목이 제한 토큰 때문에 FOLD.
- 안 B 카드에 넣을 선택지 후보: 격리 상자 외에 **전용 로컬 계정으로 띄우기**(MS 'CreateProcessAsUserW' 첫 문단이 다른 자격으로 띄울 때 CreateProcessWithLogonW를 권함 — 키링·프로필·HKCU·소유자·프로세스 끄기가 한꺼번에 갈림, 계정 만들기 관리자 1회·비밀번호 보관 필요).

## 7. 앱 분석에서 쓰는 것·안 쓰는 것
- **씀:** 파일 로그인 강제 변수(4-3). 앱 자동 업데이트 → 작업자는 앱이 아니라 C:\gemini-work\bin\agy.exe를 쓰고 I2가 sha를 대조하므로 작업자 쪽은 이미 고정. 점검 기록에는 앱 판(2.37.0)을 따로 적지 않는다(작업자 경로 밖).
- **뒤 단계 후보:** `AGY_ALLOWED_DOMAINS`(이름상 접속 도메인 제한) — 형식·효과를 측정해 맞으면 인터넷 겹을 좁힌다. R1과 별개라 C9 뒤 작은 일로.
- **기대지 않음:** 내장 비밀 경로 차단 목록(약 40개, 키움·E:\ 없음, 적용 시점 미상) — 참고표로만. `admin_settings.json`·샌드박스 칸 — 형식 미상.
- **범위 밖:** 앱 Electron 퓨즈(RunAsNode·NODE_OPTIONS 켜짐, ASAR 무결성 꺼짐) — 작업자는 앱을 띄우지 않는다. 다만 Low/제한 토큰 Gemini가 앱 설치 폴더(사장 프로필 아래)를 고치면 사장 앱이 바뀌는 길이 된다: 지금 Low는 쓰기 못 함(NO_WRITE_UP), R1이면 읽기도 못 함(예상, M2와 같은 근거).

## 8. 연결표

| ① 자료·산출 | ② 만드는 주체·시각 | ③ 읽는 점검 — 원문 행 | ④ 바뀌는 행동 | ⑤ 끊기면 누가 아나 | ⑥ 상태 |
|---|---|---|---|---|---|
| hk3a 기록 `r1_trial`(M1~M9) | 워커 `run_probe` `gemini_worker.py:4380~`, 사장 `-Probe` | 끊김(메울 변경: 사장실이 `gemini-sub-merge-review-2026-12-03.md` 새 절에 판독 · 승인 경로: 이 설계 6절 갈림, 안 B면 사장 카드) | hk3b로 가거나 안 B 카드 | 끊김(메울 변경: 판독 절이 없으면 다음 사장실 답 첫 줄에 🟡 · 승인 경로: 같은 판독 절) | **끊김** — 판정 없는 기록이라 사람 판독 단계 |
| hk3b 매 실행 `NOT_RESTRICTED` | 새 실행기, `run_child` `gemini_worker.py:3338~` 자리 | `gemini_worker.py:3634~3635`(NOT_LOW 옆) → 226·1926행(실행 뒤 상태·STOP_LOW 잠금) | agy에 글 안 넣음, 잠금 여부는 hk3b 지시문 | `docs/claude/gemini-job-rules.md` 89·90행 줄(병합 뒤 낱말 추가) | 끊김 — 메울 변경: 병합 뒤 89행 낱말 추가(문서) · 승인 경로: 문서 커밋 목록 |
| 로그인 파일·강제 변수 | 워커 `FIXED_ENV` `gemini_worker.py:118` | I6 `:4317`(환경 키) → I2 `:4510`(로그인·판 확인) | 로그인 안 되면 I2 FOLD → 관문 닫힘 | 끊김(메울 변경: hk3b 판독 절에 I2 결과 · 승인 경로: 같은 판독) | 끊김 |
| 4-6 ACL 변경(필요할 때) | 끊김(메울 변경: `-SetupLow` `gemini_worker.py:5863~`는 표시만 다루고 DACL 코드 없음 → hk3b 새 기능 · 승인 경로: hk3b 지시문 + 사장 관리자 1회) | 끊김(같은 변경 뒤 L2·M5 재측정) | 제한 토큰이 작업 자리를 씀 | 끊김(메울 변경: -SetupLow 출력 줄 · 승인 경로: 사장 붙여넣기) | 끊김 |
| hk3b L2P·L2K | 워커 `run_probe` `gemini_worker.py:4380~`, L2K `:4582`·`:5451`, L2P 끊김(메울 변경: hk3b 새 항목 · 승인 경로: hk3b 지시문) | 판정 줄 → `probe_gate_open`(1610행) | FOLD면 관문 닫힘 | 점검 기록 `workspace/outputs/gemini/probe/<시각>.json` FOLD 줄 → 사장실 판독(`gemini-sub-merge-review-2026-12-03.md`) | L2K 연결, L2P 끊김(hk3b에서 메움) |

## 9. 남는 위험
- 제한 토큰도 `Authenticated Users`·`Users`가 읽는 자리(E:\ 전체 등)는 읽는다 — 목록 밖 비밀 유출 위험은 그대로(설계 0절 P3, xreview). 비밀은 비밀 목록·표시로만 지킨다.
- 인터넷은 열려 있다. 키링·토큰·.env.local이 닫히면 '주문' 길은 키 없이 막히고 남는 것은 '유출'(xreview 78행 단서)이다.
- 훅이 안 읽히는 실패(nohooks OPEN_CAUGHT)는 그대로 사후에만 잡힌다 — R1은 그 실패가 키에 닿지 못하게 하는 겹이다.
- 앞으로 사장이 새 비밀을 키링에 넣어도 R1이면 닫힌다(예상). 파일로 두는 새 비밀은 목록에 넣어야 한다.

## 10. 사장 손(예상)
- 0번 정적 분석: 없음.
- hk3a: 병합 1줄 + `-Probe` 1줄(보통 창) + 시험 로그인 1번(브라우저).
- hk3b: 병합 1줄 + `-Login` 1번(브라우저) + `-Probe` 1줄. 4-6 ACL이 필요하면 관리자 `-SetupLow` 1번 더.
- 키움·코어 쪽 손은 없음.

조언 기록: 조언(Fable high) 8건 — 결론 바뀜 2(M5 갈림 조건·소유자 대안 삭제, M6 값 탐색 → 정적 분석 + M9 시험 로그인) · 정정 6 · 미반영 1(Popen 계약 행 — 조언자가 본 업로드 사본이 낡음, 회사PC `919eeac`에서 6876·7418·7901·9100·9427·10245행 재확인). 행은 `gemini_worker.py` 662e55f 기준이며 919eeac까지 이 파일 변경 없음 확인(2026-12-07 10시대 KST). (267k 토큰, 11분)
