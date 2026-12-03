"""의정지원 설정 읽기. uijeong/config.local.json(개인, GitHub 제외)이 있으면 그것을,
없으면 uijeong/config.example.json을, 둘 다 없으면 빈 설정을 쓴다."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent


def load_config(path=None):
    for p in ([Path(path)] if path else [BASE / "config.local.json", BASE / "config.example.json"]):
        if p.is_file():
            return json.loads(p.read_text(encoding="utf-8"))
    return {}
