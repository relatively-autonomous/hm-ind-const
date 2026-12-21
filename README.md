# hm-ind-const

Version 1 base for **Indian Constitutional Law** graphs for [Hyvmind](https://github.com/relatively-autonomous/hyvmind).

**Download v1:** [`constitution-of-india.zip`](https://github.com/relatively-autonomous/hm-ind-const/releases/download/v1/constitution-of-india.zip?rev=bb45c04) (5.4 MB, GitHub Release [v1](https://github.com/relatively-autonomous/hm-ind-const/releases/tag/v1)) — sha256 `bb45c043b2671f9cee8d3a8c741c1d249c024f97876c23ecb5fb2a0b9a93a272`

## What this is

Hyvmind organises legal knowledge as a strict five-level hierarchy:

```
curation → swarm → location → lawEntity (law token) → interpEntity (interpretation token)
```

This repository serves version 1 of one curation, **`Constitution of India (v1)`**. It is built using leanvidhan data and mapping it onto Hyvmind's five-node hierarchy. The original leanvidhan data, Lean sources, tools and site stay in the repo as the source from which the graph is generated; this repo is not for Lean development of leanvidhan itself.

## What v1 contains

| Level | Count | Names | Payload |
|---|---|---|---|
| Curation | 1 | `Constitution of India (v1)` | no attributes |
| Swarm | 28 | `Preamble (v1)`; `Part {roman}. {Title} (v1)` for Parts I–XXII (incl. IVA, IXA, IXB, XIVA); `Schedules (v1)` | no attributes |
| Location | 533 | `Preamble.1 (v1)`…`Preamble.15 (v1)`; `Article {id}. {Title} (v1)` for all 506 articles (including the 35 omitted by amendment); `1st Schedule (v1)`…`12th Schedule (v1)` | no attributes, except Article 370: `status: inoperative` |
| Law token (`lawEntity`) | 2,933 | citation plus ` (v1)`: article clauses `19(1)(a) (v1)` (or `21 (v1)` for unnumbered provisions); Preamble clause text verbatim plus ` (v1)` (trailing `:` dropped on chunk 8); schedule entries `Part B.4.(1) (v1)`, `List I.1 (v1)`, `1.(a) (v1)`, `IIIA (v1)` | attribute `content` = the clause's full exact words, untruncated (omitted when the clause has no own words; Preamble clauses have no `content` attribute) |
| Interpretation token (`interpEntity`) | 2,623 | `Automated Interpretation 1 (v1)`, `2 (v1)`, … (numbered per law token) | attributes `kind`, `what`, `who`, `to`, `if`, `when`, `unless`, `num`, `citation` when present, plus `url` = markdown link `[Constitution of India (2026), p. N](…coi2026.pdf#page=N)` to the page in the official 2026 edition PDF where its quote starts, `sources` = `[{name: "Constitution of India (2026), p. N", url: "…coi2026.pdf#page=N"}]`, and `content` = the `what` sentence |

Every node name — curation, swarm, location, law token and interpretation token — ends with ` (v1)`. The `citation` attribute keeps the plain citation without the suffix.

`edges` is empty in v1. `data/graph.json` is in Hyvmind's public read shape (`{revision, curations, swarms, locations, lawTokens, interpretationTokens, edges}`): node IDs are `@`-joined name paths; attributes are `[{key, weightedValues:[{value, weight}]}]`; each law token's `sources` lists the unique sources of its interpretations; `revision` is a placeholder (`1`) for Hyvmind's cache-busting counter, and `creator`/`createdAt` (`"leanvidhan"`, `0`) are placeholders that Hyvmind replaces with the importer on publish.

### How the data maps

- **Locations** — every row of `data/today.jsonl` becomes an article location (titles from `gen_lean.versions()`, Title-Cased, `etc.` keeps its full stop; quotes become `'`). Omitted articles and clauses are kept from their last in-force text from the replay history (falling back to the 1949 adopted text), e.g. `19(1)(f)`, `371(1)`, `214(2)`, `366(21)`; `268A` (never in force) is a location with no law tokens. Article 370 carries the location attribute `status: inoperative` (C.O. 273, 6 August 2019) although the 2026 print shows its old body.
- **Law tokens** — clauses parsed from the replayed text: `(1)`, `(a)`, `(i)` markers become `19(1)(a)`; unnumbered provisions become one token (`21`). Multi-letter labels `(aa)/(ba)/(bb)/(bc)/(cc)` and wrapped continuation lines are handled. Chapeau-only clauses with no words before their subclauses (`6(b)`, `112(3)(d)`, `233A(a)`, `239AA(2),(3),(7)`, `371A(2)(e)`) exist as citation-only tokens without `content`.
- **Interpretations** — each rule in `data/rules/<art>.json` and `data/rules/PREAMBLE.json` becomes one interpretation token, attached to the law token where its quote starts (quotes are matched by letters/digits/parentheses only, so punctuation and casing don't matter). Unmarked continuation lines default to the previous marker's token; `OVERRIDES` and a parent-lead rule in `parse_lines` fix exceptions. Several rules can share a law token.
- **Preamble** — `PREAMBLE_CHUNKS` in `tools/graph.py` is the agreed split of the 554-character Preamble; each chunk is a location `Preamble.1 (v1)`…`Preamble.15 (v1)` whose law token is named after the chunk text plus ` (v1)` (trailing `:` dropped on chunk 8) and carries no `content` attribute. The 7 Preamble rules attach to the chunk where their quote starts (`.2`, `.9`, `.10`, `.11` twice, `.12`, `.15`).
- **Schedules** — parsed from `today.jsonl` words. Parts/lists are reflected in citations: S1 `Part I.`/`Part II.`, S2 `Part A./C./D./E.`, S5 `Part A.–D.`, S7 `List I./II./III.`; S3 is the roman-numeral oath sections (`I`…`VIII`, incl. `IIIA`, `IIIB`, `VIIA`, `VIIB`). Entries are `N.` numbers with letter suffixes (`2A`, `12AA`, `20BB`), subclauses `(1)`, `(a)`, `(i)` become `Part B.4.(1)`, `Part B.4.(1)(a)`. Bare omitted entries (`List I.33`, `List II.11`, `87`, `92`, `130`, `18`) are contentless tokens. S9's `Explanation` is its own token.

## Importing into Hyvmind

1. Download [`constitution-of-india.zip`](https://github.com/relatively-autonomous/hm-ind-const/releases/download/v1/constitution-of-india.zip?rev=bb45c04) from the [v1 release](https://github.com/relatively-autonomous/hm-ind-const/releases/tag/v1).
2. In Hyvmind: **Graphs/Sources → import graph** (`parseSourceGraphZip`) and pick the ZIP.

The ZIP layout holds one folder per node: `Constitution of India (v1)/<swarm>/<location>/<law token>/`. Inside a law-token folder, `_attributes.md` (YAML frontmatter) carries its `content`, `_sources.md` lists its source links as markdown links (`[Constitution of India (2026), p. N](…pdf#page=N)`), and `Automated Interpretation n (v1).md` files (frontmatter + markdown body) are the interpretation tokens. A location folder carries `_attributes.md` when the location has attributes (in v1, only Article 370's `status: inoperative`). Names starting with `_` are reserved metadata; `@` is the path separator and must not appear in names. Edges come only from the hierarchy and `{name}` references in interpretation bodies.

The full ZIP is ~5.4 MB (~7.4 MB JSON): fine on localhost, but importing it whole into hyvmind.app may exceed the browser's localStorage quota — split by swarm if needed.

## Extending the curation

Anyone can extend v1 by editing the ZIP directly: unzip it, add or edit nodes/law tokens/interpretations, and re-zip with the top-level `Constitution of India (v1)/` folder.

**Version rule:** every swarm's version is in its name, e.g. `Part III. Fundamental Rights (v1)`.

- When you modify a swarm (add/edit/remove any node, token or interpretation inside it), **bump that swarm's version number** in its name: `Part III. Fundamental Rights (v1)` → `Part III. Fundamental Rights (v2)`.
- Swarms you did not touch keep `(v1)`.

Keep the five-node ladder strict (swarm under curation, location under swarm, law token under location, interpretation under law token; no skipping levels), keep node names free of `@ / \ : * ? " < > |`, and keep the law token's exact words in its `content` attribute. If you rebuild with `tools/graph.py`, the same rule applies to the swarm names in `PARTS`, `PREAMBLE_SWARM` and `SCHEDULES_SWARM`.

## Repository layout

| Path | What |
|---|---|
| `constitution-of-india.zip` | The v1 ZIP (attached to GitHub Release [v1](https://github.com/relatively-autonomous/hm-ind-const/releases/tag/v1); generated by `tools/graph.py`) |
| `data/graph.json` | The graph in Hyvmind's public read shape (generated) |
| `data/rule_pages.json`, `tools/rule_pages.py` | Page of every rule quote in the official 2026 PDF (`pip install pypdf` then `python tools/rule_pages.py` to regenerate) |
| `tools/graph.py` | Builder + validator + local server; `python tools/graph.py` rebuilds `data/graph.json`, `build/graph/` and the ZIP |
| `graph-ui/` | Hyvmind's graph detail UI ported for viewing the graph on localhost (see its README; files copied from hyvmind are GPL-3.0) |
| `build/` | Generated tree `build/graph/` and UI build `build/graph-ui/` (gitignored) |
| `data/`, `Leanvidhan/`, `tools/`, `site/`, `docs/` | leanvidhan source data, Lean formalisation, tools and site |

## Build, serve, preview

```sh
python tools/graph.py                      # rebuild data/graph.json, build/graph/, constitution-of-india.zip
cd graph-ui && pnpm install && pnpm build  # once, or after editing graph-ui (-> build/graph-ui/)
python tools/graph.py --serve              # http://localhost:8765/ + /graph.json
cd graph-ui && pnpm dev                    # UI hot reload on :5173, proxies /graph.json to :8765
```
