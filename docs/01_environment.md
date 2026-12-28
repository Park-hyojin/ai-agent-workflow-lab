# 01. 개발 환경 구성

- 학습일: 2026-12-28
- 학습 상태: 완료
- 실제 소요 시간: 약 2시간

## 1. 학습 목표

- 재현 가능한 Python 개발 환경을 구성한다.
- API 실행과 자동화 테스트 환경을 구축한다.
- Codex와 Claude Code가 동일한 프로젝트 지침을 따르도록 구성한다.
- AI Agent의 작업 범위와 승인 기준을 정의한다.

## 2. 개발 환경

| 구분 | 도구 | 버전 |
|---|---|---|
| OS | Windows | 11 |
| Shell | PowerShell | 7.7.1 |
| VCS | Git | 2.56.0 |
| Language | Python | 3.13.16 |
| Package Manager | uv | 0.14.0 |
| Runtime | Node.js | 26.13.1 |
| Package Manager | npm / npx | 11.20.0 |
| AI Agent | Codex CLI | 0.172.0 |
| AI Agent | Claude Code | 2.1.330 |
| Terminal Manager | Herdr TUI | 0.9.5 |

Windows PowerShell 5.1과 PowerShell 7이 함께 설치되어 있으며,
프로젝트에서는 PowerShell 7을 사용한다.

기본 bash 명령은 WSL로 연결된다.
Git Bash가 필요한 경우 실행 파일의 전체 경로를 사용한다.

GitHub 원격 저장소(`origin`) 연결을 완료하고 최초 커밋(`c223ea1`)을 원격 `main` 브랜치에 Push했다.

## 3. Python 개발 환경 관리

### uv의 역할

uv를 통해 가상환경 생성, 패키지 설치, 의존성 관리 및
프로젝트 명령 실행을 통합한다.

| 구성 요소 | 역할 | Git 관리 |
|---|---|---|
| .venv | 실제 Python 실행 환경 | 제외 |
| pyproject.toml | 프로젝트 설정 및 의존성 요구사항 | 포함 |
| uv.lock | 확정된 의존성 버전 및 관계 | 포함 |

가상환경에는 로컬 경로와 운영체제에 종속된 파일이 포함될 수 있다.
따라서 의존성 정보를 공유하고 각 환경에서 가상환경을 재생성한다.

### 프로젝트 초기화

```powershell
uv init --bare --python 3.13 --no-workspace
uv venv --python 3.13
```

실습에서는 기존 Python 설치 경로를 직접 지정하고
`--no-python-downloads` 옵션을 사용했다.

### 의존성 구성

| 구분 | 패키지 | 검증 버전 |
|---|---|---|
| 실행 | FastAPI | 0.169.1 |
| 실행 | Uvicorn | 0.58.0 |
| 실행 | Pydantic | 2.14.4 |
| 개발 | pytest | 9.2.0 |
| 개발 | HTTPX2 | 2.18.2 |
| 개발 | Ruff | 0.17.8 |

```powershell
uv add fastapi uvicorn pydantic
uv add --dev pytest httpx2 ruff
```

실행 의존성과 개발 의존성을 분리하여 관리한다.

### 환경 재현

```powershell
uv sync --locked
```

잠금 파일을 변경하지 않고 프로젝트 의존성을 동기화한다.

기존 환경에서 동기화를 검증했다.
새로운 컴퓨터에서의 환경 재현은 아직 검증하지 않았다.

## 4. API 실행 및 검증

### 기본 구성

| 구성 요소 | 역할 |
|---|---|
| FastAPI | API 정의 및 요청 처리 |
| Uvicorn | ASGI 서버 |
| Pydantic | 데이터 구조 정의 및 검증 |
| Swagger UI | API 명세 확인 및 수동 테스트 |

### 서버 실행

```powershell
uv run --locked uvicorn app.main:app --reload --port 8002
```

| 엔드포인트 | 검증 결과 |
|---|---|
| GET /docs | 200 OK |
| GET /openapi.json | 200 OK |
| GET /health | 200 OK |

Health Check 응답

```json
{
  "status": "ok"
}
```

## 5. 테스트 및 코드 품질 관리

### 검증 도구

| 도구 | 검증 대상 |
|---|---|
| Ruff check | 정적 분석 및 코드 규칙 위반 |
| Ruff format | 코드 서식 일관성 |
| pytest | 실제 기능 및 동작 |
| uv pip check | 설치된 패키지의 의존성 호환성 |

### 공통 검증 명령어

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m pytest -q
```

`--locked`는 검증 중 잠금 파일이 변경되는 것을 방지한다.
환경 동기화 및 캐시 생성은 발생할 수 있다.

### API 자동화 테스트

FastAPI의 TestClient를 사용해 별도의 서버 프로세스 없이
API 요청과 응답을 검증한다.

```python
def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

### 최종 검증 결과

| 검증 항목 | 결과 |
|---|---|
| 의존성 호환성 | 통과 |
| 정적 분석 | 통과 |
| 코드 포맷 | 통과 |
| API 자동화 테스트 | 1 passed |
| 테스트 경고 | 0건 |

## 6. AI Agent 프로젝트 지침 관리

### 문서별 역할

| 파일 | 역할 |
|---|---|
| PLAN.md | 학습 계획 및 진행 상태 |
| README.md | 프로젝트 소개 및 환경 재현 |
| AGENTS.md | AI Agent 공통 작업 규칙 |
| CLAUDE.md | Claude Code 전용 지침 및 공통 지침 참조 |

