# 밖으로 나간 것 기록

> GitHub 등 밖으로 올린 파일과, 올리기 전에 무엇을 점검했는지 남긴다. 실제 행감자료·실명·비공개 자료가 나갔는지 나중에 되짚을 수 있게 하려는 것이다.
> 이 파일 자체도 GitHub에 올라가므로 내부 자료 내용은 쓰지 않고 파일 이름과 점검 결과만 쓴다.

## 2026-12-03 — 고급 검수 체계 작업

- 올린 곳: GitHub `claude/modest-mayer-e1qpv4` 브랜치(master에는 아직 안 합침, PR 없음) [근거 1]
- 커밋: `8bc6af2`, `f403ba5`, `aad8a16`, `34578e1` — master와 비교해 파일 93개(새 파일 88, 고친 파일 5: `CLAUDE.md`, `.gitignore`, `.claude/agents/rangrang-byeol.md`, `uijeong/README.md`, `uijeong/scripts/save-to-desktop.ps1`) [근거 1]
- 점검한 사람: 총비서 해일심(명령으로 점검), 2026-12-03

### 올라간 파일 (93개)

| 묶음 | 파일 수 | 무엇 |
|---|---|---|
| 규칙 | 3 | `CLAUDE.md`, `.claude/agents/rangrang-byeol.md`, `.gitignore` |
| 스크립트 | 5 | `uijeong/scripts/factcheck.py`, `config.py`, `make_kit.py`, `mistake_stats.py`, `save-to-desktop.ps1` |
| 설정 예시 | 1 | `uijeong/config.example.json` (빈칸·자리표시만) |
| 안내 | 3 | `docs/starter-kit.md`, `docs/mistake-log.md`, `uijeong/README.md` |
| 템플릿 | 2 | `templates/rules/CLAUDE.template.md`, `templates/rules/reviewer-agent.template.md` |
| 시험 세트 | 79 | `uijeong/review-set/` — 시험 문서·발췌집·요청문 45, 정답표 15, 랑랑별 보고서 15, `README.md`, `run.py`, `config.json`, `results/2026-12-03.md` |

정확한 목록은 아래 명령으로 다시 뽑는다.

```bash
git diff --name-only origin/master origin/claude/modest-mayer-e1qpv4
```

### 점검 결과

