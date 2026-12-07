---
name: "harness-loop-graph"
description: "신규·기존 프로젝트에 Harness·Loop·Graph 에이전트 워크플로우를 설치·운영한다. 서브에이전트들이 스스로 판단·검증하고, 되돌릴 수 없는 결정만 사람에게 올리며, 모든 결정·작업을 로그와 증거로 남긴다."
---

# Harness · Loop · Graph 워크플로우

원칙은 세 줄이다.
- **Harness**는 에이전트가 할 수 있는 일을 정한다 (환경, 도구, 메모리, 벽, 트레이스).
- **Loop**는 자신감이 아니라 증거로 완료를 판정한다.
- **Graph**는 일을 노드로 쪼개고, 컨텍스트가 분리된 에이전트들이 병렬로 처리하게 한다.

운영 목표는 두 가지다.
1. **사람 개입 최소화.** 되돌릴 수 있는 결정은 전부 에이전트가 내린다. 사람은 되돌릴 수 없는 결정에만 개입한다.
2. **모든 것을 기록.** 결정, 시도, 실패, 증거(로그·스크린샷)가 파일로 남아야 한다. 채팅에만 있는 정보는 없는 정보로 취급한다.

이 스킬에는 두 가지 모드가 있다. **A. 부트스트랩**은 프로젝트에 하네스를 설치한다. **B. 작업 실행**은 설치된 하네스 위에서 태스크를 처리한다. `.agent/`가 없으면 A부터, 있으면 바로 B로 간다.

---

## 0. 결정 정책 (모든 단계에 적용)

### 되돌리는 비용으로 매긴 등급 (Undo tier)
결정과 행동은 전부 아래 등급 중 하나로 분류한다. 게이트 기준은 모델의 확신도가 아니라 **되돌리는 비용**이다.

| 등급 | 예시 | 누가 결정하나 |
|---|---|---|
| **T1 원클릭 undo** | 문서, 테스트, 모듈 내부 함수·리팩터, 새 파일, 로컬 브랜치 커밋 | 에이전트. 체크가 green이면 바로 반영 |
| **T2 정리 필요** | 공용 헬퍼, 인증/권한 로직, 스키마 정의 코드, public API 시그니처, 의존성 추가·메이저 업그레이드, 설정·CI 변경, 아키텍처 패턴 선택 | 에이전트끼리. green + trace + **독립 reviewer 동의** |
| **T3 undo 불가** | 운영/공유 DB 마이그레이션 실행, 데이터 삭제, 운영 배포, main 머지·push, 외부 발송(메일·슬랙·이슈 코멘트), 결제·비용 발생, 시크릿·권한 변경, force push, 라이선스·법적 판단 | **사람만** |

프로젝트마다 이 표를 `AGENTS.md`의 `Gate policy` 섹션에 복사해 둔다. 사용자가 그 섹션을 고치면 고친 내용이 우선한다.

### 에이전트가 직접 결정하는 방법 (T1·T2)
1. 선택지를 2~3개 적는다. 선택지가 하나뿐이면 결정할 게 없으니 바로 진행한다.
2. 기준별로 짧게 비교한다. 기준은 정확성, 기존 코드 패턴과의 일관성, 단순성, 가역성, 비용·성능이다.
3. 고르고, `DECISIONS.md`에 기록한다 (템플릿은 §4). T2라면 reviewer 서브에이전트에게 별도 컨텍스트에서 동의를 받은 뒤 기록한다.
4. 요구사항 해석이 갈리면 가장 합리적인 해석을 택하고 **가정(assumption)으로 기록**한 뒤 진행한다. 해석을 잘못 골랐을 때 하루 이상의 재작업이 생기거나, 사용자에게 보이는 동작이 크게 달라지는 경우에만 T3로 올린다.

### 사람 게이트 운영 (T3)
- 사람 결정이 필요하면 `APPROVALS.md`에 요청을 적는다. 요청에는 선택지, 추천안, 영향, 되돌리는 법을 담는다. 그리고 **그 노드에 의존하는 노드만 멈춘다.** 독립 노드는 계속 진행한다.
- 승인 요청은 하나씩 묻지 말고 **모아서 한 번에** 올린다. 요청마다 추천안을 붙여서 사용자가 "전부 추천대로" 한 마디로 끝낼 수 있게 한다.
- 사용자가 자리에 없으면(무인 실행) T3 직전까지 준비만 해두고 멈춘다. T3를 대신 실행하지 않는다.

