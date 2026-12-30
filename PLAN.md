# AI Agent 개발 환경 실습 계획

AI Agent Workflow Lab · v1.2 · 확정 · 2026-12-30

재고·주문 API 하나를 점진적으로 개발하면서 Skill로 반복 작업을 표준화하고, 독립적으로 맡길 수 있는 작업을 Subagent에 위임한다. 마지막에는 새 세션에서 기존 작업을 이어서 완료한다.

- 기간 1~2주 · 실습 20시간 + 예비 5시간 = 최대 25시간
- 하루 최대 2시간 30분. 단계별 시간은 기록과 검토를 포함한 예상치다. 일찍 끝나면 다음 단계에 들어가도 된다.
- 저장소 `ai-agent-workflow-lab` · 05. 디버깅 및 검증 실습 완료
- 다음 학습 단계는 06. Custom Skills 제작이다.

## 진행표

상태는 대기 → 진행 → 완료 순으로 갱신한다. 중단하면 보류로 표시하고 아래에 다음 행동을 적는다. 단계 번호는 날짜와 무관하다. 00은 관리용이며 실습 시간에서 제외한다.

| 단계 | 주제 | 예상 시간 | 상태 | 실제 시간 | 학습 기록 |
|---|---|---:|---|---|---|
| 00 | 프로젝트 관리 및 계획 | 산정 제외 | 진행 | — | PLAN.md |
| 01 | 개발 환경 구성 | 2시간 | 완료 | 약 2시간 | 01_environment.md |
| 02 | Agent Skills 기초 | 1.5시간 | 완료 | 미측정 | 02_agent_skills.md |
| 03 | Agent Skills 탐색 및 활용 | 1.5시간 | 완료 | 미측정 | 03_skill_discovery.md |
| 04 | Superpowers 기반 개발 | 2.5시간 | 완료 | 미측정 | 04_superpowers.md |
| 05 | 디버깅 및 검증 | 1.5시간 | 완료 | 미측정 | 05_debugging.md |
| 06 | Custom Skills 제작 | 2시간 | 대기 | — | 06_custom_skills.md |
| 07 | Multi-Agent 및 Custom Agents | 2.5시간 | 대기 | — | 07_multi_agent.md |
| 08 | Git Worktree 및 병렬 개발 | 2시간 | 대기 | — | 08_git_worktree.md |
| 09 | Herdr TUI 및 공식 Skill | 2시간 | 대기 | — | 09_herdr.md |
| 10 | 종합 실습 및 개발 환경 확정 | 2.5시간 | 대기 | — | 10_workflow.md |
| 합계 | 예비 시간 제외 | 20시간 | | | |

### 다음 세션에 전달할 내용

