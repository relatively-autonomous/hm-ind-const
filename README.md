<p align="center"><a href="https://leanvidhan.kuber.studio"><img src="site/card.png" alt="Livinglaw: India's Constitution, and every amendment to it, as code a computer can check" width="100%"></a></p>

<h1 align="center">Livinglaw</h1>

<p align="center"><b>India's Constitution, and every amendment ever made to it, as code a computer can check.</b><br>
Written in Lean 4, with a language anyone can use to write a law and see what it would change.</p>

<p align="center">
<a href="https://leanvidhan.kuber.studio"><img alt="Site" src="https://img.shields.io/badge/site-leanvidhan.kuber.studio-e8573d?style=flat-square"></a>
<img alt="Lean 4.36" src="https://img.shields.io/badge/Lean-4.36-5b86f0?style=flat-square">
<img alt="16,261 lines of Lean" src="https://img.shields.io/badge/Lean-16%2C261%20lines-23a07d?style=flat-square">
<img alt="415 theorems, 0 sorry" src="https://img.shields.io/badge/theorems-415%2C%200%20sorry-23a07d?style=flat-square">
<a href="LICENSE"><img alt="Apache 2.0" src="https://img.shields.io/badge/licence-Apache%202.0-c48a16?style=flat-square"></a>
</p>

<p align="center">
<a href="https://leanvidhan.kuber.studio">Read the findings</a> ·
<a href="https://leanvidhan.kuber.studio/write/">Write a law</a> ·
<a href="https://leanvidhan.kuber.studio/explore/">Every amendment</a> ·
<a href="https://leanvidhan.kuber.studio/library/">The library of proofs</a> ·
<a href="#use-the-lean">Use the Lean</a>
</p>

---

A law is a set of rules written in ordinary language, so its problems stay hidden until somebody is hurt by one. Mathematicians now write problems in Lean so that a computer can check any claimed answer. We did the same for India's Constitution: the 1949 text and all 106 amendments as 710 exact edits, in 16,261 lines of Lean, with 2,623 of its rules noted beside them. Then we asked it questions.

<p align="center"><img src="docs/img/hero.png" alt="The whole Constitution as one cloth of threads, coloured by who wrote each word: white for 1949, blue, red for the Emergency, green for the repair, gold for village and town councils, violet since 2000" width="100%"></p>

*Every word of the Constitution today, one thread per word, coloured by the amendment that wrote it. On the site you can play it from 1950 to 2026.*

## Contents