### 막혔을 때 올리는 순서
같은 결과(SAW)가 두 번 나오면 루프는 더 이상 배우지 못하는 상태다. 이때 순서는 다음과 같다.
1. 새 컨텍스트의 **diagnostician** 서브에이전트에게 문제를 다시 정의하게 한다 (1회).
2. 그래도 같으면 `APPROVALS.md`에 `blocked`로 기록한다. 시도한 것과 막다른 길을 전부 첨부하고 사람에게 올린다.

---

## A. 부트스트랩: 하네스 설치

### A1. 정찰 (기존 프로젝트)
읽기 전용 서브에이전트(Explore 등)로 다음을 파악한다.
- 스택, 패키지 매니저, 모노레포 여부
- test, lint, typecheck, build, dev 서버 명령어 (package.json scripts, Makefile, CI 설정에서 추출)
- 이미 있는 에이전트 문서 (`AGENTS.md`, `CLAUDE.md`, `.cursorrules`, `.claude/`)
- 위험 지역: migrations/, infra/, 결제, 인증, 시크릿 파일, 배포 스크립트
- 디렉터리 구조와 주요 진입점

신규 프로젝트라면 정찰 대신 **프로젝트 계약**(§B1 형식)을 먼저 쓴다. 스택을 사용자가 정하지 않았으면 에이전트가 고르고 D-0001로 기록한다 (초기라 되돌리기 쉬우니 T2). 그다음 **테스트 러너, lint, 최소 CI를 코드보다 먼저** 세팅한다. 이게 없으면 루프에 증거가 없다.

### A2. 베이스라인
test, lint, build를 한 번씩 돌려서 결과를 `.agent/BASELINE.md`에 저장한다. 이전부터 깨져 있던 실패를 새 작업 탓으로 돌리지 않기 위해서다. 원본 로그는 `.agent/evidence/baseline/`에 둔다.

### A3. 디렉터리 구조 생성
```
AGENTS.md                  # 루트 맵 (≤ 80줄). 매뉴얼이 아니라 지도
.agent/
  README.md                # 이 디렉터리 사용법 (아래 규칙 요약)
  BASELINE.md              # 설치 시점 상태
  PROGRESS.md              # 진행 중 태스크의 현재 상태 (짧게, 계속 덮어씀)
  DECISIONS.md             # 결정 로그 (append-only)
  APPROVALS.md             # 사람 게이트 큐
  LESSONS.md               # 실패 → 교훈 → 담당 레이어
  tasks/<T-###>/
    contract.md            # 계약
    graph.md               # 노드·엣지·상태
    runs.md                # 시도 로그 (attempt마다 EXPECTED/SAW)
    summary.md             # 완료 보고
  evidence/<T-###>/        # 테스트 로그, 스크린샷, API 응답, diff
  traces/YYYY-MM-DD.jsonl  # 훅이 자동 기록하는 도구 호출 트레이스
  bin/trace.sh
```
`.gitignore`에는 `.agent/traces/`만 추가한다. 시크릿이 섞일 수 있어서다. 나머지는 전부 커밋해서 기록이 git 히스토리에 남게 한다. 큰 바이너리 증거(동영상 등)도 ignore하되, `summary.md`에 경로와 해시를 남긴다.

### A4. AGENTS.md (맵)
이미 `CLAUDE.md`나 `AGENTS.md`가 있으면 **덮어쓰지 않는다.** 아래 섹션을 병합하고, `CLAUDE.md`에는 `AGENTS.md를 먼저 읽을 것` 한 줄을 추가한다.
```markdown
# AGENTS.md
## Map
- 아키텍처: docs/architecture.md
- 테스트 규칙: docs/testing.md
- 명령어: 아래 Commands
- 에이전트 작업 기록: .agent/README.md
## Commands
test: ...   lint: ...   typecheck: ...   build: ...   dev: ...
## Never
- (경로/행동 목록. 예: migrations/ 직접 수정 금지, .env* 읽기 금지)
## Gate policy
(§0 표를 프로젝트에 맞게 조정해 복사)
## Rules (write it twice)
- 규칙 → 대응 체크 위치 (예: "UI는 DB import 금지" → eslint no-restricted-imports)
```

