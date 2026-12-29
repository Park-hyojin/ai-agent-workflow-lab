# 02. Agent Skills 기초

- 학습 완료일: 2026-12-29
- 학습 상태: 완료
- 실제 소요 시간: 미측정
- 실습 버전: Codex CLI 0.180.0, Claude Code CLI 2.1.330, Claude Code VS Code 확장 2.1.358

## 1. 학습 목표

- Agent Skills의 개념과 SKILL.md 구조를 이해한다.
- Progressive Disclosure의 원리와 목적을 설명한다.
- Skill의 설치 범위와 도구별 탐색 경로를 구분한다.
- 지침, Skill, Plugin, MCP, Subagent, Tool의 역할을 구분한다.
- 계획과 승인 절차에 따라 상품 등록 및 단건 조회 API를 구현하고 검증한다.

## 2. Agent Skills 구조

Agent Skill은 특정 작업의 절차와 참고 자료를 묶은 폴더다.
Agent는 관련 작업을 수행할 때 이 폴더의 `SKILL.md`를 읽고 절차를 따른다.

### SKILL.md 구성

```markdown
---
name: project-verification
description: 프로젝트 검증 명령을 실행하고 결과를 보고한다. 코드 변경 후 검증이 필요할 때 사용한다.
---

수행 절차, 주의 사항, 참고 파일 안내
```

위 내용은 구조를 설명하기 위한 예시이며 실제로 만든 Skill은 아니다.

| 구성 요소 | 역할 | 작성 기준 |
|---|---|---|
| YAML Frontmatter | Skill 메타데이터 | 파일 첫 부분에 `---`로 구분 |
| name | Skill 식별자 | 64자 이하, 영문 소문자·숫자·하이픈, 폴더명과 일치 |
| description | 기능과 사용 시점 설명 | 1,024자 이하, 사용할 때와 사용하지 않을 때를 간결하게 작성 |
| 본문 | 수행 절차와 규칙 | 500줄 이하 권장, 상세 자료는 별도 파일로 분리 |

name과 description은 Agent Skills 공통 규격의 필수 항목이다.
description을 초기 Skill 목록에 포함하는지는 도구와 버전에 따라 다르며, 3장에서 비교한다.

### 실습: 기존 SKILL.md 조회

설치된 Skill에서 name, description, 본문을 구분하기 위해 `SKILL.md` 하나를 조회했다.

```powershell
$skill = Get-ChildItem -Path "$HOME\.codex\skills" `
    -Recurse -Force -File -Filter "SKILL.md" |
    Select-Object -First 1

