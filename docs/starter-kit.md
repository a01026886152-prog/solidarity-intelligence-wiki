# 처음 쓰는 사람 안내서 — AI 의정지원 체계

> 작성일: 2026-12-03 | 작성: 총비서 해일심(Claude) | 검수: 랑랑별
> 대상: 이 저장소를 받아 자기 의원실·단체에서 쓰려는 동료

## 한 줄 요약

AI가 문서를 쓰고, **코드가 숫자·이름을 근거 원문과 대조하고, 검수 AI가 뜻·논리·법적 위험을 보고, 사람이 마지막으로 확인**하는 체계다. 개인 설정은 설정 파일(`uijeong/config.local.json`)로 빼기 시작했고(아직 일부 파일에 원래 사용자의 정보가 남아 있다 — 아래 5번), 규칙을 바꾸면 시험 세트로 좋아졌는지 확인한다.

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

| 칸 | 바꿀 것 | 읽는 곳 |
|---|---|---|
| `people` | 내 호칭, 총비서 AI 이름, 검수 AI 이름 | `make_kit.py --apply` |
| `check.regions` / `check.departments` | 기계 검증이 대조할 지역명·부서명. 과·팀 이름을 더할수록 부서명 착오를 더 잘 잡는다 | `factcheck.py` |
| `pc.desktop_folder` | 바탕화면 저장 폴더 이름 | `save-to-desktop.ps1` |
| `member`, `council`, `pc.repo_path`, `accounts` | 의원·의원실, 의회·위원회, PC 저장소 경로, GitHub 저장소·자료실 주소 | 아직 읽는 코드 없음 — 한곳에 적어 두는 메모. 총비서가 문서를 쓸 때 참고하고, 실제 값은 `uijeong/profile.md`·`committee-2026.md`에도 넣는다 |

3. **AI 이름 넣기**: `people`의 세 칸을 채운 뒤('예:' 글자를 지운다. 비었거나 '예:'가 남아 있으면 명령이 멈춘다) 아래 명령을 돌린다. 이 명령은 `templates/rules/`의 규칙 템플릿에 내 설정의 이름을 넣어 `CLAUDE.md`와 검수 AI 설정을 다시 만든다(원래 파일을 덮어쓴다).

```bash
python3 -I uijeong/scripts/make_kit.py --apply
```

4. **내 위원회 자료로 바꾸기**: `uijeong/knowledge/committee-2026.md`(위원·소관 기관)와 `uijeong/profile.md`(관점·문체)를 내 위원회에 맞게 고친다.
5. **원래 사용자의 기록 지우기**: 아래 파일에는 원래 사용자의 작업 기록과 개인 정보(의원실 이름, PC 경로, 저장소 주소)가 들어 있다. 내 저장소에서는 지우거나 내 것으로 바꾼다.
   - `docs/handover-*.md` (작업 핸드오버)
   - `docs/chrome-panel-instructions.md`, `docs/claude-chrome-setup-guide.md`
   - `docs/mistake-log.md`의 '기록' 표 (빈 표로 시작해도 된다. 표 머리는 남긴다)
   - `uijeong/outputs/` 아래 문서
   - 그 밖에도 스킬(`.claude/skills/`), `wiki/`, `docs/`의 다른 문서에 이름·계정·경로가 남아 있다. 아래 명령으로 찾아 바꾼다(`<이름>` 자리에 원래 의원 이름, 저장소 계정, AI 이름 등을 차례로 넣는다).

```bash
git grep -n "<이름>"
```

   - 핸드오버를 모두 지우면 `CLAUDE.md`의 '가장 최근 핸드오버를 읽는다' 규칙이 읽을 파일이 없다. 첫 작업을 마칠 때 `정리해`로 내 핸드오버를 만든다.
6. **시험 돌려 보기**: 아래 명령의 결과 첫 줄이 '잡아야 할 오류: 8/8 (100%) · 정답표에 없는 🔴(오탐): 0'이면 기계 검증이 제대로 깔린 것이다.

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

---

## 검수 기록

- 기계 검증 없음(근거 원문 파일 없음 — 안내 문서)
- 검수자: 랑랑별 · 2026-12-03 · 지적 높음 0 / 중간 2 / 낮음 3 · 고친 수 5
- 고친 것: '개인 정보를 설정 파일 하나에 모았다'는 과장을 고치고 설정 칸마다 읽는 코드를 적음, 원래 사용자 정보를 찾는 `git grep` 안내 추가, 시험 결과 문구를 실제 출력과 맞춤, `--apply`가 멈추는 조건, 핸드오버를 지운 뒤의 안내
- 남은 확인 필요: `git revert`로 되돌리는 흐름은 아직 `규칙:` 커밋이 없어 따라 해 보지 못함

## 최종 확인 (사람)

- [ ] 5번 '원래 사용자의 기록 지우기' 목록이 동료에게 넘길 범위와 맞는지
- [ ] 동료에게 넘길 때 `docs/mistake-log.md`의 내 기록을 남길지 지울지
