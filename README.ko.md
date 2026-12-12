# Harness · Loop · Graph

여러 단계짜리 작업을 에이전트에게 맡길 때 쓰는 Codex 및 Claude Code 플러그인입니다. 서브에이전트가 스스로 판단하고 검증합니다. 되돌릴 수 없는 일만 사람에게 올라옵니다. 모든 결정은 파일로 남습니다.

[English](./README.md) | 한국어

![개요: 요청이 계약이 되고, 노드 그래프의 각 노드가 검증 루프를 돌며, check.sh가 완료를 막고, 되돌릴 수 없는 T3 단계는 승인 큐로 묶여 사람에게 가고, 모든 것이 .agent/에 기록된다](./assets/overview.svg)

## 문제

단계가 둘 이상인 작업을 에이전트에게 맡기면 같은 실패가 반복됩니다.

- **증거 없이 끝났다고 말합니다.** 테스트 로그는 없고 "이제 통과할 겁니다"만 돌아옵니다.
- **전부 물어보거나, 아무것도 물어보지 않습니다.** 변수 이름 변경까지 승인해야 할 때가 있습니다. 운영 DB 마이그레이션을 실행한 뒤에야 알게 될 때도 있습니다.
- **상태가 채팅에만 있습니다.** 세션이 끝나면 결정, 시도, 막다른 길이 함께 사라집니다.
- **막다른 길을 다시 갑니다.** 세 번째 시도가 첫 번째 시도와 같은데 확신만 커져 있습니다.
- **병렬 에이전트가 충돌합니다.** 두 작업자가 같은 파일을 고칩니다. 한쪽이 다른 쪽을 조용히 덮어씁니다.
- **같은 실수를 두 번 합니다.** 결과물은 고쳤지만 그 실수를 통과시킨 구조는 그대로입니다.
- **자기 작업을 자기가 채점합니다.** 변경을 만든 에이전트가 그 변경이 괜찮다고 판정합니다.

## 해법

구성 요소는 세 가지입니다. 원칙은 다섯 가지입니다. **Harness**는 에이전트가 건드릴 수 있는 범위를 정합니다. **Loop**는 증거가 있어야 닫힙니다. **Graph**는 컨텍스트가 분리된 에이전트들에게 일을 나눕니다.

| 원칙 | 해결하는 문제 |
|------|---------------|
| **Gate by Undo Cost** (되돌리는 비용으로 게이트를 건다) | 전부 묻거나 아무것도 묻지 않는 문제 |
| **Evidence, Not Confidence** (확신이 아니라 증거) | 증거 없는 완료 선언, 자기 채점 |
| **If It's Not in a File, It Didn't Happen** (파일에 없으면 없던 일) | 채팅과 함께 사라지는 상태, 반복되는 막다른 길 |
| **Split by Failure, Run in Parallel** (실패 원인으로 쪼개고 병렬로 돌린다) | 에이전트 충돌, 더 배우지 못하는 루프 |
| **Fix the System, Not Just the Output** (결과물이 아니라 시스템을 고친다) | 같은 실수의 반복 |

## 다섯 가지 원칙

### 1. Gate by Undo Cost

**누가 결정할지는 모델의 확신도가 아니라 그 결정을 되돌리는 비용이 정합니다.**

| 등급 | 예시 | 결정 주체 |
|------|------|-----------|
| **T1** 원클릭 undo | 문서, 테스트, 모듈 내부 리팩터, 로컬 커밋 | 에이전트가 결정합니다. 체크가 green이면 바로 반영합니다. |
| **T2** 정리 필요 | 공용 헬퍼, 인증 로직, public API 시그니처, 의존성 추가, CI 설정 | 에이전트끼리 결정합니다. green 체크와 독립 reviewer의 동의가 필요합니다. |
| **T3** undo 불가 | 운영 DB 마이그레이션, 데이터 삭제, 배포, main push, 외부 발송, 비용 발생, 시크릿 변경 | 사람만 결정합니다. |

- T3 요청은 `.agent/APPROVALS.md`에 적습니다. 선택지, 추천안, 영향, 되돌리는 방법을 함께 적습니다.
- 요청은 모아서 한 번에 올립니다. 요청마다 추천안이 붙어 있으므로 "전부 추천대로"라는 답 하나로 끝납니다.
- 승인을 기다리는 결정에 의존하는 노드만 멈춥니다. 독립 노드는 계속 진행합니다.
- 사람이 자리에 없으면 에이전트는 T3 직전까지 준비하고 거기서 멈춥니다.