- 현재 단계 — 05. 디버깅 및 검증 실습 완료. 두 번째 완료 조건은 이해 평가를 생략해 미체크
- 다음 단계 — 06. Custom Skills 제작
- 저장소 — ai-agent-workflow-lab
- 기준 브랜치 — main. 05단계 작업 브랜치 `feat/order`는 아직 main에 병합하지 않음
- 학습 기록 — docs/01_environment.md, docs/02_agent_skills.md, docs/03_skill_discovery.md, docs/04_superpowers.md, docs/05_debugging.md
- 명세와 구현 기록 — `.scratch/inventory-stock/`과 `.scratch/order-creation/`의 spec.md, plan.md
- 개발 환경 — Windows 11, PowerShell 7.7.1, Python 3.13.16, uv 0.14.0
- 실행 환경 — FastAPI, Uvicorn, Pydantic, pytest, HTTPX2, Ruff
- Agent 환경 — Codex CLI 0.180.0, Claude Code CLI 2.1.330, Claude Code VS Code 확장 2.1.358(02단계 구현에 사용), Herdr TUI 0.9.5
- 구현 상태 — Health API, 상품 등록 및 단건 조회 API, 재고 입출고 API, 주문 생성 API(SQLite). 주문 조회와 취소는 미구현
- 업무 규칙 — 재고·주문 규칙 10개, 단계별 보류 사항, 제외 범위 확정. docs/03_skill_discovery.md 8장 참조
- 도메인 용어 — GLOSSARY.md 기준. ADR은 작성하지 않음
- 데이터베이스 — 실습용은 루트의 `inventory.db`(Git 제외), 테스트용은 테스트별 임시 DB. 2026-12-30 실습용 DB에 `stock` 컬럼과 `orders` 테이블을 차례로 반영했으며, 각각의 반영 전 백업은 `inventory.backup.db`와 `inventory.backup-05.db`(모두 Git 제외). 백업 복원은 시험하지 않음
- 검증 결과(05단계) — Ruff 통과, pytest 178 passed, Codex 독립 교차 검토에서 실제 결함 0건. 디버깅 실습은 수정 전 2 failed, 176 passed에서 수정 후 178 passed. 실습용 DB에 실제 주문 요청은 보내지 않음
- 검증 결과(04단계) — Ruff 통과, pytest 118 passed, Codex 독립 교차 검토에서 확정적인 구현 결함 없음, 사용자의 Swagger UI 확인과 ChatGPT의 반영 후 DB 검증 완료. 실습용 DB에 실제 입출고 요청은 보내지 않음
- 설치한 Skill — `.claude/skills/`에 find-skills, setup-matt-pocock-skills, grill-with-docs, grilling, domain-modeling. 모두 유지하며 Codex 경로에는 설치하지 않음. 원본 라이선스는 같은 폴더의 LICENSE-vercel.txt, LICENSE-mattpocock.txt
- 설치한 Plugin — Superpowers 7.0.2(`claude-plugins-official`, 커밋 `22f0b46`). 04단계에서는 Claude Code에만 Local 범위로 설치했으며 유지함. 설치 화면의 다른 마켓플레이스 `anthropic-plugin-directory`는 7.1.0(`522986d`, ChatGPT가 원본 manifest에서 확인)이며 설치하지 않음. 설정 파일 `.claude/settings.local.json`은 사용자 전역 Git 제외 규칙으로만 제외됨
- Skill 설정 — 이슈는 로컬 Markdown(`.scratch/`), Triage 미사용, 도메인 문서는 Single-context. `docs/agents/` 참조
- 지침 관리 — AGENTS.md 공통 규칙과 CLAUDE.md 참조 구성 완료. Git 명령은 조회를 포함해 사용자가 실행(AGENTS.md 4장, v1.2에서 반영)
- 지침 검증 — 두 CLI의 새 세션에서 공통 규칙 인식 확인(01단계), Claude Code와 Codex의 새 세션에서 이슈·도메인 문서 지침 6개 항목 인식 확인(03단계). Claude Code의 실제 작업 시 지침 준수는 Plan 모드 구현 1회에서 확인(02단계)
- 서버 포트 — 8002 사용
- 미확인 사항(01단계) — Codex Plugin 조회 지연 원인, 새로운 환경에서의 의존성 재현
- 미확인 사항(02단계) — 암시적 호출의 Skill 사용 여부, 추가 리소스 실제 조회 여부
- 미확인 사항(03단계) — Skills CLI 배포 코드 전체와 취약점, setup Skill의 첫 호출 실패 원인, 세션 로그를 통한 하위 Skill 호출 및 절차 준수 여부
- 미확인 사항(04단계) — Hook 실행 로그, Subagent-driven 방식과 보조 스크립트의 실제 동작, 동시 입출고 요청
- 미확인 사항(05단계) — 교차 검토에서 추가한 테스트가 잘못된 구현에서 실제로 실패하는지 여부(타당성과 검출 가능성은 정적 분석함), 동시 주문, 커밋 실패, Agent의 자율적인 Skill 선택과 검증 설계
- Codex의 지침 준수 — 독립 검토에서 Git 명령 금지 위반 2회를 스스로 보고함(`git status -sb`). 해당 명령의 직접 실행 로그는 미확인. 실제 구현 작업에서 승인 정책을 준수하는지는 미확인
- 해결된 사항 — 상품명에 단독 서로게이트 입력 시 500 반환(`d49edc9`에서 422로 수정), `.scratch/`의 Git 포함 여부(포함하기로 결정)
- 알려진 제한 — 입출고와 주문의 중복 요청 방지 없음, `2^53`을 초과하는 정수의 JavaScript 정밀도, 깊은 중첩 입력의 환경별 차이. 전체 목록은 docs/04_superpowers.md 12장과 `.scratch/order-creation/spec.md` 9장 참조
- 보류 사항 — Herdr Hook 신뢰 승인, 대체 422 응답의 구조 검증 보강, 주문 후 입출고를 포함한 통합 흐름 검증(08단계에서 재검토)
- Agent 운영 주의 — 04단계에서 Claude Code의 미승인 Python 실행과 프로젝트 외부 임시 파일 생성, Codex의 Git 금지 지침 위반이 있었음. 허용할 행동을 명시하고 코드 실행 전 승인 범위를 확인
- Git 기준(05단계) — 정상 구현 검증 커밋 `a653a66`, 디버깅 실습 기준 커밋 `7c370db`. 두 커밋 사이에 구현, 테스트, 의존성 변경 없음(사용자 확인)
- Git 상태(05단계 기록 작성 전, 2026-12-30 사용자 확인) — `feat/order`의 HEAD `7c370db`, 작업 트리 깨끗함, 실습 브랜치 `practice/debugging` 삭제 완료. main 병합과 Push는 미진행
- Git 기준(04단계) — main의 `0a3562e`(04단계 문서 정비 및 병합 완료 기준 커밋). 04단계 학습 기록 작성 커밋은 `02da577`, 04단계 시작 커밋은 `a7204b1`
- 완료된 Git 작업(04단계, 2026-12-30 사용자 확인) — `feat/inventory`의 main 병합, origin/main Push 및 동기화, 로컬 `feat/inventory` 브랜치 삭제. 확인 당시 미커밋 변경 없음
- 세션 재개 시 확인 — 현재 브랜치, 최신 커밋, 미커밋 변경, `feat/order`의 main 병합 여부, main과 origin/main의 차이. `7c370db` 이후의 커밋과 Push 여부는 이 문서가 아닌 사용자가 전달한 Git 조회 결과로 확인
- 누적 시간 — 02~05단계 미측정으로 산정하지 않음(01단계 약 2시간)

