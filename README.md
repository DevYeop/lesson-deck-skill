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

독립 검수에서는 새로 복제한 저장소에서 예제 검사 11개를 통과했습니다. 별도 빈 프로젝트에 스킬을 설치하고 새 Codex 터미널에서 `$lesson-deck`의 `[Skill]` 항목을 선택해 호출을 확인했습니다. 그 프로젝트에서 작성한 「CSV에서 빠진 이메일 찾기」는 공개본과 강사용 본 각 6장을 1280×720과 390×844에서 화면 넘침 없이 표시했습니다. `python find_missing.py roster.csv`는 이메일이 비어 있는 행 2개를 출력했고, 하나를 채운 입력에서는 1개를 출력했습니다. 로컬 서버를 끈 뒤 공개 HTML 파일 하나를 열어 도식과 장 이동도 확인했습니다.

## 새 주제 작성

1. 예제 폴더를 새 이름으로 복사합니다. 대상, 끝나고 할 수 있어야 하는 일, 수업에서 쓸 수 있는 실행 환경을 먼저 정합니다.
2. 새 `lesson.json`의 ID와 장 순서를 정합니다. 설명할 관계는 도식으로 그리고, 비교는 카드나 표로 씁니다. 실습 장에는 실행할 파일의 핵심 행과 명령을 둡니다.
3. 공개 배포 권한을 확인한 자산과 실습 파일을 JSON 옆에 둡니다. 코드 발췌에 `revision`을 주면 체크아웃의 편집과 관계없이 지정한 Git 커밋에서 읽습니다. 출처 URL이 있다면 그 파일과 행 범위를 함께 확인합니다.
4. 강사 발화나 진행 메모를 `notes.private.json`에 작성합니다. 강사용 빌드가 필요할 때만 `--notes`와 별도 `--instructor-dir`를 지정합니다. 장표 산출물은 검수한 `dist/public/`만 공유합니다.
5. 교육생이 소스 저장소에 접근할 수 없다면 재배포가 가능한 실습 코드와 필수 입력을 교육생이 접근할 수 있는 별도 위치에 두고, 실습 장표에 다운로드 링크를 넣습니다. 교육생과 같은 접근 권한으로 공개 장표의 링크를 열고, 빈 폴더에 파일을 내려받아 안내된 명령의 실행 결과를 확인합니다.
6. 모든 장을 1280×720과 작은 화면에서 엽니다. 바꿀 내용은 JSON이나 도식 원본에 반영한 뒤 다시 빌드합니다. [입력 형식과 블록 목록](skills/lesson-deck/references/input.md)

## 구현 근거와 출처

기존 교안의 공통 지침, 최신 인계, 생성 소스와 커밋된 HTML을 대조했습니다. 아래 표에서 기존 수업에 사용된 파일과 이 저장소의 빌드에 들어가는 자료를 확인할 수 있습니다.

| 확인한 파일·자료 | 기존 제작과 이 저장소에서의 쓰임 |
| --- | --- |
| `slide-guidelines.md` | 기존 교안의 작성·화면 검수 지침입니다. 장당 한 가지 메시지, 짧은 코드, 출처와 대체 텍스트, 1280×720 확인 기준을 이 스킬의 작성·검수 절차에 반영했습니다. |
| `tools/week1_wednesday_engine.py` | 월·화요일 교안을 만들 때 두 생성기가 불러온 공통 템플릿입니다. 탐색기, 탭, 단일 Preview, 상태바, 키보드 이동과 위치 복원 동작을 확인하고 이 저장소에서 새로 구현했습니다. [HTML 틀](skills/lesson-deck/assets/deck.html), [반응형 스타일](skills/lesson-deck/assets/deck.css), [발표 조작](skills/lesson-deck/assets/deck.js) |
| `tools/make-week2-monday.py`, `tools/make-week2-tuesday.py` | 기존 회차의 HTML을 직접 만든 생성기입니다. 월요일의 정적 도식·줄 범위 발췌와 화요일의 순위 표·코드 기준점·출처 표기를 빌더의 블록 설계에 참고했습니다. 새 빌더는 확정된 행 범위를 읽고, 공개본과 강사용 본을 각각 렌더링합니다. [Python 빌더](skills/lesson-deck/scripts/build.py) |
| `tools/assets/week2-monday/` | 기존 월요일 생성기는 이 폴더의 SVG와 PNG를 장표에 내장했습니다. 이식할 때 Mermaid `.mmd` 원본과 정적 SVG를 함께 관리하는 방식을 확인했습니다. |
| 기존 공식 PDF와 공개 참고 자료 | 화요일 실습에는 기후에너지환경부훈령 별표 1 PDF가 검색 입력으로 쓰였습니다. 월요일 교안은 Microsoft의 문서 분할 안내를 출처로 달았습니다. 이식 검수에서는 기존 교안에서 실습 입력과 출처 링크를 어떻게 다뤘는지 확인했습니다. [국가법령정보센터 · 훈령과 별표](https://www.law.go.kr/LSW/admRulInfoR.do?admRulSeq=2100000272746), [Microsoft Learn · 문서 분할](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents) |
| 새 예제의 빌드·실습 입력 | 빌더는 `lesson.json`에 지정된 행만 `search.py`에서 발췌하고 새로 그린 `search-flow.svg`를 HTML에 내장합니다. 실습은 `search.py` 안의 음료 목록을 검색합니다. `notes.example.json`은 강사용 본에만 쓰고, 검수기는 두 빌드에서 공개본이 바이트 단위로 같은지 확인합니다. [예제 폴더](examples/text-search) |
| 새 예제의 공식 문서 | Python 공식 문서에서 `str.casefold()`의 동작을 확인하고 해당 장표에 출처 링크를 달았습니다. [Python · str.casefold](https://docs.python.org/3/library/stdtypes.html#str.casefold) |

공유 예제의 문구, 코드, 도식은 이 저장소를 위해 작성했고 도식에는 시스템 글꼴을 사용했습니다.

| 제작 도구·스킬 | 역할과 대체 방법 |
| --- | --- |
| `skill-creator` | 스킬의 진입점과 자료 구성 검증에 사용했습니다. 교안 빌드에는 필요하지 않습니다. |
| `humanize-korean` | 기존 지침의 한국어 윤문 기준입니다. 사용할 수 없다면 교육생 호칭, 짧은 문장, 기술명·수치·명령 보존을 직접 확인합니다. |
| `artifact-diagramming`, `dataviz` | 기존 지침에 기록된 도식과 차트 기준입니다. 관계 라벨, 직접 라벨, 색 이외의 구별 수단과 대체 텍스트는 수동으로 검수할 수 있습니다. |
| `frontend-slides`, `brainstorming` | 기존 제작 기록에서 산출물로 추정한 도구입니다. HTML 틀과 스킬의 장표 구성 절차만으로 예제를 만들 수 있습니다. |
| Mermaid CLI, 브라우저 | 기존 도식 제작·화면 검수 도구입니다. SVG를 직접 그려도 되며, Mermaid를 쓸 때는 `.mmd` 원본과 정적 SVG를 함께 둡니다. Orca 또는 일반 브라우저의 개발자 도구에서 화면을 검수할 수 있습니다. [Mermaid · 흐름도](https://mermaid.js.org/syntax/flowchart.html), [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) |

이 스킬은 Codex 프로젝트에서 설치하는 일반 스킬입니다. 출력은 저장소에서 생성하는 HTML 템플릿이며 개인 Template Gallery에서 고르는 템플릿 형식을 전제로 하지 않습니다.
