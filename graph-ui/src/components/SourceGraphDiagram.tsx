// @ts-ignore – force-graph ships as a class; the .d.ts types it correctly
import ForceGraph from "force-graph";
import type { LinkObject, NodeObject } from "force-graph";
import { useTheme } from "../lib/useTheme";
import { useCallback, useEffect, useMemo, useRef } from "react";
import { getVariant } from "../lib/themes";
import type { SourceRef } from "../types/sourceGraph";
import type { SourceGraph, SourceNode } from "../types/sourceGraph";
import { computeVisibleNodeIds, isAllVisible } from "../utils/graphVisibility";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

interface FGNode extends NodeObject {
  id: string;
  name: string;
  nodeType: string;
  content?: string;
  parentName?: string;
  attributes?: Record<string, unknown>;
  sources?: SourceRef[];
}

interface FGLink extends LinkObject<FGNode> {
  label?: string;
  edgeType?: string;
}

// Use the class constructor signature directly — no unsafe cast needed
type FGInstance = InstanceType<typeof ForceGraph<FGNode, FGLink>>;

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

const NODE_COLORS: Record<string, string> = {
  curation: "#4a9eff",
  swarm: "#ff7f50",
  location: "#90EE90",
  lawEntity: "#FFD700",
  interpEntity: "#DA70D6",
};

const BG_DARK = "#0a0a0a";
const BG_LIGHT = "#f5f5f5";

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

interface SourceGraphDiagramProps {
  graph: SourceGraph;
  width?: number;
  height?: number;
  onNodeClick?: (node: SourceNode) => void;
  graphId?: string;
  searchText?: string;
  visibleNodeTypes?: Set<string>;
  attributeFilterText?: string;
  onFitToVisible?: (fitFn: () => void) => void;
  autoFitOnLoad?: boolean;
}

