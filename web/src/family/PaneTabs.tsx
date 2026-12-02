// Adapted from Frontier's Pane.tsx tabs and ReadPage.tsx 1–4 shortcuts.
import { useId, type KeyboardEvent } from "react";

export const paneTabs = [
  ["context", "Context"],
  ["map", "Map"],
  ["sources", "Sources"],
  ["compare", "Compare"],
] as const;
export type Pane = (typeof paneTabs)[number][0];
export function selectedPane(value?: string): Pane {
  return paneTabs.find(([id]) => id === value)?.[0] ?? "context";
}
export function PaneTabs({
  pane,
  onChange,
  panelId,
}: {
  pane: Pane;
  onChange: (id: Pane) => void;
  panelId: string;
}) {
  const id = useId();
  function move(e: KeyboardEvent<HTMLDivElement>) {
    const next =
      (paneTabs.findIndex(([key]) => key === pane) +
        (e.key === "ArrowRight" ? 1 : -1) +
        4) %
      4;
    const at =
      e.key === "Home"
        ? 0
        : e.key === "End"
          ? 3
          : ["ArrowLeft", "ArrowRight"].includes(e.key)
            ? next
            : -1;
    if (at < 0) return;
    e.preventDefault();
    e.stopPropagation();
    onChange(paneTabs[at][0]);
    document.getElementById(id + at)?.focus({ preventScroll: true });
  }
  return (
    <div
      className="tabs reader-tabs"
      role="tablist"
      aria-label="Passage views"
      onKeyDown={move}
    >
      {paneTabs.map(([key, label], n) => (
        <button
          className="tabs__tab"
          key={key}
          id={id + n}
          type="button"
          role="tab"
          data-dock-tab={key}
          aria-selected={key === pane}
          aria-controls={panelId}
          aria-keyshortcuts={String(n + 1)}
          tabIndex={key === pane ? 0 : -1}
          onClick={() => onChange(key)}
        >
          <kbd aria-hidden="true">{n + 1}</kbd>
          {label}
        </button>
      ))}
    </div>
  );
}
