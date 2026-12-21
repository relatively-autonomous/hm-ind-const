"""Build the Hyvmind five-node graph of the Constitution of India.

The graph is a single curation, `Constitution of India (v1)`, holding:
  * the Preamble: swarm `Preamble (v1)`, 15 locations `Preamble.1 (v1)` ..
    `Preamble.15 (v1)` (one law token each, named after the chunk text plus
    ` (v1)`, no `content` attribute), the 7 Preamble rules as interpretations;
  * Parts I..XXII (incl. IVA, IXA, IXB, XIVA): one swarm per Part
    (`Part {roman}. {Title} (v1)`), each article a location
    (`Article 19. Protection of ... (v1)`), each clause a law token
    (`19(1)(a) (v1)`, its exact words in `content`), and each rule from
    data/rules/<art>.json an interpretation token
    (`Automated Interpretation 1..n (v1)`); omitted articles and clauses are
    kept, from their last in-force text;
  * the Schedules: swarm `Schedules (v1)`, 12 locations (`1st Schedule (v1)` ..
    `12th Schedule (v1)`), every entry/subclause a law token
    (`Part B.4.(1) (v1)`, `List I.1 (v1)`, `1.(a) (v1)`, ...), its exact words
    in `content`.

Outputs:

  data/graph.json                  the five-node graph in Hyvmind's read shape
                                   (interpretation tokens and law tokens carry sources)
  build/graph/                     the markdown folder tree (inspect by hand); each
                                   law-token folder has `_sources.md` when it has sources
  constitution-of-india.zip        the same tree zipped for Hyvmind's
                                   SourcesView "import graph" (parseSourceGraphZip),
                                   committed at the repo root as the downloadable v1

Node names are versioned: every node ends with " (v1)".  Anyone extending the
graph changes the version number of the swarm they modify.

Run:

  python tools/graph.py           rebuild data/graph.json, build/graph/ and the zip
  python tools/graph.py --serve   rebuild, then serve the local hyvmind graph UI
                                  (graph-ui/, built to build/graph-ui/) and
                                  /graph.json on localhost:8765
"""
import bisect
import json
import mimetypes
import os
import re
import sys
import zipfile
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from replay import Book, Bad, CORE, core  # noqa: E402
from gen_lean import versions  # noqa: E402

CURATION = "Constitution of India (v1)"
PREAMBLE_SWARM = "Preamble (v1)"
SCHEDULES_SWARM = "Schedules (v1)"
PARTS = [
    ("I", "The Union and Its Territory"),
    ("II", "Citizenship"),
    ("III", "Fundamental Rights"),
    ("IV", "Directive Principles of State Policy"),
    ("IVA", "Fundamental Duties"),
    ("V", "The Union"),
    ("VI", "The States"),
    ("VII", "The States in Part B of the First Schedule"),
    ("VIII", "The Union Territories"),
    ("IX", "The Panchayats"),
    ("IXA", "The Municipalities"),
    ("IXB", "The Co-operative Societies"),
    ("X", "The Scheduled and Tribal Areas"),
    ("XI", "Relations Between the Union and the States"),
    ("XII", "Finance, Property, Contracts and Suits"),
    ("XIII", "Trade, Commerce and Intercourse Within the Territory of India"),
    ("XIV", "Services Under the Union and the States"),
    ("XIVA", "Tribunals"),
    ("XV", "Elections"),
    ("XVI", "Special Provisions Relating to Certain Classes"),
    ("XVII", "Official Language"),
    ("XVIII", "Emergency Provisions"),
    ("XIX", "Miscellaneous"),
    ("XX", "Amendment of the Constitution"),
    ("XXI", "Temporary, Transitional and Special Provisions"),
    ("XXII", "Short Title, Commencement, Authoritative Text in Hindi and Repeals"),
]
PREAMBLE_CHUNKS = [
    "WE, THE PEOPLE OF INDIA,",
    "having solemnly resolved to constitute India into a",
    "SOVEREIGN",
    "SOCIALIST",
    "SECULAR",
    "DEMOCRATIC",
    "REPUBLIC",
    "and to secure to all its citizens:",
    "JUSTICE, social, economic and political;",
    "LIBERTY of thought, expression, belief, faith and worship;",
    "EQUALITY of status and of opportunity; and to promote among them all",
    "FRATERNITY assuring the dignity of the individual and the unity and integrity of the Nation;",
    "IN OUR CONSTITUENT ASSEMBLY",
    "this twenty-sixth day of November, 1949,",
    "do HEREBY ADOPT, ENACT AND GIVE TO OURSELVES THIS CONSTITUTION.",
]
CREATOR = "leanvidhan"
CREATED_AT = 0
PDF_URL = "https://www.legislative.gov.in/static/uploads/2025/07/c9fe9c9b6840524844316f74bb1c556c.pdf"
RULE_PAGES = json.load(open(ROOT / "data" / "rule_pages.json", encoding="utf8"))

# ---------------------------------------------------------------------------
# Names: Title Case for swarms and locations
# ---------------------------------------------------------------------------

MINOR = {"a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into", "nor",
         "of", "on", "onto", "or", "over", "per", "so", "the", "to", "up", "upon",
         "via", "with", "within", "without"}
KEEP_UPPER_AFTER = {"part", "schedule"}


def _tc_core(core, first, prev_lower):
    low = core.lower()
    if low == "etc":
        return "etc"
    if low in MINOR and not first:
        if len(low) == 1 and prev_lower in KEEP_UPPER_AFTER:
            return low.upper()
        return low
    if "-" in core:
        parts = core.split("-")
        out = []
        for i, p in enumerate(parts):
            out.append(_tc_core(p, first and i == 0, parts[i - 1].lower() if i else prev_lower))
        return "-".join(out)
    return core[:1].upper() + core[1:].lower()


