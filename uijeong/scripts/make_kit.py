"""규칙 파일 템플릿 만들기·적용하기.

지금 쓰는 규칙 파일(CLAUDE.md, 검수 AI 설정)에서 이름을 {{자리표시}}로 바꿔 templates/rules/에 저장하고(--build),
동료는 자기 config.local.json의 이름으로 다시 채워 넣는다(--apply).

사용법:
    python3 -I uijeong/scripts/make_kit.py --build    # 규칙을 바꾼 뒤 템플릿을 새로 만든다
    python3 -I uijeong/scripts/make_kit.py --apply    # (동료) 내 이름으로 CLAUDE.md·검수 AI 설정을 만든다
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import load_config  # noqa: E402

FILES = {"CLAUDE.md": "CLAUDE.template.md",
         ".claude/agents/rangrang-byeol.md": "reviewer-agent.template.md"}
# 긴 이름부터 바꾼다('랑랑별' 안에 '랑랑'이 들어 있다)
ORIGINAL = [("랑랑별", "{{검수AI}}"), ("해일심", "{{총비서}}"), ("랑랑", "{{사용자}}")]


def build():
    out = ROOT / "templates" / "rules"
    out.mkdir(parents=True, exist_ok=True)
    for src, dst in FILES.items():
        text = (ROOT / src).read_text(encoding="utf-8")
        for old, new in ORIGINAL:
            text = text.replace(old, new)
        head = f"<!-- 템플릿: {src}에서 만들었다(make_kit.py --build). 직접 고치지 말고 원본을 고친 뒤 다시 만든다. -->\n"
        (out / dst).write_text(head + text, encoding="utf-8")
        print(f"BUILT: templates/rules/{dst}")


def apply():
    cfg = load_config(ROOT / "uijeong" / "config.local.json")
    people = cfg.get("people", {})
    names = {"{{총비서}}": people.get("assistant"), "{{검수AI}}": people.get("reviewer"), "{{사용자}}": people.get("user")}
    if not cfg or any(not v or "예:" in v for v in names.values()):
        sys.exit("uijeong/config.local.json의 people(user, assistant, reviewer)을 먼저 채우세요.")
    for src, dst in FILES.items():
        text = (ROOT / "templates" / "rules" / dst).read_text(encoding="utf-8").split("\n", 1)[1]
        for key, value in names.items():
            text = text.replace(key, value)
        (ROOT / src).write_text(text, encoding="utf-8")
        print(f"APPLIED: {src}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--build", action="store_true")
    g.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    build() if a.build else apply()
