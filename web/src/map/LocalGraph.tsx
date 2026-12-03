// RH edition changes: group actual directed record rows by relation and formal comparison, and use the paper’s stored topic tones.
// The claims around one claim, read left to right like a sentence: what backs the claim on the
// left, the claim in the middle, what it leads to on the right. Neighbours sit in small groups,
// and a group's heading says the relation in two or three plain words ("Supported by",
// "Examples", "Answers"), so a card holds a title and nothing else. One arrow per group points
// right, toward the claim that the group bears on. Claims that go with the middle one sit under it.
// Group headings expand their cards, following the Library reader's FocusGraph disclosure: a small
// group opens in place inside a frame that keeps its height, and the camera keeps the heading
// still and then moves just enough to show the group (FocusGraph toggle and reveal).
// How a neighbour is linked to the middle claim is said in a sentence under the drawing while the
// pointer is on its card (onNote).
//
// After the Library reader's focus graph (lean-exposition site/src/map/FocusGraph.tsx, Apache-2.0):
// the browser lays out the cards, the lines are measured from them afterwards, and the camera
// (drag to pan, wheel and pinch to zoom, fit on a new subject) is that file's, reduced to what a
// small graph needs.
//
// The fit chooses a width for the drawing as well as a scale. Laid out wider, the titles wrap onto
// fewer lines (a card may be as wide as its title) and the drawing is shorter, so a frame that is
// wide for its height shows the whole drawing a little smaller where the same drawing at the
// frame's own width would be cut off.

