# 의정지원 자동화 시스템

서울시의회 주택공간위원회 활동을 위한 문서 자동 작성 도구다. 자료(HWP, HWPX, PDF, DOCX)를 올리고 명령을 부르면, Claude가 자료를 읽고 단계별로 질문한 뒤 초안을 쓴다.

## 기능

| 명령 | 언제 쓰나 | 결과물 | 상태 |
|------|-----------|--------|------|
| `/audit-issue-report` | 행정사무감사를 앞두고 기관별 쟁점과 질의안을 뽑을 때 | 쟁점보고서 + 질의서 초안 | 사용 가능 |
| `/ordinance-draft` | 새 제도를 도입하려고 현황·법적 근거를 따지고 조례안을 만들 때 | 법적 검토서 + 조례안 (의안 서식, 신·구조문대비표, 비용추계서) | 사용 가능 |
| `/project-plan` | 새 사업을 예산에 올리려고 구조·재정·성과지표를 갖출 때 | 사업계획서(안) (산출근거, 성과지표, 시범사업 설계) | 사용 가능 |
| `/floor-speech` | 본회의 5분 자유발언이나 시정질문 원고를 쓸 때 | 5분 자유발언 원고, 시정질문 일문일답 원고 | 사용 가능 |
| `/policy-research` | 정책지원관 지원시스템 자료함과 뉴스를 함께 찾아 답을 받을 때 | 출처를 단 답변(자료함·뉴스 구분, 엇갈리는 부분 표시) | 사용 가능 (Claude in Chrome 필요) |
| `정리해` (`/wrap-up`) | 그날 작업을 마칠 때 | 핸드오버, 스킬·레슨, 위키 문서 → PR ([사용법](../docs/wrap-up-command.md)) | 사용 가능 |

## 웹 페이지로 쓰기 (바탕화면 바로가기)

Claude Code 없이 브라우저에서 쓰는 화면이다: https://claude.ai/artifact/7VZmHCHttWHQAbGouRX7r9

1. [`web/의정지원시스템.url`](web/의정지원시스템.url)을 바탕화면에 두면 더블클릭으로 열린다. Chrome이라면 화면을 연 뒤 ⋮ → 저장 및 공유 → 바로가기 만들기 → '창으로 열기'를 고르면 프로그램처럼 따로 뜬다.
2. 자료를 올리고 → 문서 종류를 고르고 → '질문 받기' → 답하고 → '초안 쓰기'.
   비공개·대외비 표시가 있는 파일은 Claude에게 보내기 전에 내부 규정 확인 여부를 묻는다. '확인 안 함'을 고르면 그 파일은 보내지 않고, '파일 이름만'을 고르면 내용 없이 이름만 근거 목록에 남긴다. 고르기 전에는 '질문 받기'가 눌리지 않는다.
3. 검수 결과(자료에서 찾지 못한 숫자, 확인 필요 표시, 5분 발언 분량)를 보고 한글(.hwpx를 zip에 담아), 워드(.docx), 마크다운(.md)으로 내려받는다.

- claude.ai에 로그인해야 하고, 사용량은 내 Claude 요금제에서 차감된다. 처음 쓸 때 'Claude 사용 허락' 창이 뜬다.
- 동료에게는 화면의 공유 메뉴로 공유한다. 공유받은 사람의 사용량은 그 사람 요금제에서 차감된다.
- 스킬 지침(`.claude/skills/`)이나 기준자료(`knowledge/`)를 고치면 `python3 uijeong/web/build.py`로 다시 묶고, 같은 주소에 다시 게시한다.
- 웹 페이지 소스: `web/src/`(화면 `index.html`, 동작 `app.js`, 핵심 기능 `core.js`), 시험: `web/test/test_core.js`

## Claude Code로 쓰기

