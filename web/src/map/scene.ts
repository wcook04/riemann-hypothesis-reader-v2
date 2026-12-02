// The RH adapter to the Library / paired-essay layout and connector router.
import { layoutTree } from "./engine/layout";
import { METRICS, type EngineEdge, type Rect } from "./engine/types";
import { polygonPath, roundedPath, route } from "./engine/router";
import type { Link } from "./links";

export interface SceneNode {
  id: string;
  title: string;
  tone?: number;
}
export type SceneEdge = Link & { dashed?: boolean };
export type CanvasModel = {
  root: string;
  nodes: SceneNode[];
  edges: SceneEdge[];
  overview?: boolean;
};
export function buildScene(
  model: CanvasModel,
  width: number,
  heights: Map<string, number>,
) {
  const ids = model.nodes.map((n) => n.id);
  let structural: EngineEdge[];
  if (model.overview) {
    structural = model.edges.map((e) => ({
      key: e.key,
      from: e.to,
      to: e.from,
      kind: "record",
    }));
  } else {
    // The source has contextual cycles and parallel reports. Use recorded
    // adjacencies just to position its cards. The displayed links below always
    // retain their own endpoints and direction, independently of this forest.
    const neighbors = new Map<string, { id: string; key: string }[]>();
    for (const e of model.edges) {
      for (const [a, b] of [
        [e.to, e.from],
        [e.from, e.to],
      ]) {
        const row = neighbors.get(a) || [];
        row.push({ id: b, key: e.key });
        neighbors.set(a, row);
      }
    }
    const seen = new Set<string>();
    structural = [];
    for (const start of [model.root, ...ids]) {
      if (seen.has(start)) continue;
      seen.add(start);
      const queue = [start];
      for (let at = 0; at < queue.length; at++)
        for (const peer of neighbors.get(queue[at]) || []) {
          if (seen.has(peer.id)) continue;
          seen.add(peer.id);
          queue.push(peer.id);
          structural.push({
            key: peer.key,
            from: queue[at],
            to: peer.id,
            kind: "record",
            ghost: true,
          });
        }
    }
  }
  const { layout, plan } = layoutTree({
    root: model.root,
    nodes: ids,
    edges: structural,
    size: (id) => ({ w: width, h: heights.get(id) || 48 }),
    metrics: {
      ...METRICS,
      sepCard: model.overview ? 16 : 25,
      gapMin: model.overview ? 29 : 48,
    },
    wrap: model.overview ? undefined : Math.ceil(Math.sqrt(ids.length)),
  });
  const boxes = layout.boxes;
  const routed = route(plan, {
    boxes,
    dummyX: (key) => layout.dummies.get(key)!.x,
  });
  const wires = new Map<string, { d: string; head: string | null }>();
  for (const e of plan.edges.values()) {
    const traced = routed.edges.get(e.key);
    if (!traced) continue;
    const arrow = routed.heads.get(e.key);
    wires.set(e.key, {
      d: roundedPath(traced.points, METRICS.radius),
      head: arrow ? polygonPath(arrow) : null,
    });
  }
  const bounds = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity };
  const take = (x: number, y: number) => {
    bounds.x0 = Math.min(x, bounds.x0);
    bounds.y0 = Math.min(y, bounds.y0);
    bounds.x1 = Math.max(x, bounds.x1);
    bounds.y1 = Math.max(y, bounds.y1);
  };
  boxes.forEach((r: Rect) => {
    take(r.x, r.y);
    take(r.x + r.w, r.y + r.h);
  });
  for (const e of routed.edges.values())
    for (const p of e.points) take(p.x, p.y);
  return { bounds, boxes, wires };
}