export function SourceGraphDiagram({
  graph,
  width,
  height,
  onNodeClick,
  graphId,
  searchText,
  visibleNodeTypes,
  attributeFilterText,
  onFitToVisible,
  autoFitOnLoad,
}: SourceGraphDiagramProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const fgRef = useRef<FGInstance | null>(null);
  const { resolvedTheme } = useTheme();

  // Per-instance position cache — persists across re-renders, resets on unmount
  const positionCacheRef = useRef<
    Map<string, Map<string, { x: number; y: number }>>
  >(new Map());
  const currentGraphIdRef = useRef<string>("");

  // Hover highlight state
  const hoveredNodeIdRef = useRef<string | null>(null);
  const neighborIdsRef = useRef<Set<string>>(new Set());

  const isDark = getVariant(resolvedTheme || "minimalist-dark") === "dark";

  // Stable refs — carry updates without recreating the graph instance
  const onNodeClickRef = useRef(onNodeClick);
  useEffect(() => {
    onNodeClickRef.current = onNodeClick;
  }, [onNodeClick]);

  const isDarkRef = useRef(isDark);
  useEffect(() => {
    isDarkRef.current = isDark;
    // Push background color update to existing instance on theme change
    if (fgRef.current) {
      fgRef.current.backgroundColor(isDark ? BG_DARK : BG_LIGHT);
    }
  }, [isDark]);

  // Keep a ref to graphId so the mount-effect closure can always read the latest value
  const graphIdRef = useRef(graphId);
  useEffect(() => {
    graphIdRef.current = graphId;
  }, [graphId]);

  // Current visible node id set + whether everything is visible — read by the
  // zoomToFit callbacks without recreating the graph instance.
  const visibleIdsRef = useRef<Set<string>>(new Set());
  const allVisibleRef = useRef(true);
  const hasAutoFittedRef = useRef(false);

  // Keep the graph prop available to the visibility effect
  const graphRef = useRef(graph);
  useEffect(() => {
    graphRef.current = graph;
  }, [graph]);

  const autoFitOnLoadRef = useRef(autoFitOnLoad);

  // Zoom to the currently visible nodes (all nodes, or just the filtered set)
  const fitVisible = useCallback(() => {
    const fg = fgRef.current;
    if (!fg) return;
    if (allVisibleRef.current) {
      fg.zoomToFit(400);
    } else {
      fg.zoomToFit(400, undefined, (node) =>
        visibleIdsRef.current.has((node as FGNode).id),
      );
    }
  }, []);

  // Ref to expose the fit-to-visible function to the parent
  const onFitToVisibleRef = useRef(onFitToVisible);
  useEffect(() => {
    onFitToVisibleRef.current = onFitToVisible;
  }, [onFitToVisible]);

  // Transform SourceGraph → force-graph data
  const graphData = useMemo(() => {
    const nodes: FGNode[] = graph.nodes.map((n) => {
      return {
        id: n.id ?? n.name,
        name: n.name,
        nodeType: n.nodeType,
        content: n.content,
        parentName: n.parentName,
        attributes: n.attributes,
        sources: n.sources,
      };
    });

    // Restore cached positions so the force simulation starts from the last
    // known layout instead of randomising on every remount
    const effectiveGraphId = graphId ?? "";
    const cachedPositions = positionCacheRef.current.get(effectiveGraphId);
    if (cachedPositions) {
      for (const node of nodes) {
        const pos = cachedPositions.get(node.id);
        if (pos) {
          (node as NodeObject).x = pos.x;
          (node as NodeObject).y = pos.y;
        }
      }
    }

    const nodeFullPaths = new Set(nodes.map((n) => n.id));

    const links: FGLink[] = graph.edges
      .filter((e) => {
        const ok = nodeFullPaths.has(e.source) && nodeFullPaths.has(e.target);
        if (!ok) {
          console.warn(
            `[SourceGraph] Dropping edge: source="${e.source}" target="${e.target}" — one or both not found in nodes.`,
          );
        }
        return ok;
      })
      .map((e) => ({
        source: e.source,
        target: e.target,
        label: e.label,
        edgeType: e.edgeType,
      }));

    if (nodes.length === 0) {
      console.error(
        "[SourceGraph] Graph has zero nodes — check parser output.",
        graph,
      );
    }

    return { nodes, links };
  }, [graph, graphId]); // eslint-disable-line react-hooks/exhaustive-deps

  const graphDataRef = useRef(graphData);
  useEffect(() => {
    graphDataRef.current = graphData;
  }, [graphData]);

  // ------------------------------------------------------------------
  // Mount: create force-graph instance with correct `new` constructor
  // ------------------------------------------------------------------
  // biome-ignore lint/correctness/useExhaustiveDependencies: mount once — refs carry all updates
  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    // force-graph is a class — instantiate with `new`
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const fg: FGInstance = new (ForceGraph as any)(el);
    fgRef.current = fg;

    // Set background immediately so the canvas isn't transparent
    fg.backgroundColor(isDarkRef.current ? BG_DARK : BG_LIGHT);

    fg.autoPauseRedraw(false)
      .nodeId("id")
      .nodeLabel("name")
      .linkLabel("label")
      .linkDirectionalArrowLength(6)
      .linkDirectionalArrowRelPos(1)
      .linkLineDash((link) =>
        (link as unknown as FGLink).edgeType === "cross-ref" ? [5, 4] : null,
      )
      .linkColor((link) => {
        const neighborIds = neighborIdsRef.current;
        if (neighborIds.size === 0) return "#888888";
        const sourceId = String(
          typeof link.source === "object" ? link.source.id : link.source,
        );
        const targetId = String(
          typeof link.target === "object" ? link.target.id : link.target,
        );
        if (
          sourceId &&
          targetId &&
          neighborIds.has(sourceId) &&
          neighborIds.has(targetId)
        ) {
          return "#888888";
        }
        return "rgba(136,136,136,0.08)";
      })
      .linkDirectionalArrowColor((link) => {
        const neighborIds = neighborIdsRef.current;
        if (neighborIds.size === 0) return "#888888";
        const sourceId = String(
          typeof link.source === "object" ? link.source.id : link.source,
        );
        const targetId = String(
          typeof link.target === "object" ? link.target.id : link.target,
        );
        if (
          sourceId &&
          targetId &&
          neighborIds.has(sourceId) &&
          neighborIds.has(targetId)
        ) {
          return "#888888";
        }
        return "rgba(136,136,136,0.08)";
      })
      .nodeColor((node) => NODE_COLORS[node.nodeType] ?? "#888888")
      .nodeCanvasObject((node, ctx, globalScale) => {
        const label = node.name ?? "";
        const r = 6;
        const neighborIds = neighborIdsRef.current;
        const isDimmed = neighborIds.size > 0 && !neighborIds.has(node.id);
        ctx.globalAlpha = isDimmed ? 0.15 : 1.0;
        ctx.beginPath();
        ctx.arc(node.x ?? 0, node.y ?? 0, r, 0, 2 * Math.PI);
        ctx.fillStyle = NODE_COLORS[node.nodeType] ?? "#888888";
        ctx.fill();
        if (globalScale >= 0.6) {
          const fontSize = Math.max(10 / globalScale, 2);
          ctx.font = `${fontSize}px monospace`;
          ctx.textAlign = "center";
          ctx.textBaseline = "top";
          ctx.fillStyle = isDarkRef.current
            ? "rgba(255,255,255,0.8)"
            : "rgba(0,0,0,0.8)";
          ctx.fillText(label, node.x ?? 0, (node.y ?? 0) + r + 2);
        }
        ctx.globalAlpha = 1.0;
      })
      .nodeCanvasObjectMode(() => "replace")
      .onNodeHover((node) => {
        if (node) {
          const neighborIds = new Set<string>();
          neighborIds.add(node.id);
          for (const link of graphDataRef.current.links) {
            const srcId = String(
              typeof link.source === "object" ? link.source.id : link.source,
            );
            const tgtId = String(
              typeof link.target === "object" ? link.target.id : link.target,
            );
            if (srcId === node.id) neighborIds.add(tgtId);
            if (tgtId === node.id) neighborIds.add(srcId);
          }
          neighborIdsRef.current = neighborIds;
          hoveredNodeIdRef.current = node.id;
        } else {
          neighborIdsRef.current = new Set();
          hoveredNodeIdRef.current = null;
        }
      })
      .onNodeClick((node) => {
        if (onNodeClickRef.current) {
          const sourceNode: SourceNode = {
            id: node.id,
            name: node.name,
            nodeType: node.nodeType as SourceNode["nodeType"],
            content: node.content,
            parentName: node.parentName,
            attributes: node.attributes,
            sources: node.sources,
          };
          onNodeClickRef.current(sourceNode);
        }
      });

    // Cache node positions when the simulation settles
    fg.onEngineStop(() => {
      const effectiveId = graphIdRef.current ?? "";
      // Only capture once per graphId — subsequent stops for the same graph
      // don't overwrite the initial capture (avoids stale micro-adjustments)
      if (effectiveId === currentGraphIdRef.current) return;
      const nodesData = (
        fg.graphData() as {
          nodes: Array<{ id: string; x?: number; y?: number }>;
        }
      ).nodes;
      const posMap = new Map<string, { x: number; y: number }>();
      for (const n of nodesData) {
        if (n.id && n.x !== undefined && n.y !== undefined) {
          posMap.set(n.id, { x: n.x, y: n.y });
        }
      }
      positionCacheRef.current.set(effectiveId, posMap);
      currentGraphIdRef.current = effectiveId;

      // Expose the fit function to the parent after first layout
      if (onFitToVisibleRef.current) {
        onFitToVisibleRef.current(fitVisible);
      }

      // Auto-frame once when opened from a fuzzy-finder selection
      if (autoFitOnLoadRef.current && !hasAutoFittedRef.current) {
        hasAutoFittedRef.current = true;
        fitVisible();
      }
    });

    // Set initial size before pushing data so the canvas has dimensions
    const w = el.clientWidth;
    const h = el.clientHeight;
    if (w > 0 && h > 0) {
      fg.width(w).height(h);
    }

    // Push the current graph data
    fg.graphData(graphDataRef.current);

    return () => {
      fg._destructor();
      fgRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []); // mount once — refs carry all updates

  // ------------------------------------------------------------------
  // Push graph data changes after mount
  // ------------------------------------------------------------------
  useEffect(() => {
    if (!fgRef.current) return;
    fgRef.current.graphData(graphData);
  }, [graphData]);

  // ------------------------------------------------------------------
  // Apply visibility filter when searchText / node types / attributes change.
  // Matched nodes keep their immediate (one undirected hop) neighbours visible.
  // ------------------------------------------------------------------
  useEffect(() => {
    const fg = fgRef.current;
    if (!fg) return;

    const filters = { searchText, visibleNodeTypes, attributeFilterText };
    const allVisible = isAllVisible(filters);
    const visibleIds = computeVisibleNodeIds(graphRef.current, filters);

    allVisibleRef.current = allVisible;
    visibleIdsRef.current = visibleIds;

    if (allVisible) {
      fg.nodeVisibility(true);
      fg.linkVisibility(true);
    } else {
      const isNodeVisible = (node: FGNode) => visibleIds.has(node.id);
      fg.nodeVisibility(isNodeVisible);
      fg.linkVisibility((link) => {
        const src = link.source;
        const tgt = link.target;
        if (typeof src === "object" && typeof tgt === "object") {
          return (
            isNodeVisible(src as unknown as FGNode) &&
            isNodeVisible(tgt as unknown as FGNode)
          );
        }
        return true;
      });
    }
  }, [searchText, visibleNodeTypes, attributeFilterText]);

  // ------------------------------------------------------------------
  // Re-expose fit function whenever onFitToVisible prop changes
  // ------------------------------------------------------------------
  useEffect(() => {
    if (!fgRef.current || !onFitToVisible) return;
    onFitToVisible(fitVisible);
  }, [onFitToVisible, fitVisible]);

  // ------------------------------------------------------------------
  // Sync dimensions
  // ------------------------------------------------------------------
  const updateSize = useCallback(() => {
    const el = containerRef.current;
    if (!el || !fgRef.current) return;
    const w = width ?? el.clientWidth;
    const h = height ?? el.clientHeight;
    if (w > 0 && h > 0) {
      fgRef.current.width(w).height(h);
    }
  }, [width, height]);

  useEffect(() => {
    updateSize();
    const el = containerRef.current;
    if (!el) return;
    const ro = new ResizeObserver(updateSize);
    ro.observe(el);
    return () => ro.disconnect();
  }, [updateSize]);

  // Compute visible node count for the status bar
  const visibleNodeCount = useMemo(() => {
    const filters = { searchText, visibleNodeTypes, attributeFilterText };
    if (isAllVisible(filters)) return graph.nodes.length;
    return computeVisibleNodeIds(graph, filters).size;
  }, [graph, searchText, visibleNodeTypes, attributeFilterText]);

  return (
    <div
      className="relative w-full h-full flex flex-col border border-dashed border-border font-mono"
      style={{ minHeight: 0 }}
    >
      <div
        ref={containerRef}
        className="flex-1 w-full"
        style={{ minHeight: 0, overflow: "hidden" }}
        aria-label="Source graph visualization"
      />
      <div className="flex items-center justify-between px-3 py-1 border-t border-dashed border-border bg-background shrink-0">
        <span className="font-mono text-xs text-muted-foreground">
          {visibleNodeCount !== graph.nodes.length ? (
            <>
              <span className="text-foreground">{visibleNodeCount}</span>
              {" / "}
              {graph.nodes.length} nodes
            </>
          ) : (
            <>{graph.nodes.length} nodes</>
          )}
          {" · "}
          {(() => {
            const hierarchyCount = graph.nodes.length - 1;
            const crossRefCount = graph.edges.length - hierarchyCount;
            return `${crossRefCount} cross-ref, ${hierarchyCount} hierarchy`;
          })()}
          {graphData.nodes.length !== graph.nodes.length && (
            <span className="text-destructive ml-2">
              ({graphData.nodes.length} rendered)
            </span>
          )}
        </span>
        <span className="font-mono text-xs text-muted-foreground">
          {graph.name}
        </span>
      </div>
    </div>
  );
}

export default SourceGraphDiagram;
