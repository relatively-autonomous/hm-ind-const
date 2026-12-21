import type { Edge, SourceGraph, SourceNode, SourceRef } from "../types/sourceGraph";

// Shape of leanvidhan's data/graph.json: Hyvmind's public read shape
// (GET /api/graphs/{id}) with weighted attributes on interpretation tokens.
interface WeightedValue {
  value: string;
  weight: number;
}

interface WeightedAttribute {
  key: string;
  weightedValues: WeightedValue[];
}

interface ReadNode {
  id: string;
  name: string;
  type: string;
  parentId?: string;
  tags?: string[];
  content?: string;
  attributes?: WeightedAttribute[];
  sources?: SourceRef[];
  creator?: string;
  createdAt?: number;
}

interface ReadEdge {
  source: string;
  target: string;
  label: string;
  bidirectional: boolean;
}

export interface ReadGraph {
  revision: number;
  curations: ReadNode[];
  swarms: ReadNode[];
  locations: ReadNode[];
  lawTokens: ReadNode[];
  interpretationTokens: ReadNode[];
  edges: ReadEdge[];
}

const NODE_LISTS = [
  "curations",
  "swarms",
  "locations",
  "lawTokens",
  "interpretationTokens",
] as const;

function convertAttributes(
  attrs: WeightedAttribute[] | undefined,
): Record<string, unknown> | undefined {
  if (!attrs || attrs.length === 0) return undefined;
  const out: Record<string, unknown> = {};
  for (const a of attrs) {
    const vals = a.weightedValues.map((w) =>
      w.weight > 1 ? `${w.value}(×${w.weight})` : w.value,
    );
    out[a.key] = vals.length === 1 ? vals[0] : vals.join(", ");
  }
  return out;
}

export function graphJsonToSourceGraph(read: ReadGraph): SourceGraph {
  const all: ReadNode[] = [];
  for (const key of NODE_LISTS) {
    for (const n of read[key] ?? []) all.push(n);
  }
  const idToName = new Map(all.map((n) => [n.id, n.name]));
  const nodes: SourceNode[] = all.map((n) => ({
    id: n.id,
    name: n.name,
    nodeType: n.type as SourceNode["nodeType"],
    content: n.content,
    parentName: n.parentId ? idToName.get(n.parentId) : undefined,
    attributes: convertAttributes(n.attributes),
    sources: n.sources && n.sources.length > 0 ? n.sources : undefined,
  }));
  const edges: Edge[] = [];
  for (const n of all) {
    if (n.parentId) {
      edges.push({
        source: n.parentId,
        target: n.id,
        edgeType: "hierarchy",
        bidirectional: false,
      });
    }
  }
  for (const e of read.edges ?? []) {
    edges.push({
      source: e.source,
      target: e.target,
      label: e.label,
      bidirectional: e.bidirectional,
      edgeType: "cross-ref",
    });
  }
  return {
    id: "constitution-of-india",
    name: read.curations?.[0]?.name ?? "Constitution of India (v1)",
    nodes,
    edges,
    createdAt: Date.now(),
  };
}
