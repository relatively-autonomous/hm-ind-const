# hm-ind-constitutionl

Version 1 base of the **Indian constitutional law** curation for [Hyvmind](https://github.com/relatively-autonomous/hyvmind): the Constitution of India as a five-node knowledge graph, ready to import and extend.

**Download v1:** [`constitution-of-india.zip`](https://github.com/relatively-autonomous/hm-ind-constitutionl/releases/download/v1/constitution-of-india.zip) (3.9 MB, GitHub Release [v1](https://github.com/relatively-autonomous/hm-ind-constitutionl/releases/tag/v1)) — sha256 `7139ef70355df127def3fabddd9e5722066e0b6559f26a82440b0af70d9f3dc5`

## What this is

Hyvmind organises legal knowledge as a strict five-level hierarchy:

```
curation → swarm → location → lawEntity (law token) → interpEntity (interpretation token)
```

This repository serves version 1 of one curation, **`Constitution of India`**. It is built by taking the data of [leanvidhan](https://github.com/Kuberwastaken/leanvidhan) (the Indian Constitution Lean formalisation project, forked here) and mapping it onto Hyvmind's five-node hierarchy. The original leanvidhan data, Lean sources, tools and site stay in the repo as the source from which the graph is generated; this repo is not for Lean development of leanvidhan itself.

## What v1 contains

| Level | Count | Names | Payload |
|---|---|---|---|
| Curation | 1 | `Constitution of India` | no attributes |
| Swarm | 28 | `Preamble (ver 1)`; `Part {roman}. {Title} (ver 1)` for Parts I–XXII (incl. IVA, IXA, IXB, XIVA); `Schedules (ver 1)` | no attributes |
| Location | 533 | `Preamble.1`…`Preamble.15`; `Article {id}. {Title}` for all 506 articles (including the 35 omitted by amendment); `1st Schedule`…`12th Schedule` | no attributes |
| Law token (`lawEntity`) | 2,933 | citation: article clauses `19(1)(a)` (or `21` for unnumbered provisions); Preamble chunks `Preamble.N`; schedule entries `Part B.4.(1)`, `List I.1`, `1.(a)`, `IIIA` | attribute `content` = the clause's full exact words, untruncated (omitted when the clause has no own words) |
| Interpretation token (`interpEntity`) | 2,623 | `Automated Interpretation 1`, `2`, … (numbered per law token) | attributes `kind`, `what`, `who`, `to`, `if`, `when`, `unless`, `num`, `citation` when present; `content` = the `what` sentence |

`edges` is empty in v1. `data/graph.json` is in Hyvmind's public read shape (`{revision, curations, swarms, locations, lawTokens, interpretationTokens, edges}`): node IDs are `@`-joined name paths; attributes are `[{key, weightedValues:[{value, weight}]}]`; `revision` is a placeholder (`1`) for Hyvmind's cache-busting counter, and `creator`/`createdAt` (`"leanvidhan"`, `0`) are placeholders that Hyvmind replaces with the importer on publish.

### How the data maps

- **Locations** — every row of `data/today.jsonl` becomes an article location (titles from `gen_lean.versions()`, Title-Cased, `etc.` keeps its full stop; quotes become `'`). Omitted articles and clauses are kept from their last in-force text from the replay history (falling back to the 1949 adopted text), e.g. `19(1)(f)`, `371(1)`, `214(2)`, `366(21)`; `268A` (never in force) is a location with no law tokens.
- **Law tokens** — clauses parsed from the replayed text: `(1)`, `(a)`, `(i)` markers become `19(1)(a)`; unnumbered provisions become one token (`21`). Multi-letter labels `(aa)/(ba)/(bb)/(bc)/(cc)` and wrapped continuation lines are handled. Chapeau-only clauses with no words before their subclauses (`6(b)`, `112(3)(d)`, `233A(a)`, `239AA(2),(3),(7)`, `371A(2)(e)`) exist as citation-only tokens without `content`.
- **Interpretations** — each rule in `data/rules/<art>.json` and `data/rules/PREAMBLE.json` becomes one interpretation token, attached to the law token where its quote starts (quotes are matched by letters/digits/parentheses only, so punctuation and casing don't matter). Unmarked continuation lines default to the previous marker's token; `OVERRIDES` and a parent-lead rule in `parse_lines` fix exceptions. Several rules can share a law token.
- **Preamble** — `PREAMBLE_CHUNKS` in `tools/graph.py` is the agreed split of the 554-character Preamble; each chunk is a location `Preamble.1`…`Preamble.15` with a law token of the same name. The 7 Preamble rules attach to the chunk where their quote starts (`.2`, `.9`, `.10`, `.11` twice, `.12`, `.15`).
- **Schedules** — parsed from `today.jsonl` words. Parts/lists are reflected in citations: S1 `Part I.`/`Part II.`, S2 `Part A./C./D./E.`, S5 `Part A.–D.`, S7 `List I./II./III.`; S3 is the roman-numeral oath sections (`I`…`VIII`, incl. `IIIA`, `IIIB`, `VIIA`, `VIIB`). Entries are `N.` numbers with letter suffixes (`2A`, `12AA`, `20BB`), subclauses `(1)`, `(a)`, `(i)` become `Part B.4.(1)`, `Part B.4.(1)(a)`. Bare omitted entries (`List I.33`, `List II.11`, `87`, `92`, `130`, `18`) are contentless tokens. S9's `Explanation` is its own token.

## Importing into Hyvmind

1. Download [`constitution-of-india.zip`](https://github.com/relatively-autonomous/hm-ind-constitutionl/releases/download/v1/constitution-of-india.zip) from the [v1 release](https://github.com/relatively-autonomous/hm-ind-constitutionl/releases/tag/v1).
2. In Hyvmind: **Graphs/Sources → import graph** (`parseSourceGraphZip`) and pick the ZIP.

The ZIP layout holds one folder per node: `Constitution of India/<swarm>/<location>/<law token>/`. Inside a law-token folder, `_attributes.md` (YAML frontmatter) carries its `content`, and `Automated Interpretation n.md` files (frontmatter + markdown body) are the interpretation tokens. Names starting with `_` are reserved metadata; `@` is the path separator and must not appear in names. Edges come only from the hierarchy and `{name}` references in interpretation bodies.

The full ZIP is ~3.9 MB (~5.7 MB JSON): fine on localhost, but importing it whole into hyvmind.app may exceed the browser's localStorage quota — split by swarm if needed.

## Extending the curation

Anyone can extend v1 by editing the ZIP directly: unzip it, add or edit nodes/law tokens/interpretations, and re-zip with the top-level `Constitution of India/` folder.

**Version rule:** every swarm's version is in its name, e.g. `Part III. Fundamental Rights (ver 1)`.

- When you modify a swarm (add/edit/remove any node, token or interpretation inside it), **bump that swarm's version number** in its name: `Part III. Fundamental Rights (ver 1)` → `Part III. Fundamental Rights (ver 2)`.
- Swarms you did not touch keep `(ver 1)`.
- A new swarm starts at `(ver 1)`.

Keep the five-node ladder strict (swarm under curation, location under swarm, law token under location, interpretation under law token; no skipping levels), keep node names free of `@ / \ : * ? " < > |`, and keep the law token's exact words in its `content` attribute. If you rebuild with `tools/graph.py`, the same rule applies to the swarm names in `PARTS`, `PREAMBLE_SWARM` and `SCHEDULES_SWARM`.

## Repository layout

| Path | What |
|---|---|
| `constitution-of-india.zip` | The v1 ZIP (attached to GitHub Release [v1](https://github.com/relatively-autonomous/hm-ind-constitutionl/releases/tag/v1); generated by `tools/graph.py`) |
| `data/graph.json` | The graph in Hyvmind's public read shape (generated) |
| `tools/graph.py` | Builder + validator + local server; `python tools/graph.py` rebuilds `data/graph.json`, `build/graph/` and the ZIP |
| `graph-ui/` | Hyvmind's graph detail UI ported for viewing the graph on localhost (see its README; files copied from hyvmind are GPL-3.0) |
| `build/` | Generated tree `build/graph/` and UI build `build/graph-ui/` (gitignored) |
| `data/`, `Leanvidhan/`, `tools/`, `site/`, `docs/` | leanvidhan source data, Lean formalisation, tools and site (forked from `Kuberwastaken/leanvidhan`) |

## Build, serve, preview

```sh
python tools/graph.py                      # rebuild data/graph.json, build/graph/, constitution-of-india.zip
cd graph-ui && pnpm install && pnpm build  # once, or after editing graph-ui (-> build/graph-ui/)
python tools/graph.py --serve              # http://localhost:8765/ + /graph.json
cd graph-ui && pnpm dev                    # UI hot reload on :5173, proxies /graph.json to :8765
```

## For agents extending it

- Never hand-edit `data/graph.json` or the ZIP without also updating what generates them; change `tools/graph.py` / the source `data/`, rebuild, and bump the modified swarm's version in its name.
- `check_graph()` enforces the invariants (unique IDs, IDs equal to `parent@name` paths, no attributes on curation/swarm/location, law tokens only `content`, well-formed interp attributes); `data/graph.json` is written only after it passes.
- Rule quotes are read from `data/`, never hard-coded. Change rule attachment via `OVERRIDES` (article, exact line prefix, citation) or the parent-lead heuristic in `parse_lines`.
- Changing the Preamble split means editing `PREAMBLE_CHUNKS`; the build fails if it no longer joins to the Preamble text.
- Validation after a build: all 2,623 rules mapped, all 2,909 `_attributes.md` in the ZIP parse as YAML, `unzip -t` clean, counts as above.

## Credits and licences

The graph is derived from [leanvidhan](https://github.com/Kuberwastaken/leanvidhan) by Kuber Mehta (Apache 2.0), forked here as the source data, Lean formalisation and tools. [Hyvmind](https://github.com/relatively-autonomous/hyvmind) supplies the five-node hierarchy and the graph UI; files in `graph-ui/` copied from hyvmind remain GPL-3.0 (see `graph-ui/README.md`). The text of the Constitution and of Acts is not ours to license; see [NOTICE](NOTICE) and [LICENSE](LICENSE).