먼저 05단계 문서의 커밋, `feat/order`의 main 병합, Push 여부를 각각 결정하고 승인된 작업만 사용자가 실행한다.
06단계를 시작할 때 사용자가 전달한 결과로 실제 Git 상태를 다시 확인하고, 승인 후 사용자가 main에서 새 작업 브랜치를 만든다.
05단계에서 반복한 검증 명령과 결과 보고 방식을 바탕으로 `project-verification`의 호출 조건과 범위를 정한 뒤 제작한다.

> 최신 PLAN.md에서 현재 단계와 다음 행동을 확인해. 공통 지침과 해당 단계 기록을 읽고 실제 파일과 대조해. Git 명령은 조회를 포함해 직접 실행하지 마. 브랜치, 최신 커밋, 변경 상태, 원격 반영 상태를 확인할 명령어와 목적, 예상 결과를 알려 주고 내가 결과를 전달할 때까지 기다려. 직접 확인할 수 없는 내용은 구분해 줘. 완료 항목, 미해결 문제, 다음 작업 범위를 간단히 보고하고 승인 전에는 파일이나 설정을 변경하지 마.

## 실습 범위와 운영 원칙

- Windows에서 VS Code와 Windows Terminal을 사용한다. PowerShell을 기준으로 진행하고 기존 Git Bash도 유지한다. WSL은 호환성 문제로 필요할 때 검토한다.
- Python과 uv로 환경을 관리한다. FastAPI, Uvicorn, Pydantic, SQLite로 API를 구성하고 Swagger UI로 확인한다. pytest와 HTTPX2로 API를 테스트하고 Ruff로 형식과 코드 품질을 검사한다. 별도 프론트엔드, 로그인, 배포는 제외한다.
- Codex CLI와 Claude Code의 기본 기능을 먼저 익힌다. Superpowers는 개발 절차에, Herdr TUI는 여러 CLI 세션 관리에 사용한다. Spec Kit과 GStack은 중복 설치하지 않는다.
- 단일 Agent로 시작해 독립적인 조사나 검토부터 위임한다. 모델별 성능 경쟁이나 동일 시스템 반복 구현은 하지 않는다.
- 설치와 파일 변경은 아래 승인 기준을 따른다. 기존 사용자 변경을 보존하고 실습용 DB와 테스트용 DB를 분리한다.
- 기존 구독 한도 내에서 진행한다. API 과금, 추가 크레딧 구매, 요금제 변경은 기본 범위에서 제외한다. 사용량이 부족하면 로컬 테스트와 기록 정리로 전환한다.
- 시간이 부족하면 선택 체험부터 줄인다. 예비 5시간은 설치 문제와 복습에만 사용한다. 25시간에 도달하면 미완료 항목과 원인을 기록한다.

### 역할과 승인 범위

사용자는 핵심 명령을 직접 실행하고 Skill 호출, 작업 위임, 결과 판단을 연습한다. ChatGPT는 목적과 예상 결과를 설명하고 오류 분석과 기록 정리를 돕는다. Codex와 Claude Code에는 승인한 범위의 구현과 검토를 맡긴다.

