import { useEffect, useMemo, useRef, useState } from "react";
import FilterPanel from "./components/FilterPanel";
import GraphFuzzyFinder, {
  type SearchableItem,
} from "./components/GraphFuzzyFinder";
import OntologyModal from "./components/OntologyModal";
import PublicNodeDetailsPanel from "./components/PublicNodeDetailsPanel";
import SourceGraphDiagram from "./components/SourceGraphDiagram";
import type { SourceGraph, SourceNode } from "./types/sourceGraph";
import { graphJsonToSourceGraph, type ReadGraph } from "./utils/graphJson";
import { computeVisibleNodeIds, isAllVisible } from "./utils/graphVisibility";
import { generateFullSourceGraphTurtle } from "./utils/sourceGraphOntologyTurtle";

// ---------------------------------------------------------------------------
// Filter state (same model as hyvmind's PublicGraphView)
// ---------------------------------------------------------------------------

const ALL_NODE_TYPES = new Set([
  "curation",
  "swarm",
  "location",
  "lawEntity",
  "interpEntity",
]);

interface FilterState {
  searchText: string;
  visibleNodeTypes: Set<string>;
  isCollapsed: boolean;
  attributeFilterText?: string;
}

const defaultFilterState = (): FilterState => ({
  searchText: "",
  visibleNodeTypes: new Set(ALL_NODE_TYPES),
  isCollapsed: false,
  attributeFilterText: undefined,
});

function Spinner() {
  return (
    <div className="flex flex-1 items-center justify-center min-h-0">
      <div
        className="w-6 h-6 border-2 border-border border-t-foreground rounded-full"
        style={{ animation: "spin 0.8s linear infinite" }}
        aria-label="Loading"
      />
    </div>
  );
}

// ---------------------------------------------------------------------------
// App: the graph detail view (PublicGraphView's GraphDetail + fuzzy finder)
// fed from the local data/graph.json instead of a canister.
// ---------------------------------------------------------------------------