if ($skill) {
    $skill.FullName
    Get-Content -LiteralPath $skill.FullName -TotalCount 40
} else {
    Write-Output "SKILL.md를 찾지 못했습니다."
}
```

- 결과: `create-statusline` Skill이 조회되었고 name, description, 본문을 구분했다.
- 주의: 첫 번째 결과만 선택하므로 환경에 따라 다른 Skill이 조회될 수 있다.

### 추가 리소스

| 폴더 | 용도 | 사용 방식 |
|---|---|---|
| scripts | 반복 작업용 실행 코드 | 실행하고 결과를 활용 |
| references | 상세 문서, 명세 | 필요할 때 읽음 |
| assets | 템플릿, 이미지, 데이터 | 결과물을 만드는 재료로 사용 |

파일 형식이 아니라 용도에 따라 구분한다.
Python 파일도 실행용이면 scripts, 복사해서 수정할 템플릿이면 assets에 둔다.

## 3. Progressive Disclosure

필요한 정보를 필요한 시점에 단계적으로 읽는 방식이다.
공통 규격은 다음 순서를 제시한다.

```text
name, description → SKILL.md 본문 → scripts, references, assets
(시작 시)           (Skill 선택 시)   (작업에 필요할 때)
```

| 목적 | 설명 |
|---|---|
| 컨텍스트 절약 | 사용하지 않는 Skill의 본문을 읽지 않음 |
| 확장성 | Skill이 늘어나도 시작 시에는 목록 정보만 추가됨 |
| 집중도 유지 | 현재 작업과 관련된 정보만 제공 |

### 도구별 초기 Skill 목록

| 구분 | 시작 시 제공하는 정보 |
|---|---|
| 공통 규격 | name, description |
| Codex CLI 0.175.0 | 이름, 위치, description |
| Codex CLI 0.176.0 이상 (기본 설정) | 이름, 위치 |
| Claude Code | 이름, description |

Codex CLI는 초기 프롬프트를 줄이고 관련 없는 description이 Skill 호출을 유발하지 않도록 기본값을 변경했다.
`~/.codex/config.toml`의 `[features]`에 `omit_skill_descriptions = false`를 설정하고 재시작하면 description을 다시 포함할 수 있다.
실습 환경에는 이 설정이 없었다.

두 도구에서 함께 사용할 Skill은 이름만으로 작업을 알 수 있게 짓고,
description에는 기능과 사용 시점을 구체적으로 작성한다.

## 4. Skill 설치 범위와 탐색 경로

### 설치 범위

| 구분 | 적용 범위 | 용도 |
|---|---|---|
| 시스템 내장 | 해당 도구 | 도구 제공자가 기본 제공하는 기능 |
| 전역 | 사용자의 모든 프로젝트 | 개인 공통 절차 |
| 프로젝트 | 해당 저장소 | 프로젝트 전용 절차, Git으로 공유 가능 |

### 탐색 경로

| 구분 | Codex | Claude Code |
|---|---|---|
| 전역 | `~/.agents/skills/` | `~/.claude/skills/` |
| 프로젝트 | `.agents/skills/` | `.claude/skills/` |

위 경로는 2026-12-29 공식 문서 기준이다.
두 도구의 경로가 다르므로 한쪽에 설치한 Skill이 다른 도구에서 자동으로 인식된다고 가정하지 않는다.

### 실습: 전역 및 프로젝트 경로 확인

프로젝트 루트에서 각 경로의 디렉터리 존재 여부를 확인했다.

```powershell
@(
    "$HOME\.agents\skills"
    "$HOME\.claude\skills"
    "$PWD\.agents\skills"
    "$PWD\.claude\skills"
) | ForEach-Object {
    [PSCustomObject]@{
        Path   = $_
        Exists = Test-Path -LiteralPath $_ -PathType Container
    }
}
```

| 구분 | Codex | Claude Code |
|---|---|---|
| 전역 | False | True |
| 프로젝트 | False | False |

이 결과는 디렉터리의 존재 여부만 나타낸다.
디렉터리가 있어도 Skill을 실제로 호출할 수 있는지는 각 도구에서 별도로 확인해야 한다.

Codex 내장 Skill은 위 경로가 아닌 `~/.codex/skills/.system/` 아래에 있다.
공식 문서에는 내장 Skill의 경로가 명시되어 있지 않다.

## 5. 구성 요소별 역할

"상품 API를 추가하고 검증해 줘"라는 요청을 기준으로 비교한다.

| 구성 요소 | 역할 | 예시 |
|---|---|---|
| AGENTS.md | 프로젝트에 항상 적용하는 규칙 | 수정 전 승인, 검증 명령어 |
| Skill | 특정 작업에 필요한 절차 | 검증 순서와 결과 보고 방식 |
| Plugin | Skill, MCP 설정 등을 묶은 배포 단위 | 개발 절차 모음을 한 번에 설치 |
| MCP | 외부 도구와 데이터를 연결하는 규격 | 이슈 관리 시스템 연결 |
| Subagent | 위임받은 작업의 실행 주체 | 테스트 누락 여부를 독립적으로 조사 |
| Tool | Agent가 실제 동작에 사용하는 기능 | 파일 읽기, 명령 실행 |

Skill은 절차를 제공하고, 실제 파일 수정이나 명령 실행은 Tool이 수행한다.

## 6. 공통 검증 절차의 재사용

여러 프로젝트에서 반복하는 검증 절차는 전역 Skill로 만들어 재사용할 수 있다.

| 관리 위치 | 담을 내용 |
|---|---|
| 전역 Skill | 검증 순서, 실패 처리, 결과 보고 방식 |
| 프로젝트 AGENTS.md | 실제 검증 명령어, 프로젝트별 규칙 |

전역 Skill은 프로젝트 지침에서 명령어를 확인하도록 작성하여
특정 프로젝트의 명령어에 의존하지 않게 한다.

### 한계

- 프로젝트마다 언어, 도구, 검증 명령어가 다르다.
- 전역 Skill은 저장소에 포함되지 않아 다른 컴퓨터나 협업자에게 자동으로 공유되지 않는다.
- Codex와 Claude Code의 탐색 경로가 달라 배포 및 동기화 방법이 필요하다.
- 암시적 호출은 보장되지 않으므로 필수 검증은 AGENTS.md에도 명시한다.

이번 단계에서는 재사용 방법만 검토했다.
실제 검증 Skill은 06단계에서 제작한다.

## 7. 내장 Skill 분석 및 호출 실습

### create-statusline 구조

Codex에 내장된 `create-statusline`을 분석했다.
Codex CLI 하단에 정보를 표시하는 MCP 기반 상태 표시줄을 만드는 Skill이다.

다음 명령으로 디렉터리 구조를 확인했다.
`GetRelativePath`를 사용하므로 PowerShell 7에서 실행한다.

```powershell
$skillDir = "$HOME\.codex\skills\.system\create-statusline"