| 작업 | 진행 기준 |
|---|---|
| 파일 읽기, 도구 버전·환경 확인 | 변경 없이 진행 |
| Git 상태·이력 조회 | Agent가 목적, 명령어, 예상 결과를 제공하고 사용자가 실행해 결과를 전달 |
| 설치, 설정 변경, 코드·문서 작성 | 대상과 변경 범위를 먼저 설명하고 승인 후 실행 |
| 브랜치·Worktree 생성 | 대상과 변경 범위를 먼저 설명하고 승인 후 사용자가 실행 |
| 로컬 커밋 | 명시적으로 승인된 경우에만 사용자가 실행 |
| 원격 푸시, PR 생성, 병합, 변경 폐기 | 해당 작업에 대한 명시적 승인 후 사용자가 실행 |
| 파일 삭제 | 해당 작업에 대한 명시적 승인 후 실행 |

Git 명령은 조회를 포함해 사용자가 실행한다. 사용자가 특정 명령의 실행을 명시적으로 허용한 경우에만 해당 범위에서 Agent가 실행한다. 세부 기준은 AGENTS.md 4장을 따른다.

승인된 범위는 다시 묻지 않는다. Skill이 문서 생성이나 커밋을 제안해도 같은 기준을 적용한다.

### 채팅과 기록 관리

- 진행표의 번호와 주제를 그대로 채팅 제목, 상세 제목, 학습 문서 첫 제목에 사용한다. 예를 들어 03번 채팅과 문서 제목은 `03. Agent Skills 탐색 및 활용`이다.
- 00은 전체 관리에 사용한다. 01~10은 단계마다 새 채팅을 열고 같은 단계의 오류는 원래 채팅에서 해결한다.
- 저장소 생성 전에는 프로젝트 소스의 최신 승인본을 사용한다. 생성 후에는 저장소 루트의 `PLAN.md`를 관리한다. 재개 시 사용자가 전달한 결과로 현재 브랜치, 미커밋 변경, 로컬과 원격의 커밋 차이를 확인한다. 미푸시 변경이 있으면 GitHub만 보고 진도를 판단하지 않는다. 중복 파일은 승인 후 정리한다.
- 접근할 수 없는 저장소나 로컬 상태는 미확인으로 표시한다. 기록과 코드가 다르면 차이를 먼저 보고한다.
- 단계 종료 전에는 사용자가 핵심 원리와 재사용 조건을 설명하고 실행 결과를 확인한다. 기록과 진도 갱신은 함께 검토받는다.

## 단계별 실습

### 00. 프로젝트 관리 및 계획

- v0.3 독립 검토와 사용자 승인을 마치고 v1.0을 확정했다. 후속 변경은 목표, 선행 조건, 시간, 도구 중복, 사용량에 미치는 영향을 검토한다.
- 승인된 수정만 반영하고 확정본을 프로젝트 소스에 등록한다. 진행 중 범위 변경과 시간 조정도 이 채팅에서 결정한다.
- 10단계 종료 후 실제 소요 시간과 미완료 항목을 검토한다.

- [x] 실습 시작 전 기준 문서와 버전을 확정했다.

### 01. 개발 환경 구성

1. PowerShell에서 다음 명령으로 설치 상태를 확인한다. 없는 도구는 목록에만 기록한다.

```powershell
$PSVersionTable.PSVersion
git --version
python --version
uv --version
node --version
npm --version
npx --version
codex --version
claude --version
herdr --version
Get-Command bash -All
where.exe bash
Test-Path -LiteralPath 'C:\Program Files\Git\bin\bash.exe' -PathType Leaf
```

2. Codex의 `/status`, Claude Code의 `/status`와 `/usage`로 인증과 한도를 확인한다. 키, 토큰, 계정 식별자는 기록하지 않는다. Git 사용자 설정 유무와 상위 지침, 전역 Skill·Plugin·Agent 목록을 확인한다. Node.js 계열 도구는 npx를 사용하는 경우에만 준비한다. PATH 조회 결과와 실제 파일 존재 여부를 구분한다. 전역 PATH는 유지한다.
3. 승인 후 실습 저장소를 만들고 확정본을 루트에 `PLAN.md`로 저장한다. uv가 여전히 없으면 승인 후 설치한다. Python 환경, 기본 API, 테스트, `README.md`, 의존성 잠금 파일을 준비한다. Git 상태와 브랜치, 기준 커밋 유무를 확인한다. 로컬 실행과 GitHub 원격 연결은 구분해 진행한다.
4. 공통 규칙을 루트 `AGENTS.md`에 작성한다. `CLAUDE.md`에서는 첫 줄에 `@AGENTS.md`를 두고 Claude 전용 규칙만 추가한다. 상위 폴더의 기존 지침도 확인한다.
5. 새 세션에서 두 도구에 프로젝트의 테스트 명령과 수정 전 승인 규칙을 설명하도록 요청한다. 실제 지침과 대조한다.

