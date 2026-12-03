// The responsive disclosure follows the paired essay reader's More menu.
import { useEffect, useRef, useState, type MouseEvent } from "react";
import { front, href, type Route } from "./navigation";

import { tour } from "./tour/tourState";
import { useScheme, setScheme } from "./theme";

export function Header({
  route,
  view,
  onSearch,
  onReturn,
}: {
  route: Route;
  view: "paper" | "map" | "archive" | "questions";
  onSearch: (opener: HTMLButtonElement) => void;
  onReturn: () => void;
}) {
  function returnToPaper(event: MouseEvent<HTMLAnchorElement>) {
    if (
      view === "paper" ||
      event.ctrlKey ||
      event.metaKey ||
      event.shiftKey ||
      event.altKey
    )
      return;
    event.preventDefault();
    onReturn();
  }
  const scheme = useScheme();
  const [open, setOpen] = useState(false);
  const bar = useRef<HTMLElement>(null);
  const more = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (!open) return;
    function outside(e: PointerEvent) {
      if (!bar.current?.contains(e.target as Node)) setOpen(false);
    }
    function key(e: KeyboardEvent) {
      if (e.key === "Escape") {
        setOpen(false);
        more.current?.focus();
      }
    }
    const close = () => setOpen(false);
    document.addEventListener("pointerdown", outside);
    document.addEventListener("keydown", key);
    window.addEventListener("hashchange", close);
    window.addEventListener("resize", close);
    return () => {
      document.removeEventListener("pointerdown", outside);
      document.removeEventListener("keydown", key);
      window.removeEventListener("hashchange", close);
      window.removeEventListener("resize", close);
    };
  }, [open]);
  return (
    <header className="masthead topbar" ref={bar}>
      <div className="masthead-inner">
        <a
          className="brand topbar__mark"
          href={href(front)}
          aria-label="Rubinstein reader, title page"
        >
          <span className="bookmark">
            <svg
              aria-hidden="true"
              viewBox="0 0 24 24"
              width="22"
              height="22"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.5"
              strokeLinejoin="round"
              strokeLinecap="round"
            >
              <path d="M3 12h18M6 4v16m12-16v16" opacity=".41" />
              <path d="M12 3v18" />
              <circle
                cx="12"
                cy="7"
                r="1.6"
                fill="currentColor"
                stroke="none"
              />
              <circle
                cx="12"
                cy="17"
                r="1.6"
                fill="currentColor"
                stroke="none"
              />
            </svg>
          </span>
          <span>Rubinstein reader</span>
          <small>RH v2</small>
        </a>
        <nav className="topbar__views" aria-label="Reader tools">
          <a
            className="topbar__view read-nav"
            onClick={returnToPaper}
            href={href(route)}
            aria-current={view === "paper" ? "page" : undefined}
          >
            Read
          </a>
          <a
            className="topbar__view"
            href="#map"
            aria-label="Proof maps"
            aria-current={view === "map" ? "page" : undefined}
          >
            Maps
          </a>
          <a
            className="topbar__view questions-nav"
            href="#questions"
            aria-current={view === "questions" ? "page" : undefined}
          >
            Questions
          </a>
          <div
            className="nav-more"
            id="reader-more"
            data-open={open ? "" : undefined}
          >
            <a
              className="topbar__view questions-mobile"
              href="#questions"
              aria-current={view === "questions" ? "page" : undefined}
            >
              Questions
            </a>
            {view !== "paper" && (
              <a href={href(route)} onClick={returnToPaper}>
                Paper
              </a>
            )}
            <a
              href={href({ ...route, panel: "guide" })}
              aria-label="Reading guide"
            >
              Guide
            </a>
            <a
              href="#archive"
              aria-current={view === "archive" ? "page" : undefined}
            >
              Full record
            </a>
            <a
              className="topbar__view"
              href={href({ ...route, panel: "editions" })}
            >
              Editions
            </a>
            <button
              className="scheme"
              aria-label={
                scheme === "dark" ? "Use light theme" : "Use dark theme"
              }
              onClick={() => {
                setScheme(scheme === "dark" ? "light" : "dark");
                setOpen(false);
              }}
            >
              <svg
                width="17"
                height="17"
                viewBox="0 0 18 18"
                aria-hidden="true"
              >
                <circle
                  cx="9"
                  cy="9"
                  r="6.4"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.3"
                />
                <path d="M9 2.6a6.4 6.4 0 0 1 0 12.8z" fill="currentColor" />
              </svg>
              <span className="theme-label">
                {scheme === "dark" ? "Light appearance" : "Dark appearance"}
              </span>
            </button>
          </div>
          <button
            className="tour-help"
            data-tour="start"
            title="Guided tour (?)"
            aria-keyshortcuts="?"
            aria-label="Show me around"
            onClick={() => {
              setOpen(false);
              tour.start();
            }}
          >
            ?
          </button>
          <button
            className="header-search"
            aria-label="Search the reader"
            title="Search the reader (⌘/Ctrl K)"
            aria-keyshortcuts="/ Control+k Meta+k"
            onClick={(event) => {
              setOpen(false);
              onSearch(event.currentTarget);
            }}
          >
            <svg
              aria-hidden="true"
              width="19"
              height="19"
              viewBox="0 0 20 20"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.5"
            >
              <circle cx="8.7" cy="8.7" r="5.8" />
              <path d="m13.3 13.3 4.2 4.2" />
            </svg>
          </button>
          <button
            className="nav-toggle"
            aria-expanded={open}
            aria-controls="reader-more"
            onClick={() => setOpen(!open)}
            ref={more}
          >
            <span>More</span>
            {/* The paired essay reader's TopBar Chevron uses the icon's own centre. */}
            <svg viewBox="0 0 12 12" width="11" height="11" aria-hidden="true">
              <path
                d="M2.5 4.5 6 8l3.5-3.5"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.5"
                strokeLinecap="round"
                strokeLinejoin="round"
                transform={open ? "rotate(180 6 6)" : undefined}
              />
            </svg>
          </button>
        </nav>
        <a
          className="topbar__owner"
          href="https://wcook04.github.io/"
          rel="author"
        >
          <img src="./plectis.svg" alt="" width="24" height="24" />
          <span>Will Cook</span>
        </a>
      </div>
    </header>
  );
}