Get-ChildItem -LiteralPath $skillDir -Recurse -File |
    Select-Object @{Name="Path"; Expression={
        [IO.Path]::GetRelativePath($skillDir, $_.FullName)
    }}, Length
```

조회된 파일 5개의 역할은 다음과 같다.

| 파일 | 역할 |
|---|---|
| SKILL.md | 구현 절차, UI 요소, 활성화 및 검증 방법 |
| assets/statusline.py | 복사해서 수정하는 Python 시작 템플릿 |
| references/statusline.d.ts | 상태 데이터와 UI 구조 참고 자료 |
| references/ui-extensions-versioning.json | 버전별 지원 기능 목록 |
| agents/openai.yaml | Codex용 설정 파일 |

이 Skill에는 scripts 폴더가 없다.
`statusline.py`는 바로 실행하는 도구가 아니라 수정해서 사용하는 템플릿이므로 assets에 있다.

### 호출 방식 비교

| 구분 | 명시적 호출 | 암시적 호출 |
|---|---|---|
| 방식 | 사용자가 Skill을 직접 지정 | 일반 요청을 보고 Agent가 선택 |
| Codex CLI 0.176.0 이상 (기본 설정) | `$skill-name` | 이름이 작업과 일치하는지를 근거로 판단 |
| Claude Code | `/skill-name` | description을 근거로 판단 |
| 장점 | 사용할 Skill이 분명함 | Skill 이름을 몰라도 됨 |
| 한계 | Skill 이름을 알아야 함 | 호출이 보장되지 않음 |

### 실습: 명시적 호출과 암시적 호출 비교

Codex CLI에서 같은 작업을 두 가지 방식으로 요청했다.
이전 대화의 영향을 줄이기 위해 각각 새로운 대화를 사용했다. 새 대화는 `/new`로 시작할 수 있다.

공통 프롬프트

```text
Codex CLI 하단 상태 표시줄에 현재 모델과 토큰 사용량을
표시하는 사용자 지정 상태 표시줄을 만들고 싶어.

구현에 필요한 구성 요소와 작업 절차만 설명해 줘.