- [x] 두 도구의 공통 지침과 전용 설정이 어디에서 로드되는지 설명할 수 있다.
- [x] 두 CLI에서 공통 규칙을 확인하고, API 실행과 기본 테스트에 성공했다.

### 02. Agent Skills 기초

- 기존 Skill 하나의 `SKILL.md`에서 이름, 설명, 본문을 구분한다. 참고 문서와 스크립트를 언제 읽거나 실행하는지 확인한다. 필요한 자료를 그때 읽는 방식(Progressive Disclosure)과 전역·프로젝트 설치 범위를 비교한다. Codex는 `.agents/skills/`, Claude Code는 `.claude/skills/`부터 확인한다.
- 같은 개발 요청에서 Skill은 절차, Plugin은 배포 묶음, MCP는 도구와 데이터 연결 규격, Subagent는 위임받은 작업의 실행 주체임을 예로 설명한다.
- 같은 읽기 전용 작업을 명시적 호출과 일반 요청으로 시도한다. 호출 여부는 도구의 실행 표시나 기록으로 확인하며 근거가 없으면 미확인으로 남긴다.
- 상품 등록과 조회를 구현한다. 없는 상품에 대한 응답도 테스트한다.

- [x] 일반 지침, Skill, 실행 도구의 역할을 구분하고 상품 등록·조회 테스트를 통과했다.

### 03. Agent Skills 탐색 및 활용

- Skills.sh와 `find-skills`로 후보를 찾는다. 설치 순위는 참고 지표로 사용하고 원본 저장소, 권한, 실행 코드, 의존성을 확인한다.
- Matt Pocock의 `setup-matt-pocock-skills`와 `grill-with-docs` 설치 여부를 확인한다. 개별 설치 시 `grill-with-docs`가 호출하는 `grilling`과 `domain-modeling`도 포함한다. 기존 지침과 변경 예정 파일, 문서 저장 위치를 먼저 검토한다.
- 미설정 저장소에서는 승인 후 `/setup-matt-pocock-skills`를 한 번 실행한다. 이슈 관리는 GitHub CLI(`gh`) 없이 쓸 수 있는 로컬 Markdown을 우선한다.
- `git status --short`와 `git diff`로 새 파일과 지침 변경을 확인한다. `CLAUDE.md`에만 추가된 규칙 중 두 CLI가 공유할 내용은 승인 후 `AGENTS.md`로 옮긴다. `CLAUDE.md`의 `@AGENTS.md` 참조를 유지하고 두 CLI에서 인식을 확인한다.
- `grill-with-docs`로 재고와 주문 규칙을 검토한다. 문서 작성 범위를 먼저 합의하고 Skill의 적용 범위, 업데이트 및 제거 방법도 확인한다.
- OpenAI의 `code-change-verification`에서 검증 순서를 읽는다. 시간이 남으면 NVIDIA의 `nvidia-skill-finder`와 `rag-eval` 구조를 살펴본다. GPU 환경 구축은 생략한다.

- [x] 후보 하나를 직접 사용하고 유지·제거 여부를 근거와 함께 정했다.

### 04. Superpowers 기반 개발

- 한 CLI에서 먼저 공식 마켓플레이스 제공자와 버전을 확인한다. 동일 Skill을 여러 경로로 설치하지 않는다.
- `git branch --show-current`로 작업 위치를 확인한다. 기존 실습용 기능 브랜치가 있으면 그곳에서 진행한다. `main`이나 `master`라면 첫 수정 전에 승인 후 기능 브랜치를 만든다.
- 설계 문서와 별도 작업 공간의 생성 범위를 합의한다. `executing-plans` 실행 전에는 작업별 로컬 커밋 허용 여부를 명시한다. 커밋 승인이 없으면 변경과 검증 결과만 보고한다. Worktree의 기본 개념은 여기에서 확인하고 병렬 개발과 통합·정리는 08에서 다룬다.
- `brainstorming`으로 입출고 조건을 정하고 `writing-plans`로 작은 작업으로 나눈다.
- `test-driven-development`와 `executing-plans`를 활용한다. 실패하는 테스트 확인 → 최소 구현 → 통과 확인 → 리팩터링 순서로 진행한다.
- 수량이 0 이하이거나 재고를 초과하는 출고에서는 상태가 바뀌지 않는지 확인한다.

