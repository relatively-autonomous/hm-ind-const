"""Record the official PDF page of every rule quote in data/rule_pages.json.

Needs `pip install pypdf`.  Downloads the 2026 edition listed in
data/MANIFEST.json (coi2026.pdf), checks its sha256, extracts each page's text,
and for every rule in data/rules/<art>.json looks for the quote's letters
(Unicode NFKC, a-z only) inside the provision's page range from
data/today.jsonl: first the whole quote (up to 120 letters), then shorter
leading fragments down to 8 letters.  The page where the quote starts is
recorded: {art_id: [page_for_rule_0, page_for_rule_1, ...]}.

  python tools/rule_pages.py
"""
import hashlib
import json
import re
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def alpha(s):
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[^a-z]", "", s)


def main():
    manifest = json.load(open(ROOT / "data" / "MANIFEST.json", encoding="utf8"))
    entry = next(x for x in manifest if x["file"] == "coi2026.pdf")
    pdf = ROOT / "build" / "coi2026.pdf"
    pdf.parent.mkdir(exist_ok=True)
    if not pdf.exists() or hashlib.sha256(pdf.read_bytes()).hexdigest() != entry["sha256"]:
        print("downloading", entry["url"])
        urllib.request.urlretrieve(entry["url"], pdf)
    assert hashlib.sha256(pdf.read_bytes()).hexdigest() == entry["sha256"], "sha256 mismatch"
    from pypdf import PdfReader
    reader = PdfReader(str(pdf))
    pages = [alpha(p.extract_text() or "") for p in reader.pages]
    rows = {r["id"]: r for r in map(json.loads, open(ROOT / "data" / "today.jsonl", encoding="utf8")) if "words" in r}
    out, missing = {}, []
    for f in sorted((ROOT / "data" / "rules").glob("*.json")):
        art = f.stem
        rules = json.load(open(f, encoding="utf8")).get("rules", [])
        start, end = rows[art]["pages"]
        pgs = []
        for i, r in enumerate(rules):
            ca = alpha(r["q"])
            page = None
            for L in (min(len(ca), 120), 80, 50, 32, 20, 12, 8):
                if L > len(ca):
                    continue
                pref = ca[:L]
                hits = [p + 1 for p in range(start - 1, end) if pref in pages[p]]
                if hits:
                    page = hits[0]
                    break
            if page is None:
                missing.append((art, i, r["q"][:70]))
            pgs.append(page)
        out[art] = pgs
    if missing:
        raise SystemExit(f"could not locate {len(missing)} rules: {missing[:10]}")
    (ROOT / "data" / "rule_pages.json").write_text(json.dumps(out, ensure_ascii=False, indent=0) + "\n", "utf8", newline="\n")
    print(len(out), "articles;", sum(len(v) for v in out.values()), "rules ->", ROOT / "data" / "rule_pages.json")


if __name__ == "__main__":
    main()