### 공통 지침 구성

Codex와 Claude Code가 동일한 개발 규칙을 사용하도록
AGENTS.md를 공통 지침의 기준으로 지정했다.

CLAUDE.md에는 다음 내용을 작성했다.

```markdown
@AGENTS.md
```

공통 규칙을 한 곳에서 관리하여 중복과 문서 간 불일치를 줄인다.
Claude Code 전용 지침은 필요할 때 참조문 아래에 추가한다.

### AGENTS.md 구성 항목

1. 프로젝트 개요
2. 개발 환경 및 의존성 관리
3. 작업 범위 및 승인 정책
4. Git 관리 규칙
5. 참조 문서 및 API 계약
6. 보안 및 데이터 보호
7. 테스트 및 완료 기준
8. 오류 및 불확실성 처리
9. 작업 결과 보고

### 승인 정책

| 작업 | 승인 기준 |
|---|---|
| 파일 조회, 환경 확인, 기존 테스트 | 별도 승인 불필요 |
| 파일 생성 및 수정 | 사전 승인 |
| 승인된 범위 내 추가 작업 | 추가 승인 불필요 |
| 작업 범위 확장 | 재승인 |
| 의존성 변경 | 사전 승인 |
| 커밋, Push, PR, 병합 | 각각 명시적 승인 |

지침은 Agent의 행동 기준을 정의한다.
실제 실행 권한은 각 도구의 권한 설정과 별도로 관리한다.

### 지침 인식 검증

새로운 세션에서 두 CLI에 동일한 질문을 전달했다.
지침 파일명을 미리 알려주지 않고 답변을 실제 문서와 대조했다.

| 검증 항목 | Codex | Claude Code |
|---|---|---|
| 프로젝트 목적 | 통과 | 통과 |
| 의존성 관리 | 통과 | 통과 |
| 작업 승인 정책 | 통과 | 통과 |
| Git 관리 규칙 | 통과 | 통과 |
| 검증 명령어 | 통과 | 통과 |
| 결과 보고 기준 | 통과 | 통과 |

두 도구 모두 공통 지침을 정확하게 설명했다.
실제 작업 중 지침을 준수하는지는 이후 실습에서 검증한다.

## 7. 주요 문제 및 해결 과정

### 8000번 포트 충돌

- 증상: Uvicorn 실행 시 WinError 10013 발생
- 원인 분석: Manager 프로세스가 8000번 포트를 점유하고 있었음
- 해결: 기존 프로세스를 유지하고 8002번 포트 사용
- 검증: 서버 실행 및 API 응답 정상 확인

```powershell
netstat -ano | findstr ":8000"
netsh interface ipv4 show excludedportrange protocol=tcp
```

### HTTPX 사용 중단 예정 경고

- 증상: pytest 실행 시 StarletteDeprecationWarning 발생
- 원인: Starlette TestClient에서 기존 HTTPX 사용 중단 예정
- 해결: 개발 의존성을 HTTPX2로 변경
- 검증: 기존 테스트 코드 변경 없이 통과하고 경고 해소

```powershell
uv add --dev httpx2
uv remove --dev httpx
uv pip check
```

### Ruff 포맷 검사 실패

- 증상: 두 Python 파일의 포맷 검사 실패
- 원인: 파일 마지막 개행 문자 누락
- 해결: 변경 내용을 확인하고 Ruff 자동 포맷 적용
- 검증: 정적 분석, 포맷 검사, pytest 재통과

```powershell
uv run --locked ruff format --diff .
uv run --locked ruff format app/main.py tests/test_health.py
```

## 8. 기존 Agent 환경 점검 결과

| 항목 | 확인 결과 |
|---|---|
| Codex 전역 AGENTS.md | 빈 파일 |
| Claude 전역 CLAUDE.md | 없음 |
| Codex Skill 정의 파일 | 6개 |
| Claude Skill 정의 파일 | 15개 |
| 사용자 정의 Agent 파일 | 점검한 경로에 없음 |
| Codex Plugin | 11개 활성화 설정 확인 |
| Claude Plugin | 설치 목록 없음 |
| Herdr Hook | 등록 확인, 신뢰 승인 보류 |

Skill 정의 파일과 Plugin 설정의 존재 여부는
실제 호출 가능 여부와 구분한다.

## 9. 미해결 사항 및 후속 작업

- Codex Plugin 목록 조회 지연 원인 확인
- 실제 구현 과정에서 Agent의 승인 정책 준수 여부 검증
- 새로운 환경에서 의존성 재현 검증
- Herdr Hook 신뢰 여부를 09단계에서 검토

## 10. 참고 자료

- [uv 공식 문서](https://docs.astral.sh/uv/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [Starlette TestClient](https://github.com/Kludex/starlette/blob/main/docs/testclient.md)
- [HTTPX2](https://pypi.org/project/httpx2/)
- [pytest 공식 문서](https://docs.pytest.org/)
- [Ruff 공식 문서](https://docs.astral.sh/ruff/)
- [Codex AGENTS.md](https://developers.openai.com/codex/guides/agents-md/)
- [Claude Code Memory](https://code.claude.com/docs/en/memory)
- [Herdr 공식 문서](https://herdr.dev/tui/docs/)