| 점검 | 방법 | 결과 |
|---|---|---|
| `config.local.json`이 안 올라가는지 | `.gitignore` 18번 줄 `uijeong/config.local.json`. 시험용 빈 파일을 만들어 `git status --ignored`(`!!` 무시됨), `git add -n`(무시된다고 거절) 확인 뒤 지움. 오늘 커밋 기록에도 없음 | **안 올라감**. 단, `git add -f`로 억지로 더하면 올라가니 그 명령은 쓰지 않는다 |
| 실명(위원 13명, 리뷰어, 사용자 계정·전자우편) | 93개 파일에서 `committee-2026.md`의 위원 13명 이름, 리뷰어 이름, GitHub 계정, 전자우편 주소, `C:\Users\user` 경로를 `grep`으로 검색 | **없음**. `C:\Users\`는 `<사용자>` 자리표시뿐 |
| 사용자 호칭·AI 이름 | '랑랑'(사용자 호칭)이 `랑랑별`·`랑랑`으로 27개 파일에 있음(규칙·시험 세트·랑랑별 보고서) | **들어 있음** — 실명이 아닌 호칭. master에도 이미 있음 |
| 개인 화면 주소 | `uijeong/README.md`의 `claude.ai/artifact/…` 웹 화면 주소 | **들어 있음** — master에 이미 있던 줄이고 이번에 바꾸지 않음 |
| 실제 행감자료 | 행감 자료가 있는 `uijeong/outputs/research/`·`uijeong/inbox/`는 이 클라우드 세션에 없음(복사 불가). 커밋 기록에 `research`·`inbox`·`*.검수*.md`·`*.기계검증.md`·`config.local.json` 경로 없음 | **원문은 없음** |
| 시험 세트 수치 | 해일심이 지어낸 가상 수치. 문서·발췌집 머리에 '시험용 가상'이라고 적음 | 실제 자료 아님 — 아래 '주의' |
| 실제 기관·부서 이름 | `서울주택도시개발공사` 34개 파일(`서울주택도시개발공사(SH)` 그대로는 32개), `주택정책과`·`공공주택과` 시험 세트 5개·4개 파일, 자치구 이름, 기관 이름 5개, `서울특별시의회 (제12대)`·`주택공간위원회`·자료실 주소 `talk.sakyowon.co.kr/system`(`config.example.json`, `uijeong/README.md`) | **들어 있음** — 공개된 기관·부서 이름과 로그인이 필요한 자료실 주소(master의 `CLAUDE.md`·`sakyowon-archive.md`에 이미 있음). 비공개 정보는 아님. 아래 '주의' |
| 비공개 표시 자료 인용 | '비공개' 낱말 검색: 규칙 문장, 시험 문서 case-14의 가상 정보공개 통계뿐 | **없음** |

### 점검 범위

- 93개 파일을 `grep`으로 낱말 검색했다. 줄마다 사람이 읽은 것은 해일심이 직접 쓴 파일뿐이다. 랑랑별 보고서 15개는 낱말 검색으로만 봤다.
- GitHub 웹 화면은 열지 않았고, 이 세션의 `origin/` 추적 브랜치로 확인했다.

### 주의 (사용자가 정할 것)

1. **가상 수치가 실제 기관 이름에 붙어 있다.** 시험 문서는 '가상 자료실 > 서울주택도시개발공사(SH) > …' 형식으로 출처를 적었고, 일부 사례(대여금 후순위 전환과 이사회 의결, 한강 사업 손실)는 실제 쟁점과 비슷한 줄거리다. 수치는 모두 지어낸 것이지만, 저장소를 본 사람이 SH의 실제 수치로 오해할 수 있다. 기관 이름을 '가상공사', 사업 이름을 '가상 수변 사업'처럼 바꾸면 위험이 사라진다(바꾸면 시험 세트를 다시 채점해야 함).
2. 실제 부서 이름(`주택정책과`, `공공주택과`)도 시험 사례에서 가상의 계약 부서로 쓰였다. 위와 같은 이유로 가상 이름으로 바꿀 수 있다.
3. 이 브랜치를 master에 합치기 전에 1·2번을 정한다.
4. 자료실 주소와 의회·위원회 이름을 동료용 설정 예시(`config.example.json`)에 남길지 정한다.

## 2026-12-03 — 공개 저장소 정리와 올리지 않을 파일 규칙 (다른 세션 + 사용자 지정)

- 다른 세션이 이 브랜치와 master의 기록을 새로 써서(커밋 번호가 모두 바뀜) 아래 3개 파일을 **모든 커밋 기록에서** 뺐다. 다른 세션이라고 본 근거: 커밋 `b3804ce`에 적힌 세션 주소가 이 세션과 다르고, 정리 전 커밋(`8bc6af2` 등)이 새 기록에 들어 있지 않다. 2026-12-03 이 세션에서 GitHub를 새로 받아 `git log -- <파일>`·`git ls-tree`로 확인했을 때, 정리된 브랜치(`b3804ce`)와 master(`fbea8ca`) 모두 현재 파일과 기록에 세 파일이 없다. [근거 2]
  - `uijeong/outputs/speech/2026-10-21-youth-safe-housing.md` (5분 발언 원고)
  - `wiki/field-notes/2026-seoul-housing-committee-audit/README.md`
  - `wiki/field-notes/2026-seoul-housing-committee-audit/democratic-caucus-agenda.md`
- 같은 세션이 `.gitignore`에 규칙을 더했다(커밋 `b3804ce`): `uijeong/outputs/**`(`.gitkeep`만 예외), `*.hwp`·`*.hwpx`·`*.docx`·`*.xlsx`·`*.pdf`(어디에 있든), `analysis/`. 사용자가 이 세션에 준 규칙과 같다. [근거 2]
- 이 세션은 `CLAUDE.md` '저장'에 같은 규칙을 한 줄 더했다.
- 남은 것: 정리 전 커밋 번호(예: `8bc6af2`~`34578e1`, 위 93개 기록의 커밋)는 GitHub 화면 목록에서는 사라지지만, 번호를 아는 사람은 한동안 열 수 있다(10-31 핸드오버 남은 작업 1과 같은 사정). 완전 삭제는 GitHub 지원팀에 요청해야 한다.
- 규칙이 어긋난 곳: `.claude/agents/rangrang-byeol.md` 검토 순서 5번의 'GitHub에 올라가는 폴더(`uijeong/outputs/research/` 밖)'는 이제 `uijeong/outputs/` 전체가 올라가지 않으므로 '`uijeong/outputs/` 밖'이 맞다. 랑랑별 규칙을 고치면 시험 세트 재측정이 필요해 사용자가 정한다.
- 링크가 끊긴 곳: 지운 위키 README를 가리키는 링크가 `uijeong/knowledge/committee-2026.md`, `wiki/how-to/claude-chrome-research-assistant.md`, `wiki/how-to/audit-questionnaire-with-ai.md`, `.claude/skills/audit-issue-report/SKILL.md`에 남아 있다. 고칠지 사용자가 정한다.

## 근거 자료 목록

| 번호 | 자료 이름 | 저장 위치 | 쪽·위치 | 확인한 날짜 |
|---|---|---|---|---|
| 1 | 오늘 브랜치의 커밋과 파일 목록(정리 전) | GitHub `claude/modest-mayer-e1qpv4` (`git diff --name-only origin/master origin/claude/modest-mayer-e1qpv4`) | 커밋 4개 | 2026-12-03 |
| 2 | 정리된 브랜치·master 기록과 `.gitignore` | GitHub `claude/modest-mayer-e1qpv4`(커밋 `b3804ce`), master(커밋 `fbea8ca`) — `git log -- <파일>`, `git ls-tree -r` | `.gitignore` 23~34줄 | 2026-12-03 |

## 검수 기록

- 기계 검증 없음(근거 원문 파일 없음)
- 검수자: 랑랑별 · 2026-12-03 · 지적 높음 0 / 중간 2 / 낮음 3 · 고친 수 5
- 고친 것: 의회·위원회 이름과 자료실 주소, 사용자 호칭, 웹 화면 주소를 점검 표에 더함, 새 파일·고친 파일 구분, 기관 이름 파일 수의 센 기준, 검색 방법과 점검 범위
- 고치지 않은 것: 랑랑별은 웹 화면 주소를 '이번 브랜치에서 새로 더함'이라고 했으나, master에 이미 있던 줄이라 그렇게 적지 않음(`git show origin/master:uijeong/README.md`로 확인)
- 검수자: 랑랑별 · 2026-12-03(추가 절 재검수) · 지적 높음 0 / 중간 2 / 낮음 2 · 고친 수 3. 중간 2건(master에 세 파일이 남아 있다)은 랑랑별이 새로 받지 않은 옛 master(`19a18b8`)를 본 것이라, 새로 받은 master(`fbea8ca`)로 확인해 '정리됨'으로 적음. 정리 주체는 근거를 붙여 적음. 랑랑별 규칙 어긋남은 '남은 것'에 적음

## 최종 확인 (사람)

- [ ] 주의 1·2번: 시험 세트의 기관·부서·사업 이름을 가상 이름으로 바꿀지
- [ ] 주의 4번: 자료실 주소와 의회·위원회 이름을 설정 예시에 남길지
- [ ] `uijeong/README.md`의 웹 화면 주소를 공개 저장소에 두어도 되는지
- [ ] GitHub 웹에서 브랜치에 `config.local.json`이 없는지 한 번 눈으로 확인
