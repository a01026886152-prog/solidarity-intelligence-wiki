"""실수 기록부(docs/mistake-log.md)를 달별·종류별·잡은 곳별로 센다.

사용법:  python3 -I uijeong/scripts/mistake_stats.py [기록부 경로]
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def rows(path):
    head, out = None, []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            head = None if not line.strip() else head
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if head is None:
            head = cells
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        if "번호" in head and "종류" in head:
            out.append(dict(zip(head, cells)))
    return out


def main(argv):
    path = argv[1] if len(argv) > 1 else ROOT / "docs" / "mistake-log.md"
    data = rows(path)
    by_month = defaultdict(Counter)
    for r in data:
        by_month[r["날짜"][:7]][r["종류"]] += 1
    kinds = sorted({r["종류"] for r in data})
    months = sorted(by_month)
    print(f"실수 기록 {len(data)}건\n")
    print("| 종류 | " + " | ".join(months) + " | 합계 |")
    print("|---|" + "---|" * (len(months) + 1))
    for k in kinds:
        cnt = [by_month[m][k] for m in months]
        print(f"| {k} | " + " | ".join(map(str, cnt)) + f" | {sum(cnt)} |")
    print("| **합계** | " + " | ".join(str(sum(by_month[m].values())) for m in months) + f" | {len(data)} |")
    print("\n잡은 곳: " + ", ".join(f"{k} {v}" for k, v in Counter(r["잡은 곳"] for r in data).most_common()))
    todo = [r["번호"] for r in data if "만들 것" in r.get("시험 사례", "")]
    if todo:
        print("시험 사례를 아직 만들지 않은 기록: " + ", ".join(todo))


if __name__ == "__main__":
    main(sys.argv)