def _tc_word(w, first, prev_lower):
    m = re.match(r"^(.*?)([.,;:]+)?$", w)
    core, trail = m.group(1), m.group(2) or ""
    if not core:
        return w
    out = _tc_core(core, first, prev_lower)
    if core.lower() == "etc" and not trail.startswith("."):
        trail = "." + trail
    return out + trail


def titlecase(text):
    text = re.sub(r"\s+", " ", text.strip())
    words = text.split(" ")
    out, prev = [], ""
    for i, w in enumerate(words):
        out.append(_tc_word(w, i == 0, prev))
        prev = re.sub(r"[^A-Za-z]", "", w).lower()
    return " ".join(out)


NAME_TRANS = str.maketrans({'"': "'", "/": "-", "\\": "-", ":": ";", "*": "", "?": "", "<": "", ">": "", "|": "-", "@": "-"})


TITLE_FIXES = {
    "238": "The States in Part B of the First Schedule",  # the print prints the title without "238."
}


def location_name(art, title):
    title = TITLE_FIXES.get(art, title)
    return f"Article {art}. {titlecase(title)}".translate(NAME_TRANS)


def safe_name(name):
    if not name or name != name.strip():
        raise ValueError(f"bad node name: {name!r}")
    if name.startswith("_"):
        raise ValueError(f"name starts with _: {name!r}")
    if re.search(r'[\\/:*?"<>|@\x00-\x1f]', name):
        raise ValueError(f"name has forbidden character: {name!r}")
    if name in (".", ".."):
        raise ValueError(f"bad node name: {name!r}")
    return name


# ---------------------------------------------------------------------------
# Clause parser: article text -> law tokens (citations), line owners, overrides
# ---------------------------------------------------------------------------

ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x",
         "xi", "xii", "xiii", "xiv", "xv", "xvi", "xvii", "xviii", "xix", "xx"]
ROMANSET = set(ROMAN)
NUM = re.compile(r"^\d+[A-Z]?$")
ALPHA = re.compile(r"^[a-z]$")
ALPHAWORD = re.compile(r"^[a-z]+$")
MARK = re.compile(r"^\(([0-9]+[A-Z]?|[a-z]+)\)\s*")
CAND = re.compile(r"\(([0-9]+[A-Z]?|[a-z]+)\)\s+")
BAD_PREV = {"clause", "clauses", "sub-clause", "sub-clauses", "article", "articles",
            "section", "sections", "sub-section", "sub-sections", "paragraph", "paragraphs",
            "sub-paragraph", "sub-paragraphs", "part", "schedule", "chapter", "list", "entry", "item",
            "rule", "rules", "order", "act", "regulation", "explanation", "proviso"}


def next_alpha(c):
    return chr(ord(c) + 1) if len(c) == 1 and "a" <= c < "z" else None


def roman_next(lab):
    if lab in ROMAN and ROMAN.index(lab) + 1 < len(ROMAN):
        return ROMAN[ROMAN.index(lab) + 1]
    return None


class Parser:
    def __init__(self, art):
        self.art = art
        self.tokens = []
        self.stack = []
        self.root = None
        self._cites = set()

    def new_token(self, lab, parent, depth, kind):
        cite = (parent["cite"] if parent else self.art) + (f"({lab})" if lab is not None else "")
        if cite in self._cites:
            raise ValueError(f"duplicate citation {cite} in article {self.art}")
        self._cites.add(cite)
        t = {"art": self.art, "label": lab, "parent": parent, "depth": depth, "cite": cite, "kind": kind, "pieces": []}
        self.tokens.append(t)
        return t

    def add_root(self):
        if self.root is None:
            self.root = self.new_token(None, None, 0, "root")
            self.stack = [self.root]
        return self.root

    def place(self, lab, context_end=None):
        if NUM.match(lab):
            self.stack = []
            parent = self.root
            depth = (parent["depth"] + 1) if parent else 1
            t = self.new_token(lab, parent, depth, "num")
            self.stack.append(t)
            return t
        top = self.stack[-1] if self.stack else None
        if (lab == "i" and top and top["kind"] == "alpha" and next_alpha(top["label"]) == "i"
                and context_end is not None and context_end.rstrip().endswith(("-", ":", "\u2013", "\u2014"))):
            t = self.new_token(lab, top, top["depth"] + 1, "roman")
            self.stack.append(t)
            return t
        alpha_like = bool(ALPHA.match(lab)) or bool(ALPHAWORD.match(lab)) and lab not in ROMANSET
        for i in range(len(self.stack) - 1, -1, -1):
            N = self.stack[i]
            if N["kind"] == "alpha" and alpha_like and N["label"]:
                single_next = bool(ALPHA.match(lab)) and bool(ALPHA.match(N["label"])) and next_alpha(N["label"]) == lab
                if single_next or len(lab) > 1 or len(N["label"]) > 1:
                    del self.stack[i:]
                    t = self.new_token(lab, N["parent"], N["depth"], "alpha")
                    self.stack.append(t)
                    return t
            if N["kind"] == "roman" and lab in ROMANSET and roman_next(N["label"]) == lab:
                del self.stack[i:]
                t = self.new_token(lab, N["parent"], N["depth"], "roman")
                self.stack.append(t)
                return t
        if alpha_like:
            if top is not None and top["kind"] == "alpha" and lab == "i":
                t = self.new_token(lab, top, top["depth"] + 1, "roman")
                self.stack.append(t)
                return t
            parent = top if top is not None else self.root
            depth = (parent["depth"] + 1) if parent else 1
            t = self.new_token(lab, parent, depth, "alpha")
            self.stack.append(t)
            return t
        if lab in ROMANSET:
            parent = top if top is not None else self.root
            depth = (parent["depth"] + 1) if parent else 1
            t = self.new_token(lab, parent, depth, "roman")
            self.stack.append(t)
            return t
        raise ValueError(f"cannot place marker ({lab}) in article {self.art}")

    def next_expected(self):
        exp = set()
        nums = [t["label"] for t in self.tokens if t["kind"] == "num"]
        if nums:
            last = nums[-1]
            m = re.match(r"(\d+)([A-Z]?)$", last)
            num, suf = int(m.group(1)), m.group(2)
            if suf == "":
                exp.add(f"{num + 1}")
                exp.add(f"{num}A")
            else:
                exp.add(f"{num}{chr(ord(suf) + 1)}")
                exp.add(f"{num + 1}")
        else:
            exp.add("1")
        top = self.stack[-1] if self.stack else None
        if top is None or top["kind"] == "root":
            exp.add("a")
        elif top["kind"] == "alpha":
            na = next_alpha(top["label"])
            if na:
                exp.add(na)
            exp.add("i")
        elif top["kind"] == "num":
            exp.add("a")
        elif top["kind"] == "roman":
            rn = roman_next(top["label"])
            if rn:
                exp.add(rn)
            par = top["parent"]
            if par and par["kind"] == "alpha":
                na = next_alpha(par["label"])
                if na:
                    exp.add(na)
        return exp