**테스트:** `git revert`로 되돌릴 수 있는 일을 사람에게 물어본 적이 있습니까?

### 2. Evidence, Not Confidence

**증거 파일이 없는 주장은 주장으로 인정하지 않습니다.**

- `done_when`은 작업을 시작하기 전에 결정적 체크로 씁니다. 테스트 이름, exit 0으로 끝나는 명령, 스크린샷 조건이 그 예입니다.
- 모든 체크는 먼저 red인 것을 확인합니다. 처음부터 green인 체크는 아무것도 증명하지 못합니다.
- 시도할 때마다 EXPECTED와 SAW를 기록합니다. 원본 로그 경로도 함께 남깁니다.
- reviewer는 계약, diff, 증거를 받습니다. implementer의 추론은 받지 않습니다.

**테스트:** 채팅을 한 번도 보지 않은 사람이 파일만 보고 작업 완료를 확인할 수 있습니까?

### 3. If It's Not in a File, It Didn't Happen

**채팅은 저장소가 아닙니다.**

- `.agent/DECISIONS.md`에는 무엇을 골랐는지, 선택지와 근거, 되돌리는 방법을 적습니다.
- `.agent/APPROVALS.md`는 사람의 승인을 기다리는 큐입니다.
- `.agent/tasks/<T-###>/runs.md`에는 실패한 시도를 포함해 모든 시도를 적습니다.
- `.agent/LESSONS.md`에는 실패와 그 실패가 만든 수정 사항을 적습니다.
- 이 파일들은 오케스트레이터만 씁니다. 서브에이전트는 구조화된 결과를 돌려주기만 합니다.
- 커밋은 노드 단위로 합니다. 커밋에는 `Task:`, `Node:`, `Decision:` 트레일러를 붙입니다. git 히스토리가 그대로 감사 로그가 됩니다.

**테스트:** 새 세션을 열었을 때, 무슨 일이 있었는지 묻지 않고 작업을 이어갈 수 있습니까?

### 4. Split by Failure, Run in Parallel

**루프 하나로 시작합니다. 실패 원인이 다른 곳에서만 노드를 나눕니다.**

- 루프 하나로 접어도 잃는 것이 없으면 그래프를 만들지 않습니다. 이 판단도 기록합니다.
- 답이 하나로 정해진 일(병합, 정렬, 중복 제거, 집계)은 모델이 아니라 코드 노드가 처리합니다.
- 모든 엣지에 early-start test를 적용합니다. "B가 A보다 먼저 시작하면 무엇이 깨집니까?"라고 묻습니다. 깨지는 것이 없으면 엣지를 지우고 둘을 병렬로 돌립니다.
- 병렬 implementer에게는 서로 겹치지 않는 fence를 줍니다. 가능하면 git worktree로 격리합니다.
- 같은 SAW가 두 번 나오면 그 루프는 더 배우지 못하는 상태입니다. 새 컨텍스트의 diagnostician이 문제를 한 번 다시 정의합니다. 그래도 결과가 같으면 노드를 `blocked`로 표시합니다. 막다른 길을 전부 첨부해 사람에게 올립니다.

**테스트:** 노드마다 그 노드에만 있는 실패 원인을 말할 수 있습니까?

### 5. Fix the System, Not Just the Output

**실패가 생기면 그 실패를 통과시킨 레이어를 고칩니다.**

| 실패 | 교훈의 형태 | 레이어 |
|------|-------------|--------|
| 필요한 정보를 보지 못했습니다 | 읽기 전용 도구나 명령 추가 | harness |
| 건드리면 안 되는 파일을 수정했습니다 | deny 규칙이나 fence | harness |
| 재현 테스트 없이 "고쳤다"고 했습니다 | CI 필수 체크 | loop |
| 같은 에러가 반복됐습니다 | 종료 조건, 피드백 형식 보강 | loop |
| 병렬 노드의 작업이 겹쳤습니다 | scope 분할 규칙 | graph |
| 사소한 변경과 위험한 변경이 같은 리뷰를 받았습니다 | undo 등급 재분류 | graph |