설치, 파일 생성 및 수정, 설정 변경은 하지 마.
```

- 암시적 호출: 공통 프롬프트만 입력
- 명시적 호출: 공통 프롬프트 앞에 `$create-statusline` 추가

Skill 사용 여부는 다음 기준으로 판단한다.

- 답변 내용만으로 Skill 사용 여부를 단정하지 않는다.
- Skill 전달 정보, 도구 실행 표시, 파일 조회 기록 등을 확인한다.
- 확인할 근거가 부족하면 미확인으로 기록한다.
- Skill 본문 전달과 추가 리소스 조회를 구분한다.

| 구분 | 응답 내용 | Skill 사용 확인 |
|---|---|---|
| 명시적 호출 | MCP 기반 구현 방법 제안 | Skill 본문 전달 확인 |
| 암시적 호출 시도 | 내장 `/statusline` 활용 방법 제안 | 미확인 |

명시적 호출의 제안은 Skill 본문의 MCP 기반 절차와 방향이 일치한다.
암시적 호출은 실행 근거를 확인하지 못했으므로 Skill이 사용되었다고 판단하지 않는다.
초기 목록에서 description이 제외된 것이 결과에 영향을 주었는지도 확인하지 못했다.
두 방식 모두 references, assets 등 추가 리소스를 실제로 조회했는지는 확인하지 못했다.

## 8. 상품 API 구현 실습

### Claude Code 개발 과정

02단계 구현에는 Claude Code VS Code 확장 프로그램(2.1.358)을 사용했으며, Plan 모드에서 계획을 수립했다.

```text
계획 수립 → 검토 및 수정 요청 → 수정된 계획 검토 → 구현 승인
→ 구현 → 자동화 검증 → 사용자의 Swagger UI 수동 검증
→ ZIP을 이용한 코드 및 문서 독립 검토 → 문서 수정 및 재검증
```

계획 검토 과정에서 다음 기준을 추가했다.

- import 오류나 테스트 수집 오류는 기능 미구현에 따른 실패로 인정하지 않는다.
- 서버 실행과 수동 검증은 사용자가 직접 수행한다.
- `git diff`에 표시되지 않는 신규 파일은 내용을 별도로 검토한다.

구현 승인 이후 도구의 실행 권한은 다음과 같이 처리했다.

| 작업 | 처리 방식 |
|---|---|
| 초기 파일 변경 | 수동 승인 |
| 이후 파일 편집 및 삭제 | 해당 세션에 한해 권한 허용 |
| 터미널 명령 실행 | 별도로 권한 요청 |

프로젝트의 승인 정책은 작업 범위를 정하고, 도구의 실행 권한은 실제 동작의 허용 여부를 정한다.
둘은 별도로 관리되므로 도구에서 권한을 허용해도 승인된 작업 범위가 넓어지지 않는다.
위 권한 설정은 02단계 구현 세션의 기록이며 다른 프로젝트에 권장하는 정책이 아니다.

### 구현 내용

| 엔드포인트 | 기능 | 성공 | 오류 |
|---|---|---|---|
| POST /products | 상품 등록 | 201 | 422 |
| GET /products/{product_id} | 상품 단건 조회 | 200 | 404, 422 |

- 데이터베이스는 Python 표준 라이브러리 sqlite3를 사용하며 추가 의존성은 없다.
- 상품명은 앞뒤 공백을 제거한 후 1~100자만 허용한다.
- 중복 상품명은 허용한다.

### 데이터베이스 분리

| 구분 | 위치 | 생성 시점 |
|---|---|---|
| 실습용 | 프로젝트 루트의 `inventory.db` | 서버 시작 시 |
| 테스트용 | pytest 임시 폴더의 `test.db` | DB를 사용하는 테스트마다 |

공통 fixture가 모든 테스트의 DB 경로를 임시 경로로 변경한다.
`inventory.db`는 `.gitignore`에 따라 Git에서 제외된다.

### 자동화 검증 결과

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m pytest -q
```

| 검증 항목 | 결과 |
|---|---|
| 구현 전 pytest | 상품 테스트 18개 실패, Health 테스트 1개 통과 |
| 구현 후 pytest | 19 passed |
| 정적 분석 | 통과 |
| 코드 포맷 | 통과 |
| 자동화 테스트의 실습용 DB 생성 여부 | 생성되지 않음 |

구현 전 실패는 테스트가 모두 수집된 상태에서
상품 API가 없어 발생한 검증 실패임을 확인했다.

### Swagger UI 수동 검증 결과

| 요청 | 결과 |
|---|---|
| GET /health | 200 |
| POST /products | 201 |
| GET /products/1 | 200 |
| GET /products/999 | 404, 오류 본문 확인 |
| POST /products (공백 상품명) | 422 |

등록 응답과 조회 응답의 본문 일치 여부는 자동화 테스트에서 확인했다.

### 알려진 제한

- 증상: 상품명에 단독 서로게이트(`"\ud800"`)를 입력하면 422가 아닌 500 반환
- 원인: 입력 검증에서는 거부되지만, 입력값이 포함된 오류 응답을 UTF-8로 인코딩하지 못함
- 영향: 상품은 저장되지 않음
- 처리: 이번 구현 범위에서 제외

## 9. 미해결 사항 및 후속 작업

### 02단계 미확인 사항

- 암시적 호출 시 `create-statusline`이 실제로 사용되었는지 여부
- 호출 과정에서 추가 리소스를 실제로 조회했는지 여부

### 01단계에서 이어지는 사항

| 항목 | 상태 |
|---|---|
| Codex Plugin 목록 조회 지연 원인 | 미확인 |
| 실제 구현 과정의 승인 정책 준수 여부 | Claude Code는 상품 API 구현 1회에서 확인, Codex는 미확인 |
| 새로운 환경에서의 의존성 재현 | 미검증 |
| Herdr Hook 신뢰 여부 | 09단계에서 검토 |

Claude Code의 확인 결과는 Plan 모드를 사용한 사례다.
일반 모드에서의 승인 정책 준수 여부는 별도로 확인해야 한다.

### 다음 단계

03단계에서 외부 Skill을 탐색하고, 후보 하나를 사용해 유지 여부를 결정한다.

## 10. 참고 자료

- [Agent Skills 규격](https://agentskills.io/specification)
- [Codex Skills](https://developers.openai.com/codex/skills/)
- [Claude Code Skills](https://code.claude.com/docs/en/skills)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html)