def parse_lines(art, lines):
    """Parse an article whose print paragraphs are already separate lines.
    Returns (Parser, owners) where owners[i] is the token that owns line i.
    Each token's own words are accumulated in token["pieces"]."""
    p = Parser(art)
    nonempty = [i for i, l in enumerate(lines) if l.strip()]
    if not nonempty:
        return p, {}
    owners = {}
    if not any(MARK.match(l) for l in lines):
        r = p.add_root()
        for i in nonempty:
            owners[i] = r
            r["pieces"].append(lines[i].strip())
        return p, owners
    if not MARK.match(lines[nonempty[0]]):
        p.add_root()
    last_owner = p.root
    prev_line = ""
    for i, l in enumerate(lines):
        if not l.strip():
            continue
        pos = 0
        marks = []
        m0 = MARK.match(l)
        if m0 and NUM.match(m0.group(1)) and f"{art}({m0.group(1)})" in p._cites:
            # a wrapped line starting "(1) of article 317.": continuation, not a new clause
            m0 = None
        if m0 is None and MARK.match(l):
            owners[i] = last_owner
            owners[i]["pieces"].append(l.strip())
            prev_line = l
            continue
        while True:
            m = MARK.match(l[pos:])
            if not m:
                break
            ctx = prev_line if pos == 0 else l[:pos]
            tok = p.place(m.group(1), context_end=ctx)
            marks.append((pos, pos + m.end(), tok))
            pos += m.end()
        if marks:
            for j, (st, en, tok) in enumerate(marks):
                nxt = marks[j + 1][0] if j + 1 < len(marks) else len(l)
                seg = l[en:nxt].strip()
                if seg:
                    tok["pieces"].append(seg)
            owners[i] = marks[-1][2]
            last_owner = marks[-1][2]
        else:
            owners[i] = last_owner
        prev_line = l
    bycite = {t["cite"]: t for t in p.tokens}
    pos_of = {id(t): k for k, t in enumerate(p.tokens)}

    def later_sibling(P, T):
        k = pos_of[id(T)]
        return any(x["parent"] is P for x in p.tokens[k + 1:])

    for i, l in enumerate(lines):
        if not l.strip() or MARK.match(l):
            continue
        ov = override_cite(art, l)
        if ov:
            if ov not in bycite:
                raise ValueError(f"override citation {ov} missing in article {art}")
            owners[i] = bycite[ov]
        else:
            T = owners[i]
            P = T["parent"] if T is not None else None
            if P is not None and l.lstrip().startswith("Explanation"):
                owners[i] = P
            elif P is not None and not later_sibling(P, T):
                lead = (P["pieces"][0] if P["pieces"] else "").rstrip()
                if lead.endswith(("-", ":", "\u2013", "\u2014")):
                    owners[i] = P
        owners[i]["pieces"].append(l.strip())
    return p, owners


def parse_inline(art, text):
    """Parse a replayed text whose markers are inline (omitted articles and
    historical snapshots).  Each token's own words go to token["pieces"]."""
    p = Parser(art)
    text = re.sub(r"\s+", " ", text.strip())
    pos = 0
    marks = []
    while pos < len(text):
        exp = p.next_expected() if (p.tokens or p.root) else {"1"}
        found = None
        for m in CAND.finditer(text, pos):
            lab = m.group(1)
            if lab not in exp:
                continue
            st = m.start()
            if st > 0 and text[st - 1].isalnum():
                continue
            before = text[:st].rstrip()
            pm = re.search(r"([A-Za-z-]+)$", before)
            if pm and pm.group(1).lower() in BAD_PREV:
                continue
            found = m
            break
        if not found:
            break
        tok = p.place(found.group(1))
        marks.append((found.start(), found.end(), tok))
        pos = found.end()
    if not marks:
        if text:
            r = p.add_root()
            r["pieces"].append(text)
        return p
    for j, (st, en, tok) in enumerate(marks):
        nxt = marks[j + 1][0] if j + 1 < len(marks) else len(text)
        seg = text[en:nxt].strip()
        if seg:
            tok["pieces"].append(seg)
    return p


def token_text(tok):
    return re.sub(r"\s+", " ", " ".join(tok["pieces"])).strip()


def fill_from_history(art, version, tokens):
    """Tokens left wordless by today's print (omitted clauses like 19(1)(f) and
    371(1)) take their last words from an earlier replay snapshot."""
    empty = [t for t in tokens if not token_text(t)]
    if not empty:
        return
    states = list(reversed(version.get("snaps") or []))
    if version.get("adopted"):
        states.append(version["adopted"])
    for snap in states:
        if not snap:
            continue
        try:
            sp = parse_inline(art, snap)
        except ValueError:
            continue
        got = {t["cite"]: token_text(t) for t in sp.tokens if token_text(t)}
        rest = []
        for t in empty:
            if got.get(t["cite"]):
                t["pieces"].append(got[t["cite"]])
            else:
                rest.append(t)
        empty = rest
        if not empty:
            return