### A5. 벽 + 트레이스 (Claude Code 기준)
`.claude/settings.json`에 병합한다. 기존 값은 유지한다.
```json
{
  "permissions": {
    "deny": ["Bash(git push --force:*)", "Bash(rm -rf:*)", "Read(./.env*)"],
    "ask":  ["Bash(git push:*)", "Bash(*migrate*)", "Bash(*deploy*)"]
  },
  "hooks": {
    "PostToolUse": [
      {"matcher": "*", "hooks": [{"type": "command", "command": "$CLAUDE_PROJECT_DIR/.agent/bin/trace.sh"}]}
    ]
  }
}
```
위 deny·ask 목록은 예시다. A1에서 찾은 위험 지역에 맞춰 조정한다.

`.agent/bin/trace.sh` (실행 권한 부여):
```sh
#!/usr/bin/env sh
# PostToolUse 훅: 도구 호출마다 JSON 한 줄 기록
dir="${CLAUDE_PROJECT_DIR:-.}/.agent/traces"; mkdir -p "$dir"
f="$dir/$(date +%F).jsonl"
if command -v jq >/dev/null 2>&1; then
  jq -c --arg ts "$(date -u +%FT%TZ)" \
    '{ts:$ts, session:.session_id, tool:.tool_name, input:(.tool_input|tostring|.[0:2000])}' >> "$f"
else
  { printf '{"ts":"%s","raw":' "$(date -u +%FT%TZ)"; tr -d '\n'; printf '}\n'; } >> "$f"
fi
exit 0
```
Claude Code가 아닌 환경이라면, 오케스트레이터가 노드마다 `runs.md`에 사용한 도구와 명령을 직접 적는 것으로 대신한다.

### A6. 역할 서브에이전트 정의 (선택)
`.claude/agents/`를 지원하는 환경이면 §B3의 역할(implementer, verifier, reviewer, diagnostician)을 파일로 만든다. 지원하지 않으면 general-purpose 에이전트에 §B3의 역할 프롬프트를 붙여서 쓴다.

### A7. 설치 기록 + 보고
- `DECISIONS.md`에 D-0001로 설치 내용을 기록한다. Gate policy, deny 목록, 명령어 추론 근거를 포함한다.
- 사용자에게는 짧게 보고한다. 무엇을 깔았는지, 베이스라인 실패가 몇 개인지, Gate policy 기본값이 무엇인지 알린다. Gate policy는 확인을 기다리지 않고 기본값으로 진행하되, `AGENTS.md`에서 언제든 수정할 수 있다고 안내한다.

---

## B. 작업 실행: 태스크 하나 처리하기

### B1. 계약 (`tasks/T-###/contract.md`)
```
goal:        한 문장
inputs:      이슈/요청 원문, 관련 파일, 로그
output:      리뷰 가능한 산출물 (PR, 문서, 스크립트 …)
constraints: 금지사항, 건드려도 되는 경로(fence)
assumptions: 해석이 갈린 지점과 택한 해석 (→ D-### 링크)
done_when:   결정적 체크 목록 (테스트 이름, 명령어 exit 0, 스크린샷 조건)
undo_tier:   태스크 전체의 최고 등급
```
`done_when`을 결정적 체크로 쓸 수 없다면 아직 과제를 이해하지 못한 것이다. 이때는 정찰을 더 하거나, 해석을 가정으로 고정한 뒤 다시 쓴다.

### B2. 그래프 설계 (`graph.md`)
- **먼저 단일 루프로 충분한지 판단한다.** 노드 하나로 접어도 잃는 게 없으면 그래프를 만들지 않는다. 이 판단도 `graph.md`에 "single-loop"라고 한 줄 남긴다.
- 노드를 나누는 기준:
  - 실패 원인이 다르면 다른 노드로 나눈다.
  - 답이 정해진 일(병합, 정렬, 중복 제거, 집계)은 모델이 아니라 **코드 노드**로 처리한다.
  - 리뷰는 항상 작업자와 다른 노드가 한다.