- Write it twice: 모든 규칙은 두 번 씁니다. `AGENTS.md`에는 이유와 함께 글로 씁니다. lint, CI, 훅, permission 중 하나로도 강제합니다. 둘 중 하나만 있으면 완료가 아닙니다.
- "에이전트에게 더 조심하라고 적는다"는 교훈으로 인정하지 않습니다. 구조로 고칠 방법이 없을 때만 허용합니다. 이때는 그 사유를 함께 적습니다.

**테스트:** 같은 실패가 내일 다시 일어난다면, 모델의 기억 말고 무엇이 그 실패를 막습니까?

원칙별 구체적인 사례는 [EXAMPLES.md](./EXAMPLES.md)(영문)에 있습니다.

## 스킬이 자기 규칙을 검사합니다

원칙 5는 이 스킬에도 적용됩니다. 규칙은 `skills/harness-loop-graph/SKILL.md`에 글로 있습니다. `skills/harness-loop-graph/scripts/check.sh`에는 같은 규칙이 코드로 있습니다. `check.sh`는 의존성이 없는 bash 스크립트입니다. 기록이 완료 조건을 충족하지 않으면 작업을 완료로 인정하지 않습니다.

| 규칙 | 실패하는 경우 |
|------|---------------|
| `evidence` | `done_when` ID가 `summary.md`에 없거나, 체크되지 않았거나, `evidence:` 경로가 없거나, 그 경로에 파일이 없습니다 |
| `t2-review` | T2 결정의 `Decided by:` 줄에 `reviewer`와 `approve`가 없습니다 |
| `t3-gate` | T3 노드가 `frozen`인데 그 노드를 포함한 `approved` 승인이 없습니다 |
| `pending-gate` | 노드가 `frozen`인데 `pending` 또는 `blocked` 승인이 아직 그 노드를 가리킵니다 |
| `loop-budget` | `blocked`가 아닌 노드의 시도가 3회를 넘거나, 같은 `SAW:`가 3번 이상 나왔습니다 |
| `unverified` | 계약의 `- [R<n>]` 항목(실환경에서만 확인할 수 있는 것)이 `summary.md`에 없거나, `approved`가 아닌 승인으로 `accepted` 처리됐습니다 |

다음은 승인이 아직 pending인 T3 노드를 완료로 표시했을 때의 출력입니다.

```
$ .agent/bin/check.sh T-001
FAIL [t3-gate] T-001: N3 is a frozen T3 node with no approved approval listing it
FAIL [pending-gate] T-001: N3 is frozen but an approval for it is still pending/blocked
check.sh: 2 violation(s)
```

기록에 문제가 없으면 `check.sh: ok (1 task(s))`를 출력하고 exit 0으로 끝납니다. 위반이 있으면 exit 1, 사용법 오류는 exit 2입니다. `check.sh`가 읽는 파일 형식은 `skills/harness-loop-graph/references/formats.md`에 있습니다. `bash tests/run.sh`는 모든 규칙을 테스트합니다.

`check.sh`는 현실이 아니라 기록을 검사합니다. 증거 파일이 존재하는지는 알 수 있습니다. 그 파일의 내용이 사실인지, reviewer가 diff를 실제로 읽었는지는 알 수 없습니다. 이 빈틈은 독립 reviewer가 메웁니다.

## 설치

**요구 사항:** awk, grep, sed가 있는 bash 3.2 이상이 필요합니다. permission 규칙과 트레이스 훅은 Claude Code 기준입니다. 다른 에이전트에는 로그를 직접 남기는 대체 방법이 있습니다. `jq`는 없어도 됩니다. 하네스는 저장소에 `.agent/` 디렉터리를 만듭니다. 이 디렉터리는 git으로 추적합니다. 트레이스와 생성된 현황판은 Git 추적에서 제외합니다.

### Codex 플러그인

`codex plugin add`를 지원하는 CLI에서 이 저장소 루트로 이동한 뒤 한 번 실행합니다. 패키징 스크립트는 공용 스킬, 매니페스트, 라이선스만 복사합니다. Git 이력과 이 저장소의 작업 기록은 제외합니다. 아직 없는 경로를 지정하고, 생성된 폴더는 로컬 마켓플레이스로 유지하세요.

```bash
bash scripts/package-codex.sh "$HOME/harness-loop-graph-marketplace"
codex plugin marketplace add "$HOME/harness-loop-graph-marketplace"
codex plugin add harness-loop-graph@harness-loop-graph
codex plugin list --marketplace harness-loop-graph
```

**작업할 프로젝트**에서 새 Codex 세션을 열고 `$` 메뉴에서 스킬을 선택하거나 아래 요청을 한 줄씩 보냅니다.