# Continuation paragraphs whose owner is not simply the previous marker:
# (article, line prefix, citation).  Every other unmarked line belongs to the
# previous line's token, and a lead-in before the first marker is the article
# token itself.
OVERRIDES = [
    ("31A", "shall be deemed to be void", "31A(1)"),
    ("31A", "Provided that where such law is a law made", "31A(1)"),
    ("31A", "Provided further that where any law makes", "31A(1)"),
    ("368", "the amendment shall also require", "368(2)"),
    ("33", "be restricted or abrogated", "33"),
    ("369", "but any law made by Parliament", "369"),
    ("371D", "shall be deemed to be illegal or void", "371D(9)"),
    ("371G", "Provided that nothing in this clause shall apply", "371G(a)"),
    ("15", "Explanation.-For the purposes of this article", "15(6)"),
    ("25", "Explanation I.", "25(2)"),
    ("25", "Explanation II.", "25(2)"),
    ("372", "Explanation I.", "372(3)"),
    ("372", "Explanation II.", "372(3)"),
    ("372", "Explanation III.", "372(3)"),
    ("372", "Explanation IV.", "372(3)"),
    ("370", "Explanation.-For the purposes of this article", "370(1)"),
    ("370", "Provided that no such order which relates to the matters specified", "370(1)(d)"),
    ("370", "Provided further that no such order which relates to matters other", "370(1)(d)"),
    ("124A", "Provided that one of the eminent person", "124A(1)(d)"),
    ("124A", "Provided further that an eminent person", "124A(1)(d)"),
    ("35", "Explanation.-In this article", "35"),
]


def override_cite(art, line):
    for oa, pref, cite in OVERRIDES:
        if oa == art and line.startswith(pref):
            return cite
    return None


def analyse_article(art, version):
    """Return (tokens, assign, rules) for an article.

    version is the dict from gen_lean.versions().  For an article in force the
    tokens come from today's text; for an omitted article from its last text
    before the omitting edit (the last replay snapshot, or the 1949 text).
    Each token carries in token["text"] its own exact words."""
    today = version.get("today")
    if today is not None:
        lines = today.split("\n")
        parser, owners = parse_lines(art, lines)
        tokens = parser.tokens
        for t in tokens:
            t["text"] = token_text(t)
        fill_from_history(art, version, tokens)
        for t in tokens:
            t["text"] = token_text(t)
        rule_file = ROOT / "data" / "rules" / f"{art}.json"
        rules = json.load(open(rule_file, encoding="utf8")).get("rules", []) if rule_file.exists() else []
        starts, pos = [], 0
        for l in lines:
            starts.append(pos)
            pos += len(l) + 1
        # rule quotes match by letters/digits/parentheses only (rules carry their
        # own punctuation/casing); map core indices back to character offsets
        core_idx = [i for i, ch in enumerate(today) if ch.isascii() and CORE.match(ch.lower())]
        ct = core(today)
        assign = defaultdict(list)  # cite -> [rule index, ...]
        for i, r in enumerate(rules):
            cq = core(r["q"])
            k = ct.find(cq) if cq else -1
            if k < 0:
                raise ValueError(f"rule {i} of article {art}: quote not found: {r['q'][:60]!r}")
            p = core_idx[k]
            li = bisect.bisect_right(starts, p) - 1
            tok = owners.get(li)
            if tok is None:
                raise ValueError(f"rule {i} of article {art}: no token owns line {li}")
            assign[tok["cite"]].append(i)
        return tokens, assign, rules
    last = next((s for s in reversed(version.get("snaps") or []) if s is not None), None)
    if last is None:
        last = version.get("adopted")
    if not last:
        # never in force (e.g. 268A): location with no law tokens
        return [], {}, []
    parser = parse_inline(art, last)
    tokens = parser.tokens
    for t in tokens:
        t["text"] = token_text(t)
    return tokens, {}, []


# ---------------------------------------------------------------------------
# Schedules: S1..S12 -> law tokens (entries and subclauses)
# ---------------------------------------------------------------------------

SCHEDULES = [(f"S{i}", f"{i}{'th' if 10 < i % 100 < 14 else {1: 'st', 2: 'nd', 3: 'rd'}.get(i % 10, 'th')} Schedule") for i in range(1, 13)]


class ScheduleParser(Parser):
    """Subclause parser for a schedule entry: numeric markers (1) hang off the
    entry with a dot, e.g. Part B.4.(1); deeper markers append directly."""

    def new_token(self, lab, parent, depth, kind):
        if lab is None:
            cite = self.art
        elif parent is self.root:
            cite = f"{self.art}.({lab})"
        else:
            cite = (parent["cite"] if parent else self.art) + f"({lab})"
        if cite in self._cites:
            raise ValueError(f"duplicate citation {cite} in schedule entry {self.art}")
        self._cites.add(cite)
        t = {"art": self.art, "label": lab, "parent": parent, "depth": depth, "cite": cite, "kind": kind, "pieces": []}
        self.tokens.append(t)
        return t