- 엣지마다 **early-start test**를 적용한다. "B가 A보다 먼저 시작하면 뭐가 깨지나?"를 묻고, 아무것도 안 깨지면 엣지를 지우고 병렬로 돌린다.
- 노드 표 형식:
```
| id | job | input | output | done_when | role | tier | status |
| N1 | 버그 재현 테스트 작성 | issue | failing test | 현재 코드에서 red | implementer | T1 | frozen |
edges: N1→N2 (N2는 N1 테스트를 green으로 만드는 작업), N3 ∥ N2
```

### B3. 역할과 컨텍스트 분리
**오케스트레이터(메인 세션)**는 계약, 그래프, 상태, 모든 로그 파일을 소유한다. **로그 파일은 오케스트레이터만 쓴다** (single writer). 서브에이전트는 결과를 구조화해서 돌려주기만 한다.

| 역할 | 하는 일 | 받는 것 | 돌려주는 것 |
|---|---|---|---|
| scout | 읽기 전용 탐색 | 질문 | 사실 + 파일 경로 |
| implementer | 노드 작업 수행 | 계약 발췌, 노드 스펙, fence, dead ends, 직전 피드백 | diff 요약, 내린 결정(선택지/근거), 자기 판단 리스크 |
| verifier | 결정적 체크 실행만 하고 고치지 않음 | done_when, 명령어 | pass/fail + 로그 경로 + EXPECTED/SAW/WHERE |
| reviewer | 독립 리뷰, T2 결정 2차 의견 | 계약, diff, 증거. **implementer의 추론은 주지 않는다** | approve / changes(구체적 위치·이유) |
| diagnostician | 막혔을 때 문제 재정의 | 계약, runs.md 전체, 증거 | 새 가설, 바꿀 프레이밍 또는 "사람 필요" 판정 |

- 병렬 implementer는 가능하면 **git worktree로 격리**한다.
- 서브에이전트 프롬프트에는 항상 다음을 포함한다: 노드 id, fence(수정 가능 경로), Never 목록, 출력 형식, "결정을 내리면 선택지와 근거를 함께 반환하라".

### B4. 노드 루프
```
1. 체크 먼저: 실패하는 테스트/체크를 작성 → verifier가 red 확인 → evidence 저장
   (이미 green인 체크는 아무것도 증명하지 않는다)
2. implementer 시도
3. verifier 실행 → evidence/<T>/<node>-a<n>.log
4. pass → (T2 이상이면) reviewer → approve면 노드 frozen (출력 read-only)
5. fail → 피드백 작성 후 재시도 (최대 3회)
     FAILED / EXPECTED / SAW / WHERE / FENCE / DEAD ENDS
6. 같은 SAW 두 번 → diagnostician 1회 → 그래도 같으면 blocked로 에스컬레이션
```
- 시도할 때마다 `runs.md`에 한 블록씩 남긴다: attempt 번호, 무엇을 바꿨는지, EXPECTED/SAW, 증거 경로.
- frozen 노드는 다시 돌리지 않는다. 실패한 노드만 피드백과 함께 재실행한다.
- 예산 상한: 노드당 3회, diagnostician 1회. 상한에 닿으면 멈추고 기록한다.

### B5. 증거 수집 규칙
주장에는 반드시 증거 파일이 따라야 한다. "통과할 거예요"는 증거가 아니다.
- **백엔드/라이브러리**: 테스트 출력 원문, 타입체크·lint 결과, 재현 스크립트 출력, API 호출 요청·응답(curl 또는 httpie 출력)
- **UI**: 변경 전후 **스크린샷**. Playwright 스크립트나 사용 가능한 브라우저 도구로 `evidence/<T>/<node>-before.png`, `-after.png`를 남긴다. 상호작용 흐름이라면 단계별 스크린샷이나 GIF를 남긴다.
- **성능**: 측정 명령, 환경, 전후 수치
- **문서/조사 노드**: reviewer가 체크리스트로 판정한 결과
- 커밋은 노드 단위로 하고, 메시지에 `Task: T-###`, `Node: N#`, `Decision: D-####` 트레일러를 붙인다. git 히스토리 자체가 감사 로그가 되게 하기 위해서다.

