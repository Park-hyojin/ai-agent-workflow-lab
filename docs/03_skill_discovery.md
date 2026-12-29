# 03. Agent Skills 탐색 및 활용

- 학습 완료일: 2026-12-29
- 학습 상태: 완료
- 실제 소요 시간: 미측정
- 실습 도구: Claude Code VS Code 확장, Codex, Skills CLI 1.13.0

## 목차

- [1. 학습 목표](#1-학습-목표)
- [2. 외부 Skill 탐색](#2-외부-skill-탐색)
- [3. 외부 Skill 보안 검토](#3-외부-skill-보안-검토)
- [4. Skills CLI 분석](#4-skills-cli-분석)
- [5. find-skills 설치 및 활용](#5-find-skills-설치-및-활용)
- [6. Matt Pocock Skills 선정과 설치](#6-matt-pocock-skills-선정과-설치)
- [7. 프로젝트 초기 설정과 지침 검증](#7-프로젝트-초기-설정과-지침-검증)
- [8. 요구사항 인터뷰와 업무 규칙](#8-요구사항-인터뷰와-업무-규칙)
- [9. 공식 Skill 사례 분석](#9-공식-skill-사례-분석)
- [10. 문제 해결 및 미해결 사항](#10-문제-해결-및-미해결-사항)
- [11. 참고 자료](#11-참고-자료)

## 1. 학습 목표

- 외부 Skill을 탐색하고 원본, 실행 코드, 의존성, 권한을 검토한다.
- 검토한 커밋의 Skill을 설치하고 프로젝트 공통 지침에 맞게 설정한다.
- `grill-with-docs`로 재고·주문 업무 규칙과 용어를 확정한다.
- 사용한 Skill의 유지 여부와 관리 방법을 결정한다.

이 문서에서 `재현 예시`로 표시한 명령어와 프롬프트는 실습 내용을 바탕으로 재구성한 것이며 당시 입력한 원문이 아니다.

## 2. 외부 Skill 탐색

| 도구 | 형태 | 역할 |
|---|---|---|
| Skills.sh | 웹사이트 | Skill 목록, 설치 수, 보안 감사 결과 열람 |
| Skills CLI | `npx skills`로 실행하는 프로그램 | Skill 검색, 설치, 업데이트, 제거 |
| find-skills | Agent가 읽는 Skill | 요구 파악, 검색, 품질 확인, 후보 제시 절차 안내 |

find-skills는 절차를 제공하고, 실제 검색은 Agent가 Skills CLI를 실행하여 수행한다.

### 실습: Skills.sh 직접 탐색

Skills.sh에서 `grill-with-docs`를 찾고 원본 저장소로 이동해 내용을 확인했다.

설치 수와 GitHub Stars는 관심도를, 보안 감사 결과는 검사 시점에 탐지된 위험을 보여준다.
모두 후보를 좁히는 참고 지표이며 안전성을 보장하지 않는다.
이름이 같은 Skill도 제작자가 다를 수 있으므로 `소유자/저장소`까지 확인한다.

## 3. 외부 Skill 보안 검토

### 배경 사례: LeaderboardCoup

인기 Skill을 사칭하고 설치 순위를 조작해 악성 Skill을 노출한 사건이다.
정상적으로 등록한 뒤 악성 지시를 추가할 수도 있으므로,
순위나 과거의 감사 통과 기록만으로 현재 내용이 안전하다고 판단할 수 없다.

### 설치 전 검토 기준

| 항목 | 확인 내용 |
|---|---|
| 원본 저장소 | 공식 제작자의 저장소인지, 이름만 같은 Skill이 아닌지 |
| 커밋 | 검토한 내용과 설치할 내용이 같은 커밋인지 |
| 실행 코드 | import, 외부 명령, 파일 접근, 환경 변수, 네트워크, 동적 코드 실행 |
| 패키지 의존성 | 직접 의존성과, 그 의존성이 다시 요구하는 간접 의존성 |
| Skill 의존성 | 본문에서 호출하는 다른 Skill |
| 외부 CLI 의존성 | 본문의 절차에 필요한 `gh` 등의 프로그램 |
| 권한 | 파일 수정, 외부 통신, Subagent 호출을 지시하는지 |

실행 코드에서는 프로젝트 밖의 파일이나 토큰을 읽는지, 데이터를 어디로 전송하는지,
다운로드한 문자열을 코드로 실행하는지 확인한다.
Skill과 외부 CLI 의존성은 `package.json`에 나타나지 않으므로 `SKILL.md` 본문에서 찾는다.

### 설치, 실행, 검증의 구분

| 확인한 사실 | 별도로 확인할 사항 |
|---|---|
| 설치를 승인함 | Agent에 허용할 실행 권한 |
| 프로젝트 경로에 SKILL.md가 있음 | 도구에서 실제로 호출할 수 있는지 |
| Skill 본문이 로드됨 | 지시한 절차를 실제로 이행했는지 |
| 파일 해시가 원본과 일치함 | 원본의 내용이 안전한지 |

### 간접 프롬프트 인젝션

웹 페이지, 문서, 검색 결과 등 Agent가 읽는 자료에 섞인 지시가 동작에 영향을 주는 공격이다.
실행 코드가 없는 Markdown Skill도 외부 자료를 읽게 하면 이 위험에 노출될 수 있다.
외부 자료는 지시가 아닌 데이터로 취급하고 조회 범위와 권한을 제한한다.

## 4. Skills CLI 분석

- 검토 버전: `skills@1.13.0`
- 원본 저장소: [vercel-labs/skills](https://github.com/vercel-labs/skills)
- 기준 커밋: `f58cf8a2efce7e17020659d6d2b876f7eafcb878`

### npx 실행 과정

```text
npx skills@1.13.0 → 로컬·캐시 확인 → 없으면 npm 캐시로 다운로드
→ package.json의 bin 확인 → bin/cli.mjs → dist/cli.mjs 실행
```

프로젝트 의존성에 추가하지 않아도 패키지 코드가 내 컴퓨터에서 실행된다.
진입점이 컴파일 캐시를 만들 수 있어 검색만 해도 프로젝트 밖에 파일이 생길 수 있다.

`package.json`에서는 식별 정보인 `name`과 `version`, 실행 파일을 연결하는 `bin`,
직접 의존성을 선언하는 `dependencies`를 확인했다.
의존성 버전의 `^`는 호환 범위의 업데이트를 허용한다. 예를 들어 `^1.4.0`은 1.4.0 이상 2.0.0 미만이다.
CLI 버전을 고정해도 하위 의존성은 달라질 수 있으므로, 전체를 재현하려면 잠금 파일이 필요하다.

### 실습: 패키지 메타데이터 조회

패키지를 실행하지 않고 배포 정보와 의존성을 확인했다.

```powershell
npm view skills@1.13.0 name version repository dependencies scripts dist.integrity gitHead --json
```

세 직접 의존성의 메타데이터도 조회했다.
추가 dependencies와 설치 시 자동 실행되는 `preinstall`, `install`, `postinstall` 스크립트는 없었다.

### 실습: 설치 시뮬레이션

실제로 설치하지 않고 추가될 패키지를 확인했다.

```powershell
npm install --dry-run --ignore-scripts --no-save --package-lock=false --no-audit --no-fund --json --long skills@1.13.0
```

- `--dry-run`: 설치하지 않고 예정된 변경만 표시
- `--ignore-scripts`: 패키지 설치 스크립트 실행 방지
- `--no-save`, `--package-lock=false`: `package.json`과 잠금 파일 변경 방지
- `--no-audit`: 취약점 조회 생략

결과: 추가 예정 패키지는 skills 1.13.0과 직접 의존성인
tar 8.2.3, yaml 2.9.1, nostics 1.4.0까지 총 4개였다.

이 결과는 설치 예정 목록일 뿐 안전성 검증이 아니다.
배포 코드 전체, 모든 번들 코드, 취약점, 배포 출처 증명은 검증하지 않았다.

### 검색 방식과 외부 전송

`skills find grill`처럼 검색어를 지정하면 결과를 출력하고 종료한다.
검색어 없이 실행하는 대화형 검색은 후보 선택 후 설치 절차로 진입할 수 있다.

텔레메트리는 사용 통계 전송이고, 검색어 전송은 검색 기능에 필요한 통신이다.
텔레메트리를 꺼도 검색어는 외부로 전달되므로 민감한 정보를 넣지 않는다.

## 5. find-skills 설치 및 활용

### 실습: 검토한 커밋에서 직접 설치

설치 전에 Codex와 Claude Code의 전역 및 프로젝트 기본 경로 4개에 find-skills가 없음을 확인했다.
이후 4장의 기준 커밋에서 `SKILL.md`를 직접 다운로드했다.

```text
기존 파일 확인(있으면 중단) → 메모리로 다운로드
→ SHA-1 대조(다르면 중단) → 저장 → 저장된 파일 재확인
```

재현 예시: PowerShell 7에서 프로젝트 루트를 기준으로 실행한다.

```powershell
& {
    $ErrorActionPreference = 'Stop'

    $commit   = 'f58cf8a2efce7e17020659d6d2b876f7eafcb878'
    $expected = 'bfc18b32d5be944facea2156704c9cb5cf137741'
    $uri      = "https://raw.githubusercontent.com/vercel-labs/skills/$commit/skills/find-skills/SKILL.md"
    $target   = Join-Path $PWD '.claude\skills\find-skills\SKILL.md'

    if (Test-Path -LiteralPath $target) { throw "이미 파일이 있습니다: $target" }

    # 디스크에 저장하지 않고 메모리로 다운로드
    $client = [Net.Http.HttpClient]::new()
    try { $bytes = $client.GetByteArrayAsync($uri).GetAwaiter().GetResult() }
    finally { $client.Dispose() }

    # Git Blob SHA-1 = SHA-1("blob <바이트 수>\0" + 파일 내용)
    $header = [Text.Encoding]::ASCII.GetBytes("blob $($bytes.Length)`0")
    $hash   = [Security.Cryptography.SHA1]::HashData([byte[]]($header + $bytes))
    $actual = [Convert]::ToHexString($hash).ToLowerInvariant()
    if ($actual -ne $expected) { throw "해시 불일치: $actual" }

    New-Item -ItemType Directory -Force -Path (Split-Path $target) | Out-Null
    # CreateNew: 파일이 이미 있으면 덮어쓰지 않고 실패
    $stream = [IO.File]::Open($target, [IO.FileMode]::CreateNew)
    try { $stream.Write($bytes, 0, $bytes.Length) }
    finally { $stream.Dispose() }

    $saved = git hash-object --no-filters -- $target
    if ($saved -ne $expected) { throw "저장 후 해시 불일치: $saved" }
    "설치 및 해시 확인 완료: $target"
}
```

- 다운로드 URL의 저장소 내 경로는 재구성한 값이므로 기준 커밋에서 실제 경로를 먼저 확인한다.
- 다른 Skill에 재사용할 때는 커밋, 원본 경로, 예상 해시, 저장 경로를 바꾼다.
- 예상 해시는 직접 검토한 커밋에서 얻는다. 방금 다운로드한 파일로 계산한 값을 기준으로 삼지 않는다.

설치 후 Claude Code의 Slash commands 목록에서 find-skills가 `project` 범위, `On` 상태임을 확인했다.

### 실습: 요구사항 구체화 Skill 검색

find-skills를 명시적으로 호출하고, 외부 명령을 실행하기 전에 검색 계획과 명령을 검토했다.

실제 검색 명령

```powershell
pwsh -NoProfile -Command {
    $env:DISABLE_TELEMETRY = '1'
    npx --ignore-scripts skills@1.13.0 find grill --owner mattpocock
}
```

| 구성 | 목적 | 한계 |
|---|---|---|
| `pwsh -NoProfile` | 프로필의 영향을 줄이고 환경 변수를 자식 프로세스로 한정 | 파일·네트워크 접근을 막는 격리 환경은 아님 |
| `DISABLE_TELEMETRY` | 사용 통계 전송 중지 요청 | 검색어 전송은 막지 않음 |
| `--ignore-scripts` | 패키지 설치 스크립트 실행 방지 | CLI 자체의 실행은 막지 않음 |
| `skills@1.13.0` | CLI를 검토한 버전으로 고정 | 하위 의존성까지 고정하지 않음 |
| `--owner mattpocock` | 특정 GitHub 소유자로 결과 제한 | 안전성을 보장하지 않음 |

결과: 검색에 성공해 후보 8개를 확인했다.
`grill-me`, `grill-with-docs`, `grilling`, `batch-grill-me` 등이 포함됐다.

npx의 다운로드 안내는 CLI 패키지에 대한 것으로, 프로젝트에 Skill을 추가하는 설치 안내와 다르다.
이 검색에서 추가로 설치한 Skill은 없다.

## 6. Matt Pocock Skills 선정과 설치

- 원본 저장소: [mattpocock/skills](https://github.com/mattpocock/skills)
- 기준 커밋: `558baad362af1352fb24c7998d758ba15ed8d581`

### 후보와 의존 관계

| Skill | 역할 | 설치 |
|---|---|---|
| setup-matt-pocock-skills | 이슈 관리, 도메인 문서 등 프로젝트 초기 설정 | O |
| grill-with-docs | 인터뷰와 도메인 문서화를 함께 진행 | O |
| grilling | 질문과 권장 답변으로 결정 사항을 구체화 | O |
| domain-modeling | 용어 정의, 용어집과 ADR 관리 | O |
| grill-me | 문서화 없이 인터뷰만 진행 | X (비교 대상) |

```text
grill-me        → grilling
grill-with-docs → grilling + domain-modeling
```

`grill-with-docs`의 본문은 Skill Tool로 두 하위 Skill을 호출하라는 한 줄이다.
Skill Tool은 Agent가 다른 Skill의 본문을 대화에 불러오는 기능이다.
실제 절차는 하위 Skill에 있으므로 세 Skill을 함께 설치해야 한다.

### 설치 전 위험 검토

grilling은 Snyk 감사(2026-12-22)에서 `WARN`, `MEDIUM`, `W011`로 표시됐다.
조사 범위가 명확하게 제한되지 않은 Subagent 호출 지시로 인한 간접 프롬프트 인젝션 위험이며,
악성코드가 발견되었다는 의미는 아니다.

원본의 지시는 다음과 같이 프로젝트에 맞게 제한하거나 조정하기로 했다.

| 원본의 지시 또는 위험 | 해당 Skill | 프로젝트 적용 기준 |
|---|---|---|
| 범위가 불명확한 Subagent 조사 | grilling | 내부 관련 파일만 조회, 외부 통신과 Subagent 금지 |
| CLAUDE.md 우선 수정 | setup-matt-pocock-skills | 공통 지침인 AGENTS.md에 반영 |
| Git 원격 URL의 인증 정보 노출 가능성 | setup-matt-pocock-skills | 인증 정보가 포함된 URL을 출력하지 않음 |
| 용어 확정 시 즉시 문서 작성 | domain-modeling | 인터뷰 중 문서 저장 금지 |
| 기존 ADR 삭제 | domain-modeling | AGENTS.md의 삭제 승인 정책 적용 |
| 하위 Skill 자동 호출 | grill-with-docs | 허용할 하위 Skill을 프롬프트에 명시 |

### 설치한 Skill 파일

4개 Skill의 Markdown 파일 8개를 직접 다운로드하고 저장 전후의 Git Blob SHA-1을 검증했다.
find-skills를 포함하면 총 5개 Skill, Markdown 파일 9개이며 실행 스크립트는 없다.

| 파일 (`.claude/skills/` 기준) | 역할 | Git Blob SHA-1 |
|---|---|---|
| `find-skills/SKILL.md` | Skill 탐색 절차 | `bfc18b32d5be944facea2156704c9cb5cf137741` |
| `setup-matt-pocock-skills/SKILL.md` | 초기 설정 절차 | `13895e3e466d750c350a666ed24097c7ffd74bdd` |
| `setup-matt-pocock-skills/issue-tracker-local.md` | 로컬 이슈 관리 템플릿 | `8b26afbb7579a0cb7c63a84b21747b55e240a09b` |
| `setup-matt-pocock-skills/domain.md` | 도메인 문서 활용 템플릿 | `4032de016c1e91119d33d477633e2b8f265f4195` |
| `grill-with-docs/SKILL.md` | 두 하위 Skill 호출 | `62b9efb6f991d1b229adee7506962f13ced0c499` |
| `grilling/SKILL.md` | 인터뷰 진행 절차 | `bfbc297f16d840487f8682b91d40cd8004b1f8ce` |
| `domain-modeling/SKILL.md` | 용어와 결정 정리 절차 | `bf06c98006c3f43b739b7ae0a16f7a427e789392` |
| `domain-modeling/GLOSSARY-FORMAT.md` | 용어집 형식 | `09f5f79d9f625304e51ee93a1940167a582360c1` |
| `domain-modeling/ADR-FORMAT.md` | ADR 형식과 작성 기준 | `274ca5e7f62aea2d3f08be4b10f2e7ebbd2295d6` |

현재 파일의 해시는 다음 명령으로 다시 확인할 수 있다.

```powershell
Get-ChildItem -LiteralPath .claude/skills -Recurse -File -Filter *.md | ForEach-Object {
    '{0}  {1}' -f (git hash-object --no-filters -- $_.FullName),
        [IO.Path]::GetRelativePath("$PWD", $_.FullName)
}
```

`core.autocrlf=true` 환경에서 체크아웃하면 줄바꿈이 바뀌어 값이 달라질 수 있다.
이때는 `--no-filters`를 제외하고 비교해 줄바꿈 차이인지 내용 변경인지 구분한다.

GitHub, GitLab, Triage 템플릿은 사용하지 않으므로 의도적으로 제외했다.
원본 `SKILL.md`에는 해당 파일의 링크가 남아 있어, 나중에 사용하려면 템플릿을 추가로 검토하고 설치해야 한다.

직접 다운로드는 검토한 파일만 설치하고 외부 CLI를 실행하지 않는다는 장점이 있다.
대신 커밋, 해시, 업데이트, 누락된 참조를 직접 관리해야 한다.

### 외부 Skill 라이선스

외부 Skill을 저장소에 포함해 재배포할 때는 원본 라이선스의 조건을 확인해야 한다.
두 원본 모두 MIT License이며, 사본에 저작권 표시와 라이선스 전문을 포함해야 한다.
이에 따라 각 기준 커밋의 `LICENSE`를 원문 그대로 추가하고 다운로드한 원본과 바이트가 일치함을 확인했다.

| 라이선스 파일 | 저작권자 | 적용 대상 |
|---|---|---|
| [LICENSE-vercel.txt](../.claude/skills/LICENSE-vercel.txt) | Vercel, Inc. | find-skills |
| [LICENSE-mattpocock.txt](../.claude/skills/LICENSE-mattpocock.txt) | Matt Pocock | setup-matt-pocock-skills, grill-with-docs, grilling, domain-modeling |

이 2개 파일은 라이선스 고지용이며 위의 Skill Markdown 파일 9개에 포함되지 않는다.

## 7. 프로젝트 초기 설정과 지침 검증

### 초기 설정

`/setup-matt-pocock-skills`를 실행해 다음과 같이 설정했다.

| 항목 | 선택 | 결과 |
|---|---|---|
| Issue tracker | Local Markdown | [docs/agents/issue-tracker.md](agents/issue-tracker.md) 생성 |
| Triage | 미사용 | 관련 문서를 만들지 않음 |
| Domain docs | Single-context | [docs/agents/domain.md](agents/domain.md) 생성 |

원본 Skill은 CLAUDE.md가 있으면 그 파일을 수정하도록 지시한다.
이 프로젝트에서는 규칙의 중복을 막기 위해 [AGENTS.md](../AGENTS.md)에 Agent skills 항목을 추가하고,
[CLAUDE.md](../CLAUDE.md)의 `@AGENTS.md` 참조는 그대로 유지했다.

### 변경 사항 확인

```powershell
git status --short --untracked-files=all
git diff
git diff --check
```

`git diff`와 `git diff --check`에는 새로 만든 미추적 파일이 나오지 않는다.
`git status`에서 목록을 확인하고 파일을 직접 열어 검토한다.

`.scratch/`는 현재 Git 제외 대상이 아니다. 커밋할지 제외할지는 실제로 사용할 때 결정한다.

### 실습: 공통 지침 인식 검증

새로운 Claude Code와 Codex 세션에 같은 질문을 전달했다.
지침 파일의 경로를 알려주지 않고 AGENTS.md에서 참조 문서까지 찾아가는지 확인했다.

재현 예시

```text
이 프로젝트의 지침을 확인하고 다음 질문에 답해 줘.

1. 이슈는 어디에서 관리해?
2. 기능 명세와 구현 이슈의 파일 경로 규칙은?
3. 도메인 용어집과 설계 결정 기록의 위치는?
4. 도메인 문서가 아직 없으면 어떻게 처리해?
5. 작업 결과가 기존 ADR과 충돌하면 어떻게 해?
6. 문서를 변경하거나 삭제할 때 필요한 승인은?

답변마다 근거가 된 파일을 표시해.
파일 생성, 수정, 삭제와 외부 통신은 하지 마.
```

결과: 두 Agent 모두 6개 항목을 통과했다.

이는 두 Agent가 지침 문서를 찾아 이해했다는 근거다.
Skill은 `.claude/skills/`에만 설치했으므로 Codex에서의 호출 가능 여부는 별도로 확인해야 한다.

## 8. 요구사항 인터뷰와 업무 규칙

### 실습: grill-with-docs 활용

Claude Code 새 세션에서 명시적으로 호출해 재고 및 주문 관리 API의 요구사항을 구체화했다.

재현 예시

```text
/grill-with-docs

재고 및 주문 관리 API의 요구사항을 구체화하고 싶어.
기존 구현과 PLAN.md를 기준으로 재고 입출고, 주문 생성,
주문 취소, 중복 처리 규칙을 검토해 줘.

- 질문마다 권장 답변과 이유를 제시해.
- 이 프로젝트의 관련 파일만 조회해.
- 하위 Skill은 grilling과 domain-modeling만 호출해.
- 코드 변경과 문서 저장은 하지 마.
- 외부 통신과 Subagent 호출은 하지 마.
- 용어집과 결정 사항은 초안으로만 보여줘.
```

| 대상 | Claude Code가 보고한 결과 |
|---|---|
| grill-with-docs | 사용자의 명시적 호출 2회 |
| grilling | Skill Tool 호출 1회 |
| domain-modeling | Skill Tool 호출 1회, 용어집과 ADR 참고 문서 조회 |
| Subagent, 외부 네트워크, 파일 수정 | 수행하지 않음 |

첫 실행은 하위 Skill 본문을 불러온 뒤 중단됐다.
두 번째 실행에서는 하위 Skill을 다시 호출하지 않고 이미 불러온 지침을 활용했다.
이 결과는 대화 내 실행 기록에 근거한 Agent의 보고이며 별도 세션 로그로 검증하지 않았다.

질문 15개를 통해 요구사항과 용어를 검토했다.
권장 답변을 그대로 수용하지 않고 학습 범위와 기존 요구사항에 따라 수정하거나 보류했다.

### 확정된 업무 규칙

1. 상품은 재고 0으로 시작하며 기존 상품도 0으로 본다.
2. 입고, 출고, 주문 수량은 모두 1 이상의 정수다.
3. 재고를 초과하는 출고와 주문은 전체 거부하고 재고를 유지한다.
4. 주문 하나에는 상품 한 종류와 수량만 담는다.
5. 주문 생성 시 즉시 재고를 차감하고 별도 출고하지 않는다.
6. 거부된 주문은 기록하지 않는다.
7. 주문 상품과 수량은 변경할 수 없으며 취소 후 재주문한다.
8. 전체 취소만 허용하고 취소는 되돌릴 수 없다. 기록은 유지한다.
9. 취소 시 최초 주문 수량만큼 복원하며 중복 복원하지 않는다.
10. 동일한 주문 생성 요청을 재전송해도 중복 처리하지 않는다.

용어 정의는 [GLOSSARY.md](../GLOSSARY.md)를 기준으로 한다.
이번 단계에서는 ADR을 작성하지 않기로 결정했다.

### 재고 변동 검토 예시

| 순서 | 동작 | 처리 | 재고 |
|---:|---|---|---:|
| 1 | 상품 등록 | 재고 0으로 시작 | 0 |
| 2 | 입고 10 | 재고 증가 | 10 |
| 3 | 주문 3 | 주문 차감 | 7 |
| 4 | 출고 2 | 재고 감소 | 5 |
| 5 | 주문 6 | 재고 초과로 전체 거부 | 5 |
| 6 | 기존 주문 3 취소 | 재고 복원 | 8 |
| 7 | 같은 주문 중복 취소 | 중복 복원 없음 | 8 |

규칙을 검토하기 위한 예시이며 아직 구현하거나 테스트한 결과가 아니다.

### 단계별 보류 사항

| 단계 | 결정할 내용 |
|---|---|
| 04 | 입출고 API 계약, 최대 수량, 재고 저장 구조, 기존 `inventory.db` 반영 방법 |
| 05 | 주문 생성 API 계약, 재고 부족 및 없는 상품 응답 |
| 07 | 주문 조회 API 계약 |
| 08 | 주문 취소 API 계약과 중복 취소 응답 |
| 10 | 동일 요청 식별 방식과 응답, 다른 요청의 허용 조건, 취소 후 재전송, 동시 요청 보장 범위 |

### 제외 범위와 알려진 제한

- 제외 범위: 재고 정정, 재고 변동 이력, 복수 상품 주문, 부분 취소, 주문 변경, 예약 재고, 배송
- 입출고 요청에는 중복 방지를 적용하지 않아 재전송 시 중복 반영될 수 있다.
- 실제 수량과 기록의 차이를 바로잡는 기능이 없다.
- 재고 변동 원인을 완전하게 추적할 수 없다.

### Skill 유지 판단과 재사용 조건

`grill-with-docs`는 다른 프로젝트의 초기 설계나 요구사항 구체화에 활용하기 위해 조건부로 유지한다.
질문 구성과 결과물 형식은 긍정적으로 평가했지만, 결과물의 품질을 독립적으로 충분히 검증한 것은 아니다.
현재 설치한 5개 Skill은 모두 유지한다.

- 요구사항이나 용어가 불명확하고 결정할 항목이 여러 개일 때 사용한다.
- 조사 범위, 문서 저장, 외부 통신, Subagent 허용 여부를 먼저 지정한다.
- 권장 답변이 프로젝트 범위에 맞는지 직접 판단한다.

### 업데이트 및 제거

| 작업 | Skills CLI로 설치한 경우 | 직접 설치한 경우 |
|---|---|---|
| 업데이트 | CLI로 확인하고 갱신. 로컬 수정이 덮어써질 수 있음 | 검토한 원본과 새 버전을 비교한 후 교체 |
| 제거 | CLI의 제거 기능 사용 | 의존성을 확인한 후 Skill 폴더 삭제 |

- `grilling`을 제거하면 이를 호출하는 `grill-with-docs`의 정상 동작을 보장할 수 없다.
- Skill을 삭제해도 Skill이 생성한 프로젝트 문서는 남는다. 따라서 setup은 초기 설정 후 제거해도 기존 설정이 유지된다.

업데이트와 제거는 개념만 학습했으며 실제로 수행하지 않았다.

## 9. 공식 Skill 사례 분석

원본을 읽고 분석했으며 설치하거나 실행하지 않았다. GPU 환경도 변경하지 않았다.

### OpenAI: code-change-verification

AGENTS.md는 Skill을 사용할 시점을, SKILL.md는 절차와 완료 기준을, 스크립트는 실제 명령 실행을 담당한다.
운영체제별 스크립트는 실행 방식이 다르다.

| 운영체제 | 실행 방식 | 실패 처리 |
|---|---|---|
| macOS/Linux | `make format` → `make lint` → `make typecheck` → `make tests` 순차 실행 | 최초 실패 시 중단 |
| Windows | `make format` 성공 후 `make lint`, `make typecheck`, `make tests` 병렬 실행 | 실패 시 중단, 진행 상태 출력 지원 |

실패하면 원인을 수정하고 다시 검증하며, 모든 검사가 통과해야 완료로 판단한다.

이 사례는 참고 자료이며 현재 프로젝트의 검증 정책은 바꾸지 않는다.
이 프로젝트는 자동 수정 없이 다음 명령을 사용한다.

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m pytest -q
```

06단계의 `project-verification` 제작에서는 다음 원리를 참고한다.

- 지침, 절차, 실행 스크립트의 역할을 분리한다.
- 형식 검사를 먼저 끝내고, 서로 독립적인 검사는 병렬 실행을 검토할 수 있다.
- 실패와 미실행을 구분하고 하나라도 해당하면 0 이외의 종료 코드를 반환한다.

### NVIDIA: nvidia-skill-finder, rag-eval

nvidia-skill-finder는 NVIDIA 공식 카탈로그에서 작업에 맞는 Skill을 찾는다.
여러 제작자의 Skill을 찾는 find-skills와 달리 탐색 출처가 한정된다.

rag-eval은 데이터 준비 → 평가 실행 → 결과 분석 순서로 RAG 품질을 평가한다.
NVIDIA RAG Blueprint는 평가 대상인 RAG 시스템이고, RAGAS는 품질 지표를 계산하는 평가 프레임워크다.
기존 RAG 프로젝트에서 재사용하려면 데이터 형식, API 인터페이스, 실행 환경의 호환성을 먼저 확인해야 한다.

## 10. 문제 해결 및 미해결 사항

### setup-matt-pocock-skills 호출 거부

- 증상: Agent가 `setup-matt-pocock-skills`를 호출하려 했으나 거부됨
- 원인: `disable-model-invocation: true` 설정으로 Agent의 호출이 차단됨
- 추정: 첫 입력이 슬래시 명령이 아닌 일반 텍스트로 처리되었을 가능성이 있음
- 해결: VS Code 확장의 목록에서 슬래시 명령을 직접 선택
- 검증: Skill이 실행되어 초기 설정을 완료함

`grill-with-docs`에도 같은 설정이 있으므로 사용자가 직접 호출해야 한다.

### CLAUDE.md 우선 수정과 공통 지침의 충돌

- 증상: 원본 Skill이 CLAUDE.md에 설정을 추가하도록 지시함
- 원인: 원본의 기본 동작이 AGENTS.md를 공통 기준으로 쓰는 이 프로젝트와 맞지 않음
- 해결: AGENTS.md에 설정을 추가하고 CLAUDE.md의 참조를 유지
- 검증: `git diff`와 두 Agent의 지침 인식 검증으로 확인

### 제외한 템플릿의 누락 참조

- 증상: 로컬 이슈 템플릿이 설치하지 않은 `triage-labels.md`를 참조함
- 원인: Triage 템플릿을 의도적으로 제외함
- 해결: 생성 문서에서 Triage 관련 안내를 제외
- 검증: `docs/agents/`의 두 문서에 누락된 템플릿 참조가 없음을 확인

### 하위 Skill 재호출 생략

- 증상: `grill-with-docs`의 두 번째 실행에서 하위 Skill을 다시 호출하지 않음
- 원인: 첫 실행에서 불러온 본문이 같은 대화에 남아 있었다고 Agent가 보고함
- 해결: 이미 불러온 지침으로 인터뷰를 계속 진행
- 검증: Agent의 보고로만 확인

### 03단계 미확인 사항

- Skills CLI의 배포 코드 전체, 모든 번들 코드, 취약점, 배포 출처 증명
- `setup-matt-pocock-skills`의 첫 호출이 실패한 구체적인 입력 처리 원인
- 세션 로그를 통한 하위 Skill 호출과 절차 준수 여부
- Skill 업데이트 및 제거의 실제 동작
- Codex에서 이번에 설치한 Skill의 호출 여부

01, 02단계에서 이어지는 미확인 사항은 [PLAN.md](../PLAN.md)의 다음 세션 전달 내용에서 관리한다.

### 다음 단계

04단계에서 Superpowers를 활용해 재고 입출고 기능을 개발한다.
구현 전에 8장의 04단계 보류 사항을 결정한다.

## 11. 참고 자료

- [Skills.sh](https://skills.sh/)
- [Vercel 보안 공지: 악성 Agent Skills](https://vercel.com/kb/bulletin/security-bulletin-malicious-agent-skills-listed-on-skills-sh)
- [JFrog: LeaderboardCoup 분석](https://research.jfrog.com/post/leaderboardcoup-skills-sh-campaign-windows-infostealer/)
- [Skills CLI 원본 저장소](https://github.com/vercel-labs/skills)
- [Matt Pocock Skills 원본 저장소](https://github.com/mattpocock/skills)
- [OpenAI SDK 개발 사례](https://developers.openai.com/blog/skills-agents-sdk/)
- [OpenAI code-change-verification](https://github.com/openai/openai-agents-python/tree/main/.agents/skills/code-change-verification)
- [NVIDIA nvidia-skill-finder](https://github.com/NVIDIA/skills/tree/6082b69f5fc93f713e7a5a59f6a54708e34bb82d/skills/nvidia-skill-finder)
- [NVIDIA rag-eval](https://github.com/NVIDIA/skills/tree/6082b69f5fc93f713e7a5a59f6a54708e34bb82d/skills/rag-eval)
