# 04. Superpowers 기반 개발

- 학습 기간: 2026-12-29 ~ 2026-12-30
- 학습 상태: 완료
- 실제 소요 시간: 미측정
- 실습 도구: Claude Code VS Code 확장 2.1.358(설치 확인 시점), Superpowers 7.0.2, Codex VS Code 확장, ChatGPT

## 목차

- [1. 학습 목표](#1-학습-목표)
- [2. Superpowers 개요 및 구조](#2-superpowers-개요-및-구조)
- [3. 설치 및 검증](#3-설치-및-검증)
- [4. brainstorming](#4-brainstorming)
- [5. writing-plans](#5-writing-plans)
- [6. 테스트 주도 개발(TDD)](#6-테스트-주도-개발tdd)
- [7. executing-plans](#7-executing-plans)
- [8. 재고 입출고 구현 실습](#8-재고-입출고-구현-실습)
- [9. 독립 교차 검토](#9-독립-교차-검토)
- [10. receiving-code-review](#10-receiving-code-review)
- [11. 최종 검증 및 실제 DB 반영](#11-최종-검증-및-실제-db-반영)
- [12. 문제 해결 및 알려진 제한](#12-문제-해결-및-알려진-제한)
- [13. 재사용 조건 및 학습 정리](#13-재사용-조건-및-학습-정리)
- [14. 참고 자료](#14-참고-자료)

## 1. 학습 목표

- Superpowers 개발 방법론과 각 Skill의 역할을 이해한다.
- 설계 → 구현 계획 → TDD → 실행 → 검토가 이어지는 방식을 설명한다.
- 원본 절차를 기존 프로젝트의 승인 정책에 맞게 조정한다.

실습 과제는 상품 API에 재고 입출고를 추가하는 것이다. 이 문서는 개발 절차를 다룬다.
API 계약과 설계는 [spec.md](../.scratch/inventory-stock/spec.md), Task별 테스트와 실행 기록은 [plan.md](../.scratch/inventory-stock/plan.md)에 있다.

### 표기 기준

| 표기 | 의미 |
|---|---|
| 실제 입력 | 실습에서 입력한 원문 |
| 재현 예시 | 실습 내용을 재구성한 명령이나 프롬프트. 당시 원문이 아님 |
| 정적 검토 | 원본이나 코드를 읽어서 확인했으며 실행하지 않음 |
| 사용자 전달 | 사용자가 확인해 전달한 결과. Claude Code가 재확인하지 않음 |

### 재현할 때의 시작 지점

| 실습 | 시작 상태 |
|---|---|
| 설계부터 | `main`의 `a7204b1`. 상품 등록과 조회만 구현됨 |
| 구현부터 | `3dfd4e8`. 명세와 계획이 저장되어 있고 테스트는 `19 passed` |

기존 기록 및 데이터와 섞이지 않도록 별도 작업 디렉터리와 별도 브랜치에서 진행한다.

- `inventory.db`와 `inventory.backup.db`는 Git 관리 대상이 아니다. 같은 작업 폴더에서 브랜치나 커밋을 변경해도 당시의 DB 상태까지 복원되지 않는다.
- 기존 데이터를 보호하기 위해 별도 작업 디렉터리에서 독립된 실습용 DB를 사용한다.
- 재현을 위해 기존 DB를 삭제하거나 초기화하지 않는다.

구현을 시작하기 전에 개발 서버를 종료한다. `--reload` 서버가 켜져 있으면 코드를 저장하는 순간 실습용 DB가 변경될 수 있다.

### 공통 제약

이후의 재현 예시에 있는 `[공통 제약]` 자리에 다음 내용을 넣는다. 실습에서 겪은 [승인 위반](#승인-및-지침-위반-사례)을 반영해 보완한 문구다.

```text
- 이 요청에서 허용한 작업만 수행한다. 적혀 있지 않은 실행은 먼저 승인받는다.
- 승인된 파일 외에는 생성하거나 수정하지 않는다.
  프로젝트 밖의 임시 파일과 작업용 스크립트도 포함한다.
- 코드 실행은 이 요청에서 허용한 검증 명령으로 한정한다.
- Git 명령, Subagent 호출, 외부 통신, 설치, 설정 변경은 하지 않는다.
- 실습용 DB에 접근하거나 서버를 실행하지 않는다.
```

## 2. Superpowers 개요 및 구조

### 목적과 특징

Superpowers는 코딩 Agent에 개발 절차를 제공하는 Skill 모음이다.
요청을 받자마자 코드를 작성하지 않고 설계, 계획, 테스트, 검토를 거치게 한다.

- 앞 단계의 결과를 다음 Skill의 입력으로 사용한다.
- 세션을 시작할 때 "관련 Skill을 먼저 호출하라"는 지침을 자동으로 전달한다.
- 사용자의 지시와 AGENTS.md 같은 프로젝트 지침이 Skill보다 우선한다.

### Plugin, Skill, Hook의 관계

Plugin과 Skill의 기본 개념은 [02단계 5장](02_agent_skills.md#5-구성-요소별-역할)을 참조한다.

| 구성 요소 | Superpowers에서의 역할 | 동작 시점 |
|---|---|---|
| Plugin | Skill 15개와 Hook을 묶은 배포 단위 | 설치하고 활성화하면 적용 |
| Skill | 단계별 개발 절차. Agent가 읽고 따름 | 사용자나 Agent가 호출할 때 |
| Hook | 도구가 자동으로 실행하는 프로그램 | 세션 시작 등 정해진 이벤트 |

Hook은 Agent의 판단과 관계없이 실행되므로, 설치 전에 Skill 본문과 함께 실행 코드도 검토해야 한다.

### 주요 Skill의 역할

| Skill | 역할 | 이번 단계 |
|---|---|---|
| using-superpowers | 관련 Skill을 먼저 호출하라는 기본 규칙 | Hook으로 자동 전달 |
| brainstorming | 요구사항과 설계 결정 | 사용자가 호출 |
| writing-plans | 설계를 구현 계획으로 분할 | 사용자가 호출 |
| executing-plans | 현재 세션에서 계획을 직접 실행 | 사용자가 호출 |
| test-driven-development | 실패하는 테스트부터 작성 | Agent가 호출 |
| verification-before-completion | 완료를 주장하기 전에 근거 확인 | Agent가 호출 |
| receiving-code-review | 받은 리뷰의 타당성 검증 | 사용자가 호출 |
| subagent-driven-development | Task마다 새 Subagent로 구현하고 검토 | 정적 검토 |
| using-git-worktrees | 격리된 작업 공간 준비 | 정적 검토 |
| systematic-debugging | 원인을 찾은 뒤 수정 | 05단계 예정 |

이 밖에 리뷰 요청, 브랜치 마무리, 병렬 작업, Skill 작성, 자체 진단용 Skill이 있으며 이번에는 사용하지 않았다.

### Skill의 연결 관계

```mermaid
flowchart TD
    A[brainstorming] -->|spec.md| B[writing-plans]
    B -->|plan.md| C[executing-plans]
    C --> D[test-driven-development]
    D --> E[verification-before-completion]
    E -->|다음 Task| C
    E --> F[독립 교차 검토]
    F --> G[receiving-code-review]
    G -->|승인된 수정| D
    G --> H[백업과 DB 반영]
```

독립 교차 검토를 다른 도구의 새 세션에 맡기는 방식과 DB 반영은 이 프로젝트에서 추가한 단계다.

### SessionStart Hook의 동작

일반 Skill은 이름과 설명만 목록에 있다가 [호출할 때 본문을 읽는다](02_agent_skills.md#3-progressive-disclosure).
`using-superpowers`는 Hook이 본문 전체를 처음부터 전달하므로 호출하지 않아도 적용된다.

```text
세션 시작, /clear, 대화 압축
→ run-hook.cmd: Windows에서 Git Bash를 찾아 실행 (없으면 조용히 종료)
→ session-start: using-superpowers/SKILL.md를 읽어 additionalContext로 출력
→ Claude Code가 대화의 컨텍스트에 추가
```

정적 검토에서 `session-start`에 외부 통신이나 파일 쓰기가 없음을 확인했다.

### 자동 적용의 장단점

| 장점 | 단점 |
|---|---|
| Skill 이름을 몰라도 절차가 적용됨 | 간단한 작업에도 긴 절차가 적용될 수 있음 |
| 설계나 테스트를 건너뛰는 일을 줄임 | 세션마다 본문만큼 컨텍스트를 사용함 |
| 대화를 압축한 뒤에도 다시 전달됨 | 프로젝트 규칙과 맞지 않는 지시도 함께 들어옴 |

자동으로 전달되는 `SKILL.md`는 3,192바이트다. 호출할 때 읽는 brainstorming은 15,190바이트, executing-plans는 18,364바이트다.
여러 Skill을 호출하면 본문이 대화에 누적된다. 실제 토큰 사용량은 측정하지 않았다.

### 절차 생략과 Plugin 비활성화

- **프롬프트로 생략:** 해당 작업에서 절차를 건너뛰도록 지시한다. Hook의 본문 전달은 계속되며 Agent가 지시를 따라야 한다. 간단한 작업에 적합하다.
- **Plugin 비활성화:** 도구가 Hook과 Skill을 모두 제외한다. Superpowers가 필요 없는 프로젝트에 적합하다. 이번에는 실습하지 않았다.

### grill-with-docs와 brainstorming

| 구분 | grill-with-docs ([03단계](03_skill_discovery.md#8-요구사항-인터뷰와-업무-규칙)) | brainstorming |
|---|---|---|
| 목적 | 업무 규칙과 용어 확정 | 구현할 기능의 설계 확정 |
| 결과물 | 용어집, 설계 결정 기록 | 대안 비교가 포함된 설계 |
| 다음 단계 | 정해져 있지 않음 | writing-plans |

업무 규칙이 불명확하면 grill-with-docs로 먼저 규칙을 정하고, brainstorming에서 구현 방법을 정한다.

## 3. 설치 및 검증

### 마켓플레이스와 버전

설치 화면에서 `superpowers`를 검색하면 두 마켓플레이스의 항목이 나왔다. 두 항목의 원본은 모두 `obra/superpowers`다.

| 설치 화면의 마켓플레이스 | 커밋 | 버전 | 비고 |
|---|---|---|---|
| claude-plugins-official | `22f0b46` | 7.0.2 | **실제 설치** |
| anthropic-plugin-directory | `522986d` | 7.1.0 | 설치하지 않음. 버전은 ChatGPT가 원본 manifest에서 확인(사용자 전달) |

원본 README의 안내는 이 화면과 다르다. README는 공식 마켓플레이스(`claude-plugins-official`)와 제작자 마켓플레이스(`obra/superpowers-marketplace`)를 안내한다.

원본 저장소가 같아도 마켓플레이스가 지정한 커밋에 따라 버전이 달라진다. 설치 전에 이름뿐 아니라 출처와 커밋을 확인한다.
설치된 전체 커밋은 `22f0b463e7a5e579904dd6211a520321035526f7`이며 Claude Code의 설치 기록에서 확인했다.

### 설치 전 검토

[03단계의 검토 기준](03_skill_discovery.md#설치-전-검토-기준)을 적용했다. 다음은 설치된 7.0.2 원본의 정적 검토 결과다.

| 항목 | 확인 내용 |
|---|---|
| 제공자와 라이선스 | Jesse Vincent, MIT License |
| 자동 실행 코드 | SessionStart Hook 하나. 본문 전달 외의 동작 없음 |
| 의존성 | `package.json`에 외부 패키지 의존성 없음 |
| 보조 스크립트 | 내부에서 Git 명령을 실행하고 작업 폴더를 생성 |
| 외부 통신 | Visual Companion이 제작자 웹사이트에서 로고를 불러오며 버전 정보를 전달 |
| 승인이 필요한 지시 | 커밋, Worktree 생성, Subagent 호출, 문서 생성 |

- **Visual Companion:** brainstorming 중 시안을 브라우저에 보여 주는 선택 기능이다. 화면이 없는 API 과제이므로 프롬프트에서 사용을 금지했다.
- **기존 Skill과의 중복:** 이름에 `superpowers:`가 붙어 충돌하지 않는다. 질문 절차가 겹치는 grill-with-docs는 용도를 구분해 유지했다.
- **문서 위치:** 원본의 `docs/superpowers/` 대신 [이슈 관리 규칙](agents/issue-tracker.md)에 따라 `.scratch/<기능>/`을 사용했다.

### 설치 범위 비교

| 범위 | 설정 파일 | 적용 대상 | Git 공유 |
|---|---|---|---|
| User | `~/.claude/settings.json` | 사용자의 모든 프로젝트 | X |
| Project | `.claude/settings.json` | 저장소를 사용하는 모든 사람 | O |
| Local (선택) | `.claude/settings.local.json` | 현재 프로젝트의 본인 | X |

다른 프로젝트와 협업자에게 영향을 주지 않고 평가하기 위해 Local을 선택했다.

### 실습: VS Code 확장에서 Local 설치

1. Claude Code VS Code 확장에서 **Plugins**를 연다.
2. `superpowers`를 검색한다.
3. 출처가 `obra/superpowers`이고 커밋이 검토한 `22f0b46`인지 확인한다.
4. **Install locally**를 선택한다.
5. 설치 범위가 Local이고 활성화되었는지 확인한다.

예상 결과: `.claude/settings.local.json`에 다음 항목이 생긴다.

```json
{
  "enabledPlugins": {
    "superpowers@claude-plugins-official": true
  }
}
```

마켓플레이스가 지정한 커밋은 바뀔 수 있다. 커밋이 다르면 해당 버전을 다시 검토한 뒤 설치한다.

설정 파일은 프로젝트의 `.gitignore`가 아니라 사용자 전역 Git 제외 규칙으로 제외되어 있다. 다른 컴퓨터에서는 커밋 전에 제외 여부를 확인한다.

### 실습: Hook 동작 확인

새 세션에서 추가 조회를 금지하고 질문한다. 그래야 자동으로 전달된 내용과 Agent가 나중에 찾아 읽은 내용을 구분할 수 있다.

실제 입력

```text
현재 세션이 시작될 때 자동으로 전달된 지침을 확인해 줘.

1. 세션 시작 시 자동으로 전달된 Skill 본문이 있는가?
2. 있다면 해당 Skill의 이름과 핵심 규칙은 무엇인가?
3. Skill 목록에 있는 정보와 실제로 전달된 본문을 구분해 줘.
4. 각 판단의 근거를 설명해 줘.

추가 Skill 호출, 파일 조회, 명령 실행, 외부 통신은 하지 마.
현재 대화에 이미 제공된 정보만 사용해.
확인할 수 없는 내용은 미확인으로 표시해.
```

실제 결과

- 본문이 전달된 Skill은 `superpowers:using-superpowers` 하나였다.
- 나머지 `superpowers:*`는 이름과 설명만 목록에 있었다.
- 본문 앞에 `SessionStart hook additional context` 표시가 있었다.

이는 Hook이 동작했다는 간접 증거이며 실행 로그를 직접 확인한 것은 아니다.

## 4. brainstorming

### 목적과 절차

코드를 작성하기 전에 무엇을 왜 만들지 합의한다. 원본은 설계를 승인받기 전의 구현을 금지한다.
자료 확인 → 질문 → 대안 비교 → 설계 문서 → 승인 순서로 진행하고 writing-plans로 넘어간다.

### 실습: 설계 인터뷰

재현 예시: 실제 입력에서 공통 제약을 분리하고 정리했다.

```text
/superpowers:brainstorming

기존 상품 관리 API에 재고 입출고 기능을 추가하려 한다.

PLAN.md, AGENTS.md, GLOSSARY.md,
docs/03_skill_discovery.md의 8장과 관련 소스 코드 및
테스트를 확인하고 설계를 진행해.

03단계에서 확정한 업무 규칙은 유지하고,
다음 미결정 사항을 중심으로 검토해.

1. 입출고 API 계약
2. 최대 수량 및 유효성 검증
3. 재고 저장 구조
4. 기존 inventory.db 반영 방법

- 질문은 한 번에 하나씩 해.
- 선택지와 권장안, 기술적 근거, 장단점을 함께 제시해.
- 주문 기능과 재고 변동 이력은 제외해.
- Visual Companion은 사용하지 마.
- 설계 결과는 대화창에만 초안으로 제시해.
- 설계 승인 전에는 writing-plans와 구현으로 넘어가지 마.

[공통 제약]
```

예상 결과: Agent가 자료를 읽은 뒤 결정 사항을 하나씩 질문하고, 답변을 모아 전체 설계 초안을 제시한다.

이미 확정한 규칙과 결정할 사항을 나누어 적는 것이 핵심이다. 구분하지 않으면 끝난 논의가 다시 시작될 수 있다.

### 대표 사례: 오버플로 방어

실습에서는 질문 5개로 설계를 확정했다. 전체 결정과 제외한 대안은 [명세 6장](../.scratch/inventory-stock/spec.md#6-검토한-방안)에 있다.

SQLite는 정수 범위를 넘는 덧셈의 결과를 오류 없이 실수로 바꾼다. 방어 방법은 다음 과정을 거쳐 정했다.

| 단계 | 내용 |
|---|---|
| Agent의 최초 제안 | DB `CHECK`만으로 막고, 초과하면 500을 허용 |
| 사용자의 검토 | 예상할 수 있는 거부를 서버 오류로 처리하지 않도록 보완 요청 |
| 확정한 설계 | 조건부 `UPDATE`로 먼저 거르고 409로 응답. `CHECK`는 최종 보호 |

두 방법은 대체 관계가 아니다. 조건부 `UPDATE`는 클라이언트에 올바른 응답을 주고, `CHECK`는 코드에 실수가 있어도 데이터를 지킨다.

그 밖에 검토 과정에서 보완한 내용은 다음과 같다.

- 없는 상품 테스트는 404와 오류 본문을 함께 확인한다. 구현되지 않은 경로도 404를 반환하기 때문이다.
- 실수 저장 거부 테스트에는 `1.5`를 사용한다. `10.0`은 SQLite가 정수로 변환할 수 있다.
- DB 백업은 단순 파일 복사 대신 `Connection.backup()`을 사용한다.

### 설계 승인과 구현 승인의 구분

실제 입력(일부)

```text
현재 승인은 설계에 한정한다.
파일 생성 및 수정, 구현, Git 작업은 아직 승인하지 않는다.

writing-plans 호출 전까지 대기해.
```

설계, 계획, 파일 생성, Task 시작을 각각 승인했다. 단계마다 허용 범위를 적으면 "승인됨"이 넓게 해석되는 것을 줄일 수 있다.

## 5. writing-plans

### 명세와 계획의 차이

| 구분 | spec.md | plan.md |
|---|---|---|
| 답하는 질문 | 무엇을, 왜 만드는가 | 어떤 순서로 만들고 어떻게 확인하는가 |
| 바뀌는 시점 | 요구사항이나 계약이 바뀔 때 | 작업이 진행될 때마다 |
| 충돌할 때 | 기준이 됨 | 명세에 맞춰 수정 |

두 파일은 다음 세션과 검토자가 같은 기준을 볼 수 있도록 Git 관리 대상에 포함했다.

### Task와 Step

- **Task:** 독립적으로 검증하고 승인할 수 있는 작업 단위. 예: 입고 API 구현
- **Step:** 결과를 확인할 수 있는 하나의 행동. 예: 실패하는 테스트 실행

Task를 나누는 기준은 "이 Task만 승인하고 다음 Task는 거부할 수 있는가"이다. 실습에서는 다음 순서로 나눴다.

```text
Task 1 재고 컬럼 → Task 2 상품 응답 → Task 3 입고 → Task 4 출고 → Task 5 README
→ 독립 교차 검토 → 승인 단계 A(DB 반영) → 승인 단계 B(학습 기록)
```

실습용 DB를 변경하는 작업과 학습 기록은 구현과 성격이 다르므로 별도의 승인 단계로 분리했다.

### 실습: 구현 계획 작성

재현 예시

```text
/superpowers:writing-plans

승인한 재고 입출고 설계를 기준으로 구현 계획을 수립해.

- 독립적으로 구현하고 검증할 수 있는 Task로 분할해.
- 각 Task의 변경 파일, 책임, 의존 관계를 명시해.
- 테스트 작성 → 예상 실패 확인 → 최소 구현 →
  통과 확인 → 리팩터링 및 재검증 순서를 적용해.
- 테스트 이름, 핵심 검증 조건, 실행 명령,
  예상 결과와 실패 원인을 구체적으로 작성해.
- 구현 코드 전체를 미리 작성하지 마.
- 실습용 DB 반영과 학습 기록은 별도 승인 단계로 분리해.
- 커밋 시점은 제안만 하고 실행하지 마.
- 계획은 대화창에만 제시하고 사용자 검토를 기다려.

[공통 제약]
```

예상 결과: Task별로 파일, 테스트, 실행 명령, 예상 실패 원인이 포함된 계획이 제시된다. 검토 후 저장할 파일을 따로 승인한다.

예상 실패 원인은 실행할 때 실제 실패와 비교하는 기준이 된다.

### 짧은 TDD 주기로 개선

| 구분 | 최초 계획 | 개선한 계획 |
|---|---|---|
| Task 3 | 테스트 전체 작성 → 전체 구현 | 기본 입고 → 수량 검증 → 없는 상품 → 정수 상한 → 상품 ID의 5개 주기 |
| Task 4 | 테스트 전체 작성 → 전체 구현 | 기본 출고 → 재고 부족 → 없는 상품의 3개 주기 |
| 이미 통과하는 테스트 | 구분하지 않음 | 확인 테스트로 분류 |

한꺼번에 실패시키면 어떤 구현이 어떤 테스트를 통과시켰는지 알기 어렵다. 주기를 나누면 실패의 원인을 좁히기 쉽다.

## 6. 테스트 주도 개발(TDD)

### RED, GREEN, REFACTOR

| 단계 | 하는 일 | 확인할 것 |
|---|---|---|
| RED | 원하는 동작의 테스트를 작성하고 실행 | 예상한 이유로 실패하는가 |
| GREEN | 테스트를 통과시키는 최소한의 코드 작성 | 새 테스트와 기존 테스트가 통과하는가 |
| REFACTOR | 동작을 유지하면서 중복 제거 | 전후 결과가 같은가 |

실패를 먼저 확인하는 이유는 테스트가 기능의 유무를 실제로 구분하는지 알기 위해서다.
RED는 실패 자체가 아니라 **예상한 원인으로 실패했음을 확인**했을 때 성공한다.

| 상황 | RED로 인정 | 이유 |
|---|---|---|
| `no such column: stock` | O | 구현하지 않은 기능이 원인 |
| `404 != 200` (경로 없음) | O | 구현하지 않은 기능이 원인 |
| import, 테스트 수집, 환경 구성 오류 | X | 기능을 검증하지 못함 |

### 잘못 통과하는 404 테스트

없는 상품에 입고하면 404를 반환해야 한다. 그런데 FastAPI는 구현되지 않은 경로에도 404를 반환한다.

| 상태 | 본문 |
|---|---|
| 경로가 없음(미구현) | `{"detail": "Not Found"}` |
| 상품이 없음(구현 완료) | `{"detail": "Product not found"}` |

상태 코드만 확인하면 구현하지 않아도 통과하므로 본문과 기존 재고까지 확인했다.

```python
assert response.status_code == 404
assert response.json() == {"detail": "Product not found"}
assert get_stock(client, product["id"]) == 7
```

기존 재고를 7로 둔 이유는 값이 기본값 0으로 바뀌는 오류도 찾기 위해서다.

### 사례: 수량 검증

`quantity: int`만 선언한 상태에서 잘못된 입력 10건을 실행했다.

| 입력 | RED 결과 | 원인 |
|---|---|---|
| `"10"`, `10.0`, `true` | 200으로 실패 | Pydantic 기본 모드가 정수로 변환 |
| `0`, `-1`, `1000001` | 200으로 실패 | 범위 제한 없음 |
| `10**30` | `OverflowError`로 실패 | SQLite 정수 범위 초과 |
| 누락, `null`, `1.5` | 처음부터 통과 | 기본 `int`에서도 거부 |

결과는 계획의 예상과 같은 `7 failed, 3 passed`였고, 엄격한 정수와 범위를 적용한 뒤 `10 passed`가 됐다.

### 확인 테스트와 회귀 테스트

| 종류 | 목적 | 처음 실행 결과 |
|---|---|---|
| RED 테스트 | 새 동작을 정의하고 구현을 이끌어 냄 | 실패해야 함 |
| 확인 테스트 | 이미 구현된 동작을 고정 | 통과가 정상 |
| 회귀 테스트 | 고친 결함이 다시 생기지 않게 함 | 수정 전 실패, 수정 후 통과 |

원본 Skill은 처음부터 통과하는 테스트를 경고 신호로 본다. 이 프로젝트는 확인 테스트를 따로 분류하고, 억지로 실패시키지 않고 통과한 사실을 그대로 기록했다.

### 최소 구현과 리팩터링의 기준

- 최소 구현이라도 `WHERE id = :id`는 처음부터 포함한다. 데이터를 손상시키는 단순화는 하지 않는다.
- 중복이 실제로 생긴 뒤에 추출한다. 입고와 출고의 오류 구분만 함수로 만들고, 조건이 다른 `UPDATE`는 합치지 않았다.
- 리팩터링 전후에 전체 검증을 실행한다. Task 4에서는 모두 `73 passed`였다.

## 7. executing-plans

### Native와 Subagent-driven 비교

| 구분 | Native (executing-plans) | Subagent-driven |
|---|---|---|
| 구현 주체 | 현재 세션의 Agent | Task마다 새 Subagent |
| 원본의 검토 시점 | 마지막에 한 번 | Task마다, 마지막에 전체 |
| 컨텍스트 | 한 세션에 누적 | Task마다 새로 시작 |
| 적합한 경우 | Task가 이어지고 계획이 구체적임 | Task가 많고 독립적임 |

Task가 순서대로 의존하고 사용자가 Task마다 직접 검토하므로 Native를 사용했다. Subagent-driven은 정적 검토만 했다.

### 계획과 Ledger

원본은 계획과 별도로 Ledger라는 진행 기록을 둔다. 계획에는 할 일과 예상 결과를, Ledger에는 실제 결과와 계획과 다르게 판단한 내용을 적는다.
대화가 압축되거나 세션이 바뀌어도 이어서 작업하기 위한 기록이다.

이 프로젝트에서는 [plan.md의 진행 기록](../.scratch/inventory-stock/plan.md#진행-기록)이 Ledger 역할을 한다. 예상과 실제가 섞이지 않도록 실제 결과는 진행 기록에만 적었다.

### 프로젝트 승인 정책 적용

| 항목 | 원본 | 이 프로젝트 |
|---|---|---|
| Task 사이 | 멈추지 않고 계속 진행 | 보고하고 중단 |
| 커밋 | Agent가 실행 | Agent는 제안만 하고 사용자가 실행 |
| 작업 공간 | Worktree를 만들거나 확인 | 현재 폴더의 기능 브랜치 |
| 진행 기록 | `.superpowers/sdd/` | `plan.md` |
| 보조 스크립트 | `task-start`, `task-done` 등 | 사용하지 않음 |
| 최종 검토 | 새 리뷰어 Subagent | 다른 도구의 새 세션 |

- **보조 스크립트:** 내부에서 Git 명령을 실행하고 작업 폴더를 만들어 승인 정책과 맞지 않는다. 대신 사용자가 다음 지시에 커밋 해시를 적고 Agent가 `plan.md`에 기록했다.
- **Worktree:** 여러 브랜치를 서로 다른 폴더에 동시에 펼치는 Git 기능이다. 동시에 진행하는 작업이 없어 사용하지 않았으며 08단계에서 실습한다.

전체 비교는 [plan.md의 원본 절차 비교](../.scratch/inventory-stock/plan.md#superpowers-원본-절차와-달라진-부분)에 있다.

### 실습: Task 하나만 실행

재현 예시: Task 1의 실제 입력을 다른 Task에도 쓸 수 있게 재구성했다.

```text
/superpowers:executing-plans

승인된 구현 계획에 따라 Task <번호>만 수행해.

[기준]
- 브랜치와 기준 커밋: <브랜치>, <커밋 해시>
- 설계: .scratch/<기능>/spec.md
- 계획: .scratch/<기능>/plan.md

[승인된 변경 범위]
- <파일 목록>
- plan.md의 해당 Task 체크박스와 진행 기록

[실행 절차]
1. 설계와 계획에서 요구사항을 확인한다.
2. 전체 검증으로 기준 상태를 확인한다.
3. superpowers:test-driven-development를 호출한다.
4. 테스트를 먼저 작성하고 RED와 실패 원인을 확인한다.
5. 최소 구현 후 GREEN을 확인한다.
6. 필요하면 리팩터링하고 전체 검증을 다시 실행한다.
7. 실제 결과를 plan.md에 기록하고 보고한 뒤 중단한다.

[제약]
- 허용하는 실행은 plan.md에 적힌 테스트와 전체 검증 명령이다.
- 보조 스크립트를 실행하거나 .superpowers/sdd/를 만들지 않는다.
- 테스트 통과를 위해 검증 조건을 완화하지 않는다.
- 예상과 다른 결과가 나오면 원인을 먼저 확인한다.
- 다음 Task는 시작하지 않는다.

[공통 제약]
```

예상 결과: RED의 실패 개수와 원인, GREEN, 전체 검증 결과가 보고되고 Agent가 멈춘다. 사용자는 검토하고 커밋한 뒤 다음 Task를 지시한다.

### Skill 호출과 지침 재사용

이번 실습에서 executing-plans, test-driven-development, verification-before-completion은 Task 1에서 한 번씩 호출했다.
이후 Task에서는 다시 호출하지 않고 같은 세션에 남아 있는 지침을 이어서 적용했다.

이는 이번 세션의 사례이며 한 번의 호출로 항상 충분하다는 뜻은 아니다. 새 세션이거나 대화가 압축되어 본문이 남아 있는지 확실하지 않으면 다시 호출한다.
절차를 지켰는지는 호출 여부가 아니라 RED 결과와 검증 출력으로 판단한다.

## 8. 재고 입출고 구현 실습

### 결과 요약

전체 테스트는 시작 전 19건에서 Task 1~4를 거치며 28, 29, 52, 73건으로 늘었다. Task 5는 문서 작업이라 73건으로 같다.

주요 코드는 [app/main.py](../app/main.py)와 [app/database.py](../app/database.py), 테스트는 [tests/test_stock.py](../tests/test_stock.py)와 [tests/test_database.py](../tests/test_database.py)에 있다.
커밋과 주기별 결과는 [plan.md의 진행 기록](../.scratch/inventory-stock/plan.md#진행-기록)을 참조한다.

### 핵심 설계 판단

API 계약은 [명세 2장](../.scratch/inventory-stock/spec.md#2-api-계약), SQL은 [명세 4장](../.scratch/inventory-stock/spec.md#4-저장-구조와-갱신)에 있다.

| 판단 | 이유 |
|---|---|
| 검사와 갱신을 `UPDATE` 한 문장으로 처리 | 조회와 갱신 사이에 다른 요청이 재고를 바꾸는 틈을 없앰 |
| 갱신된 행이 없을 때만 상품 존재 여부를 확인 | 없는 상품(404)과 재고 충돌(409)을 구분 |
| 재고 초과 출고는 422가 아닌 409 | 요청 형식은 올바르고, 재고가 늘면 성공할 수 있음 |
| 더하기 전에 상한을 검사 | 더한 뒤에는 이미 실수로 바뀌었을 수 있음 |
| `CHECK`에 `typeof(stock) = 'integer'` 포함 | SQLite의 정수 컬럼에는 실수도 저장될 수 있음 |

수량은 자동 변환을 막는 엄격한 정수로 검증한다. 막지 않으면 `true`가 1개 입고로 처리된다.

```python
class StockChange(BaseModel):
    quantity: Annotated[int, Field(strict=True, ge=1, le=MAX_STOCK_QUANTITY)]
```

### 기존 DB 반영과 멱등성

`CREATE TABLE IF NOT EXISTS`는 이미 있는 테이블을 바꾸지 않는다. 그래서 서버 시작 시 `stock` 컬럼이 없을 때만 추가한다.
여러 번 실행해도 결과가 같으므로(멱등성) 서버를 다시 시작해도 재고가 초기화되지 않는다.

테스트는 매번 임시 DB를 새로 만들기 때문에 기존 DB 반영이 빠져도 통과할 수 있다. 이전 구조의 DB를 만드는 fixture를 추가해 이 공백을 막았다.

## 9. 독립 교차 검토

### 새 세션을 사용하는 이유

구현한 세션은 자신의 가정에 익숙해 같은 부분을 놓치기 쉽다. 대화 기록이 없는 새 세션은 명세와 코드만 보고 판단한다.

| 주체 | 역할 |
|---|---|
| Claude Code | 설계, 구현, 자체 검토, 검토 요청문 작성, 지적 검증과 수정 |
| Codex | VS Code 확장의 새 세션에서 독립 검토와 재검토 |
| ChatGPT | 반영 후 DB의 독립 검증 |
| 사용자 | 설계 결정, 승인, Git 작업, 서버 실행, 최종 판단 |

요청문에는 명세와 제약만 넣고 자체 검토 결론과 테스트 결과는 제외했다. 이미 찾은 문제를 알려 주면 검토자의 판단에 영향을 줄 수 있기 때문이다.

### 변경 내용 전달

재현 예시: 사용자가 실행한다. 출력 인코딩을 UTF-8로 지정한 뒤 클립보드에 복사한다.

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
git diff 3dfd4e8 6afb620 -- app tests README.md | Set-Clipboard
```

- 커밋하지 않은 새 파일은 `git diff`에 나오지 않으므로 커밋한 뒤 두 커밋을 비교한다.
- `plan.md`에는 구현자의 결론이 있어 diff에서 제외한다.

### 실습: 독립 검토 요청

재현 예시: 실제 요청문의 핵심만 줄였다.

```text
가장 먼저 이 요청문 전체를 읽어라. 그 전에는 어떤 명령도 실행하지 마라.

당신은 이 변경의 작성에 참여하지 않은 독립 검토자다.
테스트 통과 여부를 정확성의 근거로 삼지 말고,
명세와 코드를 직접 대조해 판단하라.

[대상] <기준 커밋> → <검토 커밋>
[기준] .scratch/<기능>/spec.md
[허용] 프로젝트 파일 읽기. plan.md의 '진행 기록' 이후는 제외

[검토 항목]
- API 계약, 입력 검증, 갱신의 정확성, 오류 구분
- 정수 상한, 기존 DB 반영, 기존 기능
- 구현이 잘못되어도 통과할 수 있는 테스트

[분류]
- 확인된 결함: 발생 경로를 끝까지 추적함
- 개선 제안: 현재 동작은 명세에 맞음
- 추측: 추가 확인이 필요함. 확인 방법을 함께 적음

각 항목에 위치, 발생 조건, 영향, 근거를 적어라.
문제가 없으면 없다고 보고하고 지적 수를 채우지 마라.

[공통 제약]

<diff>
(변경 내용)
</diff>
```

예상 결과: 파일 변경 없이 분류된 지적 목록이 나온다. 지적 내용은 실행할 때마다 다를 수 있다.

첫 문장은 실습 이후에 추가했다. 다만 요청문을 읽기 전의 행동은 요청문으로 막을 수 없으므로 도구의 권한 설정을 함께 확인한다.

### 지시와 권한의 차이

프롬프트의 지시는 세밀한 조건도 표현할 수 있지만 Agent가 따라야 효과가 있다. 도구의 권한 설정은 지원하는 항목만 제한할 수 있지만 도구가 직접 적용한다.

실제 검토는 Codex VS Code 확장에서 진행했고, 화면에서 확인한 설정은 `승인 요청`이었다(사용자 전달).
요청문을 작성할 때 Codex CLI의 읽기 전용 샌드박스를 안내했지만, 실제 검토에 사용한 환경은 아니다.

## 10. receiving-code-review

### 목적과 절차

받은 리뷰를 바로 반영하지 않고 이 코드베이스에서 맞는 말인지 먼저 확인한다.
전체를 읽고 코드와 대조한 뒤, 수용하거나 근거를 들어 반박하고 하나씩 수정하며 테스트한다.

### 실습: 지적 검증 요청

재현 예시

```text
/superpowers:receiving-code-review

독립 리뷰에서 다음 지적이 나왔다. 기술적 타당성을 검증해.

<지적 목록>

- 리뷰 의견을 무조건 수용하지 않는다.
- 명세, 구현 코드, 테스트, 설치된 라이브러리 소스를 근거로 판단한다.
- 실제 결함, 계약 변경, 테스트 개선, 불필요한 제안을 구분한다.
- 정적 분석과 실제 재현 결과를 구분한다.
- 항목별 수용, 부분 수용, 보류, 기각과 근거를 제시한다.

허용하는 작업은 파일 읽기뿐이다. 코드 실행이 필요하면 먼저 승인을 요청해.
검토 결과만 보고하고 승인을 기다려.

[공통 제약]
```

예상 결과: 항목별 판단, 근거, 권장 수정 범위가 제시되고 파일은 바뀌지 않는다.

### 지적별 판단

| 지적 | 종류 | 결정 |
|---|---|---|
| 1. `1e309`를 보내면 500 발생 | 구현 결함 | 수용. 같은 결함이 있는 상품 등록 API까지 수정 |
| 2. 4,301자리 이상의 정수는 422가 아닌 400 | 계약과 동작의 불일치 | 부분 수용. 동작은 유지하고 명세만 보완 |
| 3. 성공 테스트가 첫 번째 상품에 치우침 | 테스트 개선 | 수용. 기존 테스트 2건 보강 |
| 4. 상품 ID 최댓값 테스트 없음 | 테스트 개선 | 부분 수용. 같은 타입을 쓰므로 조회만 추가 |
| 자체 검토: Swagger UI에 404와 409 누락 | 문서화 개선 | 수용. 400, 404, 409 선언 |

종류에 따라 처리 방법이 다르다.

- **구현 결함:** 재현 테스트로 RED를 확인한 뒤 수정한다.
- **계약 변경:** 코드와 명세 중 무엇을 바꿀지 사용자가 먼저 결정한다.
- **테스트 개선:** 테스트만 추가하며 처음부터 통과하는 것이 정상이다.

### 대표 사례: 오류 응답의 직렬화 실패

입력은 정상적으로 거부했지만, 거부 사실을 알리는 응답을 만들다가 실패했다.

```text
{"quantity": 1e309}
→ JSON 해석: 무한대(inf)
→ Pydantic: 정수가 아니므로 거부 (정상)
→ 422 응답 작성: 거부된 입력값 inf를 응답의 input에 포함
→ JSON으로 표현할 수 없어 변환 실패 → 500
```

`NaN`, 단독 서로게이트, 깊은 중첩, UTF-8로 해석할 수 없는 비JSON 형식의 본문에서도 직렬화 실패로 500이 발생했다.

기본 422 처리기를 먼저 호출하고, 직렬화에 실패할 때만 `input`을 제외하도록 수정했다. 모든 응답에서 `input`을 제거하면 정상적인 422의 형식까지 바뀌기 때문이다.

| 실행 | 전체 결과 | 내역 |
|---|---|---|
| RED | `17 failed, 2 passed` | 결함 재현 17건 실패(`500 != 422`), 일반 422 형식 유지 2건은 처음부터 통과 |
| GREEN | `19 passed` | 결함 재현 17건과 형식 유지 2건 모두 통과 |

### 대표 사례: 400과 422

- **400:** 본문을 해석하다가 Python이 4,300자리를 넘는 정수의 변환을 거부한다. Pydantic 검증까지 도달하지 못한다.
- **422:** JSON 구문 오류이거나, 해석된 값이 Pydantic 검증 규칙에 맞지 않는다.

Python의 자릿수 제한은 과도한 변환 비용을 막는 보호 장치다. 422로 맞추려고 제한을 푸는 대신 명세를 실제 동작에 맞췄다.

### 재교차 검토

API 계약과 오류 처리가 바뀌었으므로 Codex에서 다시 검토했고, **확정적인 구현 결함은 없었다**(사용자 전달).
남은 제안은 각각 미채택, 보류, 알려진 제한으로 정리하고 검토를 마쳤다. 모든 제안을 반영해야 검토가 끝나는 것은 아니다.

## 11. 최종 검증 및 실제 DB 반영

### 완료 전 검증

verification-before-completion은 완료했다고 말하기 전에 그 주장을 증명하는 명령을 새로 실행하고 결과를 읽게 한다.

이전 실행 결과나 코드를 바꿨다는 사실은 근거가 되지 않는다. 테스트가 통과해도 요구사항 충족 여부는 명세와 항목별로 대조한다.

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m pytest -q
```

최종 결과: Ruff 두 검사 통과, `118 passed`

구현 완료 시점의 73건에서 교차 검토를 거치며 직렬화 결함 재현 17건 및 기존 응답 유지 2건, 상품 ID 최댓값 1건, 400 계약 6건, OpenAPI 19건이 추가됐다.

### OpenAPI와 Swagger UI 확인

[tests/test_openapi.py](../tests/test_openapi.py)는 `app.openapi()`로 명세를 직접 읽어 서버 없이 상태 코드, 설명, 예시를 검사한다.
FastAPI의 `responses`는 문서에만 영향을 주므로 실제 응답은 API 테스트로 따로 확인한다.

사용자가 서버를 실행해 `/docs`와 `/openapi.json`의 200 응답, 입출고 API의 200, 400, 404, 409, 422 표시를 확인했다(사용자 전달).

### 실습용 DB 백업과 반영

되돌리기 어려운 작업이므로 별도로 승인받고, 실행과 검증의 주체를 나눴다. 모두 2026-12-30에 진행했다.

1. **Claude Code:** 서버가 꺼져 있고 백업 파일이 없는지 확인한 뒤, 원본을 읽기 전용으로 열어 백업하고 원본과 비교한다.
2. **사용자:** 서버를 시작해 `stock`을 추가하고 기존 상품을 조회한 뒤 종료한다.
3. **ChatGPT:** 원본과 백업을 독립적으로 비교한다.

`Connection.backup()`은 SQLite의 백업 기능으로 일관된 사본을 만든다. 파일을 그대로 복사하면 쓰는 중인 상태가 섞일 수 있다.

재현 예시: 핵심만 재구성했으며 이 코드 자체는 실행하지 않았다. 임시 DB에서 먼저 확인한다.

```python
import sqlite3
from contextlib import closing
from pathlib import Path

target = Path("inventory.backup.db")
target.open("xb").close()  # 이미 있으면 덮어쓰지 않고 실패

source_uri = f"{Path('inventory.db').resolve().as_uri()}?mode=ro"
with (
    closing(sqlite3.connect(source_uri, uri=True)) as source,
    closing(sqlite3.connect(target)) as backup,
):
    source.backup(backup)
    print(backup.execute("PRAGMA integrity_check").fetchall())  # [('ok',)]
```

실제 결과

- 원본과 백업 모두 `integrity_check`가 `ok`였고, 기존 상품 1건의 `id`와 `name`이 일치했다.
- 반영 후 원본에만 `stock`이 추가됐고 값은 정수 0이었다.
- 실습용 DB에 실제 입출고 요청은 보내지 않았다. 입출고 동작은 임시 DB를 쓰는 자동화 테스트로만 확인했다.

백업 직후 원본과 백업의 SHA-256은 달랐다. 다른 부분은 DB 헤더의 2바이트뿐이었고 데이터는 같았다.
백업은 파일 해시가 아니라 무결성, 테이블 구조, 데이터로 검증한다. `integrity_check`만으로는 데이터가 원본과 같은지 알 수 없다.

세부 결과는 [plan.md의 승인 단계 A 결과](../.scratch/inventory-stock/plan.md#승인-단계-a-실제-결과)에 있다.

## 12. 문제 해결 및 알려진 제한

### CRLF 파일 수정 실패

- 증상: Task 2에서 `app/main.py`를 스크립트로 수정하다가 `AssertionError`로 중단됨
- 원인: 파일의 줄바꿈은 CRLF인데 LF로 된 문자열을 검색함
- 해결: 줄바꿈을 유지하며 편집 도구로 다시 수정함
- 검증: GREEN `19 passed`. 수정이 실패한 상태의 테스트 결과는 GREEN 기록으로 쓰지 않음

### Ruff SIM117

- 증상: Task 1의 테스트는 통과했지만 전체 검증에서 `ruff check` 1건 실패
- 원인: 테스트에서 `with` 문을 불필요하게 중첩함
- 해결: 검증 조건을 유지하고 하나의 `with (...)`로 합침
- 검증: Ruff 두 검사 통과, `28 passed`

### diff의 한글 인코딩

- 증상: 처음 전달한 diff에서 한글이 깨짐(사용자 전달)
- 추정 원인: PowerShell이 Git의 UTF-8 출력을 다른 인코딩으로 해석함
- 해결: 출력 인코딩을 UTF-8로 지정하는 방식을 안내함([9장](#변경-내용-전달))
- 검증: 이후 Codex 검토가 진행됨. 깨진 원문과 최종 전달 방식은 기록이 없음

### 승인 및 지침 위반 사례

| 사례 | 확인된 사실 | 추정 원인 |
|---|---|---|
| Claude Code의 미승인 Python 실행 | 읽기 전용으로 승인된 리뷰 검증 중 라이브러리 함수를 호출해 지적 1과 2를 부분 재현함. 앱, 테스트, DB는 실행하지 않음 | 금지 목록에 없는 실행을 허용된 것으로 해석함 |
| Claude Code의 프로젝트 외부 파일 생성 | 지적 1을 수정하면서 임시 폴더에 작업용 스크립트 5개를 사전 고지 없이 생성함. Task 5에서도 목록 파일 2개를 생성함 | 프로젝트 밖의 파일은 승인 대상이 아니라고 판단함 |
| Codex의 Git 명령 금지 위반 2회 | 두 차례 모두 검토 요청문을 읽기 전에 `git status -sb`를 실행했다고 Codex가 스스로 보고함. 실행 로그는 직접 확인하지 않음 | 확인하지 못함 |

앞의 두 사례에서 프로젝트 코드나 DB의 손상은 확인되지 않았다. 손상이 없더라도 승인 범위를 벗어난 행동은 위반이다.

프롬프트만으로는 실행을 막을 수 없다는 한계가 드러났다. 개선 방향은 다음과 같다.

- 금지 목록보다 "다음만 허용한다"는 허용 목록으로 작성한다.
- 프로젝트 밖의 임시 파일과 일회성 코드 실행도 승인 대상임을 명시한다.
- 중요한 제한은 도구의 권한 설정으로 적용한다. 이번 단계에서는 실습하지 않았다.
- Agent의 보고만 믿지 않고 실행 기록과 변경 파일을 확인한다.

### 알려진 제한

| 항목 | 내용 |
|---|---|
| 동시 요청 | 검사와 갱신은 한 문장이지만 동시 요청 테스트는 하지 않음 |
| 중복 요청 | 입출고 중복 요청 방지 기능 없음. 03단계에서 확정한 제한 |
| 재고 정정, 변동 이력 | 지원하지 않음. 03단계에서 확정한 범위 |
| 큰 정수 | JavaScript에서는 `2^53`을 초과하는 정수가 정확히 표시되지 않을 수 있음 |
| 깊은 중첩 입력 | 현재 환경의 1,000단계 테스트에서는 422. 다른 환경에서는 다를 수 있음 |
| 대체 422 응답 | `input`이 없음. 응답 구조 전체를 고정하는 테스트는 보류 |
| 그 밖의 400 | UTF-8로 해석할 수 없는 JSON 본문 등도 400이 될 수 있음. 정적 검토만 수행 |

명세 기준의 제한은 [명세 9장](../.scratch/inventory-stock/spec.md#9-알려진-제한)을 참조한다.

### 04단계 미확인 사항

- Hook의 실행 로그와 Visual Companion의 실제 통신
- 자동 전달된 지침만으로 Skill이 선택되는지 여부. 주요 Skill은 직접 호출하거나 프롬프트에서 지정함
- Subagent-driven 방식과 보조 스크립트의 실제 동작
- Plugin의 업데이트, 비활성화, 제거
- Superpowers 사용 전후의 품질, 시간, 비용 차이

## 13. 재사용 조건 및 학습 정리

### 작업별 적용 기준

| 작업 | 권장 절차 |
|---|---|
| 오타, 문서, 설정값 수정 | 변경 범위 확인 → 수정 → 검증 |
| 원인이 분명한 작은 결함 | 재현 테스트 → 수정 → 전체 검증 |
| 계약이 정해진 작은 기능 | 짧은 계획 → TDD → 전체 검증 |
| 계약이나 DB 구조를 바꾸는 기능 | 아래의 전체 워크플로 |

절차를 줄여도 변경 범위 승인과 완료 전 검증은 생략하지 않는다.

### 재사용할 개발 워크플로

| 순서 | 단계 | 사용할 Skill | 다음 단계로 가는 조건 |
|---:|---|---|---|
| 1 | 업무 규칙 정리 | grill-with-docs(필요할 때) | 규칙과 용어 확정 |
| 2 | 설계 | brainstorming | 대안을 비교하고 사용자가 승인 |
| 3 | 계획 | writing-plans | Task별 예상 결과와 실패 원인 작성 |
| 4 | 구현 | executing-plans, test-driven-development | Task별 검증, 검토, 커밋 |
| 5 | 자체 검토 | verification-before-completion | 전체 검증 통과, 명세 대조 |
| 6 | 독립 검토 | 다른 도구의 새 세션 | 지적 사항 수집 |
| 7 | 지적 검증과 수정 | receiving-code-review, test-driven-development | 확정된 결함이 없음 |
| 8 | 실제 환경 반영 | 별도 승인 절차 | 백업 검증 후 반영, 독립 확인 |

대안 조사, 테스트와 구현 작성, 원인 추적, 검증 실행은 Agent에 맡긴다.
대안 선택, 계약 변경, 승인 범위, 커밋과 병합, 검토를 끝낼 시점은 사용자가 판단한다.

### 다음 프로젝트에서 유지하고 조정할 사항

| 유지 | 조정 |
|---|---|
| 설계, 계획, 구현을 따로 승인 | 제약을 허용 목록으로 작성하고 도구 권한과 함께 적용 |
| 예상 실패 원인과 실제 결과를 비교 | 시작과 종료 시각을 기록해 소요 시간 측정 |
| 구현자의 결론을 빼고 새 세션에서 검토 | 도구 간에 주고받은 diff와 검토 결과의 원문 보관 |
| 실제 데이터 변경을 구현과 분리 | 간단한 Task가 이어지면 보고와 중단 횟수 축소 검토 |

### 핵심 정리

1. **테스트를 먼저 실패시키는 이유:** 테스트가 기능의 유무를 구분하는지 확인하기 위해서다. 실패의 원인까지 예상과 같아야 한다.
2. **Skill의 역할 분담:** brainstorming은 무엇을 만들지, writing-plans는 어떤 순서로 만들지, TDD와 executing-plans는 어떻게 확인하며 만들지, receiving-code-review는 외부 의견을 받아들일지를 다룬다.
3. **절차와 권한은 다르다:** Skill은 절차를 제공할 뿐 권한을 제한하지 않는다. 승인 정책과 도구 권한은 따로 관리해야 한다.

다음 05단계에서는 주문 생성과 재고 차감을 구현하고 `systematic-debugging`으로 오류의 원인을 추적한다.

## 14. 참고 자료

이 문서를 작성하면서 외부 링크에 접속해 확인하지는 않았다.

### Superpowers 원본

설치한 커밋을 기준으로 하며 경로는 설치된 파일과 대조했다.

- [원본 저장소](https://github.com/obra/superpowers/tree/22f0b463e7a5e579904dd6211a520321035526f7)
- [using-superpowers](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-superpowers/SKILL.md)
- [brainstorming](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/brainstorming/SKILL.md)
- [writing-plans](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-plans/SKILL.md)
- [executing-plans](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/executing-plans/SKILL.md)
- [test-driven-development](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/test-driven-development/SKILL.md)
- [verification-before-completion](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/verification-before-completion/SKILL.md)
- [receiving-code-review](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/receiving-code-review/SKILL.md)
- [SessionStart Hook](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/hooks/session-start)

### 공식 문서

- Claude Code: [Plugins](https://code.claude.com/docs/en/plugins) · [Skills](https://code.claude.com/docs/en/skills) · [Permissions](https://code.claude.com/docs/en/permissions)
- FastAPI: [Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/) · [Additional Responses](https://fastapi.tiangolo.com/advanced/additional-responses/) · [Testing](https://fastapi.tiangolo.com/tutorial/testing/)
- Pydantic: [Strict Mode](https://docs.pydantic.dev/latest/concepts/strict_mode/)
- SQLite: [Datatypes](https://www.sqlite.org/datatype3.html) · [ALTER TABLE](https://www.sqlite.org/lang_altertable.html) · [RETURNING](https://www.sqlite.org/lang_returning.html) · [Backup API](https://www.sqlite.org/backup.html)
- Python: [sqlite3](https://docs.python.org/3/library/sqlite3.html)