export default function App() {
  const [read, setRead] = useState<ReadGraph | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    fetch("graph.json")
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((data: ReadGraph) => {
        if (alive) setRead(data);
      })
      .catch((e) => {
        if (alive) setError(e instanceof Error ? e.message : String(e));
      });
    return () => {
      alive = false;
    };
  }, []);

  const convertedGraph = useMemo(
    () => (read ? graphJsonToSourceGraph(read) : null),
    [read],
  );

  const [selectedNode, setSelectedNode] = useState<SourceNode | null>(null);
  const [ontologyTurtle, setOntologyTurtle] = useState<string | null>(null);
  const [copiedOntology, setCopiedOntology] = useState(false);
  const [searchSelectKey, setSearchSelectKey] = useState(0);
  const [autoFitOnOpen, setAutoFitOnOpen] = useState(false);
  const [filterState, setFilterState] = useState<FilterState>(() =>
    defaultFilterState(),
  );

  // Fit-to-visible
  const fitFnRef = useRef<(() => void) | null>(null);
  const handleFitToVisible = () => {
    fitFnRef.current?.();
  };
  const handleFitRegister = (fn: () => void) => {
    fitFnRef.current = fn;
  };

  // Visible node count for FilterPanel
  const visibleNodeCount = useMemo(() => {
    if (!convertedGraph) return 0;
    const filters = {
      searchText: filterState.searchText,
      visibleNodeTypes: filterState.visibleNodeTypes,
      attributeFilterText: filterState.attributeFilterText,
    };
    if (isAllVisible(filters)) return convertedGraph.nodes.length;
    return computeVisibleNodeIds(convertedGraph, filters).size;
  }, [
    convertedGraph,
    filterState.searchText,
    filterState.visibleNodeTypes,
    filterState.attributeFilterText,
  ]);

  const handleOntology = () => {
    if (!convertedGraph) return;
    setOntologyTurtle(generateFullSourceGraphTurtle(convertedGraph));
    setCopiedOntology(false);
  };

  const handleCopyOntology = () => {
    if (!ontologyTurtle) return;
    navigator.clipboard.writeText(ontologyTurtle);
    setCopiedOntology(true);
    setTimeout(() => setCopiedOntology(false), 2000);
  };

  const handleFuzzySelect = (item: SearchableItem) => {
    let attributeFilterText: string | undefined;
    let searchText = "";
    if (item.type === "node" && item.node) {
      searchText = item.node.name;
    } else if (item.type === "edge" && item.sourceName) {
      searchText = item.sourceName;
    } else if (item.type === "attribute" && item.nodeName) {
      searchText = item.nodeName;
      attributeFilterText = `${item.key}${item.value ? `:${item.value}` : ""}`;
    }
    setFilterState({
      ...defaultFilterState(),
      ...(attributeFilterText && { attributeFilterText }),
      searchText,
    });
    setAutoFitOnOpen(true);
    setSearchSelectKey((k) => k + 1);
  };

  const graphName = convertedGraph?.name ?? "Constitution of India (v1)";
  const graphId = convertedGraph?.id ?? "constitution-of-india";
  const currentGraph: SourceGraph | null = convertedGraph;

  return (
    <div className="flex flex-col h-full bg-background font-mono text-foreground">
      <div className="flex items-center gap-3 px-4 py-2 h-11 border-b border-dashed border-border bg-card shrink-0">
        <span className="font-mono text-sm text-foreground font-semibold shrink-0">
          {graphName}
        </span>
        {currentGraph && (
          <span className="font-mono text-xs text-muted-foreground shrink-0">
            {currentGraph.nodes.length} nodes, {currentGraph.edges.length} edges
          </span>
        )}
        <div className="ml-auto w-full max-w-sm">
          {currentGraph && (
            <GraphFuzzyFinder
              graph={currentGraph}
              onSelect={handleFuzzySelect}
            />
          )}
        </div>
      </div>

      {!read && !error && <Spinner />}

      {error && (
        <div className="flex flex-1 items-center justify-center">
          <span className="font-mono text-xs text-destructive">
            Failed to load graph.json: {error}
          </span>
        </div>
      )}

      {currentGraph && (
        <div className="flex flex-1 min-h-0">
          <div className="flex-1 min-w-0 min-h-0">
            <SourceGraphDiagram
              key={`${graphId}-${searchSelectKey}`}
              graph={currentGraph}
              graphId={graphId}
              onNodeClick={setSelectedNode}
              searchText={filterState.searchText}
              visibleNodeTypes={filterState.visibleNodeTypes}
              attributeFilterText={filterState.attributeFilterText}
              onFitToVisible={handleFitRegister}
              autoFitOnLoad={autoFitOnOpen}
            />
          </div>
          <FilterPanel
            searchText={filterState.searchText}
            onSearchChange={(text) =>
              setFilterState((prev) => ({ ...prev, searchText: text }))
            }
            visibleNodeTypes={filterState.visibleNodeTypes}
            onNodeTypesChange={(types) =>
              setFilterState((prev) => ({ ...prev, visibleNodeTypes: types }))
            }
            attributeFilterText={filterState.attributeFilterText ?? ""}
            onAttributeFilterChange={(text) =>
              setFilterState((prev) => ({
                ...prev,
                attributeFilterText: text || undefined,
              }))
            }
            totalNodes={currentGraph.nodes.length}
            visibleNodes={visibleNodeCount}
            onReset={() => setFilterState(defaultFilterState())}
            onFitToVisible={handleFitToVisible}
            isCollapsed={filterState.isCollapsed}
            onToggleCollapsed={() =>
              setFilterState((prev) => ({
                ...prev,
                isCollapsed: !prev.isCollapsed,
              }))
            }
            onOntology={handleOntology}
          />
        </div>
      )}

      {selectedNode && (
        <PublicNodeDetailsPanel
          node={selectedNode}
          onClose={() => setSelectedNode(null)}
        />
      )}

      {ontologyTurtle && (
        <OntologyModal
          turtle={ontologyTurtle}
          onClose={() => setOntologyTurtle(null)}
          onCopy={handleCopyOntology}
          copied={copiedOntology}
          graphName={graphName}
        />
      )}
    </div>
  );
}
