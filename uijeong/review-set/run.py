"""시험 문제 세트 채점기.

기계 검증(factcheck.py)과 검수 AI(랑랑별)가 일부러 넣은 오류를 얼마나 잡는지 센다.
규칙(CLAUDE.md, 랑랑별, factcheck.py)을 고칠 때마다 돌려, 고치기 전보다 나빠지지 않았는지 본다.

사용법:
    python3 -I uijeong/review-set/run.py                       # 기계 검증만 채점
    python3 -I uijeong/review-set/run.py --ai <보고서 폴더>     # 랑랑별 보고서(<사례 이름>.md)도 채점
    python3 -I uijeong/review-set/run.py --ai <폴더> --save    # results/YYYY-MM-DD.md로 저장

정답표는 answers/에 있다. 검수 AI에게는 cases/만 보여 주고 answers/는 보여 주지 않는다.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import factcheck  # noqa: E402
from config import load_config  # noqa: E402

RANK = {"✅": 0, "🟡": 1, "🔴": 2}


def n(s):
    return re.sub(r"[\s,.]", "", s)


def machine(case_dir, cfg):
    terms = cfg.get("check", {})
    return factcheck.check((case_dir / "doc.md").read_text(encoding="utf-8"),
                           [str(case_dir / "근거.발췌.md")], terms.get("regions", []), terms.get("departments", []))


def score_machine(errors, findings):
    hits, used = [], set()
    for e in errors:
        if e["detector"] != "machine":
            continue
        ok = False
        for i, f in enumerate(findings):
            if RANK[f["level"]] >= RANK[e["level"]] and n(e["item"]) in n(f["item"]):
                ok = True
                used.add(i)
        hits.append((e, ok))
    # 정답표에 없는 🔴 = 오탐. 정답 오류와 같은 줄의 🔴는 같은 오류로 본다.
    err_items = [n(e["item"]) for e in errors]
    false_red = [f for i, f in enumerate(findings)
                 if f["level"] == "🔴" and i not in used and not any(x in n(f["item"]) for x in err_items)]
    return hits, false_red


def score_ai(errors, report):
    hits = []
    lines = report.splitlines()
    for e in errors:
        ok = any(any(k in line for k in e["keywords"]) for line in lines if "|" in line or line.lstrip().startswith("-"))
        hits.append((e, ok))
    m = re.search(r"높음\s*(\d+)\D+중간\s*(\d+)", report)
    high_mid = (int(m.group(1)) + int(m.group(2))) if m else None
    return hits, high_mid


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ai", help="랑랑별 검수 보고서 폴더(<사례 이름>.md)")
    ap.add_argument("--save", action="store_true")
    args = ap.parse_args(argv)
    cfg = load_config(HERE / "config.json")

    rows, tot = [], {"m": 0, "m_ok": 0, "fp": 0, "a": 0, "a_ok": 0, "ctrl_bad": 0, "ctrl": 0}
    for ans_path in sorted((HERE / "answers").glob("*.json")):
        ans = json.loads(ans_path.read_text(encoding="utf-8"))
        case = ans["case"]
        m_hits, false_red = score_machine(ans["errors"], machine(HERE / "cases" / case, cfg))
        tot["m"] += len(m_hits)
        tot["m_ok"] += sum(ok for _, ok in m_hits)
        tot["fp"] += len(false_red)
        m_txt = " ".join(("○" if ok else "✗") + e["type"] for e, ok in m_hits) or "-"
        if false_red:
            m_txt += f" · 오탐 {len(false_red)}: " + ", ".join(f["item"] for f in false_red)

        a_txt = "-"
        if args.ai:
            rp = Path(args.ai) / f"{case}.md"
            if not rp.is_file():
                a_txt = "보고서 없음"
            else:
                a_hits, hm = score_ai(ans["errors"], rp.read_text(encoding="utf-8"))
                tot["a"] += len(a_hits)
                tot["a_ok"] += sum(ok for _, ok in a_hits)
                a_txt = " ".join(("○" if ok else "✗") + e["type"] for e, ok in a_hits)
                if not ans["errors"]:
                    tot["ctrl"] += 1
                    bad = hm is None or hm > 0
                    tot["ctrl_bad"] += bad
                    a_txt = ("✗ 정상 문서에 높음·중간 지적 " + str(hm)) if bad else "○ 통과 판정"
        rows.append(f"| {case} | {ans['lesson']} | {m_txt} | {a_txt} |")

    pct = lambda a, b: f"{a}/{b} ({a * 100 // b}%)" if b else "-"
    out = [
        f"# 시험 세트 결과 — {dt.date.today()}",
        "",
        f"- 기계 검증이 잡아야 할 오류: {pct(tot['m_ok'], tot['m'])} · 정답표에 없는 🔴(오탐): {tot['fp']}",
    ]
    if args.ai:
        out.append(f"- 랑랑별(모든 정답 오류): {pct(tot['a_ok'], tot['a'])} · 정상 문서 오판: {tot['ctrl_bad']}/{tot['ctrl']}")
    out += ["", "| 사례 | 실수 종류 | 기계 검증 | 랑랑별 |", "|---|---|---|---|", *rows, "",
            "○ 잡음 · ✗ 놓침. 기계 검증은 글자 대조만 하므로 뜻을 잘못 쓴 오류(약정/집행 등)는 랑랑별 몫이다."]
    text = "\n".join(out) + "\n"
    print(text)
    if args.save:
        dest = HERE / "results" / f"{dt.date.today()}.md"
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(text, encoding="utf-8")
        print(f"SAVED: {dest}")
    return 0 if tot["m_ok"] == tot["m"] and tot["fp"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
