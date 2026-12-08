# Lesson Deck

수업 개요, 도식, 실행 가능한 실습을 IDE형 HTML 교안으로 만드는 Codex 스킬입니다. 목차, 파일 탭, Preview, 상태바가 있는 장표를 HTML 파일 하나로 생성합니다. 강사용 노트가 필요하면 같은 장표의 강사용 본을 별도로 만듭니다.

## 복제와 설치

Git, Python 3.9 이상, 최신 브라우저가 필요합니다. 빌더는 Python 표준 라이브러리로 실행합니다. 아래는 PowerShell 예시입니다.

```powershell
git clone https://github.com/DevYeop/lesson-deck-skill.git
cd lesson-deck-skill
New-Item -ItemType Directory -Force .agents/skills/lesson-deck | Out-Null
Copy-Item -Recurse -Force skills/lesson-deck/* .agents/skills/lesson-deck/
```

복제한 폴더에서 Codex를 열고 `$lesson-deck`을 입력합니다. 예를 들어 “`$lesson-deck`으로 `examples/text-search/lesson.json`의 공개본과 강사용 본을 빌드하고, 1280×720에서 도식과 코드 장표를 확인해줘”라고 요청할 수 있습니다. 이미 열려 있던 세션에서 스킬이 표시되지 않으면 Codex를 다시 엽니다. [OpenAI · Codex 스킬 검색 위치](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

다른 프로젝트에서도 `skills/lesson-deck` 폴더 전체를 해당 프로젝트의 `.agents/skills/`로 복사하면 됩니다. 프로젝트에 포함할 때는 사용 중인 스킬 버전이 함께 기록되도록 전체 폴더를 커밋할 수 있습니다. 아래 예제처럼 Python 명령으로 직접 실행할 수도 있습니다.

## 예제 빌드와 확인

```powershell
python skills/lesson-deck/scripts/build.py examples/text-search/lesson.json --public-dir dist/public --notes examples/text-search/notes.example.json --instructor-dir dist/instructor
python examples/text-search/search.py coffee
python examples/text-search/search.py water
python checks/verify_example.py
```

`coffee`는 `Iced Coffee` 한 줄을 출력합니다. `water`는 출력이 비어 있습니다. 빌드한 `dist/public/index.html`과 `dist/instructor/index.html`을 브라우저에서 엽니다. 외부 참조 링크를 열려면 인터넷 연결이 필요합니다.

| 조작 | 동작 |
| --- | --- |
| 방향키, Space, Page Up/Down | 장 이동 |
| Home, End | 첫 장과 마지막 장 |
| 목차, `#2` 같은 주소 | 지정한 장으로 이동 |
| N 또는 발표자 노트 버튼 | 강사용 본에서 노트 표시 |
| E, Escape | 문단 현장 수정 시작과 저장 |
| L, C | 장표 위 그리기 켜기·끄기와 지우기 |

브라우저가 허용하는 경우 장 이동과 현장 수정 사항은 로컬에 저장됩니다. 노트와 수정한 문구는 다음 빌드를 위해 원본에 직접 반영합니다. [브라우저 검수 절차](skills/lesson-deck/references/review.md)

표준 검수 스크립트는 실습 입출력, 코드 행 일치, 도식 내장, 두 판의 장 수와 노트 분리를 검사합니다. Codex의 `skill-creator`를 사용할 수 있다면 해당 스킬에 포함된 `quick_validate.py`에 `skills/lesson-deck` 경로를 넘깁니다. 이 검증기에만 PyYAML이 필요합니다.

## 새 주제 작성

1. 예제 폴더를 새 이름으로 복사합니다. 대상, 끝나고 할 수 있어야 하는 일, 수업에서 쓸 수 있는 실행 환경을 먼저 정합니다.
2. 새 `lesson.json`의 ID와 장 순서를 정합니다. 설명할 관계는 도식으로 그리고, 비교는 카드나 표로 씁니다. 실습 장에는 실행할 파일의 핵심 행과 명령을 둡니다.
3. 공개 배포 권한을 확인한 자산과 실습 파일을 JSON 옆에 둡니다. 코드 발췌에 `revision`을 주면 체크아웃의 편집과 관계없이 지정한 Git 커밋에서 읽습니다. 출처 URL이 있다면 그 파일과 행 범위를 함께 확인합니다.
4. 강사 발화나 진행 메모를 `notes.private.json`에 작성합니다. 강사용 빌드가 필요할 때만 `--notes`와 별도 `--instructor-dir`를 지정합니다. 공개 파일은 검수한 `dist/public/`만 공유합니다.
5. 실습 명령으로 결과를 확인하고, 모든 장을 1280×720과 작은 화면에서 엽니다. 바꿀 내용은 JSON이나 도식 원본에 반영한 뒤 다시 빌드합니다. [입력 형식과 블록 목록](skills/lesson-deck/references/input.md)

## 구현 근거와 출처

기존 비공개 수업 제작 과정에서 공통 장표 지침, 최신 인계, 월·화요일 회차별 Python 생성기, 두 생성기가 함께 쓴 HTML 엔진, 커밋된 HTML의 동작을 확인했습니다. 오래된 제작 기록은 지침에 문서화된 기준과 산출물에서 추정한 도구를 구분합니다. 이 저장소의 빌더와 템플릿은 확인한 동작을 새로 구현했습니다.

| 제작 방식에서 확인한 점 | 이 저장소의 구현과 검수 |
| --- | --- |
| 공통 엔진의 탐색기, 상단 파일 탭, 단일 Preview, 하단 상태바 | [HTML 틀](skills/lesson-deck/assets/deck.html), [반응형 스타일](skills/lesson-deck/assets/deck.css), [발표 조작](skills/lesson-deck/assets/deck.js). 작은 화면에서 목차를 버튼으로 펼칠 수 있습니다. |
| 월요일의 정적 도식·짧은 코드 발췌와 화요일의 순위 표·출처 | [Python 빌더](skills/lesson-deck/scripts/build.py)의 이미지, 코드, 표, 출처 블록. 월요일의 줄 범위 방식은 그대로 표현할 수 있고, 화요일처럼 코드 기준점으로 찾을 때는 작성 단계에서 실제 범위를 확정합니다. |
| 기존 생성기는 강사용 출력에서 노트 속성을 제거해 공개본 생성 | 공개본은 처음부터 노트가 없는 입력으로 렌더링합니다. 강사용 본은 선택적으로 생성합니다. 예제 검수기가 공개본의 바이트 동일성을 확인합니다. |
| 1280×720 고정 화면, 키보드, 장 위치 복원, 발표 중 수정 | 장표 한 장이 1280×720에 들어오는지 직접 검수합니다. 작은 화면은 Preview 안에서 읽기와 스크롤을 지원합니다. 브라우저 수정은 리뷰용 텍스트 필드에 적용됩니다. |

기존 과목의 교안 문장, 배포 연결, 조직 정보, 데모 소스 및 제3자 로고·그림·캡처는 포함하지 않았습니다. [예제 SVG](examples/text-search/search-flow.svg)는 이 저장소의 실습을 위해 새로 그렸고 시스템 글꼴을 사용합니다. [예제 코드](examples/text-search/search.py)와 [장표 원본](examples/text-search/lesson.json)도 이 저장소용으로 작성했습니다. 예제가 근거로 삼은 동작은 공식 문서에서 확인할 수 있습니다. [Python · str.casefold](https://docs.python.org/3/library/stdtypes.html#str.casefold)

| 제작 도구·스킬 | 역할과 대체 방법 |
| --- | --- |
| `skill-creator` | 스킬의 진입점과 자료 구성 검증에 사용했습니다. 교안 빌드에는 필요하지 않습니다. |
| `humanize-korean` | 기존 지침의 한국어 윤문 기준입니다. 사용할 수 없다면 교육생 호칭, 짧은 문장, 기술명·수치·명령 보존을 직접 확인합니다. |
| `artifact-diagramming`, `dataviz` | 기존 지침에 기록된 도식과 차트 기준입니다. 관계 라벨, 직접 라벨, 색 이외의 구별 수단과 대체 텍스트는 수동으로 검수할 수 있습니다. |
| `frontend-slides`, `brainstorming` | 기존 제작 기록에서 산출물로 추정한 도구입니다. HTML 틀과 스킬의 장표 구성 절차만으로 예제를 만들 수 있습니다. |
| Mermaid CLI, 브라우저 | 기존 도식 제작·화면 검수 도구입니다. SVG를 직접 그려도 되며, Mermaid를 쓸 때는 `.mmd` 원본과 정적 SVG를 함께 둡니다. Orca 또는 일반 브라우저의 개발자 도구에서 화면을 검수할 수 있습니다. [Mermaid · 흐름도](https://mermaid.js.org/syntax/flowchart.html), [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) |

이 스킬은 Codex 프로젝트에서 설치하는 일반 스킬입니다. 출력은 저장소에서 생성하는 HTML 템플릿이며 개인 Template Gallery에서 고르는 템플릿 형식을 전제로 하지 않습니다.
