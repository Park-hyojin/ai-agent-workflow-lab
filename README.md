# AI Agent Workflow Lab

AI 코딩 에이전트를 활용한 개발 방법론을 실습하고,
재사용 가능한 개인 개발 워크플로를 구축하는 프로젝트입니다.

재고·주문 관리 API를 점진적으로 개발하면서 Agent Skills,
Superpowers, Multi-Agent, Git Worktree를 실습합니다.

현재는 상태 확인, 상품 등록, 상품 단건 조회, 재고 입출고, 주문 생성 API가 구현되어 있으며, 주문 조회와 취소는 단계별로 추가합니다.

## 학습 문서

| 문서 | 주제 |
| --- | --- |
| [PLAN.md](PLAN.md) | 전체 학습 계획 및 진행 상황 |
| [01. 개발 환경 구성](docs/01_environment.md) | Python 개발 환경, 기본 API, AI Agent 공통 지침 |
| [02. Agent Skills 기초](docs/02_agent_skills.md) | Skill 구조와 호출 방식, 상품 API 구현 |
| [03. Agent Skills 탐색 및 활용](docs/03_skill_discovery.md) | 외부 Skill 검토와 설치, 재고·주문 업무 규칙 정의 |
| [04. Superpowers 기반 개발](docs/04_superpowers.md) | 설계, 계획, TDD, 교차 검토 절차와 재고 입출고 구현 |
| [05. 디버깅 및 검증](docs/05_debugging.md) | 주문 생성 구현, 근본 원인 추적과 완료 전 검증 |
| [GLOSSARY.md](GLOSSARY.md) | 재고·주문 도메인 용어집 |

## 기술 스택

| 구분 | 기술 |
| --- | --- |
| Language | Python 3.13 |
| Package Manager | uv |
| Backend | FastAPI, Uvicorn, Pydantic |
| Database | SQLite (Python 표준 라이브러리 sqlite3) |
| Testing | pytest, HTTPX2 |
| Code Quality | Ruff |
| AI Coding Agent | Codex CLI, Claude Code |
| Version Control | Git |

## 프로젝트 구조

```text
ai-agent-workflow-lab/
├── .claude/
│   └── skills/           # Claude Code 프로젝트 Skill
│       ├── domain-modeling/
│       ├── find-skills/
│       ├── grill-with-docs/
│       ├── grilling/
│       ├── setup-matt-pocock-skills/
│       ├── LICENSE-mattpocock.txt
│       └── LICENSE-vercel.txt
├── .scratch/
│   ├── inventory-stock/  # 재고 입출고 명세(spec.md)와 구현 계획(plan.md)
│   └── order-creation/   # 주문 생성 명세(spec.md)와 구현 계획(plan.md)
├── app/
│   ├── database.py       # SQLite 연결, 테이블 생성 및 기존 DB 반영
│   └── main.py           # FastAPI 애플리케이션
├── docs/
│   ├── agents/
│   │   ├── domain.md            # 도메인 문서 활용 기준
│   │   └── issue-tracker.md     # 로컬 이슈 관리 규칙
│   ├── 01_environment.md        # 01단계 학습 기록
│   ├── 02_agent_skills.md       # 02단계 학습 기록
│   ├── 03_skill_discovery.md    # 03단계 학습 기록
│   ├── 04_superpowers.md        # 04단계 학습 기록
│   └── 05_debugging.md          # 05단계 학습 기록
├── tests/
│   ├── conftest.py       # 테스트 DB 격리 및 공통 fixture
│   ├── test_database.py  # DB 제약 및 기존 DB 반영 테스트
│   ├── test_health.py    # 상태 확인 API 테스트
│   ├── test_openapi.py   # OpenAPI 응답 명세 테스트
│   ├── test_orders.py    # 주문 생성 API 및 원자성 테스트
│   ├── test_products.py  # 상품 API 테스트
│   └── test_stock.py     # 재고 입출고 API 테스트
├── .gitignore
├── AGENTS.md             # AI Agent 공통 개발 지침
├── CLAUDE.md             # Claude Code 지침 및 공통 지침 참조
├── GLOSSARY.md           # 도메인 용어집
├── PLAN.md               # 학습 계획 및 진행 현황
├── README.md
├── pyproject.toml        # 프로젝트 및 의존성 설정
└── uv.lock               # 의존성 잠금 파일
```

