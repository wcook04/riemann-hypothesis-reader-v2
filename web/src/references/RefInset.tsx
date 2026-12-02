// Adapted from lean-exposition's reader/page/RefInset.tsx. The slot belongs to
// the referring paragraph; the copy is made from this edition's exact target.
import {
  useLayoutEffect,
  useRef,
  useState,
  type RefObject,
  type MouseEvent as ReactMouseEvent,
} from "react";
import { createPortal } from "react-dom";
import type { Index, Page } from "../api";
import { fitWideMath } from "../mathFit";
import { eligible, referenceTarget, type Target } from "./target";
import "./ref-inset.css";

type Origin = { owner: string; ordinal: number; label: string; top?: number };
type Open = {
  link: HTMLAnchorElement;
  slot: HTMLElement;
  target: Target;
  keyboard: boolean;
  top?: number;
};
const changed = "rh-reference-change";
const entry = (): Origin | undefined => history.state?.rhReference;

function placeSlot(link: HTMLElement, slot: HTMLElement) {
  const block = link.closest("p, li, td, th, blockquote, figcaption");
  if (!block) return false;
  if (block.matches("li, td, th")) block.append(slot);
  else block.after(slot);
  return true;
}

function RefInset({ open, id }: { open: Open; id: string }) {
  const text = useRef<HTMLDivElement>(null);
  const jumpLink = useRef<HTMLAnchorElement>(null);
  useLayoutEffect(() => {
    if (!text.current) return;
    text.current.innerHTML = open.target.html;
    const cleanup = fitWideMath(text.current);
    const paper = document.getElementById("paper");
    if (paper && open.top !== undefined) paper.scrollTop = open.top;
    if (open.keyboard) jumpLink.current?.focus({ preventScroll: true });
    return cleanup;
  }, [open]);
  function jump(event: ReactMouseEvent<HTMLAnchorElement>) {
    // From a deep link, the reader can encounter a later reference to the
    // very same address. Remember that jump even though no hashchange fires.
    if (
      event.button !== 0 ||
      event.altKey ||
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      open.link.href !== location.href
    )
      return;
    const owner = open.link.dataset.targetId!;
    const label = open.link.dataset.label!;
    if (!document.getElementById("loc-" + label)) return;
    event.preventDefault();
    event.stopPropagation();
    const top = document.getElementById("paper")?.scrollTop;
    history.replaceState(
      { ...history.state, rhReference: { ...entry(), top } },
      "",
    );
    history.pushState(
      {
        ...history.state,
        rhReference: undefined,
        rhReferenceJump: { owner, label },
      },
      "",
      location.href,
    );
    window.dispatchEvent(new Event(changed));
  }
  return (
    <aside id={id} className="ref-inset" aria-label={open.target.title}>
      <div ref={text} className="ref-inset__text" />
      <div className="ref-inset__bar">
        <a
          ref={jumpLink}
          className="ref-inset__go"
          href={open.link.href}
          onClick={jump}
        >
          Go to {open.target.title}
        </a>
        <button
          type="button"
          className="ref-inset__close"
          onClick={() => history.back()}
        >
          Close
        </button>
      </div>
    </aside>
  );
}

