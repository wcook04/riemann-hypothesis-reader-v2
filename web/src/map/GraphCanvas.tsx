// Ported from frontier-essay-reader MapCanvas: measured cards, imperative camera,
// pointer capture with a click threshold, pinch, wheel and keyboard controls.
// The scene adapter supplies RH records and the original library engine.
import {
  useCallback,
  useEffect,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import {
  clampView,
  fitBounds,
  revealBox,
  zoomPath,
  travelMs,
  type View,
  type Viewport,
  type Bounds,
} from "./engine/camera";
import { graphWheel } from "./graphWheel";
import { drawLinks } from "./links";
import { buildScene, type CanvasModel, type SceneEdge } from "./scene";
import "./graph-cards.css";
import "./canvas.css";
const K_MIN = 0.012,
  K_MAX = 3,
  FIT_MAX = 1.15;
const ease = (t: number) =>
  t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
const reducedMotion = () =>
  matchMedia("(prefers-reduced-motion: reduce)").matches;
type Props = {
  model: CanvasModel;
  selected: string;
  all?: boolean;
  onSelect: (id: string) => void;
  onEdge: (edge: SceneEdge) => void;
};
export function GraphCanvas({
  model,
  selected,
  all = false,
  onSelect,
  onEdge,
}: Props) {
  const canvas = useRef<HTMLDivElement>(null),
    world = useRef<HTMLDivElement>(null),
    measurer = useRef<HTMLDivElement>(null);
  const view = useRef<View>({ x: 0, y: 0, k: 1 }),
    anim = useRef<number | null>(null),
    // A reader's own pan or zoom survives later resizes until Fit is pressed.
    held = useRef(false);
  const [measured, setScene] = useState<
    ReturnType<typeof buildScene> & { model: CanvasModel }
  >();
  const scene = measured?.model === model ? measured : undefined;
  const cardW = model.overview ? 138 : 166;
  useLayoutEffect(() => {
    let live = true;
    const el = measurer.current;
    if (!el) return;
    const measure = () => {
      if (!live) return;
      const hs = new Map<string, number>();
      for (const n of el.querySelectorAll<HTMLElement>("[data-claim]"))
        hs.set(n.dataset.claim!, n.offsetHeight);
      setScene((previous) =>
        previous?.model === model &&
        [...hs].every(([id, height]) => previous.boxes.get(id)?.h === height)
          ? previous
          : { ...buildScene(model, cardW, hs), model },
      );
    };
    measure();
    const card = el.querySelector(".claim");
    if (card) {
      const style = getComputedStyle(card);
      void document.fonts
        .load(`${style.fontWeight} ${style.fontSize} ${style.fontFamily}`)
        .then(measure, () => {});
    }
    return () => {
      live = false;
    };
  }, [model, cardW]);
  const viewport = useCallback(
    (): Viewport => ({
      width: canvas.current!.clientWidth,
      height: canvas.current!.clientHeight,
      insets: { top: 12, right: 10, bottom: 12, left: 10 },
    }),
    [],
  );
  const apply = useCallback((v: View) => {
    view.current = v;
    if (world.current)
      world.current.style.transform = `translate(${v.x}px, ${v.y}px) scale(${v.k})`;
  }, []);

  const stop = () => {
    if (anim.current !== null) cancelAnimationFrame(anim.current);
    anim.current = null;
  };

  const moveTo = useCallback(
    (target: View, animate: boolean) => {
      stop();
      if (!animate || reducedMotion()) return apply(target);
      const path = zoomPath(view.current, target, viewport());
      const ms = Math.min(travelMs(path.length), 650);
      const start = performance.now();
      const step = (now: number) => {
        const t = Math.min(1, (now - start) / ms);
        apply(path.at(ease(t)));
        anim.current = t < 1 ? requestAnimationFrame(step) : null;
      };
      anim.current = requestAnimationFrame(step);
    },
    [apply, viewport],
  );

  const sceneRef = useRef<ReturnType<typeof buildScene> | null>(null);
  sceneRef.current = scene ?? null;
  const clamp = useCallback(
    (v: View) =>
      sceneRef.current ? clampView(v, sceneRef.current.bounds, viewport()) : v,
    [viewport],
  );

  const fit = useCallback(
    (animate: boolean) => {
      const s = sceneRef.current;
      held.current = false;
      if (s)
        moveTo(
          fitBounds(s.bounds, viewport(), { min: K_MIN, max: FIT_MAX }),
          animate,
        );
    },
    [moveTo, viewport],
  );

  const zoomBy = useCallback(
    (factor: number, px?: number, py?: number) => {
      stop();
      held.current = true;
      const v = view.current;
      const vp = viewport();
      const x0 = px ?? vp.width / 2;
      const y0 = py ?? vp.height / 2;
      const k = Math.min(K_MAX, Math.max(K_MIN, v.k * factor));
      apply(
        clamp({
          k,
          x: x0 - ((x0 - v.x) * k) / v.k,
          y: y0 - ((y0 - v.y) * k) / v.k,
        }),
      );
    },
    [apply, clamp, viewport],
  );

  const panBy = useCallback(
    (dx: number, dy: number) => {
      stop();
      held.current = true;
      const v = view.current;
      apply(clamp({ ...v, x: v.x + dx, y: v.y + dy }));
    },
    [apply, clamp],
  );

  /** Bring a card fully into the part of the canvas the panel leaves clear, moving as little as possible. */
  const reveal = useCallback(
    (id: string, animate: boolean) => {
      const box = sceneRef.current?.boxes.get(id);
      if (!box) return;
      const pad = 10;
      const b: Bounds = {
        x0: box.x - pad,
        y0: box.y - pad,
        x1: box.x + box.w + pad,
        y1: box.y + box.h + pad,
      };
      const next = revealBox(b, viewport(), view.current, K_MIN);
      if (next) moveTo(next, animate);
    },
    [moveTo, viewport],
  );

  const center = useCallback(
    (id: string, animate: boolean) => {
      const s = sceneRef.current,
        box = s?.boxes.get(id);
      if (!box) return;
      const vp = viewport(),
        k = 0.86;
      moveTo(
        clamp({
          k,
          x: vp.width / 2 - (box.x + box.w / 2) * k,
          y: vp.height / 2 - (box.y + box.h / 2) * k,
        }),
        animate,
      );
    },
    [clamp, moveTo, viewport],
  );
  const focus = model.overview ? "" : selected;
  const lastFocus = useRef(focus);
  useLayoutEffect(() => {
    if (!scene) return;
    if (lastFocus.current !== focus) {
      lastFocus.current = focus;
      held.current = false;
    }
    const resize = () => {
      const el = canvas.current!;
      // The height at which the whole scene reaches its readable fitted scale
      // for this width. It depends only on width, so a host may size the
      // canvas from it without feeding back into this observer.
      const { bounds } = scene;
      const bw = bounds.x1 - bounds.x0,
        bh = bounds.y1 - bounds.y0;
      if (bw > 0 && bh > 0) {
        const k = Math.min(FIT_MAX, Math.max(K_MIN, (el.clientWidth - 20) / bw));
        el.style.setProperty("--canvas-fit-height", Math.ceil(bh * k + 24) + "px");
      }
      if (held.current) apply(clamp(view.current));
      else if (model.overview) fit(false);
      else center(focus, false);
    };
    resize();
    const observer = new ResizeObserver(resize);
    observer.observe(canvas.current!);
    return () => observer.disconnect();
  }, [scene, model.overview, focus, fit, center, apply, clamp]);
  useEffect(() => stop, []);
  const drag = useRef<{
    x: number;
    y: number;
    vx: number;
    vy: number;
    far: boolean;
  } | null>(null);
  const touches = useRef(new Map<number, { x: number; y: number }>());
  const pinch = useRef<{ dist: number; k: number } | null>(null);
  const suppressClick = useRef(false);
  const pressing = useRef(false);
  const local = (e: { clientX: number; clientY: number }) => {
    const r = canvas.current!.getBoundingClientRect();
    return { x: e.clientX - r.left, y: e.clientY - r.top };
  };
  const onPointerDown = (e: React.PointerEvent) => {
    pressing.current = true;
    if (e.pointerType === "touch")
      touches.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (touches.current.size === 2) {
      const [a, b] = [...touches.current.values()];
      pinch.current = {
        dist: Math.hypot(a.x - b.x, a.y - b.y),
        k: view.current.k,
      };
      drag.current = null;
      return;
    }
    if (e.button !== 0) return;
    stop();
    drag.current = {
      x: e.clientX,
      y: e.clientY,
      vx: view.current.x,
      vy: view.current.y,
      far: false,
    };
  };
  const onPointerMove = (e: React.PointerEvent) => {
    if (touches.current.has(e.pointerId))
      touches.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pinch.current && touches.current.size === 2) {
      const [a, b] = [...touches.current.values()];
      const mid = local({ clientX: (a.x + b.x) / 2, clientY: (a.y + b.y) / 2 });
      zoomBy(
        (pinch.current.k * Math.hypot(a.x - b.x, a.y - b.y)) /
          pinch.current.dist /
          view.current.k,
        mid.x,
        mid.y,
      );
      return;
    }
    const d = drag.current;
    if (!d) return;
    const dx = e.clientX - d.x;
    const dy = e.clientY - d.y;
    if (!d.far && Math.hypot(dx, dy) < 5) return;
    if (!d.far) {
      d.far = true;
      held.current = true;
      canvas.current!.setPointerCapture(e.pointerId);
      canvas.current!.classList.add("is-panning");
    }
    apply(clamp({ ...view.current, x: d.vx + dx, y: d.vy + dy }));
  };
  const onPointerUp = (e: React.PointerEvent) => {
    pressing.current = false;
    touches.current.delete(e.pointerId);
    if (touches.current.size < 2) pinch.current = null;
    const d = drag.current;
    drag.current = null;
    if (d?.far) {
      suppressClick.current = true;
      window.setTimeout(() => (suppressClick.current = false), 0);
      if (canvas.current!.hasPointerCapture(e.pointerId))
        canvas.current!.releasePointerCapture(e.pointerId);
      canvas.current!.classList.remove("is-panning");
    }
  };
  useEffect(() => {
    const el = canvas.current;
    if (!el) return;
    const wheel = (e: WheelEvent) => {
      e.preventDefault();
      const gesture = graphWheel(e, el);
      if ("zoom" in gesture) {
        const p = local(e);
        zoomBy(gesture.zoom, p.x, p.y);
      } else panBy(gesture.panX, 0);
    };
    el.addEventListener("wheel", wheel, { passive: false });
    return () => el.removeEventListener("wheel", wheel);
  }, [zoomBy, panBy]);
  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const step = e.shiftKey ? 160 : 60;
    const pans: Record<string, [number, number]> = {
      ArrowLeft: [step, 0],
      ArrowRight: [-step, 0],
      ArrowUp: [0, step],
      ArrowDown: [0, -step],
    };
    if (pans[e.key]) panBy(...pans[e.key]);
    else if (e.key === "+" || e.key === "=") zoomBy(1.2);
    else if (e.key === "-" || e.key === "_" || e.key === "−") zoomBy(1 / 1.2);
    else if (e.key === "0") fit(true);
    else return;
    e.preventDefault();
  };
  // A transformed drawing cannot scroll a focused card into view: the camera brings it in.
  const onFocus = (e: React.FocusEvent) => {
    const id = (e.target as HTMLElement).closest<HTMLElement>(".claim")?.dataset
      .claim;

    if (id && !pressing.current) reveal(id, true);
  };
  const onBlur = (e: React.FocusEvent) => {
    void e;
  };
  const onDoubleClick = (e: React.MouseEvent) => {
    if ((e.target as HTMLElement).closest("button")) return;
    const p = local(e);
    zoomBy(1.6, p.x, p.y);
  };
  const onClickCapture = (e: React.MouseEvent) => {
    if (!suppressClick.current) return;
    e.stopPropagation();
    e.preventDefault();
  };

  const direct = useMemo(() => {
    if (!scene || model.overview) return [];
    const near = model.edges.filter(
      (e) => e.from === selected || e.to === selected,
    );
    const lit = drawLinks(
      selected,
      near,
      scene.boxes,
      (t) => Math.min(135, 7 * t.length + 9),
      15,
    );
    if (!all) return lit;
    const chosen = new Set(near.map((e) => e.key));
    const rest = model.edges
      .filter((e) => !chosen.has(e.key))
      .flatMap((e) => {
        const subset = new Map([
          [e.from, scene.boxes.get(e.from)!],
          [e.to, scene.boxes.get(e.to)!],
        ]);
        return drawLinks(e.from, [e], subset, () => 14, 15);
      });
    return [...rest, ...lit];
  }, [scene, model, selected, all]);
  const byId = useMemo(
    () => new Map(model.edges.map((e) => [e.key, e])),
    [model.edges],
  );
  const wires =
    model.overview && scene
      ? [...scene.wires].map(([key, e]) => ({ ...e, key }))
      : direct;
  const related = new Set([
    selected,
    ...model.edges
      .filter((e) => e.from === selected || e.to === selected)
      .flatMap((e) => [e.from, e.to]),
  ]);
  return (
    <div className={"donor-map" + (model.overview ? " donor-overview" : "")}>
      <div className="dm-tools" role="group" aria-label="Map camera">
        <button
          type="button"
          aria-label="Zoom out"
          onClick={() => zoomBy(1 / 1.25)}
        >
          −
        </button>
        <button type="button" aria-label="Zoom in" onClick={() => zoomBy(1.25)}>
          +
        </button>
        <button type="button" onClick={() => fit(true)}>
          Fit
        </button>
        {!model.overview && (
          <button type="button" onClick={() => center(selected, true)}>
            Selected step
          </button>
        )}
      </div>
      <div
        ref={canvas}
        tabIndex={0}
        className="map-canvas"
        role="group"
        aria-label={
          model.overview ? "Proof overview diagram" : "Whole graph canvas"
        }
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={onPointerUp}
        onPointerCancel={onPointerUp}
        onKeyDown={onKeyDown}
        onFocus={onFocus}
        onBlur={onBlur}
        onDoubleClick={onDoubleClick}
        onClickCapture={onClickCapture}
      >
        <div className="dm-world" ref={world}>
          {scene && (
            <>
              <svg className="dm-wires" aria-label="Recorded connections">
                {wires.map((w) => {
                  const edge = byId.get(w.key)!;
                  const selectedEdge =
                    edge.from === selected || edge.to === selected;
                  return (
                    <g
                      key={w.key}
                      className="dm-edge"
                      data-edge-id={w.key}
                      data-dimmed={
                        !model.overview && !selectedEdge ? "" : undefined
                      }
                      tabIndex={model.overview || selectedEdge ? 0 : -1}
                      role="button"
                      aria-label={edge.reads}
                      onClick={() => onEdge(edge)}
                      onKeyDown={(e) => {
                        if (e.key === "Enter" || e.key === " ") {
                          e.preventDefault();
                          onEdge(edge);
                        }
                      }}
                    >
                      <title>{edge.reads}</title>
                      <path className="dm-hit" d={w.d} />
                      <path
                        className="wire"
                        data-rel={edge.dashed ? "illustrates" : undefined}
                        d={w.d}
                      />
                      {w.head && <path className="wire-head" d={w.head} />}
                    </g>
                  );
                })}
              </svg>
              {model.nodes.map((n) => {
                const b = scene.boxes.get(n.id)!;
                return (
                  <button
                    key={n.id}
                    className="claim map-card"
                    type="button"
                    data-claim={n.id}
                    data-proof-node={model.overview ? n.id : undefined}
                    data-tone={n.tone}
                    data-selected={selected === n.id ? "" : undefined}
                    aria-current={model.overview && selected === n.id ? "location" : undefined}
                    data-dimmed={
                      !model.overview && !related.has(n.id) ? "" : undefined
                    }
                    style={{
                      width: b.w,
                      height: b.h,
                      transform: `translate(${b.x}px,${b.y}px)`,
                    }}
                    onClick={() => onSelect(n.id)}
                  >
                    <span className="claim__title">{n.title}</span>
                  </button>
                );
              })}
              {direct
                .filter(
                  (link) => link.from === selected || link.to === selected,
                )
                .map((link) => (
                  <button
                    type="button"
                    key={"word:" + link.key}
                    className="map-word"
                    title={link.reads}
                    aria-label={"Inspect " + link.text + " connection"}
                    style={{
                      left: link.label.x - link.label.w / 2,
                      top: link.label.y - link.label.h / 2,
                      width: link.label.w,
                      height: link.label.h,
                    }}
                    onClick={() => onEdge(byId.get(link.key)!)}
                  >
                    {link.text}
                  </button>
                ))}
            </>
          )}
        </div>
      </div>
      <div
        className="dm-measure"
        ref={measurer}
        aria-hidden="true"
        inert
        style={{ width: cardW }}
      >
        {model.nodes.map((n) => (
          <div key={n.id} className="claim" data-claim={n.id}>
            <span className="claim__title">{n.title}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
