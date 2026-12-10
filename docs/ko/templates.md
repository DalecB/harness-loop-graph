# 템플릿 (한국어 형식)

영어 형식은 `skills/harness-loop-graph/references/formats.md`가 기준이다. `check.sh`는 영어 형식만 읽고, 현황판(`dashboard/build.py`)은 두 형식을 모두 읽는다.

파일이나 항목을 처음 쓸 때 연다. 형식은 예시이며 프로젝트에 맞게 줄여도 된다.

## AGENTS.md (A4)
기존 `AGENTS.md`·`CLAUDE.md`가 있으면 아래 섹션만 병합한다.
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
(SKILL.md §0 표를 프로젝트에 맞게 조정해 복사)
## Rules (write it twice)
- 규칙 → 대응 체크 위치 (예: "UI는 DB import 금지" → eslint no-restricted-imports)
```

## .claude/settings.json (A5)
기존 값은 유지하고 병합한다. deny·ask는 예시이며 A1에서 찾은 위험 지역에 맞춘다.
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

## graph.md 노드 표 (B2)
```
| id | job | input | output | done_when | role | tier | status |
| N1 | 버그 재현 테스트 작성 | issue | failing test | 현재 코드에서 red | implementer | T1 | frozen |
edges: N1→N2 (N2는 N1 테스트를 green으로 만드는 작업), N3 ∥ N2
```

## DECISIONS.md 항목
```
## D-0012 · 2026-11-17 · T-003/N2 · T2
결정: refresh 토큰 검증을 middleware에서 service로 이동
선택지: A) middleware 유지+순서 변경  B) service로 이동  C) 라이브러리 교체
근거: A는 dead end(runs.md a1), C는 범위 초과. B가 기존 패턴(user.service)과 일치
증거: evidence/T-003/n2-a2.log
결정자: agent(implementer) + reviewer approve
되돌리는 법: 커밋 abc123 revert
```
- 머리줄은 `번호 · 날짜 · 기능 또는 T-###/N# · 등급` 네 칸으로 고정하고, `결정자:` 줄은 빼지 않는다.
- 같은 결정을 여러 레포에 적을 때는 제목 문장을 똑같이 쓴다. 현황판이 날짜와 제목으로 한 건으로 합친다.

## APPROVALS.md 항목
```
## A-0003 · 2026-11-17 · T-003 · T3
상태: pending
요청: 운영 DB에 마이그레이션 0042 실행
추천: 승인. 영향: users 테이블에 컬럼 추가, 락 없음 (dry-run 로그: evidence/T-003/migrate-dry.log)
대안: 다음 배포 윈도우로 연기
되돌리는 법: 0042_down (dry-run 검증 완료)
실환경 미확인: R1 대용량 테이블 락 시간(로컬 1만 행으로만 측정) — 확인 방법: 운영 복제본에서 dry-run
막힌 노드: N5   계속 진행 중: N3, N4
```
- 접두어는 `A-` 하나만 쓴다. 머리줄은 `번호 · 날짜 · 기능 또는 T-### · 등급`으로 쓴다.
- `상태:`는 둘째 줄에 둔다. 값은 `pending | approved | rejected | blocked | closed` 중 하나다. 상태가 바뀌면 그 줄을 고치고 끝에 날짜를 붙인다: `상태: approved (2026-11-18)`.
- 나중에 범위를 넓히는 승인은 새 번호로 적는다. 기존 항목 아래에 덧붙이면 상태를 하나로 읽을 수 없다.

## contract.md 의 unverified (B1)
한 줄에 하나씩 쓴다.
```
unverified:
- R1 · 통합 테스트(docker 없음) · 확인 방법: Colima 로 실행 · 상태: 미확인
- R2 · 실기기 키보드 · 확인 방법: dev 빌드 설치 · 상태: 확인됨 (2026-12-08)
```

## runs.md 블록 (B4)
머리줄은 고정이다. 시도는 네 줄로 쓰고, 리뷰는 판정 줄을 쓴다.
```
## attempt 3 · 2026-12-07 · ctx_0f1e2d3c4b5a
변경: …
EXPECTED: …
SAW: …
증거: evidence/T-001/unit-a3.txt, evidence/T-001/screenshots/a3-01.png

## review 2 · 2026-12-07
판정: approve | changes
지적: blocker 0 · should-fix 0 · nit 8
```
증거 경로는 `*-a3.txt` 같은 줄임 표기 대신 실제 파일 이름을 쓴다.

## SESSIONS.md (레포별 워커 세션을 쓸 때)
표의 상태 칸에는 한 줄 요약만 쓰고, 긴 이력은 표 아래에 둔다.
```
| 기능 | 브랜치 | dispatch id | workspace | 단계 | 남은 확인 | 상태 |
| checkout-v2 | feat/checkout-v2 | ctx_a1b2c3d4e5f6 | /abs/path | dev | 실기기 1 | 2026-12-09 16:20 3c9e1a7 dev 반영, Deploy success |
단계: 구현 | 리뷰 | dev | master | 완료 중 하나 (머지 후에는 완료)
### checkout-v2 이력
- 2026-12-09 · 3c9e1a7 · dev 5f54941 · 실기기 확인 남음
```

## PROGRESS.md (태스크마다 덮어씀)
```
T-003 fix login redirect loop · 노드 3/5 frozen
tried:  middleware 재정렬 → 실패 (SAW 302→/dashboard)
known:  만료 세션 쿠키에서만 발생
next:   N4 billing 영향 조사 (병렬), N5 PR 생성 (A-0003 대기)
never:  migrations/ 수정
```

## summary.md (B6)
```
## T-### 요약
결과: 무엇이 바뀌었나 (PR/브랜치/파일)
done_when: 항목별 ✅/❌ + 증거 경로
최종 검증: evidence/T-###/final.log
결정: D-0012(T2, reviewer 동의), D-0013(T1) …
가정: …
실환경 미확인: 계약 unverified 사본 (R# · 확인 방법 · 상태)
형식 지적: n건(기록만)
사람 승인 대기: A-0003 (추천: …)
교훈: L-0005 → harness/loop/graph
```