def parse_entry_subclauses(entry_cite, entry_text):
    """Split one schedule entry into its subclauses.  Returns tokens with text."""
    p = ScheduleParser(entry_cite)
    root = p.add_root()
    text = re.sub(r"\s+", " ", entry_text).strip()
    pos, marks = 0, []
    while pos < len(text):
        exp = p.next_expected()
        found = None
        for m in CAND.finditer(text, pos):
            lab = m.group(1)
            if lab not in exp:
                continue
            st = m.start()
            if st > 0 and text[st - 1].isalnum():
                continue
            before = text[:st].rstrip()
            pm = re.search(r"([A-Za-z-]+)$", before)
            if pm and pm.group(1).lower() in BAD_PREV:
                continue
            found = m
            break
        if not found:
            break
        tok = p.place(found.group(1))
        marks.append((found.start(), found.end(), tok))
        pos = found.end()
    if not marks:
        root["pieces"].append(text)
    else:
        pre = text[:marks[0][0]].strip()
        if pre:
            root["pieces"].append(pre)
        for j, (st, en, tok) in enumerate(marks):
            nxt = marks[j + 1][0] if j + 1 < len(marks) else len(text)
            seg = text[en:nxt].strip()
            if seg:
                tok["pieces"].append(seg)
    for t in p.tokens:
        t["text"] = token_text(t)
    return p.tokens


SCHED_BAD_PREV = BAD_PREV | {"sub-paragraphs", "sub-paragraph", "sub-section", "sub-sections"}


def _find_sections(sid, text, rows):
    """Return list of (prefix, body_search_start, body_end).  Empty prefix = no part."""
    if sid == "S1":
        heads = [(m.start(), m.end(), "I") for m in re.finditer(r"(?<![A-Za-z])I\.\s+THE\s+STATES\b", text)]
        heads += [(m.start(), m.end(), "II") for m in re.finditer(r"(?<![A-Za-z])II\.\s+THE\s+UNION\s+TERRITORIES\b", text)]
        heads.sort()
    elif sid in ("S2", "S5"):
        heads = []
        for m in re.finditer(r"\bPART\s+([A-Z])\b", text):
            if m.group(1) in ("A", "B", "C", "D", "E"):
                heads.append((m.start(), m.end(), m.group(1)))
        # keep only headings whose next words are uppercase title text (not body references)
        kept = []
        for hs, he, letter in heads:
            tail = text[he:he + 80].lstrip()
            if tail[:1].isupper() and re.match(r"[A-Z][A-Z ,\-]{3,}", tail):
                kept.append((hs, he, letter))
        heads = kept
    elif sid == "S7":
        heads = [(m.start(), m.end(), m.group(1)) for m in re.finditer(r"List\s+(I{1,3})\s*[-\u2013\u2014]\s*(?:Union|State|Concurrent)\s+List", text)]
    else:
        return [("", 0, len(text))]
    if not heads:
        return [("", 0, len(text))]
    out = []
    for k, (hs, he, lab) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(text)
        if sid in ("S2", "S5"):
            prefix = f"Part {lab}."
        elif sid == "S7":
            prefix = f"List {lab}."
        else:
            prefix = f"Part {lab}."
        out.append((prefix, he, end))
    return out


SCHED_TOP_BAD = {"paragraph", "paragraphs", "sub-paragraph", "sub-paragraphs", "article", "articles",
                  "section", "sections", "sub-section", "clause", "clauses", "rule", "rules", "entry",
                  "entries", "item", "items", "order", "act", "sub"}


def _scan_entries(text, start, end, cur_num, cur_suf):
    """Find top-level numbered entries (N.) in text[start:end] in sequence.
    Returns list of (label, marker_start, marker_end)."""
    pat = re.compile(r"(?<![\w.])(\d+)([A-Z]*)\.\s+")
    out = []
    pos = start
    while True:
        found = None
        for m in pat.finditer(text, pos, end):
            num, suf = int(m.group(1)), m.group(2)
            before = text[start:m.start()].rstrip()
            pm = re.search(r"([A-Za-z]+)$", before)
            pw = pm.group(1).lower() if pm else ""
            if pw in SCHED_TOP_BAD:
                continue
            if suf == "":
                ok = num == cur_num + 1 or (cur_num == 0 and num == 1) or (1 <= num - cur_num <= 3 and cur_num > 0)
            else:
                ok = (num == cur_num + 1) or (num == cur_num and suf != cur_suf)
            if not ok:
                continue
            found = (m, num, suf)
            break
        if not found:
            break
        m, num, suf = found
        cur_num, cur_suf = num, suf
        out.append((f"{num}{suf}", m.start(), m.end()))
        pos = m.end()
    return out, cur_num, cur_suf


def parse_schedule(sid, text, row):
    """Return list of (citation, text) law tokens for schedule S1..S12."""
    text = re.sub(r"\s+", " ", text).strip()
    if sid == "S3":
        return parse_schedule_s3(sid, text, row)
    if sid == "S4":
        text = text.replace(" 31 Jammu and Kashmir", " 31. Jammu and Kashmir")
    entries = []  # dicts: cite, label, ms, me, ce, syn
    cur_num, cur_suf = 0, ""
    for prefix, start, end in _find_sections(sid, text, row):
        if sid in ("S1", "S7"):
            cur_num, cur_suf = 0, ""
        marks, new_num, new_suf = _scan_entries(text, start, end, cur_num, cur_suf)
        cur_num, cur_suf = new_num, new_suf
        if not marks:
            continue
        for k, (lab, ms, me) in enumerate(marks):
            ce = marks[k + 1][1] if k + 1 < len(marks) else end
            entries.append({"cite": f"{prefix}{lab}", "label": lab, "ms": ms, "me": me, "ce": ce, "syn": False})
            if k + 1 < len(marks):
                cur = int(re.match(r"\d+", lab).group())
                nxt = int(re.match(r"\d+", marks[k + 1][0]).group())
                if nxt > cur + 1:
                    region = text[me:marks[k + 1][1]]
                    for miss in range(cur + 1, nxt):
                        mm = re.search(r"(?<=\s)%d(?=\s)" % miss, region)
                        if mm:
                            entries[-1]["ce"] = me + mm.start()
                            entries.append({"cite": f"{prefix}{miss}", "label": str(miss),
                                            "ms": None, "me": None, "ce": None, "syn": True})
    toks = []
    for e in entries:
        if e["syn"]:
            toks.append({"cite": e["cite"], "text": ""})
            continue
        body = text[e["me"]:e["ce"]].strip()
        if sid == "S4" and e["cite"] == "31":
            body = re.sub(r"\s*Total\s+233\s*$", "", body).strip()
        if sid == "S9" and e["cite"] == "284":
            k = body.rfind("Explanation:-")
            if k >= 0:
                toks.extend(parse_entry_subclauses(e["cite"], body[:k].strip()))
                toks.append({"cite": "Explanation", "text": body[k + len("Explanation:-"):].strip()})
                continue
        toks.extend(parse_entry_subclauses(e["cite"], body))
    return [(t["cite"], t["text"]) for t in toks]


