# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
- 지금: 하네스(harness-loop-graph)로 AI 에이전트 작업을 지휘하는 개발자 본인(오케스트레이터). 두 장면에서 본다.
  - 매일: 작업 중간에 열어 "지금 나를 기다리는 것"(승인 대기, 실환경 미확인)과 기능별 진행 상태를 빠르게 확인.
  - 마무리: 기능을 끝낼 때 무엇을 결정했고, 무엇을 시도·실패했고, 어떤 증거가 남았는지 되돌아봄.
- 나중(당장은 아님): 팀(PM·팀원)에게 진행과 결정 근거를 공유.

## Product Purpose
`.agent/` 아래 텍스트 기록(SESSIONS, DECISIONS, APPROVALS, tasks/runs, evidence, traces)을 한 화면에서 읽히게 만든다. 성공 = 텍스트를 열지 않고도 "무엇이 나를 기다리나 / 기능이 어디까지 왔나 / 왜 그렇게 정했나"에 답할 수 있음.

## Positioning
여러 레포에 흩어진 같은 기능의 기록을 기능 단위로 합쳐 보여 준다. 레포마다 복사된 결정·승인은 한 건으로 합친다.

## Operating Context
- 생성기 `build.py`가 `--root` 아래 `.agent/`를 찾아 JSON을 만들고 `template.html`에 끼워 HTML 한 파일을 만든다.
- 결과는 Claude 앱(claude.ai Artifact)으로 올려서 본다. 로컬 file:// 열기도 가능해야 한다.
- 기록 형식이 자유 문장이라 일부 값(단계, 승인 상태)은 추정값이다. 추정임을 숨기지 않는다.

## Capabilities and Constraints
- 정보 구조: 기능 목록 → 기능 상세(사용자 확정). 첫 화면은 기능 목록과 대기 항목, 기능을 누르면 그 기능의 결정·태스크·증거를 넓게.
- Artifact 제약을 충족해야 한다(사용자가 밝힌 유일한 제약): 외부 스크립트는 허용 CDN만, 나머지 인라인, 16MB 이하.
- 데이터: build.py 가 만드는 JSON(schema 1). 트레이스는 시각·세션·도구만, 비밀 모양 문자열 가림.
- UI 문구는 한국어.

## Evidence on Hand
- 예시 데이터: `tests/fixture/` 의 가상 프로젝트(api·web·jobs 세 저장소, 기능 4개, 결정 5, 승인 5, 태스크 3, 증거 15).
- 기록 형식: 스킬의 `references/formats.md`. 영어 형식과 한국어 형식을 모두 읽는다.

## Product Principles
1. 나를 기다리는 것이 먼저 보인다.
2. 한 번에 한 기능에 집중한다. 밀도보다 읽힘.
3. 추정은 추정이라고 말한다.
4. 기록에 없는 것을 꾸며내지 않는다.

## Brand commitment
- 2026-12-09: Two rerolls of the visual direction, then the user picked "SaaS standard with no metaphor". Linear, Vercel, Sentry, and GitHub set the quality bar. Do not use metaphor worlds (shipping, subway, timetable, etc.).