```text
$harness-loop-graph:harness-loop-graph 이 저장소에 하네스를 설정해줘. 프로젝트 조사와 독립 검토에 서브에이전트를 사용해줘.
$harness-loop-graph:harness-loop-graph 이슈 #142를 수정하고 결과를 검증해줘.
```

플러그인을 설치하는 것만으로 프로젝트가 변경되지는 않습니다. 처음 설정할 때 기존 `AGENTS.md`에 필요한 지침을 병합하고 `.agent/`를 만듭니다. Codex의 샌드박스와 승인 설정은 유지합니다. 각 시도에 사용한 명령은 `runs.md`에 기록하며 T2 작업은 독립 검토가 필요합니다.

기본 브랜치에 이 버전이 포함되어 있으면 `codex plugin marketplace add DalecB/harness-loop-graph`로 [저장소 마켓플레이스](https://developers.openai.com/plugins/build/plugins)를 등록하고 위의 `codex plugin add` 명령을 실행해도 됩니다.

### Claude Code 플러그인

Claude Code 안에서 마켓플레이스를 추가합니다.
```
/plugin marketplace add DalecB/harness-loop-graph
```

그다음 플러그인을 설치합니다.
```
/plugin install harness-loop-graph@harness-loop-graph
```

**업데이트.** 플러그인 업데이트는 `.claude-plugin/plugin.json`의 `version`을 따릅니다. `/plugin marketplace update harness-loop-graph`를 실행하거나, `/plugin` → Marketplaces에서 이 마켓플레이스의 자동 업데이트를 켭니다.

### Claude Code 스킬 직접 복사

`skills/harness-loop-graph`를 `~/.claude/skills/`(모든 프로젝트) 또는 `.claude/skills/`(프로젝트 하나)에 복사합니다.
```bash
git clone https://github.com/DalecB/harness-loop-graph
cp -r harness-loop-graph/skills/harness-loop-graph ~/.claude/skills/
```

## 현황판 (선택)

`skills/harness-loop-graph/dashboard/build.py`는 여러 저장소의 `.agent/` 기록을 읽어 HTML 한 장을 만듭니다. 나를 기다리는 승인, 남은 실환경 확인, 결정, 시도와 증거를 기능별로 묶어 보여 줍니다. 파이썬 표준 라이브러리만 씁니다.

```bash
python3 skills/harness-loop-graph/dashboard/build.py --root <프로젝트>            # <프로젝트>/.agent/dashboard.html
python3 skills/harness-loop-graph/dashboard/build.py --root <저장소들이 있는 폴더> --serve 8765   # 열 때마다 다시 읽는 실시간 판
```

허용 목록에 있는 기록 파일만 읽고, 비밀처럼 보이는 문자열은 가리며, 트레이스에서는 시각·세션·도구 이름만 씁니다. 스킬은 만들기 전에 먼저 묻습니다. 테스트: `cd skills/harness-loop-graph/dashboard && python3 -m unittest discover tests` (예시 데이터는 가상 프로젝트입니다).

## 사용법

저장소마다 한 번 부트스트랩합니다.
```
set up harness-loop-graph in this repo
```
에이전트가 프로젝트를 정찰합니다. test, lint, build의 베이스라인을 기록합니다. `AGENTS.md`와 `.agent/`(체커는 `.agent/bin/check.sh`)를 만듭니다. Claude Code에서만 permission과 트레이스 훅을 `.claude/settings.json`에 병합합니다. 기존 `AGENTS.md` 지침을 보존합니다. `CLAUDE.md`는 Claude Code에서만 수정합니다.

그다음 태스크를 실행합니다.
```
fix issue #142 with harness-loop-graph
```
한국어로 "이 저장소에 harness-loop-graph 설치해줘", "#142 이슈를 harness-loop-graph로 고쳐줘"라고 해도 됩니다. 작업이 끝나면 짧은 메시지가 돌아옵니다. 메시지에는 결과, 승인이 필요한 항목, `summary.md` 경로가 들어 있습니다.

## 핵심 통찰

[Andrej Karpathy의 글](https://x.com/karpathy/status/2015883857489522876)은 LLM으로 코딩하는 방법을 다룹니다. 그 글의 한 줄이 이 스킬의 중심에 있는 루프를 잘 설명합니다.

> "Don't tell it what to do, give it success criteria and watch it go."

이 저장소는 독립 프로젝트입니다. Karpathy는 이 저장소와 관련이 없습니다. 이 저장소는 루프를 사람 없이 돌리는 데 필요한 나머지를 더합니다.

- **Harness**가 있어야 루프가 건드릴 수 있는 범위가 제한됩니다. 루프가 한 일도 흔적으로 남습니다.
- **Graph**가 필요합니다. 작업의 각 부분을 맡는 에이전트는 그 부분만 컨텍스트에 담습니다. 누구도 자기 작업을 직접 리뷰하지 않습니다.
- **Gate**가 필요합니다. 되돌릴 수 없는 일은 루프가 스스로 닫지 않고 사람을 기다립니다.

## 잘 작동하는지 확인하는 방법

- **승인 요청이 추천안과 함께 묶음으로 옵니다.** 답은 대부분 한 줄로 끝납니다.
- **끝난 태스크마다 증거 경로가 적힌 `summary.md`가 있습니다.** 그 태스크에 대해 `check.sh`가 exit 0으로 끝납니다.
- **`.agent/LESSONS.md`가 늘어납니다.** 같은 실패가 다시 나오지 않습니다.
- **reviewer가 가끔 수정을 요구합니다.** 항상 승인만 하는 reviewer는 리뷰가 형식적이라는 신호입니다.
- **새 세션이 `.agent/`만 읽고 작업을 이어갑니다.** 지난 일을 다시 설명할 필요가 없습니다.

## 커스터마이징

- **Gate policy.** 등급 표는 프로젝트 `AGENTS.md`의 `Gate policy` 섹션에 복사됩니다. 그 섹션을 고치면 고친 내용이 우선합니다.
- **Claude Code 권한 설정.** `.claude/settings.json`의 deny, ask 목록은 `skills/harness-loop-graph/templates/`의 기본값에서 출발합니다. 부트스트랩에서 찾은 위험 지역에 맞게 조정합니다.
- **루프 예산.** `check.sh`는 환경 변수 `HLG_MAX_ATTEMPTS`를 읽습니다. 기본값은 3입니다.
- **역할.** 역할별 프롬프트는 `skills/harness-loop-graph/references/roles.md`에 있습니다.

## 트레이드오프

이 워크플로우는 사소한 작업에는 무겁습니다. 오타 수정이나 한 줄짜리 변경에는 single-loop 모드를 쓰거나 스킬을 쓰지 않는 편이 낫습니다.

훅과 permission 규칙은 Claude Code 전용입니다. 다른 환경에서는 오케스트레이터가 사용한 도구와 명령을 `runs.md`에 직접 적습니다. 역할 프롬프트는 general-purpose 에이전트에 붙입니다.

`check.sh`는 장부가 맞는지만 검사합니다. 단계를 건너뛰면 드러나게 해 줍니다. 거짓으로 쓴 기록을 참으로 바꿔 주지는 못합니다.

## 관련 프로젝트

- [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills)의 `agent-harness`: 실행 가능한 루프 컨트롤러입니다. 검증되지 않은 태스크가 있으면 종료를 거부합니다.
- [stellarlinkco/myclaude](https://github.com/stellarlinkco/myclaude)의 `harness`: 여러 세션에 걸친 장기 작업을 다룹니다. 실패하면 git으로 롤백합니다. 에러는 유형별로 분류합니다.
- [Dfintz/Fintz-harness-kit](https://github.com/Dfintz/Fintz-harness-kit): 여러 코딩 에이전트(Claude Code, Codex, Cursor 등)에 공통으로 쓰는 운영 계약입니다. 스킬로도, 루프 엔진이 들어 있는 Claude Code 플러그인으로도 배포됩니다.
- Birgitta Böckeler의 ["Harness engineering for coding agent users"](https://martinfowler.com/articles/harness-engineering.html) (martinfowler.com): 에이전트를 모델과 하네스의 합으로 보는 관점을 제시합니다.

이 저장소는 세 가지에 집중합니다. 결정 정책은 되돌리는 비용을 기준으로 합니다. 사람 승인은 추천안과 함께 묶어서 올립니다. 학습 규칙은 실패를 담당 레이어에 연결합니다.

## 라이선스

MIT 라이선스입니다. [LICENSE](./LICENSE)를 참고하세요.

영어판과 같은 규칙을 담은 한국어판 스킬은 [`docs/ko/`](./docs/ko/SKILL.md)에 있습니다.
