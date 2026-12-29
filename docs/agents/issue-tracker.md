# 이슈 관리: 로컬 Markdown

이 저장소의 이슈와 명세는 `.scratch/` 아래의 Markdown 파일로 관리한다.
전체 학습 계획과 진행 상황은 `PLAN.md`를 기준으로 한다.

## 규칙

- 기능마다 디렉터리 하나를 사용한다: `.scratch/<feature-slug>/`
- 명세는 `.scratch/<feature-slug>/spec.md`에 작성한다.
- 구현 이슈는 `.scratch/<feature-slug>/issues/<NN>-<slug>.md`에 하나씩 작성한다. 번호는 `01`부터 시작하며 여러 이슈를 한 파일에 합치지 않는다.
- 의견과 논의 기록은 파일 맨 아래 `## Comments` 항목에 추가한다.
- 파일 생성과 수정은 `AGENTS.md`의 승인 정책을 따른다.

## Skill이 이슈 등록을 요청할 때

`.scratch/<feature-slug>/` 아래에 새 파일을 만든다. 디렉터리가 없으면 함께 만든다.

## Skill이 이슈 조회를 요청할 때

사용자가 전달한 경로 또는 이슈 번호에 해당하는 파일을 읽는다.