import {
  useCallback,
  useEffect,
  useId,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { type Edge, relation } from "./model";
import { graphWheel } from "./graphWheel";
import { boxInView, cameraMotion, revealBox, zoomAt, type View } from "./engine/camera";

export interface ClaimNode {
  id: string;
  title: string;
  text: string;
  tone?: number;
}
const direction: Record<string, [string, string]> = {
  uses: ["Inputs", "Used by"],
  bounds: ["Bounds from", "Bounds"],
  proves: ["Proved from", "Proves"],
  chooses: ["Choice from", "Chooses"],
  illustrates: ["Illustrated by", "Illustrates"],
  checks: ["Checked by", "Checks"],
  supports: ["Supported by", "Supports"],
  formalizes: ["Lean comparisons", "Compared with"],
  connection: ["Incoming links", "Outgoing links"],
};
import "./local-graph.css";

interface Props {
  model: ReturnType<typeof graphModel>;
  /** The claim in the middle. */
  subject: string;
  /** The claims of the sentence in hand, while another claim is in the middle: their cards are marked as the way back. */
  home?: readonly string[];
  onOpen(claim: string): void;
  /** What to say under the drawing: the claim under the pointer and why it is linked, or nothing. */
  onNote?(note: { id: string; title: string; text: string } | null): void;
  /** The drawing's height at reading size and the frame's own width: the least height its frame is given. */
  onHeight?(height: number, minimum?: number): void;
  renderNote?(text: string): React.ReactNode;
}

export interface Group {
  key: string;
  label: string;
  side: "before" | "after" | "beside";
  rows: { node: ClaimNode; why: string }[];
}

interface Wire {
  key: string;
  d: string;
  head: string | null;
  plain: boolean;
}

const K_MIN = 0.4;
const K_MAX = 2;
/** A title is never fitted smaller than this on screen, in px: the fit stops there and the rest is a drag away. */
const SMALLEST_TITLE = 10;
/** A title this size on screen is still easy to read: the frame need be no taller than the drawing at that size. */
const EASY_TITLE = 13;
/** The scales the fit tries, largest first. The first keeps a title in a tall frame no larger than the notes above it. */
const FITS = [1.1, 1.05, 1, 0.94, 0.88, 0.82, 0.77, 0.72, 0.68, 0.64, 0.6];
const MARGIN = 12;
/** The world's side padding in local-graph.css. */
const PAD = 14;
/** The frame a revealed box must lie inside: the zoom tools stand over its foot (FocusGraph TOOLS_ROOM). */
function revealFrame(s: HTMLElement) {
  const tools = s.querySelector<HTMLElement>(".lg__tools");
  const bottom = MARGIN + (tools ? tools.offsetHeight + 8 : 0);
  return {
    width: s.clientWidth,
    height: s.clientHeight,
    insets: { top: MARGIN, right: MARGIN, bottom, left: MARGIN },
  };
}
/** As in FocusGraph, longer lists open beside the drawing. */
const LIST_ABOVE = 8;

/** A box in the world's own coordinates, unaffected by the camera. */
function worldBox(w: HTMLElement, el: HTMLElement) {
  let x = 0;
  let y = 0;
  for (
    let node: HTMLElement | null = el;
    node && node !== w;
    node = node.offsetParent as HTMLElement | null
  ) {
    x += node.offsetLeft;
    y += node.offsetTop;
  }
  return { x0: x, y0: y, x1: x + el.offsetWidth, y1: y + el.offsetHeight };
}

/** The groups around the subject, as the drawing lays them out. Shared with the caption under the
    drawing (Neighborhood), which reserves one line per card it can show. */
export function graphModel(
  nodes: readonly ClaimNode[],
  edges: readonly Edge[],
  subject: string,
) {
  const byId = new Map(nodes.map((node) => [node.id, node]));
  const groups = new Map<string, Group>();
  for (const edge of edges) {
    const side =
      edge.to === subject
        ? "before"
        : edge.from === subject
          ? "after"
          : undefined;
    if (!side) continue;
    const id = side === "before" ? edge.from : edge.to;
    const node = byId.get(id);
    if (!node) continue;
    const rel = relation(edge);
    const verdict = edge.fidelity
      ? {
          same: "same statement",
          input: "input",
          part: "partial",
          different: "different",
          weaker: "weaker",
          stronger: "stronger",
          background: "background",
        }[edge.fidelity] || edge.fidelity
      : "";
    const key = side + ":" + rel + ":" + verdict;
    const names = direction[rel] || [rel + " in", rel + " out"];
    const label =
      names[side === "before" ? 0 : 1] + (verdict ? " · " + verdict : "");
    if (!groups.has(key)) groups.set(key, { key, label, side, rows: [] });
    const rows = groups.get(key)!.rows;
    const why =
      edge.reads_as || edge.how || edge.note || edge.why || edge.label || rel;
    const previous = rows.find((r) => r.node.id === id);
    if (!previous) rows.push({ node, why });
    else if (previous.why !== why) previous.why += " " + why;
  }
  const sideGroups = (side: Group["side"]) =>
    [...groups.values()].filter((g) => g.side === side);
  return {
    center: byId.get(subject),
    before: sideGroups("before"),
    after: sideGroups("after"),
    beside: undefined as Group | undefined,
  };
}

/** On crowded sides, keep the later relation names visible as folded groups. */
function previewCount(groups: readonly Group[], group: Group) {
  const side = groups.filter((other) => other.side === group.side);
  if (side.length > 3 && side.indexOf(group) >= 2) return 0;
  return side.reduce((n, other) => n + other.rows.length, 0) > 5 ? 1 : 3;
}

/** Include folded cards so their caption space stays stable through expansion. */
export function connectionRows(model: ReturnType<typeof graphModel>) {
  return [...model.before, ...model.after, ...(model.beside ? [model.beside] : [])]
    .flatMap((group) => group.rows);
}

export function LocalGraph({
  model,
  subject,
  home,
  onOpen,
  onNote,
  onHeight,
  renderNote,
}: Props) {
  const stage = useRef<HTMLDivElement>(null);
  const world = useRef<HTMLDivElement>(null);
  const list = useRef<HTMLElement>(null);
  const id = useId();
  const cam = useRef({ x: 0, y: 0, k: 1 });
  const auto = useRef(true);
  const [wires, setWires] = useState<{
    w: number;
    h: number;
    list: Wire[];
  } | null>(null);
  const [listed, setListed] = useState<string | null>(null);
  const [opened, setOpened] = useState<string | null>(null);
  const [hot, setHot] = useState<string | null>(null);
  // The parent's callbacks are read when called, not when the fit is made: a parent that passes a
  // new function on each render (a hover re-renders it) must not make a new fit, which would re-run
  // the layout effect and re-frame the drawing under a stationary pointer.
  const told = useRef({ onHeight, onNote });
  told.current = { onHeight, onNote };
  // While a group is open in place the frame keeps the height it had folded (FocusGraph's fixed
  // canvas): the open group is shown by the camera and never takes height from the panes around it.
  const openNow = useRef(false);
  openNow.current = opened !== null;
  /** The camera before the first group opened, and whether the reader has moved it since. */
  const before = useRef<{ view: View; auto: boolean; moved: boolean } | null>(null);
  /** The toggled group's heading on screen before the toggle, so the toggle leaves it where it is. */
  const anchor = useRef<{ key: string; x: number; y: number } | null>(null);
  const handled = () => {
    if (before.current) before.current.moved = true;
  };

  const apply = useCallback((view: View) => {
    cam.current = view;
    const { x, y, k } = view;
    if (world.current)
      world.current.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) scale(${k.toFixed(4)})`;
  }, []);
  const motion = useMemo(() => cameraMotion(apply), [apply]);
  useEffect(() => motion.stop, [motion]);

  const fit = useCallback((animate = false) => {
    const s = stage.current;
    const w = world.current;
    if (!s || !w || !s.clientHeight || !s.clientWidth) return;
    const previousWidth = w.style.width;
    const wide = s.clientWidth;
    const room = s.clientHeight - 2 * MARGIN;
    // The drawing is the columns; the world around them is as wide as it is laid out.
    const span = () => {
      const cols = [...w.querySelectorAll<HTMLElement>(".lg__col")];
      return {
        left: Math.min(...cols.map((col) => col.offsetLeft)),
        right: Math.max(...cols.map((col) => col.offsetLeft + col.offsetWidth)),
      };
    };
    // The largest scale at which the whole drawing is inside the frame. At scale k it is laid out
    // wide / k across, so that scaled it spans the frame. The same pass finds the least height the
    // frame needs: the drawing's height at the smallest scale that keeps a title easy to read.
    // That height depends on the frame's width alone, so the frame and the fit cannot chase each other.
    const title =
      w.querySelector<HTMLElement>(".lg__group .claim__title") ??
      w.querySelector<HTMLElement>(".claim__title");
    const size = title ? parseFloat(getComputedStyle(title).fontSize) : 14;
    let k = 0;
    let over = 0;
    let last = 1;
    let need = 0;
    let minimum = 0;
    for (const each of FITS) {
      const easy = each <= 1 && each * size >= EASY_TITLE;
      if (each !== FITS[0] && each * size < SMALLEST_TITLE && !easy) break;
      w.style.width = `${Math.round(wide / each)}px`;
      const { left, right } = span();
      // The columns are inside the world's own side padding unless their least widths overflow it.
      const across = right - left <= w.clientWidth - 2 * PAD + 1;
      const tall = Math.ceil(w.offsetHeight * each);
      last = each;
      if (across) {
        minimum = minimum ? Math.min(minimum, tall) : tall;
        if (easy || each === 1) need = need ? Math.min(need, tall) : tall;
      }
      if (!k && across && tall <= room) k = each;
      else if (!k) over = each;
    }
    if (!k) {
      k = last;
      over = 0;
    }
    // The scales tried are steps. Between the last that did not fit and the first that did, four
    // halvings find the largest that fits, so the drawing uses the frame it has.
    for (let step = 0; over && step < 4; step++) {
      const mid = (k + over) / 2;
      w.style.width = `${Math.round(wide / mid)}px`;
      const { left, right } = span();
      if (
        right - left <= w.clientWidth - 2 * PAD + 1 &&
        Math.ceil(w.offsetHeight * mid) <= room
      )
        k = mid;
      else over = mid;
    }
    if (minimum) w.style.width = `${Math.round(wide / k)}px`;
    const { left, right } = span();
    // A narrow phone may still have less room than the readable column
    // widths. Keep those line breaks and shrink the whole drawing to fit.
    if (!minimum) k = Math.min(k, (wide - 2) / (right - left + 2 * PAD));
    const drawing = Math.ceil(w.offsetHeight * k);
    if (!openNow.current)
      told.current.onHeight?.(
        2 * MARGIN + (need || minimum || drawing),
        2 * MARGIN + (minimum || drawing),
      );
    const center = w.querySelector<HTMLElement>(".lg__subject");
    const tall = w.offsetHeight * k > room;
    // A graph too tall to fit at reading size opens on its subject, moved no further than leaves
    // the frame full: no empty band above the drawing while its foot is cut off. The rest is a drag away.
    const onSubject = center
      ? s.clientHeight / 2 -
        (center.offsetTop +
          center.offsetHeight / 2 +
          (center.offsetParent as HTMLElement).offsetTop) *
          k
      : 0;
    const y = tall
      ? Math.min(
          MARGIN,
          Math.max(s.clientHeight - MARGIN - w.offsetHeight * k, onSubject),
        )
      : (s.clientHeight - w.offsetHeight * k) / 2;
    const goal = { k, x: wide / 2 - ((left + right) / 2) * k, y };
    const heading = motion.target;
    if (animate && previousWidth === w.style.width) motion.move(cam.current, goal);
    // A refit caused by the move's own layout (a folding group) leaves a move to the same view running.
    else if (
      !heading ||
      Math.abs(heading.x - goal.x) > 0.5 ||
      Math.abs(heading.y - goal.y) > 0.5 ||
      Math.abs(heading.k - goal.k) > 0.001
    ) {
      motion.stop();
      apply(goal);
    }
  }, [apply, motion]);

  // Measure the boxes and draw one line per group.
  const measure = useCallback(() => {
    const w = world.current;
    if (!w) return;
    const box = (el: HTMLElement | null) => {
      if (!el) return null;
      const b = worldBox(w, el);
      return { x: b.x0, y: b.y0, w: b.x1 - b.x0, h: b.y1 - b.y0 };
    };
    const c = box(w.querySelector<HTMLElement>(".lg__subject"));
    if (!c) return setWires(null);
    const head = 7;
    const arrow = (x: number, y: number) =>
      `M${x.toFixed(1)} ${y.toFixed(1)} l${-head} ${(-head * 0.6).toFixed(1)} v${(head * 1.2).toFixed(1)} z`;
    // From (x1, y1) rightward to (x2, y2): leaves and arrives level, with the arrowhead on a straight run.
    const run = (x1: number, y1: number, x2: number, y2: number) => {
      const end = x2 - head;
      const mx = (x1 + end) / 2;
      return `M${x1.toFixed(1)} ${y1.toFixed(1)} C${mx.toFixed(1)} ${y1.toFixed(1)}, ${mx.toFixed(1)} ${y2.toFixed(1)}, ${(end - 4).toFixed(1)} ${y2.toFixed(1)} H${end.toFixed(1)}`;
    };
    const list: Wire[] = [];
    const spread = (count: number, i: number) =>
      count > 1
        ? (i / (count - 1) - 0.5) * Math.min(c.h - 14, (count - 1) * 12)
        : 0;
    const before = [
      ...w.querySelectorAll<HTMLElement>('.lg__group[data-side="before"]'),
    ];
    before.forEach((el, i) => {
      const g = box(el)!;
      const cy = c.y + c.h / 2 + spread(before.length, i);
      list.push({
        key: el.dataset.group!,
        d: run(g.x + g.w, g.y + g.h / 2, c.x, cy),
        head: arrow(c.x, cy),
        plain: false,
      });
    });
    const after = [
      ...w.querySelectorAll<HTMLElement>('.lg__group[data-side="after"]'),
    ];
    after.forEach((el, i) => {
      const g = box(el)!;
      const gy = g.y + g.h / 2;
      list.push({
        key: el.dataset.group!,
        d: run(c.x + c.w, c.y + c.h / 2 + spread(after.length, i), g.x, gy),
        head: arrow(g.x, gy),
        plain: false,
      });
    });
    const beside = box(
      w.querySelector<HTMLElement>('.lg__group[data-side="beside"]'),
    );
    if (beside) {
      const x = c.x + c.w / 2;
      list.push({
        key: "beside",
        d: `M${x} ${c.y + c.h} V${beside.y}`,
        head: null,
        plain: true,
      });
    }
    setWires({ w: w.offsetWidth, h: w.offsetHeight, list });
  }, []);

  // Fit first, since the fit sets the width the cards are laid out in, then draw the lines.
  const frame = useCallback((animate = false) => {
    if (auto.current) fit(animate);
    measure();
  }, [fit, measure]);

  useLayoutEffect(() => {
    frame();
    const w = world.current;
    const s = stage.current;
    if (!w || !s) return;
    // The frame changes height whenever the notes above it do: the drawing is fitted again each time.
    const reframe = () => frame();
    const observer = new ResizeObserver(reframe);
    observer.observe(w);
    observer.observe(s);
    const fonts = document.fonts;
    fonts?.addEventListener("loadingdone", reframe);
    return () => {
      observer.disconnect();
      fonts?.removeEventListener("loadingdone", reframe);
    };
  }, [frame, model]);

  // A new subject is framed afresh; a reader's own pan or zoom is kept until then.
  const refocus = useRef(false);
  useLayoutEffect(() => {
    auto.current = true;
    before.current = null;
    anchor.current = null;
    // The new subject's height is reported even while the old group's fold is still to render.
    openNow.current = false;
    stage.current?.removeAttribute("data-moved");
    setOpened(null);
    setListed(null);
    frame();
    // The card that was selected is now the one in the middle: the keyboard stays on it.
    if (refocus.current)
      world.current
        ?.querySelector<HTMLElement>(".lg__subject")
        ?.focus({ preventScroll: true });
    refocus.current = false;
  }, [subject, frame]);

  // The cards have moved under a still camera. Before the browser paints, the camera puts the
  // toggled heading back where it was on screen; then it opens back out to the view the reader had
  // before the group opened, or moves just enough to show the opened group.
  useLayoutEffect(() => {
    const was = anchor.current;
    anchor.current = null;
    const s = stage.current;
    const w = world.current;
    if (!was || !s || !w) return;
    measure();
    const head = w.querySelector<HTMLElement>(
      `.lg__group[data-group="${CSS.escape(was.key)}"] .lg__grouphead`,
    );
    const from = cam.current;
    let view = from;
    if (head) {
      const b = worldBox(w, head);
      view = { ...from, x: was.x - b.x0 * from.k, y: was.y - b.y0 * from.k };
    }
    motion.stop();
    apply(view);
    const back = before.current;
    if (!opened) {
      before.current = null;
      if (!back || back.moved) return;
      auto.current = back.auto;
      if (back.auto) fit(true);
      else motion.move(view, back.view, 220);
      return;
    }
    const group = w.querySelector<HTMLElement>(`.lg__group[data-group="${CSS.escape(opened)}"]`);
    if (!group) return;
    const title = group.querySelector<HTMLElement>(".claim__title");
    const size = title ? parseFloat(getComputedStyle(title).fontSize) : 14;
    const goal = revealBox(worldBox(w, group), revealFrame(s), view, Math.max(K_MIN, SMALLEST_TITLE / size), head ? worldBox(w, head) : null);
    if (goal) motion.move(view, goal, 220);
  }, [opened, apply, fit, measure, motion]);

  useLayoutEffect(() => {
    if (listed) list.current?.focus();
  }, [listed]);

  const zoomBy = useCallback((factor: number, animate = false, cx?: number, cy?: number) => {
    const s = stage.current!;
    const from = animate ? motion.target ?? cam.current : cam.current;
    const next = Math.min(K_MAX, Math.max(K_MIN, from.k * factor));
    const px = cx ?? s.clientWidth / 2;
    const py = cy ?? s.clientHeight / 2;
    auto.current = false;
    handled();
    stage.current?.setAttribute("data-moved", "");
    const goal = zoomAt(from, next, px, py);
    if (animate) motion.move(cam.current, goal);
    else {
      motion.stop();
      apply(goal);
    }
  }, [apply, motion]);

  useEffect(() => {
    const el = stage.current;
    if (!el) return;
    const wheel = (event: WheelEvent) => {
      event.preventDefault();
      const gesture = graphWheel(event, el);
      const rect = el.getBoundingClientRect();
      if ("zoom" in gesture)
        zoomBy(
          gesture.zoom,
          false,
          event.clientX - rect.left,
          event.clientY - rect.top,
        );
      else {
        auto.current = false;
        handled();
        stage.current?.setAttribute("data-moved", "");
        motion.stop();
        apply({ ...cam.current, x: cam.current.x + gesture.panX });
      }
    };
    el.addEventListener("wheel", wheel, { passive: false });
    return () => el.removeEventListener("wheel", wheel);
  }, [apply, motion, zoomBy]);

  // Drag to pan. A press that moves less than 5px is a click on the card under it.
  const drag = useRef<{
    x: number;
    y: number;
    cx: number;
    cy: number;
    far: boolean;
  } | null>(null);
  const suppress = useRef(false);
  const down = (event: React.PointerEvent) => {
    if (
      event.button !== 0 ||
      (event.target as HTMLElement).closest(".lg__tools")
    )
      return;
    motion.stop();
    drag.current = {
      x: event.clientX,
      y: event.clientY,
      cx: cam.current.x,
      cy: cam.current.y,
      far: false,
    };
  };
  const move = (event: React.PointerEvent) => {
    const d = drag.current;
    if (!d) return;
    const dx = event.clientX - d.x;
    const dy = event.clientY - d.y;
    if (!d.far && Math.hypot(dx, dy) < 5) return;
    if (!d.far) {
      d.far = true;
      stage.current!.setPointerCapture(event.pointerId);
      stage.current!.classList.add("is-panning");
    }
    auto.current = false;
    handled();
    stage.current?.setAttribute("data-moved", "");
    apply({ ...cam.current, x: d.cx + dx, y: d.cy + dy });
  };
  const up = (event: React.PointerEvent) => {
    const d = drag.current;
    drag.current = null;
    if (!d?.far) return;
    suppress.current = true;
    window.setTimeout(() => (suppress.current = false), 0);
    if (stage.current!.hasPointerCapture(event.pointerId))
      stage.current!.releasePointerCapture(event.pointerId);
    stage.current!.classList.remove("is-panning");
  };
  const keys = (event: React.KeyboardEvent) => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key === "+" || event.key === "=") zoomBy(1.2, true);
    else if (event.key === "-" || event.key === "_") zoomBy(1 / 1.2, true);
    else if (event.key === "0") {
      handled();
      auto.current = true;
      stage.current?.removeAttribute("data-moved");
      frame(true);
    } else return;
    event.preventDefault();
  };

  // Browser scrolling cannot reveal a card outside a transformed drawing (FocusGraph onFocus): the
  // camera pans to a card or heading the keyboard reaches. A pointer press leaves the card still.
  const focus = (event: React.FocusEvent) => {
    if (drag.current) return;
    const s = stage.current;
    const w = world.current;
    const node = (event.target as HTMLElement).closest<HTMLElement>(".lg__card, .lg__grouphead");
    if (!s || !w || !node || !w.contains(node)) return;
    const bounds = worldBox(w, node);
    const view = motion.target ?? cam.current;
    const frame = revealFrame(s);
    const visible = { ...frame, insets: { top: 0, right: 0, bottom: 0, left: 0 } };
    const tools = s.querySelector<HTMLElement>(".lg__tools");
    const centerX = view.x + (bounds.x0 + bounds.x1) * view.k / 2;
    const centerY = view.y + (bounds.y0 + bounds.y1) * view.k / 2;
    const clearOfTools = !tools || centerX <= tools.offsetLeft || centerY <= tools.offsetTop;
    // A slight overlap with the controls doesn't merit panning an already visible card.
    if (clearOfTools && boxInView(bounds, visible, view, 1)) return;
    const goal = revealBox(bounds, frame, view, view.k);
    if (!goal) return;
    auto.current = false;
    handled();
    motion.move(cam.current, goal);
  };

  const point = (node: ClaimNode | null, why?: string) => {
    setHot(node?.id ?? null);
    told.current.onNote?.(
      node ? { id: node.id, title: node.title, text: why ?? node.text } : null,
    );
  };
  const card = (node: ClaimNode, why?: string, center = false) => (
    <button
      key={node.id}
      type="button"
      className={`claim lg__card${center ? " lg__subject" : ""}`}
      data-claim={node.id}
      data-tone={node.tone}
      data-selected={center ? "" : undefined}
      data-home={!center && home?.includes(node.id) ? "" : undefined}
      title={
        !center && home?.includes(node.id)
          ? "The claim of the sentence you were reading. Select it to go back."
          : undefined
      }
      data-lit={hot === node.id ? "" : undefined}
      onClick={() => {
        if (suppress.current) return;
        setListed(null);
        setOpened(null);
        refocus.current = !center;
        onOpen(node.id);
      }}
      onPointerEnter={() => point(node, why)}
      onPointerLeave={() => point(null)}
      onFocus={() => point(node, why)}
      onBlur={() => point(null)}
    >
      <span className="claim__title">{node.title}</span>
    </button>
  );
  const groups = [...model.before, ...model.after, ...(model.beside ? [model.beside] : [])];
  const selectedGroup = groups.find((g) => g.key === listed);
  const groupElement = (key: string) =>
    world.current?.querySelector<HTMLElement>(`.lg__group[data-group="${CSS.escape(key)}"]`);
  const collapsible = (g: Group) => g.rows.length > previewCount(groups, g);
  const expanded = (g: Group) => g.key === opened || g.key === listed;
  const membersId = (g: Group) => `${id}-${groups.indexOf(g)}-members`;
  const closeList = () => {
    if (listed) groupElement(listed)?.querySelector<HTMLButtonElement>(".lg__grouphead")
      ?.focus({ preventScroll: true });
    setListed(null);
  };
  function toggle(g: Group) {
    if (suppress.current) return;
    if (!collapsible(g)) {
      groupElement(g.key)?.querySelector<HTMLButtonElement>(".lg__card")
        ?.focus({ preventScroll: true });
      return;
    }
    if (g.rows.length > LIST_ABOVE) {
      if (listed === g.key) closeList();
      else setListed(g.key);
      return;
    }
    setListed(null);
    const s = stage.current;
    const w = world.current;
    const head = groupElement(g.key)?.querySelector<HTMLElement>(".lg__grouphead");
    if (s && w && head) {
      // The heading's place on screen, read from where the camera is now, even mid-move.
      const b = worldBox(w, head);
      const { x, y, k } = cam.current;
      anchor.current = { key: g.key, x: x + b.x0 * k, y: y + b.y0 * k };
      if (!opened && !before.current)
        before.current = { view: motion.target ?? cam.current, auto: auto.current, moved: false };
      // The frame does not refit around the open group; the effect above moves the camera.
      auto.current = false;
    }
    setOpened(opened === g.key ? null : g.key);
  }
  const group = (g: Group) => {
    const limit = g.key === opened ? g.rows.length : previewCount(groups, g);
    return (
      <div key={g.key} className="lg__group" data-group={g.key} data-side={g.side}>
        {collapsible(g) ? (
          <button
            type="button"
            className="lg__label lg__grouphead"
            aria-expanded={expanded(g)}
            aria-controls={g.rows.length <= LIST_ABOVE || g.key === listed ? membersId(g) : undefined}
            aria-label={g.label}
            aria-description={`${g.rows.length} connections`}
            onClick={() => toggle(g)}
          >
            <span>{g.label}</span>
            <span className="lg__count" aria-hidden="true">{g.rows.length}</span>
            <span className="lg__sign" aria-hidden="true">{expanded(g) ? "−" : "+"}</span>
          </button>
        ) : (
          <p className="lg__label">{g.label}</p>
        )}
        <div className="lg__cards" id={g.rows.length <= LIST_ABOVE ? membersId(g) : undefined} hidden={!limit}>
          {g.rows.slice(0, limit).map((row) => card(row.node, row.why))}
        </div>
      </div>
    );
  };
  if (!model.center) return null;
  const shape =
    model.before.length && model.after.length
      ? "full"
      : model.before.length
        ? "before"
        : model.after.length
          ? "after"
          : "lone";

  return (
    <>
      <div
        className="lg"
        role="group"
        aria-label="Passage graph"
        tabIndex={0}
        ref={stage}
        onPointerDown={down}
        onPointerMove={move}
        onPointerUp={up}
        onPointerCancel={up}
        onKeyDown={keys}
        onFocus={focus}
      >
        <div className="lg__world" ref={world} data-shape={shape}>
          {model.before.length > 0 && (
            <div className="lg__col lg__col--before">
              {model.before.map(group)}
            </div>
          )}
          <div className="lg__col lg__col--mid">
            {card(model.center, undefined, true)}
            {model.beside && group(model.beside)}
          </div>
          {model.after.length > 0 && (
            <div className="lg__col lg__col--after">
              {model.after.map(group)}
            </div>
          )}
          {wires && (
            <svg
              className="lg__wires"
              width={wires.w}
              height={wires.h}
              viewBox={`0 0 ${wires.w} ${wires.h}`}
              aria-label="Passage connections"
            >
              {wires.list.map((wire) => {
                const related = groups.find((g) => g.key === wire.key);
                if (!related) return null;
                return (
                <g
                  key={wire.key}
                  role="button"
                  tabIndex={0}
                  aria-label={"Inspect " + related.label}
                  aria-expanded={collapsible(related) ? expanded(related) : undefined}
                  className="lg__edge"
                  onClick={() => toggle(related)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      toggle(related);
                    }
                  }}
                >
                  <path className="dm-hit" d={wire.d} />
                  <path
                    className="wire"
                    data-rel={wire.plain ? "complements" : undefined}
                    d={wire.d}
                  />
                  {wire.head && <path className="wire-head" d={wire.head} />}
                </g>
                );
              })}
            </svg>
          )}
        </div>
        <div className="lg__tools">
          <button
            type="button"
            className="lg__tool"
            onClick={() => zoomBy(1 / 1.25, true)}
            aria-label="Zoom out"
            title="Zoom out"
          >
            −
          </button>
          <button
            type="button"
            className="lg__tool"
            onClick={() => zoomBy(1.25, true)}
            aria-label="Zoom in"
            title="Zoom in"
          >
            +
          </button>
          <button
            type="button"
            className="lg__tool lg__tool--word"
            onClick={() => {
              handled();
              auto.current = true;
              stage.current?.removeAttribute("data-moved");
              frame(true);
            }}
          >
            Fit
          </button>
        </div>
      </div>
      {selectedGroup && (
        <section
          className="lg__detail"
          id={membersId(selectedGroup)}
          ref={list}
          tabIndex={-1}
          aria-label={`Connections for ${selectedGroup.label}`}
          onKeyDown={(event) => {
            if (event.key !== "Escape") return;
            event.preventDefault();
            event.stopPropagation();
            closeList();
          }}
        >
          <header>
            <strong>{selectedGroup.label}</strong>
            <button onClick={closeList}>Back to the graph</button>
          </header>
          <ul>
            {selectedGroup.rows.map((row, i) => (
              <li key={row.node.id + i}>
                <button
                  onClick={() => {
                    setListed(null);
                    onOpen(row.node.id);
                  }}
                >
                  {row.node.title}
                </button>
                <p>{renderNote ? renderNote(row.why) : row.why}</p>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