- [x] 정상 입출고와 잘못된 요청을 검증하고 구현 전후 테스트 결과를 기록했다.
- [x] 테스트를 먼저 실패시키는 이유와 각 Skill이 담당한 작업을 설명할 수 있다.

### 05. 디버깅 및 검증

- 주문 생성 시 재고를 차감하도록 구현한다. 아래 조건으로 정상 동작을 검증한 뒤, 승인 후 사용자가 기준 커밋을 만들고 별도 실습 브랜치를 준비한다.
- 초기 재고 10개에서 각각 독립적으로 주문한다. 3개 주문 후 7개, 10개 주문 후 0개, 11개 주문 거부 후 10개를 기대한다. 음수 수량과 없는 상품도 확인한다.
- 오류 준비 세션의 Agent가 승인된 실습 브랜치에서 주문 또는 재고 처리 코드에 오류 하나를 넣는다. 기존 테스트는 유지하고 증상만 전달한다. 오류가 남은 상태로 병합하거나 푸시하지 않는다.
- 준비 세션과 분리된 새 세션에서 증상을 재현하고, 증상만으로 첫 가설과 확인 방법을 기록한다. 이후 `systematic-debugging`으로 사용자가 전달한 `git diff`와 최근 커밋 조회 결과를 확인해 원인을 검증한다. 수정 후 회귀 테스트를 수행한다.
- `verification-before-completion`으로 관련 테스트와 전체 테스트 결과를 확인한다. 리뷰 의견이 있으면 하나를 골라 재현 여부를 판단한다.

- [x] 수정 전 실패와 수정 후 통과를 확인하고 기존 상품·재고 기능에도 문제가 없음을 검증했다.
- [ ] 증상, 근본 원인, 재발을 막는 테스트를 구분해 설명할 수 있다.
  - 근본 원인은 사용자가 직접 설명했으나 회귀 테스트에 대한 독립적인 이해 평가는 생략함

### 06. Custom Skills 제작