def parse_schedule_s3(sid, text, row):
    """Third Schedule: roman-numeral sections (I, II, III A, III B, ... VIII)."""
    breaks = row.get("breaks", [])
    line_starts = [0]
    for b in breaks:
        if 0 < b <= len(text):
            line_starts.append(b if text[b - 1] == " " else b - 1)
    line_starts = sorted(set(line_starts))
    heads = []
    cur_roman = None
    for ls in line_starts:
        seg = text[ls:ls + 20]
        lab = None
        mend = None
        m = re.match(r"(VIII|VII|VI|V|IV|III|II|I)(?:\s+([AB]))?(?=\s|$)", seg)
        if m and (ls == 0 or text[ls - 1] == " "):
            cur_roman = m.group(1)
            lab = cur_roman + (m.group(2) or "")
            mend = ls + m.end()
        else:
            m = re.match(r"([AB])(?=\s|$)", seg)
            if m and cur_roman:
                lab = cur_roman + m.group(1)
                mend = ls + m.end()
        if lab is None:
            continue
        if any(h[0] == lab for h in heads):
            continue
        heads.append((lab, ls, mend))
    toks = []
    for k, (lab, hs, he) in enumerate(heads):
        ce = heads[k + 1][1] if k + 1 < len(heads) else len(text)
        body = text[he:ce].strip()
        toks.append({"cite": lab, "text": body})
    return [(t["cite"], t["text"]) for t in toks]


# ---------------------------------------------------------------------------
# Graph construction
# ---------------------------------------------------------------------------

def attr(key, values):
    if isinstance(values, (str, int, float)):
        values = [values]
    return {"key": key, "weightedValues": [{"value": str(v), "weight": 1} for v in values]}


def rule_attributes(r, citation):
    out = [attr("kind", r["k"]), attr("what", r["what"])]
    for k in ("who", "to"):
        if r.get(k):
            out.append(attr(k, r[k]))
    for k in ("if", "when", "unless"):
        if r.get(k):
            out.append(attr(k, r[k]))
    if r.get("num"):
        out.append(attr("num", f"{r['num'][0]} {r['num'][1]}"))
    out.append(attr("citation", citation))
    return out


def rule_body(r):
    what = r["what"].strip()
    text = what[:1].upper() + what[1:]
    if not text.endswith((".", "?", "!", ":")):
        text += "."
    return text


# ---------------------------------------------------------------------------
# Graph construction
# ---------------------------------------------------------------------------

def _new_swarm(graph, name):
    safe_name(name)
    sid = f"{CURATION}@{name}"
    graph["swarms"].append({"id": sid, "name": name, "type": "swarm",
                            "parentId": CURATION, "tags": [], "attributes": [], "sources": [],
                            "creator": CREATOR, "createdAt": CREATED_AT})
    return sid


# The only location carrying attributes in v1: Article 370 is inoperative since
# C.O. 273 (6 August 2019), though the 2026 print still shows its old body.
LOCATION_ATTRIBUTES = {"370": [("status", "inoperative")]}


def _new_location(graph, swarm_id, name, attrs=()):
    name = f"{name} (v1)"
    safe_name(name)
    lid = f"{swarm_id}@{name}"
    graph["locations"].append({"id": lid, "name": name, "type": "location",
                               "parentId": swarm_id, "attributes": [attr(k, v) for k, v in attrs],
                               "sources": [], "creator": CREATOR, "createdAt": CREATED_AT})
    return lid


def _new_law_token(graph, loc_id, name, text):
    name = f"{name} (v1)"
    safe_name(name)
    tid = f"{loc_id}@{name}"
    text = text.strip()
    attrs = [attr("content", text)] if text else []
    graph["lawTokens"].append({"id": tid, "name": name, "type": "lawEntity",
                               "parentId": loc_id, "attributes": attrs, "sources": [],
                               "creator": CREATOR, "createdAt": CREATED_AT})
    return tid


def _add_interps(graph, law_id, cite, rules, idxs, pages):
    for n, ri in enumerate(idxs, 1):
        r = rules[ri]
        page = pages[ri]
        if page is None:
            raise ValueError(f"no page recorded for rule {ri} of {cite}")
        iname = f"Automated Interpretation {n} (v1)"
        iid = f"{law_id}@{iname}"
        url = f"[Constitution of India (2026), p. {page}]({PDF_URL}#page={page})"
        source = {"name": f"Constitution of India (2026), p. {page}",
                  "url": f"{PDF_URL}#page={page}"}
        graph["interpretationTokens"].append({
            "id": iid, "name": iname, "type": "interpEntity", "parentId": law_id,
            "content": rule_body(r), "attributes": rule_attributes(r, cite) + [attr("url", url)],
            "sources": [source], "creator": CREATOR, "createdAt": CREATED_AT})


def attach_law_sources(graph):
    """Set each law token's sources to the unique sources of its interpretations."""
    by_law = defaultdict(list)
    for i in graph["interpretationTokens"]:
        by_law[i["parentId"]].extend(i["sources"])
    for t in graph["lawTokens"]:
        seen = set()
        out = []
        for s in by_law.get(t["id"], []):
            key = (s["name"], s["url"])
            if key not in seen:
                seen.add(key)
                out.append(s)
        t["sources"] = out