- [What we found](#what-we-found)
- [How it works](#how-it-works)
- [Use the Lean](#use-the-lean)
- [Test a change in your browser](#test-a-change-in-your-browser)
- [What's in the repo](#whats-in-the-repo)
- [Limits](#limits)
- [What's next](#whats-next)
- [Sources, licence and citation](#sources-licence-and-citation)

## What we found

### 2,321 places where Indian law is out of date or broken

Laws point at other laws. When one is repealed or a State is renamed, the laws that mention it are rarely updated. 353 of these problems have been wrong for more than 50 years, and "the Governor-General", an office that ended in 1950, still appears in 22 sections of 9 laws. Of the 88 mistakes in the Constitution we can date, 4 have ever been fixed.

<img src="docs/img/broken.png" alt="Each line is one problem, from the year it began to today, grouped by kind: mentions of repealed laws, missing sections, offices that no longer exist, old names, provisions no longer valid, contradictions and printing mistakes" width="100%">

<details><summary>How long the fixed ones lasted</summary>

<img src="docs/img/lasting.png" alt="Bars from when each mistake began to when it was fixed, from 4 days to 63 years" width="100%">

</details>

### The Government's printed Constitution has mistakes in 23 articles

Replay the 1949 text through every amendment and you should get the official edition, word for word. In 23 articles you don't, and no Act explains the difference.

| Article | The law | The 2026 edition |
|---|---|---|
| [320(3)](Leanvidhan/Findings.lean) | "...the State Public Service **Commission, as the case may be, shall be consulted**— (a) on all matters..." | "...the State Public Service (a) on all matters..." A line fell out at a page break, and the verb with it. |
| 168(1) | Six States have two Houses | Eight. Madhya Pradesh and Tamil Nadu are listed, but neither change was brought into force. |
| 335 | "reservation in matters **of** promotion" | "reservation in matters **or** promotion" |
| 108(1) | "unless the Bill has **lapsed**" | "unless the Bill has **elapsed**" |

Sixteen are proved in [`Findings.lean`](Leanvidhan/Findings.lean), with both quotations checked against the page of the official PDF.

### None of the 1,129 amendments MPs proposed on their own has become law

We downloaded 272 of the bills behind the most-proposed changes and read the 206 whose text was readable and was the right bill. The most common asks: a right to health care and a right to housing (11 bills each), a right to work (12), more Scheduled Caste, Scheduled Tribe and other under-represented judges in the Supreme Court (10), and a deadline for mercy petitions (7). Three ideas were later taken up by the Government: a quota for economically weaker sections (MPs 2011, law 2019), removing Ministers facing serious charges (MPs 2004, now the 130th Amendment Bill) and simultaneous elections (MPs 2016, now the 129th).

<img src="docs/img/tries.png" alt="Every proposal by year as a stack of blocks, with the topics MPs keep returning to and what their bills ask for" width="100%">

### 553 of 861 laws lean on the same ten

Ten laws, such as the Penal Code and the General Clauses Act, are mentioned by 553 of the 861 central Acts we checked. On the site you can repeal any law and watch what points at nothing.

<img src="docs/img/repeal.png" alt="Every Act as a square; repealing the Penal Code lights up the 309 Acts that mention it in red, and 273 that mention one of those in yellow" width="100%">

### The Emergency rewrote the Constitution, and most of it did not last

The 42nd Amendment of 1976 added 5,198 words, more than any other; 2,601 are left. Over half of what was added during the Emergency was gone within four years. For every other amendment put together, it is 2%. Of eleven basic protections tested on every day since 1950, only four amendments ever switched one off, three of them during the Emergency.

<img src="docs/img/emergency.png" alt="Every word ever written into the Constitution, stacked by year: above the line still in force, below it removed. The 42nd Amendment's column is half below the line" width="100%">

### Since 1950, State legislatures have gained the most powers

We read the rules in every version of the text, including 29,481 words since removed, and counted who holds them on every day. State legislatures went from 39 powers to 109, mostly when village and town councils were added in 1993. The President went from 133 to 175, Parliament from 118 to 162, and the Rajpramukh lost all twelve in 1956.

<img src="docs/img/power.png" alt="Lines for each office's powers since 1950; State legislatures highlighted, jumping in 1993" width="100%">

### 18 rules were meant to expire. Only 11 did.

Reserved seats in Parliament were meant to end in 1960. They have been extended seven times, to 2030, and each bill gave its reason in almost the same sentence. Free schooling for every child was promised within ten years; it became a right in 2010. Every date is proved in [`Sunsets.lean`](Leanvidhan/Model/Sunsets.lean). This shows what the text said and when, not whether any of it should continue.

<img src="docs/img/expiry.png" alt="Each time limit from 1950: extended by amendment, kept by ordinary law, missed, ended on time, or ended early" width="100%">

### Ten bad rules a check would have caught

A drug law that pointed at the wrong paragraph for seven years. Adoption leave almost nobody could use. Headlights that must be on, but may be on high beam. Three taxes on the same popcorn. Four amendments that took basic protections away. In each, the flaw was in the wording before anyone voted. [`CaughtEarly.lean`](Leanvidhan/Cases/CaughtEarly.lean), [`Hindsight.lean`](Leanvidhan/Model/Hindsight.lean)

<img src="docs/img/pastrules.png" alt="Ten real rules, each with the check it fails and what happened instead" width="100%">

### More, each proved

| | |
|---|---|
| **Half a seat** | The 132nd Amendment Bill gives each State "an increase of fifty per cent." in its seats. In 19 of the 36 the number is odd, so no allocation obeys it. [`FiftyPerCent.lean`](Leanvidhan/Cases/FiftyPerCent.lean) |
| **A raise that costs you money** | Above ₹12 lakh, a 4% cess added after the marginal relief means each ₹1,000 more income costs ₹1,040. Proved for every income, with the Act's rounding to ten rupees and without it, and a repair. [`TheRaise.lean`](Leanvidhan/Cases/TheRaise.lean) |
| **A House that never gets five years again** | On the literal words of the 129th Amendment Bill, one early dissolution cuts short every later House. [`UnexpiredTerm.lean`](Leanvidhan/Cases/UnexpiredTerm.lean) |
| **Twenty-nine days in** | Under the 130th Amendment Bill, a Minister can spend 29 days of every 30 in custody and never lose office. [`ThirtyDays.lean`](Leanvidhan/Cases/ThirtyDays.lean) |
| **Gödel's loophole** | A doctrine protecting the Constitution's basic features survives every lawful amendment **if and only if** it protects the limit on amendment itself: why *Minerva Mills* (1980) had to follow *Kesavananda* (1973). [`Amendment.stands_iff`](Leanvidhan/Model/Amendment.lean) |
| **The right to life in an Emergency** | Article 359 let the President close the courts to a claim for life and liberty on exactly the days before 20 June 1979, and in Punjab again from 1988 to 1990. [`Emergency.lean`](Leanvidhan/Model/Emergency.lean), [`Days.lean`](Leanvidhan/Model/Days.lean) |
| **No Ordinance outlives 226 days** | A limit no article states. [`Parliament.lean`](Leanvidhan/Model/Parliament.lean) |

## How it works

**The history is replayed.** Start from the text adopted in 1949. Apply the amendments in order, each finding the exact words it removes. If the history is right, the result is the Government's current edition, word for word. For all 507 provisions, it is:

```lean
theorem partIII_ok : partIII.all Article.ok = true := by decide +kernel
```

**Text is a number.** A provision is its bytes read in base 256. Lean's kernel does arithmetic on numbers of any size, so cutting a clause out of an article or checking a quotation is a division and a comparison. [`Text.splice_bytes`](Leanvidhan/Kernel/Text.lean) proves once that this arithmetic is text editing.

<img src="docs/img/number.png" alt="Four steps: each letter is a number from 0 to 255; read in base 256 the words become one number; cutting the text is division; an amendment is the same sum" width="100%">

**We tested that it works.** A checker that accepts everything would also accept the truth. So we broke each of the 710 edits on purpose, in up to five ways: leaving it out, cutting one letter too far, misspelling a word, or making it twice. Lean rejected 2,955 of the 2,974 results. None got through in any article still in force, and that is a theorem. The 19 that got through are all in articles since deleted, where there is no text of today to compare against. [`Mutation.lean`](Leanvidhan/Tests/Mutation.lean)

**The 1949 text** is rebuilt from four witnesses that vote on every doubtful word: a transcription of the calligraphed original, the Gazette of 26 November 1949, and two early Government prints. **The history** is 710 edits: 141 provisions derived by undoing the edition's own footnotes, 170 read from the Acts by a language model. Neither route is trusted; a history counts only if it replays exactly. **The Acts**: 399 inserted passages are proved to be in the Act credited with them, letter for letter. **The rules**: every line of the 472 provisions in force is read into who must, may or must not do what, 2,623 rules in all, each quoting its article.

**What the theorems are about.** Lean proves exactly what it is told, so the question is what each theorem says. 291 are about the words: what an article said on a day, that a quotation is exact, that the edits replay. 99 are about a rule written as a program, such as seats, days in custody or rupees of tax, and cover every case at once; whether the program fits the law is our reading, and each [case](Leanvidhan/Cases) sets the two side by side. 25 are about the checker itself. The 2,623 rules are not proved at all: only their quotations are. On the [list of faults](https://leanvidhan.kuber.studio/faults/), "proved in Lean" means a theorem states the fault itself; a fault proved of a model says so, and a reading stays a reading even when Lean checks its quotations.

**Two engines.** The site runs bills in your browser with a second implementation of the language in JavaScript. [`tools/agree.mjs`](tools/agree.mjs) checks it gives Lean's answer on every bill, and that it refuses all 368 deliberately spoiled ones.

## Use the Lean

You need [elan](https://github.com/leanprover/elan). There is no Mathlib, so a full build takes a few minutes on a laptop.

```sh
git clone https://github.com/relatively-autonomous/livinglaw && cd livinglaw
lake build            # checks everything
bash tools/audit.sh   # no sorry, no native_decide, only Lean's standard axioms
```

### Quote the Constitution, on any day

Every article is a value with its whole history. A `cite` fails to compile if the words are not there on that day.

```lean
import Leanvidhan
namespace Vidhan

cite liberty : a21 at 20260501 says "life or personal liberty"
cite half_the_states : a368 at 20260501 says "ratified by the Legislatures of not less than one-half of the States"

-- on which days did article 352 allow an Emergency for "internal disturbance"?
example {d : Nat} (h : 19500126 ≤ d) : a352.speaks d law!"internal disturbance" = lit [19500126, 19790620] d := by
  exact Days.internal_disturbance h
```

### Write a bill and test it

```lean
bill Sixteen "Votes at sixteen" at 20270101 where
  clause "2" in a326 replace "eighteen years" with "sixteen years"

#lint Sixteen   -- what it leaves dangling, and whether the States must agree
#test Sixteen   -- which of the 39 tests of the Constitution would no longer hold
```

```
Votes at sixteen
39 tests, 38 still hold, 1 would no longer:
  ✗ vote_at_eighteen: Every adult citizen of eighteen may vote.
```

If those words are not in article 326 on that day, the bill does not compile. If they are, `Sixteen.a326` is the article as amended, and you can state theorems about it.

| Clause | What it does |
|---|---|
| `in a326 replace "…" with "…"` | swaps words that occur exactly once |
| `in a19 within "(2) Nothing" replace "…" with "…"` | the same, after a given place |
| `in a75 after "…" insert "…"` | adds words |
| `in a81 strike "…"` | takes words out |
| `in a47 add "…"` | adds to the end |
| `in a368 substitute "…"` | replaces the article |
| `strike a324` · `create a21B "Title" "…"` | omits or adds an article |

### Add a test, or any other law

```lean
/-- Articles 20 and 21 cannot be suspended even in an Emergency. -/
test life_survives_emergency : a359.speaks now law!"(except articles 20 and 21)"

statute ita156 "Income-tax Act, 2025, s. 156(2)" at 20260401
  source "https://egazette.gov.in/WriteReadData/2025/265620.pdf" page 186 sha "7acfb16f…"
  text "…"
```

The full guide is [docs/writing-bills.md](docs/writing-bills.md). To use the library from your own project:

```toml
[[require]]
name = "Leanvidhan"
git = "https://github.com/relatively-autonomous/livinglaw"
rev = "main"
```

## Test a change in your browser

The [editor](https://leanvidhan.kuber.studio/write/) shows the words of any article beside its Lean. Change either side and the other follows. 39 tests show what your change breaks, and the whole bill can be downloaded as one file that stock Lean checks.

<img src="docs/img/test.png" alt="An edit lowering the voting age to sixteen: the article's words on the left, the Lean bill on the right, and one of 39 tests failing" width="100%">

## What's in the repo

| Where | What |
|---|---|
| [`Leanvidhan/Kernel`](Leanvidhan/Kernel) | text as numbers, histories, citations and search |
| [`Leanvidhan/Lang`](Leanvidhan/Lang), [`Charter.lean`](Leanvidhan/Charter.lean) | the language for bills, tests and statutes, and the 39 tests |
| [`Leanvidhan/Model`](Leanvidhan/Model), [`Cases`](Leanvidhan/Cases) | models of the Constitution and case studies, written by hand |
| [`Leanvidhan/Bills`](Leanvidhan/Bills) | four amendment bills, as Lean |
| `Leanvidhan/Const`, `Acts`, `Refs`, `Findings`, `Rules`, `Central` | generated from `data/` |
| [`data/`](data) | every source's history, rules, faults and findings, as JSON |
| [`tools/`](tools) | the Python that fetches, parses, replays, checks and generates |
| [`site/`](site) | the website, built to static files by `python site/build.py` |
| [`docs/`](docs) | how to write a bill, a history, and how rules were read |
| [`graph-ui/`](graph-ui) | Hyvmind's graph detail UI ported for viewing `data/graph.json` on localhost (see [Hyvmind graph](#hyvmind-graph)) |

Key data:

| File | What it holds |
|---|---|
| `data/history/` | how every article changed, edit by edit |
| `data/rules/` | the 2,623 rules, each with its quotation |
| `data/faults.json` | all 142 faults, by kind and by how each is known |
| `data/powers.json` | who held which powers on every day since 1950 |
| `data/sunsets.json` | the 18 time limits of 1949 and what became of them |
| `data/attempts.json`, `data/proposals.json` | every amendment bill on Parliament's site, and what MPs' bills ask for |
| `data/checkup.json`, `data/central.json` | the check-up of 801 central Acts, and which mentions which |
| `data/MANIFEST.json` | the address and sha256 of every source |
| `data/graph.json` | the Constitution as a Hyvmind five-node knowledge graph (see [Hyvmind graph](#hyvmind-graph)) |

To rebuild everything from the sources, with PyMuPDF installed, run in `tools/`: `fetch.py`, `parse_today.py`, `collate_1949.py`, `notes.py`, `acts.py`, `solve.py`, `gen_lean.py`, `refs.py`, `findings.py`, `rules_lean.py`, `bills.py`, `central.py`, `checkup.py`, `attempts.py`, `faults.py`, `export.py`, `summary.py`. Then `python site/build.py && python -m http.server -d site/dist`.

## Hyvmind graph

`tools/graph.py` turns the data into a five-node Hyvmind knowledge graph and an importable ZIP. The original data files, Lean sources and site are untouched; the graph is a derived layer.

**Files**

| Path | What |
|---|---|
| `data/graph.json` | The graph in Hyvmind's public read shape: `{revision, curations, swarms, locations, lawTokens, interpretationTokens, edges}`; node IDs are `@`-joined name paths; attributes are `[{key, weightedValues:[{value, weight}]}]`; `revision` is a placeholder (`1`) for Hyvmind's cache-busting version counter, and `creator`/`createdAt` (`"leanvidhan"`, `0`) are placeholders (Hyvmind assigns the importer on publish). |
| `tools/graph.py` | Builder + validator + local server. Rebuilds everything from `data/`. |
| `build/graph/` | The same graph as a markdown/folder tree (gitignored). |
| `build/constitution-of-india.zip` | The tree zipped for Hyvmind's **SourcesView → import graph** (`parseSourceGraphZip`). |
| `graph-ui/` | Hyvmind's graph detail UI ported for local viewing (see its own README; files copied from hyvmind are GPL-3.0). |
| `build/graph-ui/` | Vite build of `graph-ui/` (gitignored). |

**The five-node ladder (strict: one type per level)**

| Level | `type` | Count | Name | Fields |
|---|---|---|---|---|
| Curation | `curation` | 1 | `Constitution of India` | no attributes |
| Swarm | `swarm` | 28 | `Preamble (ver 1)`; `Part {roman}. {Title} (ver 1)` for Parts I–XXII; `Schedules (ver 1)` | no attributes |
| Location | `location` | 533 | `Preamble.1`…`Preamble.15`; `Article {id}. {Title}`; `1st Schedule`…`12th Schedule` | no attributes |
| LawToken | `lawEntity` | 2,933 | citation: article clauses `19(1)(a)`, `21`; Preamble chunks `Preamble.N`; schedule entries `Part B.4.(1)`, `List I.1`, `1.(a)`, `IIIA` | one attribute `content` = the clause's full exact words (and nothing else; omitted when the clause has no own words) |
| InterpToken | `interpEntity` | 2,623 | `Automated Interpretation 1`, `2`, … (per law token, in `data/rules` order) | attributes `kind`, `what`, `who`, `to`, `if`, `when`, `unless`, `num`, `citation` (only when present); `content` = the `what` sentence |

`edges` is empty today.

**How leanvidhan maps into it**

- **Article locations**: every row of `data/today.jsonl` (506 articles, 35 of them omitted by amendment) under its Part. Titles come from `gen_lean.versions()` and are Title-Cased (minor words lower, `etc.` keeps its full stop; `TITLE_FIXES` covers 238; `"` becomes `'`, etc. via `NAME_TRANS`).
- **Article law tokens**: clauses parsed from the replayed text: `(1)`, `(a)`, `(i)` markers become `19(1)(a)`; unnumbered provisions become one token (`21`). Multi-letter labels `(aa)/(ba)/(bb)/(bc)/(cc)` are supported (arts 145, 217, 239AA, 280). A wrapped line that starts with a duplicate numeric marker (art 145: `(1) of article 317.`) is treated as continuation text. Omitted clauses/articles take their last in-force words from the replay snapshots (then the 1949 `adopted` text), e.g. `19(1)(f)`, `371(1)`, `214(2)`, `366(21)`; `268A` (never in force) is a location with no law tokens. Chapeau-only clauses with no words before their subclauses (`6(b)`, `112(3)(d)`, `233A(a)`, `239AA(2),(3),(7)`, `371A(2)(e)`) exist as citation-only tokens without `content`.
- **Rules → interp tokens**: each rule in `data/rules/<art>.json` and `data/rules/PREAMBLE.json` is matched to a clause by the position of its quote in the text — compared by `replay.core()` letters/digits/parentheses only, so quote marks, casing and line breaks don't matter. It attaches to the token owning the line where the quote starts. Unmarked continuation lines (Explanation, proviso, closing sentence) default to the previous marker's token; `OVERRIDES` fixes exceptions, and `parse_lines` moves an Explanation or a closing line to the parent clause when the parent's lead-in ends in `-`/`:`/`—` and its child list is finished. Several rules can share a law token (`Automated Interpretation 1..n`).
- **Preamble**: `PREAMBLE_CHUNKS` in `tools/graph.py` is the hand-agreed split of the 554-char Preamble (asserted equal to the text at build time). Each chunk is a location `Preamble.1`…`Preamble.15` with one law token of the same name and the chunk as `content`; the 7 Preamble rules attach to the chunk where their quote starts (`.2`, `.9`, `.10`, `.11` twice, `.12`, `.15`).
- **Schedules**: parsed from `today.jsonl` words (no replay/rules exist for schedules). `_find_sections` splits parts/lists where the print has them: S1 `Part I.`/`Part II.`, S2 `Part A./C./D./E.`, S5 `Part A.–D.`, S7 `List I./II./III.`; S3 is the roman-numeral oath sections (`I`, `II`, `IIIA`, `IIIB`, `IV`…`VIII`); the rest are plain. Top-level entries are `N.` numbers with letter suffixes (`2A`, `12AA`, `20BB`), scanned in sequence (small gaps allowed); subclauses `(1)`, `(a)`, `(i)` become `Part B.4.(1)`, then `Part B.4.(1)(a)` descendants. Bare omitted entry numbers (`List I.33`, `List II.11`, `87`, `92`, `130`, `18`) become contentless tokens and are trimmed from the previous token's text. S9's trailing `Explanation` is its own token.

**Build, serve, import**

```sh
python tools/graph.py                    # rebuild data/graph.json, build/graph/, ZIP
cd graph-ui && pnpm install && pnpm build # once, or after editing graph-ui (-> build/graph-ui/)
python tools/graph.py --serve            # http://localhost:8765/ + /graph.json
cd graph-ui && pnpm dev                  # UI hot reload on :5173, proxies /graph.json to :8765
```

- ZIP import into Hyvmind: Graphs/Sources → **import graph** (`parseSourceGraphZip`): curation folder → swarm folders → location folders → law-token folders; `_attributes.md` (frontmatter) carries attributes (`content` on law tokens); `Automated Interpretation n.md` (YAML frontmatter + body) are interp tokens; names starting `_` are reserved; `@` is the path separator; edges only come from hierarchy and `{name}` references in interp bodies.
- The full ZIP is ~3.9 MB (~5.7 MB JSON) — fine for localhost, but importing it whole into hyvmind.app may exceed the browser's localStorage quota; split by swarm if needed.

**For agents extending it**

- Add a Part's swarm by editing `PARTS` (title is passed through `titlecase`); the `(ver 1)` suffix is the version convention already used by every swarm.
- Change rule attachment by editing `OVERRIDES` (article, exact line prefix, citation) or the parent-lead heuristic in `parse_lines`; never hard-code quotes — they are read from `data/`.
- Changing the Preamble split means editing `PREAMBLE_CHUNKS`; the build fails if it no longer joins to the Preamble text.
- `check_graph()` enforces the invariants: unique IDs, IDs equal to `parent@name` paths, curation/swarm/location have no attributes, law tokens only `content`, interp attributes well-formed. `data/graph.json` is written only after it passes.
- Validation done after a build: all 2,623 rules mapped, all 2,909 `_attributes.md` in the ZIP parse as YAML, `unzip -t` clean, counts as above.

## Limits

- This is an independent project, built largely by AI models under one person's direction, and not reviewed by lawyers or peers. The findings report what the text says and what the checks show, not the author's views on any law, party or policy. If something is wrong, inaccurate or harmful, please [open an issue](https://github.com/relatively-autonomous/livinglaw/issues/new).
- The rules were read by a language model. Lean checks that every quotation is exact and that no line was skipped. It does not check that a rule means what its line means.
- The 39 tests are a choice. A bill that fails none may still be bad, and one that fails several may be doing what it set out to do.
- The central Acts come from an open corpus that stops at 2023.
- The proofs are about words, or about our programs for a rule. They do not say what a court would hold.
- A date in the middle of a history is as good as the footnote or Act it came from.
- The twelve Schedules are not replayed.
- The edition prints some provisions courts have struck down, such as 368(4) and (5). They are kept as printed, with notes.

This is not an official text and not legal advice. The official text is at [legislative.gov.in](https://www.legislative.gov.in).

## What's next

- **Every Act of Parliament**, section by section, with every quotation checked in Lean. The text of 873 Acts is in, and the reading is under way.
- **The Supreme Court**: which provisions it struck down or read down, and which rulings overruled which, so the text can say what the courts did to it.
- **The Schedules**, and the amendments made to them by ordinary Acts.
- **A person who knows law** to check a random sample of the rules. If that is you, open an issue.

Ideas and corrections are welcome as issues. If you find a rule read wrongly, quote the line and say what it should be.

## Sources, licence and citation

The Legislative Department, Ministry of Law and Justice, for the 2026 edition and the Amendment Acts. Parliament's website for bills. The Gazette of India for tax law. The Internet Archive for the early texts. The Constituent Assembly Debates, via constitutionofindia.net. PRS Legislative Research and the Election Commission of India. [open-laws](https://github.com/kanoonhq/open-laws) for the central Acts. Every file is listed with its address and fingerprint on the [sources page](https://leanvidhan.kuber.studio/docs/sources/).

[Apache 2.0](LICENSE) for the code, proofs, readings and site. The law itself is not ours to license; see [NOTICE](NOTICE).

If you use this work, please cite it: [CITATION.cff](CITATION.cff).

<p align="center">Made with &lt;3, coffee and AI by <a href="https://kuber.studio">Kuber Mehta</a></p>