- `skill-creator`와 OpenAI SDK 사례를 참고해 `project-verification`을 만든다. `SKILL.md`에는 호출 조건과 결과 보고 방식을, `scripts/verify.py`에는 반복 명령을 둔다.
- 준비된 환경에서 아래 검사를 실행한다. 자동 수정 옵션을 쓰지 않는다. `--locked`는 잠금 파일 갱신을 막지만 환경 동기화나 캐시 생성은 발생할 수 있다.

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m pytest -q
```

- 실패한 검사와 미실행 검사를 구분한다. 의도적인 테스트 실패와 정상 상태를 각각 확인한다. 검사 실패나 필수 검사 미실행 시 스크립트는 0 이외의 종료 코드를 반환한다. 잠금 파일이 오래됐다면 갱신하지 않고 보고한다.
- Codex의 `.agents/skills/`와 Claude Code의 `.claude/skills/`에서 각 도구가 Skill을 찾는지 확인한다. 원본은 한 곳에서 관리하고 연결 또는 배포 방법을 기록한다. Windows에서 복사와 심볼릭 링크의 권한·동기화 차이를 비교하고 중복 등록이나 버전 차이가 없는지 확인한다.

- [ ] 두 CLI에서 호출 결과를 확인하고 실패를 성공으로 보고하지 않는지 검증했다.
- [ ] 실제 종료 코드와 보고가 일치하며 다른 저장소에 맞춰 바꿀 항목을 설명할 수 있다.

### 07. Multi-Agent 및 Custom Agents

- 주문 조회 기능을 구현한다. 두 CLI에서 각각 코드 경로 탐색과 테스트 누락 조사를 독립적인 읽기 작업으로 위임한다.
- `project-reviewer` 한 역할을 설계한다. Codex의 `.codex/agents/*.toml`과 Claude Code의 `.claude/agents/*.md`를 비교하고 한쪽에서 먼저 구현한다.
- 검토자는 파일을 수정하지 않고 문제 위치, 발생 조건, 영향, 재현 근거를 보고한다. 메인 Agent가 의견을 검증하고 필요한 수정만 한다.
- 검증 Skill은 실행 권한이 있는 담당자가 호출한다. 읽기 전용 검토자에게 검증 목적으로 쓰기 권한을 부여하지 않는다.
- 선택 체험으로 Claude Agent View와 Agent Teams의 차이를 확인한다. 실험 기능 활성화는 별도 승인 후 진행한다.

- [ ] 위임 결과를 통합하고 독립 리뷰 의견을 채택하거나 기각한 이유를 설명했다.
- [ ] 단일 Agent로 충분한 작업과 독립적으로 위임할 작업을 구분할 수 있다.

### 08. Git Worktree 및 병렬 개발

- 먼저 상품 API 테스트 누락과 주문 API의 예외 처리 누락 여부를 별도 읽기 작업으로 위임한다. 공유 상태가 없는 두 조사에 `dispatching-parallel-agents`를 적용하고 순차 위임 방식인 `subagent-driven-development`와 비교한다.
- 주문 취소 API의 경로, 요청, 응답, 재고 복구 규칙, 중복 취소 결과를 먼저 합의한다. 구현과 테스트는 이 계약에 의존한다.
- 승인 후 사용자가 같은 기준 커밋에서 서로 다른 브랜치로 Worktree 두 개를 만든다. 구현 담당은 주문 취소 코드, 테스트 담당은 별도의 테스트 파일만 수정한다.
- 작업 공간마다 테스트 DB를 분리한다. 서버를 동시에 실행할 경우 포트도 분리한다. 구현이 없는 테스트 브랜치에서 발생하는 예상 실패와 통합 후 오류를 구분한다.
- 변경 범위를 검토하고 승인 후 사용자가 로컬에서 통합한다. 두 번 취소해도 재고가 한 번만 복구되는지 확인한다. 미반영 변경이 있는 공간은 삭제하지 않는다.

- [ ] 작업 공간과 변경 내역을 구분하고 통합 후 전체 테스트를 통과했다.
- [ ] 브랜치와 Worktree의 차이, 병렬 처리 전에 합의할 사항을 설명할 수 있다.

### 09. Herdr TUI 및 공식 Skill

- `herdr --version`으로 설치된 Herdr TUI 버전을 확인하고 [공식 릴리스](https://github.com/herdrdev/herdr/releases)와 [Windows 안내](https://herdr.dev/tui/docs/windows-beta/)에서 안정 버전 여부를 확인한다. 필요할 때만 승인 후 업데이트한다. 한글 입력, 단축키, 시작 경로를 점검한다. 데스크톱 App은 별도 프로그램이다.
- 한 Workspace에 Codex, Claude Code, 테스트용 Pane을 둔다. 작업 중·입력 대기·유휴 상태를 확인하고 연결 해제와 재접속을 실습한다. 세션 복구에 필요한 CLI별 Integration과 설정 변경 범위를 확인한다.
- `herdr --skill`은 설치 버전에 맞는 지침을 출력한다. 내용을 검토한 뒤 적용할 CLI와 설치 범위를 정해 공식 Skill을 별도로 설치하고 등록 여부를 확인한다.
- Herdr Pane의 PowerShell에서 `$env:HERDR_ENV` 값이 `1`인지 확인한 뒤 해당 Pane 안에서 공식 Skill을 명시적으로 호출한다.
- 다른 Agent에 변경 내용 검토를 요청하고 실제 답변을 읽는다. 전송 성공, 작업 시작, 작업 완료를 구분한다. 유휴 표시만으로 성공을 판정하지 않는다. 작업이 끝난 세션과 창만 정리한다.

- [ ] 두 CLI를 한 화면에서 관리하고 다른 Agent의 검토 결과를 확인했다.
- [ ] 내장 Subagent와 Herdr를 각각 언제 사용할지 설명할 수 있다.

### 10. 종합 실습 및 개발 환경 확정

- 과제는 동일 요청을 재전송해도 주문과 재고 차감이 중복되지 않도록 하는 것이다. 구현 전에 동일 요청의 식별 기준과 다른 요청의 허용 조건을 정한다.
- 사용할 Skill과 위임 범위를 직접 선택한다. 중간에 진행표와 다음 행동을 갱신한 뒤 새 세션에서 재개한다.
- 동일 요청 재전송, 서로 다른 정상 주문, 재고 부족, 취소 후 재시도 결과를 확인한다. 동시 요청까지 보장하려면 별도의 동시성 테스트로 확인하고 검증 범위를 명시한다.
- 독립 리뷰와 전체 검증을 거쳐 기본 Agent, 유지할 Skill, Worktree와 Herdr를 사용할 조건을 정리한다.

- [ ] 새로운 세션에서 기존 결정을 복구하고 중복 주문 방지와 기존 기능을 검증했다.
- [ ] 다음 프로젝트에서 재사용할 설정과 개발 절차를 기록했다.

## 기록과 인수인계

- 저장소의 `README.md`에 실행 방법과 문서 목차를 둔다. 01~10단계의 기록은 진행표에 지정한 파일명으로 `docs/` 아래에 단계별로 하나씩 작성한다. 실제 학습 전에는 빈 문서를 만들지 않는다.
- 핵심 개념과 목적은 짧게, 비교는 표로, 흐름은 화살표나 흐름도로 정리한다. 각 실습의 명령·결과·재사용 조건은 관련 개념 바로 아래에 둔다. 코드는 필요한 부분만 발췌한다.
- 오류는 증상 → 원인 → 해결 → 검증 순으로 기록한다. 확인한 버전과 공식 문서 또는 원본 저장소 링크를 남긴다.
- 단계 종료 시 실제 소요 시간, 검증 명령과 결과, 미해결 문제, 다음 행동을 정리한다. 검토와 승인 후 해당 문서와 진행표에 반영한다. 단계 종료 시 로컬 커밋과 원격 푸시를 각각 실행할지 함께 확인한다. 승인된 작업만 사용자가 실행하고, 미커밋 또는 미푸시 변경은 다음 세션에 브랜치명과 함께 전달한다.
- 설정은 필요할 때만 추가한다. Codex의 `.codex/config.toml`과 Claude Code의 `.claude/settings.json`은 적용 범위와 기존 설정을 먼저 확인한다.
- 설치하지 않은 기능, 읽기만 한 사례, 직접 검증한 동작을 구분한다. 한도나 호환성 문제로 핵심 실습을 수행하지 못하면 보류로 남긴다.

## 변경 이력

| 날짜 | 버전 | 변경 사항 |
|---|---|---|
| 2026-12-28 | v0.1 | 최초 계획 수립 |
| 2026-12-28 | v0.2 | 00 관리 단계 추가, 10단계 명칭과 기록 통일, 승인·검증·인수인계 보완, 예상 시간 조정 |
| 2026-12-28 | v0.3 | 사전 점검 환경과 Git 동기화 기준 반영, Skill 초기 설정·실습 브랜치·오류 재현 절차 보완, Herdr 시간 조정 |
| 2026-12-28 | v1.0 | 독립 검토 및 사용자 승인 완료. Git Bash 경로, Skill 의존성과 공통 지침, 커밋 승인 범위, 디버깅 순서 반영 |
| 2026-12-28 | v1.1 | 01단계 완료, 개발 환경 및 검증 결과 갱신, HTTPX에서 HTTPX2로 변경 |
| 2026-12-30 | v1.2 | 공통 운영 정책 변경. Git 명령은 조회를 포함해 사용자가 실행하도록 승인 기준, 인수인계 프롬프트, 05·08단계 표현 수정 |

이후 내용과 일정 변경은 부 버전, 전체 구조 변경은 주 버전을 올린다. 단순 진도와 시간 갱신은 버전을 유지한다.

## 참고 자료

| 주제 | 자료 |
|---|---|
| 공통 규격과 탐색 | [Agent Skills](https://agentskills.io/home) · [Skills.sh 집계 방식](https://skills.sh/docs) |
| Codex | [Skills](https://developers.openai.com/codex/skills/) · [Subagents](https://developers.openai.com/codex/subagents/) · [Windows](https://developers.openai.com/codex/windows/) |
| Claude Code | [프로젝트 지침](https://code.claude.com/docs/en/memory) · [Skills](https://code.claude.com/docs/en/skills) · [Subagents](https://code.claude.com/docs/en/sub-agents) · [Agent Teams](https://code.claude.com/docs/en/agent-teams) |
| 개발 실습 | [Superpowers](https://github.com/obra/superpowers) · [Git Worktree](https://git-scm.com/docs/git-worktree) · [Matt Pocock Skills](https://github.com/mattpocock/skills) |
| Skill 사례 | [OpenAI SDK 개발 사례](https://developers.openai.com/blog/skills-agents-sdk/) · [Anthropic Skills](https://github.com/anthropics/skills) · [NVIDIA Skills](https://github.com/NVIDIA/skills) |
| Herdr TUI | [설치](https://herdr.dev/tui/docs/install/) · [Windows 지원](https://herdr.dev/tui/docs/windows-beta/) · [공식 Skill](https://herdr.dev/tui/docs/agent-skill/) |
| 검증 환경 | [uv 잠금 및 동기화](https://docs.astral.sh/uv/concepts/projects/sync/) · [FastAPI 테스트](https://fastapi.tiangolo.com/tutorial/testing/) |