def _core_positions(text):
    """(core string, list mapping each core char back to its index in text)."""
    idx = [i for i, ch in enumerate(text) if ch.isascii() and CORE.match(ch.lower())]
    return core(text), idx


def build_preamble(graph, today_words):
    swarm_id = _new_swarm(graph, PREAMBLE_SWARM)
    full = " ".join(PREAMBLE_CHUNKS)
    assert full == today_words, "PREAMBLE_CHUNKS no longer match the Preamble text"
    starts, pos = [], 0
    for ch in PREAMBLE_CHUNKS:
        starts.append(pos)
        pos += len(ch) + 1
    rules = json.load(open(ROOT / "data" / "rules" / "PREAMBLE.json", encoding="utf8")).get("rules", [])
    pages = RULE_PAGES["PREAMBLE"]
    assert len(pages) == len(rules)
    ct, cidx = _core_positions(full)
    assign = defaultdict(list)
    for i, r in enumerate(rules):
        cq = core(r["q"])
        k = ct.find(cq) if cq else -1
        if k < 0:
            raise ValueError(f"PREAMBLE rule {i}: quote not found: {r['q'][:60]!r}")
        j = bisect.bisect_right(starts, cidx[k]) - 1
        assign[j].append(i)
    total = 0
    for j, chunk in enumerate(PREAMBLE_CHUNKS):
        loc_name = f"Preamble.{j + 1}"
        loc_id = _new_location(graph, swarm_id, loc_name)
        # ':' is a forbidden node-name character; drop the trailing one on chunk 8.
        title = chunk[:-1] if chunk.endswith(":") else chunk
        law_id = _new_law_token(graph, loc_id, title, "")
        _add_interps(graph, law_id, loc_name, rules, assign.get(j, []), pages)
        total += len(assign.get(j, []))
    return total


def build():
    B = Book()
    V = {}
    for a in B.today:
        if a[0] in "SA":
            continue
        try:
            v = versions(B, a)
        except Bad:
            continue
        V[a] = v
    order = [r["id"] for r in map(json.loads, open(ROOT / "data" / "today.jsonl", encoding="utf8")) if "words" in r]
    part_ids = {p: [] for p, _ in PARTS}
    for a in order:
        if a in V and V[a]["part"] in part_ids:
            part_ids[V[a]["part"]].append(a)

    graph = {"revision": 1, "curations": [], "swarms": [], "locations": [],
             "lawTokens": [], "interpretationTokens": [], "edges": []}
    graph["curations"].append({"id": CURATION, "name": CURATION, "type": "curation",
                               "creator": CREATOR, "attributes": [], "sources": [], "createdAt": CREATED_AT})
    total_rules = build_preamble(graph, B.today["PREAMBLE"]["words"])
    for part, title in PARTS:
        swarm_id = _new_swarm(graph, f"Part {part}. {title} (v1)")
        for art in part_ids[part]:
            v = V[art]
            loc_id = _new_location(graph, swarm_id, location_name(art, v["title"]),
                                   LOCATION_ATTRIBUTES.get(art, ()))
            tokens, assign, rules = analyse_article(art, v)
            pages = RULE_PAGES.get(art, [])
            if rules:
                assert len(pages) == len(rules), (art, len(pages), len(rules))
            for tok in tokens:
                cite = tok["cite"]
                law_id = _new_law_token(graph, loc_id, cite, tok["text"])
                _add_interps(graph, law_id, cite, rules, assign.get(cite, []), pages)
                total_rules += len(assign.get(cite, []))
    rows = {r["id"]: r for r in map(json.loads, open(ROOT / "data" / "today.jsonl", encoding="utf8")) if "words" in r}
    sched_swarm = _new_swarm(graph, SCHEDULES_SWARM)
    for sid, loc_name in SCHEDULES:
        loc_id = _new_location(graph, sched_swarm, loc_name)
        for cite, text in parse_schedule(sid, rows[sid]["words"], rows[sid]):
            _new_law_token(graph, loc_id, cite, text)
    attach_law_sources(graph)
    return graph, total_rules


# ---------------------------------------------------------------------------
# Writers and checks
# ---------------------------------------------------------------------------

def write_graph(graph):
    (ROOT / "data" / "graph.json").write_text(
        json.dumps(graph, ensure_ascii=False, indent=1) + "\n", "utf8", newline="\n")


def check_graph(graph):
    ids = set()
    by_type = defaultdict(dict)
    for t in ("curations", "swarms", "locations", "lawTokens", "interpretationTokens"):
        for n in graph[t]:
            if n["id"] in ids:
                raise ValueError(f"duplicate id {n['id']}")
            ids.add(n["id"])
            by_type[t][n["id"]] = n
    for c in graph["curations"]:
        assert c["type"] == "curation" and "parentId" not in c and not c["attributes"]
    for s in graph["swarms"]:
        assert s["type"] == "swarm" and s["parentId"] in by_type["curations"] and not s["attributes"]
        assert s["id"] == f'{CURATION}@{s["name"]}'
    for l in graph["locations"]:
        sw = by_type["swarms"][l["parentId"]]
        assert l["type"] == "location" and l["id"] == f'{sw["id"]}@{l["name"]}'
        for a in l["attributes"]:
            assert a["key"] and a["weightedValues"]
            for w in a["weightedValues"]:
                assert set(w) == {"value", "weight"} and isinstance(w["value"], str)
    for t in graph["lawTokens"]:
        loc = by_type["locations"][t["parentId"]]
        assert t["type"] == "lawEntity" and t["id"] == f'{loc["id"]}@{t["name"]}'
        for a in t["attributes"]:
            assert a["key"] == "content" and len(a["weightedValues"]) == 1
            assert set(a["weightedValues"][0]) == {"value", "weight"}
    for i in graph["interpretationTokens"]:
        tok = by_type["lawTokens"][i["parentId"]]
        assert i["type"] == "interpEntity" and i["id"] == f'{tok["id"]}@{i["name"]}'
        assert i["attributes"], i["id"]
        assert [a["key"] for a in i["attributes"]].count("url") == 1
        for a in i["attributes"]:
            assert a["key"] and a["weightedValues"]
            for w in a["weightedValues"]:
                assert set(w) == {"value", "weight"} and isinstance(w["value"], str)
        u = next(a for a in i["attributes"] if a["key"] == "url")["weightedValues"][0]["value"]
        assert u.startswith("[Constitution of India (2026), p. ") and u.endswith("](" + PDF_URL + "#page=") is False
        assert PDF_URL + "#page=" in u and u.endswith(")")
        assert len(i.get("sources", [])) == 1, i["id"]
        src = i["sources"][0]
        assert set(src) == {"name", "url"} and src["url"] == u[u.rindex("](") + 2:-1], i["id"]
    return True