export function useReferenceInset(
  root: RefObject<HTMLDivElement | null>,
  page: Page,
  index: Index,
) {
  const [open, setOpen] = useState<Open>();
  const id = "reference-inset-" + page.id;
  useLayoutEffect(() => {
    const el = root.current;
    if (!el) return;
    const links = [...el.querySelectorAll<HTMLAnchorElement>("a[data-label]")];
    let live = true;
    let pending = 0;
    let standing: Open | undefined;

    function remove(refocus: boolean) {
      if (!standing) return;
      const { link, slot } = standing;
      const hadFocus = slot.contains(document.activeElement);
      slot.remove();
      link.removeAttribute("aria-expanded");
      link.removeAttribute("aria-controls");
      if ((refocus || hadFocus) && link.isConnected)
        link.focus({ preventScroll: true });
      standing = undefined;
      setOpen(undefined);
    }
    function show(
      link: HTMLAnchorElement,
      target: Target,
      keyboard: boolean,
      top?: number,
    ) {
      if (standing?.link === link) return;
      remove(false);
      const slot = document.createElement("div");
      slot.className = "ref-slot";
      if (!placeSlot(link, slot)) return;
      link.setAttribute("aria-expanded", "true");
      link.setAttribute("aria-controls", id);
      standing = { link, slot, target, keyboard, top };
      setOpen(standing);
    }
    async function restore(event?: Event) {
      const token = ++pending;
      const source = entry();
      const link =
        source?.owner === page.id ? links[source.ordinal] : undefined;
      if (
        !source ||
        !link ||
        link.dataset.label !== source.label ||
        !eligible(link, index)
      ) {
        const jumped = history.state?.rhReferenceJump;
        remove(event?.type === "popstate" && !source && !jumped);
        if (jumped?.owner === page.id) {
          const target = el?.querySelector<HTMLElement>(
            "#" + CSS.escape("loc-" + jumped.label),
          );
          if (target) {
            target.tabIndex = -1;
            target.scrollIntoView({ block: "center" });
            target.focus({ preventScroll: true });
          }
        }
        return;
      }
      if (standing?.link === link) return;
      const result = await referenceTarget(source.label, page, index).catch(
        () => undefined,
      );
      if (live && token === pending && result)
        show(link, result, false, source.top);
    }
    async function click(event: MouseEvent) {
      if (
        event.defaultPrevented ||
        event.button !== 0 ||
        event.metaKey ||
        event.altKey ||
        event.ctrlKey ||
        event.shiftKey ||
        !(event.target instanceof Element)
      )
        return;
      const link = event.target.closest<HTMLAnchorElement>("a[data-label]");
      if (
        !link ||
        link.closest("[data-document]") !== el ||
        link.closest(".ref-slot") ||
        !eligible(link, index) ||
        !link.closest("p,li,td,th,blockquote,figcaption")
      )
        return;
      const ordinal = links.indexOf(link);
      if (ordinal < 0) return;
      event.preventDefault();
      event.stopPropagation();
      if (standing?.link === link) {
        history.back();
        return;
      }
      const token = ++pending;
      const address = location.href;
      const label = link.dataset.label!;
      const target = await referenceTarget(label, page, index).catch(
        () => undefined,
      );
      if (
        !live ||
        pending !== token ||
        location.href !== address ||
        !link.isConnected
      )
        return;
      if (!target) {
        location.assign(link.href);
        return;
      }
      const source: Origin = { owner: page.id, ordinal, label };
      history.pushState(
        { ...history.state, rhReference: source, rhReferenceJump: undefined },
        "",
        location.href,
      );
      show(link, target, event.detail === 0);
      window.dispatchEvent(new Event(changed));
    }
    function key(event: KeyboardEvent) {
      if (
        !standing ||
        event.key !== "Escape" ||
        event.defaultPrevented ||
        document.querySelector("dialog[open]:not(.dock-sheet)")
      )
        return;
      event.preventDefault();
      event.stopImmediatePropagation();
      history.back();
    }
    el.addEventListener("click", click);
    window.addEventListener(changed, restore);
    window.addEventListener("popstate", restore);
    window.addEventListener("hashchange", restore);
    window.addEventListener("keydown", key, true);
    void restore();
    return () => {
      live = false;
      el.removeEventListener("click", click);
      window.removeEventListener(changed, restore);
      window.removeEventListener("popstate", restore);
      window.removeEventListener("hashchange", restore);
      window.removeEventListener("keydown", key, true);
      remove(false);
    };
  }, [root, page, index, id]);
  return open
    ? createPortal(<RefInset open={open} id={id} />, open.slot)
    : null;
}
