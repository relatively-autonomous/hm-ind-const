# graph-ui

Local knowledge-graph viewer for `data/graph.json`, ported from hyvmind's graph
detail view (https://github.com/relatively-autonomous/hyvmind, `src/frontend/src`):

- `components/SourceGraphDiagram.tsx` — force-graph canvas
- `components/FilterPanel.tsx` — search / attribute / node-type filters
- `components/PublicNodeDetailsPanel.tsx` — node details overlay
- `components/GraphFuzzyFinder.tsx` — fuzzy search over nodes, edges, attributes
- `components/OntologyModal.tsx` + `utils/sourceGraphOntologyTurtle.ts`,
  `utils/coreOntology.ts`, `utils/ontologySanitize.ts` — Turtle export
- `utils/graphVisibility.ts`, `types/sourceGraph.ts`, `lib/themes.ts`

Local adaptations: `App.tsx` loads `/graph.json` and converts it with
`utils/graphJson.ts`; `lib/useTheme.ts` fixes the theme to hyvmind's default
minimalist-dark; the backend hooks were replaced by the local graph.

The files copied from hyvmind are licensed under GPL-3.0 (hyvmind's licence).