def frontmatter(attrs):
    def q(v):
        return json.dumps(v, ensure_ascii=False)
    lines = ["---"]
    for a in attrs:
        vals = [w["value"] for w in a["weightedValues"]]
        if a["key"] in ("if", "unless"):
            lines.append(f"{a['key']}: {q(vals)}")
        else:
            assert len(vals) == 1
            lines.append(f"{a['key']}: {q(vals[0])}")
    lines.append("---")
    return "\n".join(lines) + "\n"


def write_tree_and_zip(graph):
    out = ROOT / "build" / "graph"
    if out.exists():
        import shutil
        shutil.rmtree(out)
    root = out / CURATION
    root.mkdir(parents=True)
    interps = defaultdict(list)
    for i in graph["interpretationTokens"]:
        interps[i["parentId"]].append(i)
    swarms = {s["id"]: s for s in graph["swarms"]}
    locs = {l["id"]: l for l in graph["locations"]}
    for s in graph["swarms"]:
        (root / s["name"]).mkdir(parents=True)
    for l in graph["locations"]:
        sw = swarms[l["parentId"]]
        d = root / sw["name"] / l["name"]
        d.mkdir(parents=True)
        if l["attributes"]:
            (d / "_attributes.md").write_text(frontmatter(l["attributes"]), "utf8", newline="\n")
    for t in graph["lawTokens"]:
        loc = locs[t["parentId"]]
        sw = swarms[loc["parentId"]]
        d = root / sw["name"] / loc["name"] / t["name"]
        d.mkdir(parents=True, exist_ok=True)
        if t["attributes"]:
            (d / "_attributes.md").write_text(frontmatter(t["attributes"]), "utf8", newline="\n")
        if t["sources"]:
            lines = [f"[{s['name']}]({s['url']})" for s in t["sources"]]
            (d / "_sources.md").write_text("\n".join(lines) + "\n", "utf8", newline="\n")
        for i in interps.get(t["id"], []):
            md = frontmatter(i["attributes"]) + "\n" + i["content"].rstrip("\n") + "\n"
            (d / f"{i['name']}.md").write_text(md, "utf8", newline="\n")
    zp = ROOT / "constitution-of-india.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as zf:
        for base, dirs, files in os.walk(out):
            dirs.sort()
            files.sort()
            rel = os.path.relpath(base, out)
            parts = [] if rel == "." else rel.split(os.sep)
            arc = "/".join(parts) + "/" if parts else ""
            if arc:
                zi = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
                zi.external_attr = 0o40775 << 16
                zf.writestr(zi, b"")
            for f in files:
                zi = zipfile.ZipInfo(arc + f, date_time=(2026, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o100644 << 16
                zf.writestr(zi, open(os.path.join(base, f), "rb").read())
    return root, zp


# ---------------------------------------------------------------------------
# Local server: the hyvmind graph UI (graph-ui/, built to build/graph-ui)
# plus data/graph.json at /graph.json
# ---------------------------------------------------------------------------

def serve(port=8765):
    graph_path = ROOT / "data" / "graph.json"
    dist = (ROOT / "build" / "graph-ui").resolve()
    if not (dist / "index.html").exists():
        raise SystemExit("build/graph-ui is missing: run `cd graph-ui && pnpm install && pnpm build`")
    index_html = (dist / "index.html")

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path == "/graph.json":
                body, ctype = graph_path.read_bytes(), "application/json; charset=utf-8"
            else:
                f = index_html if path in ("", "/") else (dist / path.lstrip("/")).resolve()
                if f != index_html and dist not in f.parents:
                    self.send_error(404)
                    return
                if not f.is_file():
                    self.send_error(404)
                    return
                body = f.read_bytes()
                ctype = mimetypes.guess_type(str(f))[0] or "application/octet-stream"
                if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
                    ctype += "; charset=utf-8"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    print(f"serving http://localhost:{port}/  (Ctrl-C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def main():
    graph, total_rules = build()
    check_graph(graph)
    write_graph(graph)
    root, zp = write_tree_and_zip(graph)
    print(f"curations: {len(graph['curations'])}, swarms: {len(graph['swarms'])}, "
          f"locations: {len(graph['locations'])}, lawTokens: {len(graph['lawTokens'])}, "
          f"interpretationTokens: {len(graph['interpretationTokens'])} ({total_rules} rules)")
    print(f"wrote {ROOT / 'data' / 'graph.json'}")
    print(f"wrote {root}")
    print(f"wrote {zp}")
    if "--serve" in sys.argv:
        port = 8765
        if "--port" in sys.argv:
            port = int(sys.argv[sys.argv.index("--port") + 1])
        serve(port)


if __name__ == "__main__":
    main()