### B6. 마무리 (`summary.md` + 사용자 보고)
```
## T-### 요약
결과: 무엇이 바뀌었나 (PR/브랜치/파일)
done_when 체크: 항목별 ✅/❌ + 증거 경로
결정: D-0012(T2, reviewer 동의), D-0013(T1) …
가정: …
사람 승인 대기: A-0003 (추천: …)
교훈: L-0005 → harness/loop/graph
```
사용자에게 보내는 메시지는 짧게 쓴다. 결과, 승인이 필요한 항목(모아서 추천안과 함께), summary.md 경로만 담는다. 단계별 과정을 다시 늘어놓지 않는다.

---

## C. 학습: 실패할 때마다 시스템을 업그레이드
결과물만 고치고 끝내지 않는다. 그 실패의 **종류**를 담당 레이어에 기록하고, 그 레이어를 고친다.

| 실패 | 교훈이 되는 형태 | 레이어 |
|---|---|---|
| 필요한 정보를 못 봄 (로그, 운영 상태) | 읽기 전용 도구나 명령 추가 | harness |
| 지난번 막다른 길을 반복 | Never 목록이나 PROGRESS의 dead ends | harness |
| 건드리면 안 되는 파일을 수정 | settings deny 또는 fence | harness |
| 재현 테스트 없이 "고침" | CI 필수 체크 | loop |
| 같은 에러 반복 | 종료 조건, 피드백 형식 보강 | loop |
| 병렬 노드 작업이 겹침 | scope 분할 규칙 | graph |
| 사소한 변경과 위험한 변경이 같은 리뷰를 받음 | undo tier 재분류 | graph |

- `LESSONS.md` 항목 형식: `L-#### · 날짜 · 증상 · 원인 · 조치(파일/체크) · 레이어`
- **Write it twice**: 새 규칙은 `AGENTS.md`에 이유와 함께 쓰고, 같은 규칙을 lint, CI, 훅, permission 중 하나로도 강제한다. 둘 중 하나만 있으면 미완료다.
- 교훈 칸에 "프롬프트에 조심하라고 적기"는 넣지 않는다. 구조로 고칠 수 없는 경우에만 예외로 허용하고, 그 사유를 함께 적는다.

---

## 4. 템플릿

### DECISIONS.md 항목
```
## D-0012 · 2026-11-17 · T-003/N2 · T2
결정: refresh 토큰 검증을 middleware에서 service로 이동
선택지: A) middleware 유지+순서 변경  B) service로 이동  C) 라이브러리 교체
근거: A는 dead end(runs.md a1), C는 범위 초과. B가 기존 패턴(user.service)과 일치
증거: evidence/T-003/n2-a2.log
결정자: agent(implementer) + reviewer approve
되돌리는 법: 커밋 abc123 revert
```

### APPROVALS.md 항목
```
## A-0003 · T-003 · 상태: pending | approved | rejected | blocked
요청: 운영 DB에 마이그레이션 0042 실행
추천: 승인. 영향: users 테이블에 컬럼 추가, 락 없음 (dry-run 로그: evidence/T-003/migrate-dry.log)
대안: 다음 배포 윈도우로 연기
되돌리는 법: 0042_down (dry-run 검증 완료)
막힌 노드: N5   계속 진행 중: N3, N4
```

### PROGRESS.md (태스크마다 덮어씀)
```
T-003 fix login redirect loop · 노드 3/5 frozen
tried:  middleware 재정렬 → 실패 (SAW 302→/dashboard)
known:  만료 세션 쿠키에서만 발생
next:   N4 billing 영향 조사 (병렬), N5 PR 생성 (A-0003 대기)
never:  migrations/ 수정
```

---

## 체크리스트 (태스크 종료 전 확인)
- [ ] done_when을 실행 전에 썼고, 체크가 처음에 한 번은 red였다
- [ ] 모든 done_when 항목에 증거 파일이 있다
- [ ] 모든 T2 결정에 reviewer 동의가 기록돼 있다
- [ ] T3 행동을 하나도 직접 실행하지 않았다 (승인된 것만 실행)
- [ ] 같은 결과가 두 번 나온 루프를 계속 돌리지 않았다
- [ ] 로그 파일은 오케스트레이터만 썼다
- [ ] 실패가 있었다면 LESSONS에 레이어와 조치가 기록됐다
- [ ] summary.md가 있고, 사용자 보고에 승인 대기 항목이 추천안과 함께 묶여 있다