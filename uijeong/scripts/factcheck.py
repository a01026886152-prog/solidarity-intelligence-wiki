"""기계 검증: 문서의 숫자·날짜·사업명·지역명·부서명을 근거 원문과 대조하고, 근거 표시가 없는 문장을 찾는다.

AI(랑랑별) 검수 전에 돌린다. 코드가 틀림없이 확인할 수 있는 것만 본다.
판단(논리, 표현, 법적 위험, 짝 숫자의 뜻)은 하지 않는다.

사용법:
    python3 -I uijeong/scripts/factcheck.py <문서.md> <근거 원문...> [--out 보고서.md] [--json]

    근거 원문: 발췌집(*.발췌.md), extract.py로 뽑은 .txt, 그 밖의 .md/.txt. 여러 개 줄 수 있다.
    보고서를 따로 정하지 않으면 문서 옆에 <문서 이름>.기계검증.md로 저장한다.

표시:
    🔴 원문에서 찾지 못함 / 근거 표시 없음 / 원문과 다른 지역·부서 — 고치거나 근거를 단다
    🟡 원문에 있지만 다른 근거에만 있음, 단위가 다름, 계산·추정값 — 사람이 식·뜻을 확인한다
    ✅ 인용한 근거 원문에 그대로 있음

끝 상태: 🔴가 하나라도 있으면 1, 없으면 0.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import load_config  # noqa: E402

# ───────────── 문서 나누기 ─────────────

SKIP_SECTIONS = re.compile(r"근거\s*자료\s*목록|검수\s*기록|최종\s*확인|근거\s*각주|기계\s*검증|붙임\s*\d*\s*근거")
CITE = re.compile(
    r"\[(?:출처|근거)[^\]]*\]"          # [출처: ...] [근거 3] [근거 1·2]
    r"|\]\(https?://"                     # 마크다운 링크
    r"|\(근거\s*\d"                       # (근거 3)
    r"|\[\^\w+\]"                         # 각주 [^1]
    r"|〔근거[^〕]*〕"
    r"|\(출처\s*:"                      # 질의서 양식의 표 아래 (출처 : …)
)
CALC = re.compile(r"계산|추정|환산|합계\s*\(|÷|×|=")


def _strip_cites(text):
    """출처 표시 속 숫자(쪽·표 번호, 파일 이름 번호)는 주장 숫자가 아니므로 지운다."""
    text = re.sub(r"\[(?:출처|근거)[^\]]*\]", " ", text)
    text = re.sub(r"\[([^\]]*)\]\(https?://[^)]*\)", r"\1", text)
    text = re.sub(r"\(근거\s*[\d·,\s]+\)", " ", text)
    text = re.sub(r"\[\^\w+\]", " ", text)
    text = re.sub(r"〔근거[^〕]*〕", " ", text)
    text = re.sub(r"\(출처\s*:[^)]*\)", " ", text)
    return text


def cited_ids(text):
    ids = set()
    for m in re.finditer(r"(?:\[|\()(?:출처|근거)([^\]\)]*)[\]\)]", text):
        body = m.group(1)
        if m.group(0)[1:3] == "근거":
            ids.update(re.findall(r"\d+", body))
    for m in re.finditer(r"〔근거([^〕]*)〕", text):
        ids.update(re.findall(r"\d+", m.group(1)))
    return ids


def cited_names(text):
    """[출처: 사교원 … > 카드 > 파일 이름.hwpx, 3쪽] 에서 파일 이름을 뽑는다."""
    names = []
    for m in re.finditer(r"\[출처:([^\]]*)\]", text):
        body = m.group(1)
        last = body.split(">")[-1]
        name = re.split(r",\s*(?=\d|[^,]*쪽|표)", last)[0].strip()
        if name:
            names.append(name)
    return names


def blocks(markdown):
    """(줄 번호, 종류, 글) 단위로 나눈다. 표는 한 덩어리, 목록·문단은 한 줄씩."""
    out, table, skip_level = [], [], None
    lines = markdown.splitlines()
    in_code = False
    for no, raw in enumerate(lines, 1):
        line = raw.rstrip()
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if m := re.match(r"^(#{1,6})\s+(.*)", line.strip()):
            if table:
                out.append(table_block(table, lines))
                table = []
            level = len(m.group(1))
            if skip_level is not None and level <= skip_level:
                skip_level = None
            if SKIP_SECTIONS.search(m.group(2)):
                skip_level = level
            out.append((no, "heading", m.group(2), skip_level is not None))
            continue
        if line.lstrip().startswith("|"):
            table.append((no, line, skip_level is not None))
            continue
        if table:
            out.append(table_block(table, lines))
            table = []
        s = line.strip()
        if not s or s.startswith("<!--") or re.fullmatch(r"-{3,}|\*{3,}", s):
            continue
        out.append((no, "line", s, skip_level is not None))
    if table:
        out.append(table_block(table, lines))
    return out


def table_block(rows, lines):
    first, last = rows[0][0], rows[-1][0]
    body = [r[1] for r in rows if not re.fullmatch(r"\|?[\s:|-]+\|?", r[1].strip())]
    # 표 바로 위·아래 두 줄 안의 출처 표시는 표 전체의 근거로 본다
    around = "\n".join(lines[max(0, first - 3):first - 1] + lines[last:last + 2])
    return (first, "table", "\n".join(body), rows[0][2], around)


# ───────────── 근거 원문 읽기 ─────────────

def read_sources(paths):
    """발췌집은 '## 근거 n' 단위로, 그 밖의 파일은 통째로 읽는다."""
    by_id, by_name, whole = {}, {}, []
    for p in paths:
        text = Path(p).read_text(encoding="utf-8", errors="replace")
        parts = re.split(r"^##\s*근거\s*(\d+)\s*$", text, flags=re.M)
        for i in range(1, len(parts) - 1, 2):
            n, body = parts[i], parts[i + 1]
            quote = re.search(r"원문\s*발췌:\s*(.*?)(?=^\s*-\s*문서에서|\Z)", body, flags=re.S | re.M)
            by_id[n] = quote.group(1) if quote else body   # 출처 줄의 파일 번호를 원문 숫자로 잡지 않게
            if m := re.search(r"출처:\s*(.+)", body):
                src = m.group(1).split(">")[-1]
                name = re.split(r",\s*(?=\d|[^,]*쪽|표)", src)[0].strip()
                by_name.setdefault(name, []).append(by_id[n])
        if len(parts) == 1:
            by_name.setdefault(Path(p).name, []).append(text)
            whole.append(text)
        else:
            whole.extend(by_id[parts[i]] for i in range(1, len(parts) - 1, 2))
    return by_id, by_name, "\n".join(whole)


def norm(text):
    return re.sub(r"[\s,]", "", text)


def has(form, hay, numeric):
    """숫자는 앞뒤가 다른 숫자에 붙어 있지 않을 때만 같은 값으로 본다('1,200' 속 '200'은 아니다)."""
    if not numeric:
        return form in hay
    return re.search(r"(?<![\d.])" + re.escape(form) + r"(?![\d])", hay) is not None


# ───────────── 뽑아낼 것 ─────────────

UNITS = ["조", "억", "만", "천", "백만", "원", "%", "퍼센트", "%p", "호", "세대", "가구", "명", "건", "개",
         "곳", "회", "차", "년", "월", "일", "㎡", "평", "개월", "시간", "배", "위", "km", "m", "동", "단지", "필지"]
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?\s*(" +
                 "|".join(sorted(map(re.escape, UNITS), key=len, reverse=True)) + r")?")
DATE = re.compile(r"(?<!\d)((?:19|20)\d{2})\s*(?:[.\-/]|년)\s*(\d{1,2})\s*(?:[.\-/]|월)\s*(?:(\d{1,2})\s*(?:일|\.)?)?")
NAME = re.compile(r"「([^」]{2,40})」|『([^』]{2,40})』|‘([^’]{2,40})’|“([^”]{2,40})”")


def date_forms(y, m, d):
    m, d2 = int(m), int(d) if d else None
    forms = [f"{y}.{m}.", f"{y}.{m:02d}.", f"{y}-{m:02d}", f"{y}년{m}월", f"{y}/{m}", f"{y}.{m}", f"{y}.{m:02d}"]
    if d2:
        forms = [f"{y}.{m}.{d2}", f"{y}.{m:02d}.{d2:02d}", f"{y}-{m:02d}-{d2:02d}", f"{y}년{m}월{d2}일", f"{y}/{m}/{d2}"]
    return [norm(f) for f in forms]


def find_claims(text):
    """(종류, 보이는 글, 찾을 형태들, 단위) 목록."""
    claims, taken = [], []
    clean = _strip_cites(text)
    for m in DATE.finditer(clean):
        claims.append(("날짜", m.group(0).strip(), date_forms(*m.groups()), None))
        taken.append(m.span())
    for m in NUM.finditer(clean):
        if any(a <= m.start() < b for a, b in taken):
            continue
        whole, frac, unit = m.group(1), m.group(2), m.group(3)
        digits = whole.replace(",", "") + (f".{frac}" if frac else "")
        if len(digits.replace(".", "")) < 2 and not unit:
            continue                                   # 한 자리 맨숫자는 번호·순서일 때가 많다
        if re.match(r"^\s*$", clean[:m.start()]) and clean[m.end():m.end() + 1] in ".)":
            continue                                   # 줄 첫머리 번호 '1.' '2)'
        if unit in ("년",) and len(digits) == 4 and not frac:
            forms = [digits]
        else:
            forms = list({digits, f"{int(whole.replace(',', '')):,}" + (f'.{frac}' if frac else '')})
        claims.append(("숫자", m.group(0).strip(), [norm(f) for f in forms], unit))
    for m in NAME.finditer(clean):
        name = next(g for g in m.groups() if g)
        claims.append(("사업명·인용", name, [norm(name)], None))
    return claims


def find_terms(text, terms):
    """이름 앞 글자가 한글이면 다른 낱말의 일부로 본다(예: '집중구역'의 '중구').
    긴 이름에 든 짧은 이름(예: '동대문구' 속 '문구')도 따로 세지 않는다."""
    clean = _strip_cites(text)
    found = []
    for t in sorted(terms, key=len, reverse=True):
        for m in re.finditer(re.escape(t), clean):
            if m.start() and re.match(r"[가-힣]", clean[m.start() - 1]):
                continue
            if any(t in f for f in found):
                continue
            found.append(t)
            break
    return found


# ───────────── 대조 ─────────────

def check(doc_text, source_paths, regions, departments):
    by_id, by_name, whole = read_sources(source_paths)
    whole_n = norm(whole)
    findings = []

    def add(no, level, kind, item, msg):
        findings.append({"line": no, "level": level, "kind": kind, "item": item, "message": msg})

    for blk in blocks(doc_text):
        no, kind, text, skipped = blk[0], blk[1], blk[2], blk[3]
        if skipped or kind == "heading":
            continue
        around = blk[4] if kind == "table" else ""
        ids = cited_ids(text) | cited_ids(around)
        names = cited_names(text) + cited_names(around)
        has_cite = bool(CITE.search(text) or CITE.search(around))
        is_calc = bool(CALC.search(_strip_cites(text)))

        cited_texts = [by_id[i] for i in ids if i in by_id]
        for nm in names:
            for key, bodies in by_name.items():
                if norm(nm) and (norm(nm) in norm(key) or norm(key) in norm(nm)):
                    cited_texts += bodies
        cited_n = norm("\n".join(cited_texts))
        missing_ids = sorted(i for i in ids if i not in by_id)
        if missing_ids and by_id:
            add(no, "🔴", "근거 번호", ", ".join(missing_ids), "발췌집에 이 번호의 근거가 없다")

        claims = find_claims(text)
        terms_here = find_terms(text, regions) + find_terms(text, departments)
        if (claims or terms_here) and not has_cite:
            sample = ", ".join(c[1] for c in claims[:3]) or ", ".join(terms_here[:3])
            add(no, "🔴", "근거 표시", sample, "숫자·이름이 있는데 근거 표시가 없다")

        for ckind, shown, forms, unit in claims:
            numeric = ckind != "사업명·인용"
            in_cited = bool(cited_n) and any(has(f, cited_n, numeric) for f in forms)
            in_any = any(has(f, whole_n, numeric) for f in forms)
            if in_cited:
                if unit and ckind == "숫자" and not any(has(f + norm(unit), cited_n, True) for f in forms) \
                        and not unit_compatible(forms, unit, cited_n):
                    if is_calc:
                        add(no, "🟡", "계산·추정", shown, "원문의 같은 숫자와 단위가 다르다 — 계산·추정값이면 식을 사람이 확인")
                    else:
                        add(no, "🟡", "단위", shown, "숫자는 원문에 있으나 이 단위로는 없다 — 단위·기준을 확인")
                else:
                    add(no, "✅", ckind, shown, "인용한 근거 원문에 있음")
            elif in_any:
                level = "🟡"
                msg = "원문에 있지만 인용한 근거가 아닌 곳에 있다" if cited_n else "원문에 있음(인용한 근거 번호가 없어 어디서 왔는지는 확인 못 함)"
                add(no, level, ckind, shown, msg)
            elif is_calc and ckind == "숫자":
                add(no, "🟡", "계산·추정", shown, "원문에 없는 계산·추정값 — 식과 입력값을 사람이 확인")
            else:
                add(no, "🔴", ckind, shown, "근거 원문에서 찾지 못함")

        for label, terms in (("지역명", regions), ("부서명", departments)):
            for t in find_terms(text, terms):
                if cited_n:
                    if norm(t) in cited_n:
                        add(no, "✅", label, t, "인용한 근거 원문에 있음")
                        continue
                    others = [o for o in terms if o != t and norm(o) in cited_n]
                    if others:
                        add(no, "🔴", label, t, f"인용한 근거 원문에는 '{'·'.join(others[:3])}'만 있다")
                    elif norm(t) in whole_n:
                        add(no, "🟡", label, t, "원문에 있지만 인용한 근거가 아닌 곳에 있다")
                    else:
                        add(no, "🔴", label, t, "근거 원문에서 찾지 못함")
                elif norm(t) not in whole_n:
                    add(no, "🔴", label, t, "근거 원문에서 찾지 못함")
    return findings


SCALE = {"조": 10**12, "억": 10**8, "만": 10**4, "천": 10**3, "백만": 10**6}


def unit_compatible(forms, unit, hay):
    """'1,234억'을 원문 '123,400백만원'처럼 다른 돈 단위로 적은 경우는 같은 값으로 본다."""
    if unit not in SCALE:
        return False
    for f in forms:
        try:
            value = float(f) * SCALE[unit]
        except ValueError:
            continue
        for u, s in SCALE.items():
            if u == unit:
                continue
            v = value / s
            cand = f"{int(v):,}" if v == int(v) else f"{v:,.1f}".rstrip("0").rstrip(".")
            if norm(cand) + u in hay:
                return True
    return False


# ───────────── 보고서 ─────────────

def report(doc, sources, findings):
    red = [f for f in findings if f["level"] == "🔴"]
    yellow = [f for f in findings if f["level"] == "🟡"]
    ok = [f for f in findings if f["level"] == "✅"]
    lines = [
        f"# 기계 검증: {Path(doc).name}",
        "",
        f"> 대상: `{doc}` · 대조한 원문: " + ", ".join(f"`{s}`" for s in sources),
        f"> 🔴 {len(red)} · 🟡 {len(yellow)} · ✅ {len(ok)} — 🔴는 고치거나 근거를 단 뒤 다시 돌린다. 🟡는 랑랑별·사람이 뜻을 확인한다.",
        "> 이 검증은 글자 대조만 한다. 숫자가 원문에 있어도 다른 뜻(약정/집행, 호/세대)으로 쓰였는지는 모른다.",
        "",
        "| 표시 | 줄 | 종류 | 항목 | 내용 |",
        "|---|---|---|---|---|",
    ]
    for f in sorted(findings, key=lambda f: ("🔴🟡✅".index(f["level"]), f["line"])):
        item = f["item"].replace("|", "\\|")
        lines.append(f"| {f['level']} | {f['line']} | {f['kind']} | {item} | {f['message']} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("doc")
    ap.add_argument("sources", nargs="+")
    ap.add_argument("--out")
    ap.add_argument("--json", action="store_true", help="보고서 대신 JSON을 표준출력으로")
    ap.add_argument("--config", help="설정 파일(기본: uijeong/config.local.json, 없으면 config.example.json)")
    args = ap.parse_args(argv)

    cfg = load_config(args.config)
    regions = cfg.get("check", {}).get("regions", [])
    departments = cfg.get("check", {}).get("departments", [])
    findings = check(Path(args.doc).read_text(encoding="utf-8"), args.sources, regions, departments)

    if args.json:
        print(json.dumps(findings, ensure_ascii=False, indent=1))
    else:
        out = Path(args.out) if args.out else Path(args.doc).with_suffix(".기계검증.md")
        out.write_text(report(args.doc, args.sources, findings), encoding="utf-8")
        red = sum(f["level"] == "🔴" for f in findings)
        yellow = sum(f["level"] == "🟡" for f in findings)
        print(f"🔴 {red} · 🟡 {yellow} · ✅ {sum(f['level'] == '✅' for f in findings)}")
        print(f"REPORT: {out}")
    return 1 if any(f["level"] == "🔴" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
