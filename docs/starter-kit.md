# 처음 쓰는 사람 안내서 — AI 의정지원 체계

> 작성일: 2026-12-03 | 작성: 총비서 해일심(Claude) | 검수: 랑랑별
> 대상: 이 저장소를 받아 자기 의원실·단체에서 쓰려는 동료

## 한 줄 요약

AI가 문서를 쓰고, **코드가 숫자·이름을 근거 원문과 대조하고, 검수 AI가 뜻·논리·법적 위험을 보고, 사람이 마지막으로 확인**하는 체계다. 개인 정보는 설정 파일 하나에 모았고, 규칙을 바꾸면 시험 세트로 좋아졌는지 확인한다.

## 왜 이렇게 하나

문서를 쓰는 AI(총비서)와 검수하는 AI(검수AI)는 같은 계열의 AI라서 **같은 실수를 서로 못 볼 수 있다**. 그래서 AI 판단에만 기대지 않는다.

| 관문 | 누가 | 보는 것 |
|---|---|---|
| 1. 기계 검증 | 코드 (`uijeong/scripts/factcheck.py`) | 숫자·날짜·「사업명」·지역명·부서명이 근거 원문에 글자 그대로 있는가, 근거 표시가 빠진 줄이 있는가 |
| 2. AI 검수 | 검수AI (`.claude/agents/rangrang-byeol.md`) | 숫자의 뜻(약정/집행, 호/세대), 논리, 단정·과장, 법적 위험. 작성 과정의 대화는 보지 않고 결과물과 근거만 본다 |
| 3. 최종 확인 | 사람 | 문서 끝 **최종 확인 (사람)** 목록(7개 이내)을 체크한다. 법적 책임은 사람에게 있다 |

규칙 전체는 저장소 맨 위 [`CLAUDE.md`](../CLAUDE.md)에 있다.

## 처음 30분: 설정하기

1. **저장소 받기**: GitHub에서 이 저장소를 Fork하거나 복사본을 받아 PC에 내려받는다.
2. **설정 파일 만들기**: `uijeong/config.example.json`을 같은 폴더에 `config.local.json`으로 복사하고 내 정보로 바꾼다. 이 파일은 GitHub에 올라가지 않는다.

| 칸 | 바꿀 것 |
|---|---|
| `people` | 내 호칭, 총비서 AI 이름, 검수 AI 이름 |
| `member` | 의원 이름·정당·지역구·의원실 이름 |
| `council` | 의회·위원회 이름, 위원회 기준자료 파일 |
| `pc` | 내 PC의 저장소 경로, 바탕화면 저장 폴더 이름 |
| `accounts` | 내 GitHub 저장소, 자료실 주소 |
| `check.regions` / `check.departments` | 기계 검증이 대조할 지역명·부서명. 과·팀 이름을 더할수록 부서명 착오를 더 잘 잡는다 |

3. **AI 이름 넣기**: 아래 명령은 `templates/rules/`의 규칙 템플릿에 내 설정의 이름을 넣어 `CLAUDE.md`와 검수 AI 설정을 다시 만든다(원래 파일을 덮어쓴다).

```bash
python3 -I uijeong/scripts/make_kit.py --apply
```

4. **내 위원회 자료로 바꾸기**: `uijeong/knowledge/committee-2026.md`(위원·소관 기관)와 `uijeong/profile.md`(관점·문체)를 내 위원회에 맞게 고친다.
5. **원래 사용자의 기록 지우기**: 아래 파일에는 원래 사용자의 작업 기록과 개인 정보(의원실 이름, PC 경로, 저장소 주소)가 들어 있다. 내 저장소에서는 지우거나 내 것으로 바꾼다.
   - `docs/handover-*.md` (작업 핸드오버)
   - `docs/chrome-panel-instructions.md`, `docs/claude-chrome-setup-guide.md`
   - `docs/mistake-log.md`의 '기록' 표 (빈 표로 시작해도 된다. 표 머리는 남긴다)
   - `uijeong/outputs/` 아래 문서
6. **시험 돌려 보기**: 아래 명령의 결과가 '8/8 · 오탐 0'이면 기계 검증이 제대로 깔린 것이다.

```bash
python3 -I uijeong/review-set/run.py
```

## 날마다 쓰는 흐름

1. Claude Code에서 저장소를 열고 명령을 부른다(예: `/audit-issue-report`). 기능 목록은 [`uijeong/README.md`](../uijeong/README.md).
2. 총비서가 초안과 **근거 발췌집**(근거로 쓴 원문 대목 모음)을 만든다.
3. 총비서가 기계 검증을 돌려 🔴를 고치고, 검수 AI를 불러 검수받는다(자동).
4. 문서 끝의 **최종 확인 (사람)** 목록을 내가 원문과 대조해 체크한다. 체크하기 전까지는 초안이다.
5. 실수가 나오면 [`docs/mistake-log.md`](mistake-log.md)에 한 줄 남기라고 한다. 매달 `python3 -I uijeong/scripts/mistake_stats.py`로 센다.
6. 하루를 마칠 때 `정리해`라고 입력한다.

## 규칙을 바꿀 때 (Git으로 되돌릴 수 있게)

규칙 파일: `CLAUDE.md`, `.claude/agents/`, `.claude/skills/`, `uijeong/scripts/factcheck.py`

1. 규칙을 고친다.
2. 시험 세트를 돌린다: `python3 -I uijeong/review-set/run.py`. 검수 AI 규칙을 고쳤으면 [`uijeong/review-set/README.md`](../uijeong/review-set/README.md)의 순서대로 검수 AI 채점도 한다.
3. 잡는 수가 줄지 않았으면 커밋한다. 커밋 메시지는 `규칙:`으로 시작하고 시험 결과를 적는다(예: `규칙: 랑랑별에 기준일 확인 추가 — 시험 세트 기계 8/8, AI 11/13`).
4. 공유할 규칙이면 `python3 -I uijeong/scripts/make_kit.py --build`로 템플릿도 새로 만든다.
5. 잘못 바꿨으면 되돌린다. `git log --oneline --grep "규칙:"`로 커밋을 찾고, 아래 명령으로 되돌린다. `<커밋 번호>` 자리에 그 커밋 번호를 넣는다.

```bash
git revert <커밋 번호>
```

## 묶음에 든 것

| 무엇 | 위치 |
|---|---|
| 처음 쓰는 사람 안내서 | `docs/starter-kit.md` (이 문서) |
| 설정 파일 예시 | `uijeong/config.example.json` |
| 규칙 파일 템플릿 | `templates/rules/CLAUDE.template.md`, `templates/rules/reviewer-agent.template.md` |
| 기계 검증 | `uijeong/scripts/factcheck.py` |
| 시험 세트와 채점기 | `uijeong/review-set/` |
| 실수 기록부와 집계 | `docs/mistake-log.md`, `uijeong/scripts/mistake_stats.py` |

## 한계

- 기계 검증은 **글자만** 대조한다. 숫자가 원문에 있어도 다른 뜻으로 쓴 것은 못 잡는다. 한글로 쓴 수('세 차례')도 대조하지 않는다.
- 근거 원문 파일(발췌집, 추출한 글)이 있어야 대조할 수 있다. 로그인이 필요한 자료실은 PC 세션에서 발췌집을 만들어야 한다.
- 시험 세트 채점은 보고서에 정답 낱말이 나오는지로 하므로 대략의 값이다.
- 최종 확인 목록을 형식적으로 체크하면 사람 관문이 사라진다. 목록의 항목은 원문을 열어 확인한다.