`.claude/skills/`의 Skill은 [vercel-labs/skills](https://github.com/vercel-labs/skills)와
[mattpocock/skills](https://github.com/mattpocock/skills)에서 가져왔으며 MIT License를 따릅니다.
라이선스 전문은 [LICENSE-vercel.txt](.claude/skills/LICENSE-vercel.txt)와
[LICENSE-mattpocock.txt](.claude/skills/LICENSE-mattpocock.txt)에 있습니다.

## 개발 환경 구성

Windows 11 및 PowerShell 7 환경을 기준으로 합니다.

### 사전 요구 사항

- Python 3.13
- uv
- Git

### 의존성 설치

프로젝트 루트에서 다음 명령어를 실행합니다.

```powershell
uv sync --locked
```

`uv.lock`을 기준으로 가상환경과 의존성을 구성합니다.

## 서버 실행

### 실행 전 확인: 기존 데이터베이스

재고 또는 주문 기능 추가 전에 만든 `inventory.db`가 있으면 새 버전을 처음 실행하기 전에 서버를 종료하고 `inventory.db`를 백업하는 것을 권장합니다.
이전 백업을 덮어쓰지 않도록 새로운 파일 이름을 사용합니다.
`--reload`로 실행 중인 서버는 코드가 바뀌면 자동으로 다시 시작되므로 코드를 갱신하기 전에 종료합니다.

서버를 시작하면 없는 구조만 자동으로 추가되고 기존 데이터는 유지됩니다.

- **`products.stock` 컬럼이 없는 경우:** 컬럼을 추가합니다. 기존 상품의 재고는 0으로 시작합니다.
- **`orders` 테이블이 없는 경우:** 빈 테이블을 생성합니다.

이미 있는 `stock` 컬럼과 `orders` 테이블은 자동으로 재구성하지 않으며, 기존 구조의 제약 조건과 호환성도 검사하지 않습니다.

### 실행

```powershell
uv run --locked uvicorn app.main:app --reload --port 8002
```

| 항목 | 주소 |
| --- | --- |
| Health Check | http://127.0.0.1:8002/health |
| Swagger UI | http://127.0.0.1:8002/docs |

서버를 종료하려면 `Ctrl + C`를 누릅니다.

서버를 시작하면 프로젝트 루트에 실습용 데이터베이스 `inventory.db`가 없을 경우 생성됩니다.
자동화 테스트는 테스트마다 별도의 임시 데이터베이스를 사용합니다.

## API

| 메서드 | 경로 | 설명 | 성공 | 오류 |
| --- | --- | --- | --- | --- |
| GET | `/health` | 상태 확인 | 200 | - |
| POST | `/products` | 상품 등록 | 201 | 400, 422 |
| GET | `/products/{product_id}` | 상품 단건 조회 | 200 | 404, 422 |
| POST | `/products/{product_id}/stock/receive` | 입고 | 200 | 400, 404, 409, 422 |
| POST | `/products/{product_id}/stock/issue` | 출고 | 200 | 400, 404, 409, 422 |
| POST | `/orders` | 주문 생성 및 재고 차감 | 201 | 400, 404, 409, 422 |

상품 등록 요청의 `name`은 앞뒤 공백을 제거한 후 1~100자여야 합니다.
상품 등록, 조회, 입출고 응답은 `id`, `name`, `stock`을 반환합니다.
`stock`은 현재 재고이며, 등록 직후에는 0이고 입출고 응답에서는 변경 후 수량입니다.

### 재고 입출고

입고와 출고는 같은 형식의 요청을 사용합니다.

```json
{"quantity": 10}
```

재고가 0인 상품에 10개를 입고하면 다음과 같이 응답합니다.

```json
{"id": 1, "name": "키보드", "stock": 10}
```

`quantity`는 1~1,000,000의 정수여야 합니다. 상한은 실습용 정책이며 실제 업무 기준이 아닙니다.
`"10"`, `10.0`, `true`처럼 정수 형식이 아닌 값은 변환하지 않고 거부합니다.

### 주문 생성

주문 하나에는 상품 한 종류와 수량을 담습니다.

```json
{"product_id": 1, "quantity": 3}
```

주문을 기록하고 재고를 즉시 차감하므로 별도로 출고하지 않습니다.

```json
{"id": 1, "product_id": 1, "quantity": 3, "status": "completed"}
```

- `product_id`는 1~`2^63-1`의 정수여야 합니다. `quantity`의 범위는 입출고와 같으며, 두 값 모두 정수 형식이 아니면 거부합니다.
- 생성된 주문의 `status`는 항상 `completed`입니다. 요청에 `status`를 포함해도 무시합니다.
- 남은 재고는 상품 조회 API로 확인합니다. 저장된 주문을 조회하는 API는 아직 없습니다.

### 오류 응답

| 상태 코드 | 발생 조건 | `detail` |
| --- | --- | --- |
| 400 | 요청 본문의 정수가 Python의 정수 변환 제한(기본 4,300자리)을 초과함 | `There was an error parsing the body` |
| 404 | 상품이 없음 | `Product not found` |
| 409 | 출고 또는 주문 수량이 현재 재고를 초과함 | `Insufficient stock` |
| 409 | 입고 후 재고가 SQLite 정수 최댓값(`2^63-1`)을 초과함 | `Stock limit exceeded` |
| 422 | JSON 구문 오류이거나, 요청 본문 또는 상품 ID가 검증 규칙에 맞지 않음 | 검증 오류 목록 |

위 오류로 거부된 입출고와 주문 요청은 재고를 변경하지 않으며, 거부된 주문은 기록하지 않습니다.

### 데이터 반영과 재시도

- **DB 원자성:** 주문 기록과 재고 차감은 함께 반영되거나 함께 롤백됩니다.
- **응답 전달:** 처리 결과가 클라이언트에 전달되는 것까지는 보장하지 않습니다. 500 응답이나 연결 종료만으로는 요청이 반영됐는지 알 수 없습니다.
- **재시도:** 입출고와 주문에는 중복 방지가 없습니다. 같은 요청을 다시 보내면 재고 변경과 주문 기록이 중복될 수 있으므로, 재시도하기 전에 상품 조회 API로 재고를 확인합니다. 다른 요청도 재고를 바꿀 수 있어 재고만으로 반영 여부를 확정할 수는 없습니다.

## 테스트 및 코드 품질 검사

### 자동화 테스트

```powershell
uv run --locked python -m pytest -v
```

### 정적 분석

```powershell
uv run --locked ruff check .
```

### 코드 포맷 검사

```powershell
uv run --locked ruff format --check .
```

### 전체 검증

```powershell
uv run --locked ruff check . && uv run --locked ruff format --check . && uv run --locked python -m pytest -q
```