1. Claude Code(웹·앱·터미널)에서 이 저장소를 연다.
2. 자료를 대화창에 올리거나 `uijeong/inbox/`에 넣는다.
3. 명령을 부른다. 예: `/audit-issue-report 주택실이랑 SH 위주로`
4. Claude가 범위를 묻는다(대상 기관, 질의 의원, 분량, 초점). 답하면 초안을 쓴다.
5. 결과는 `uijeong/outputs/<유형>/`에 Markdown과 한글(HWPX) 파일로 저장된다. 완성된 문서와 근거 발췌집은 **바탕화면 `행정지원\날짜 주제\` 폴더**에도 자동으로 복사된다(바탕화면이 OneDrive와 동기화되면 처음 한 번 묻는다). HWPX는 한글 2014 이상에서 바로 열리고, HWP로 다시 저장할 수 있다. DOCX가 필요하면 `profile.md`의 출력 형식을 바꾼다.

### 자료함 검색 (`/policy-research`)

정책지원관 지원시스템은 로그인이 필요해서, **내 PC의 Chrome**을 Claude가 대신 조작해야 한다. 클라우드 세션(claude.ai/code 웹)이나 위 웹 페이지에서는 자료함에 들어가지 못한다.

1. PC에 **Claude Desktop 앱**을 설치하고 로그인한다.
2. Chrome 웹스토어에서 **Claude in Chrome** 확장 프로그램을 설치하고, 같은 계정으로 로그인한다.
3. Chrome에서 지원시스템에 미리 로그인해 둔다.
4. Desktop 앱에서 이 저장소 폴더를 열고 부른다. 예: `/policy-research 청년안심주택 공실 현황, 자료함이랑 최근 뉴스`
5. 처음에 사이트 접근 허용 창이 뜨면 허용한다. 지원시스템 주소는 처음 한 번 묻고 `profile.md`에 저장한다.

Chrome이 연결되지 않은 곳에서 부르면 뉴스만 검색하고, 자료함 자료는 내려받아 올린 파일로 대신한다. Claude는 자료함을 읽기만 하고, 글쓰기·수정·삭제는 하지 않는다. 비공개 표시가 있는 자료는 열기 전에 내부 규정상 외부 AI에 넣어도 되는지 확인했는지 묻고, 확인하지 않았으면 제목·등록일만 쓴다. 결과는 항상 `outputs/research/`에 Markdown으로 저장한다. 이 폴더는 GitHub에 올라가지 않는다(내부 자료 보호).

처음 쓸 때는 [`profile.md`](profile.md)에 관점(의원실/시민단체)과 의원명을 적어 두면 묻는 횟수가 줄어든다.

## 구성

```
uijeong/
├── README.md               # 이 문서
├── profile.md              # 사용자 설정 (관점, 의원명, 어조, 출력)
├── config.example.json     # 개인 설정 예시 → config.local.json으로 복사(GitHub 제외)
├── knowledge/
│   ├── committee-2026.md   # 위원회 구성·소관 기관·일정
│   ├── legal-basis.md      # 근거 법령 참고표, 상위법 저촉 체크리스트
│   └── sakyowon-archive.md # 사교원 행감 자료실 구조, 근거 표기·문건 찾기·출력
├── scripts/
│   ├── extract.py          # HWP/HWPX/PDF/DOCX → 텍스트
│   ├── mdparse.py          # Markdown → 문서 블록 (두 변환기 공용)
│   ├── md2hwpx.py          # Markdown → 한글(HWPX)
│   ├── md2docx.py          # Markdown → DOCX
│   ├── save-to-desktop.ps1 # 결과물·발췌집을 바탕화면 '행정지원' 폴더로 복사
│   ├── factcheck.py        # 기계 검증: 숫자·날짜·사업명·지역·부서를 근거 원문과 대조
│   ├── mistake_stats.py    # 실수 기록부 달별 집계
│   ├── make_kit.py         # 규칙 템플릿 만들기(--build)·내 이름으로 적용(--apply)
│   ├── config.py           # 설정 읽기
│   └── requirements.txt
├── review-set/             # 시험 문제 세트(가상 자료 15편)와 채점기 run.py
├── inbox/                  # 올린 자료 (git에 올리지 않음)
└── outputs/                # 생성 문서

.claude/skills/
├── audit-issue-report/     # 행감 쟁점보고서
├── ordinance-draft/        # 법적 검토·조례안
├── project-plan/           # 사업계획서(안)
├── floor-speech/           # 5분발언·시정질문
├── policy-research/        # 자료함·뉴스 검색 답변
└── wrap-up/                # 정리해: 핸드오버·스킬·레슨·위키 배포

.claude/agents/
└── rangrang-byeol.md       # 검수AI 랑랑별
```

## 원칙

- **총비서와 검수AI**: Claude는 총비서 **해일심**으로 일하고, 만든 문서는 넘기기 전에 검수AI **랑랑별**(`.claude/agents/rangrang-byeol.md`)이 다시 검토해 근거 없는 주장·틀린 수치·깨진 링크를 찾는다. 규칙은 저장소 맨 위 [`CLAUDE.md`](../CLAUDE.md)에 있다.
- **세 관문 검수**: 기계 검증(`scripts/factcheck.py`) → 검수AI 랑랑별 → 사람 최종 확인. 실수는 [`docs/mistake-log.md`](../docs/mistake-log.md)에 남기고, 규칙을 바꾸면 [`review-set/`](review-set/README.md)으로 시험한다. 동료용 안내: [`docs/starter-kit.md`](../docs/starter-kit.md)
- **찾아갈 수 있는 출처**: 근거마다 바로가기 링크를 붙이고, 링크가 없으면 자료 이름과 저장 위치(전체 경로, 지원시스템 메뉴 경로, 쪽)를 적는다.
- **출처 우선**: 모든 수치와 사실에 출처 문서를 단다. 받은 자료에서 찾지 못한 수치는 `[확인 필요]`로 표시한다.
- **조문 확인**: 법령 조문은 `knowledge/legal-basis.md`나 받은 자료에 있는 것만 쓰고, 그 밖은 `[조문 확인 필요]`로 표시한다. 최종본 전에 국가법령정보센터에서 현행 조문을 확인한다.
- **초안일 뿐**: 결과물은 초안이다. 제출·발언 전에 사람이 검토한다.
- **자료 성격 구분**: 공식 자료와 정당·단체·언론 자료를 구분해 표기한다.
- **비공개 자료 확인**: 비공개·대외비 표시가 있는 자료는 쓰기 전에 내부 규정상 외부 AI에 넣어도 되는지 확인했는지 묻는다. 확인하지 않았으면 그 자료는 빼고 쓴다.

## 연도별 갱신

새 연도 행감 계획서가 나오면 `knowledge/committee-2026.md`를 새 파일로 만들고 `profile.md`의 기준자료 링크를 바꾼다.
