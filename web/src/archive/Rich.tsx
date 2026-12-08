import { leanHref } from "../lean/route";
import { Fragment, type ReactNode } from "react";
import katex from "katex";
import {
  protectMath,
  splitUnclosedEnvironment,
  type MathSpan,
} from "./protectMath";
import { address, type Catalog, type Outline } from "./model";
import type { TopicData } from "../topics/useTopics";

export type Calculations = Record<
  string,
  {
    files: string[];
    archive_only: string[];
    related_files?: string[];
    urls?: string[];
  }
>;
export type Links = {
  outline: Outline;
  declarations: Catalog;
  calculations?: Calculations;
  topics?: TopicData;
};
export function leanUrl(name: string, links: Links) {
  const decl = links.declarations[name];
  if (!decl) return;
  return leanHref(name, Number(decl.url.match(/#L(\d+)/)?.[1]) || undefined);
}
function target(raw: string, links: Links) {
  if (raw.startsWith("#lean:")) return leanUrl(raw.slice(6), links);
  if (raw.startsWith("#mark:")) return address("notes", raw.slice(6));
  if (raw.startsWith("#ref:"))
    return (
      links.outline.paper.pdf.url +
      "#nameddest=cite." +
      encodeURIComponent(raw.slice(5))
    );
  if (/^https?:\/\//i.test(raw)) return raw;
}
const inline =
  /(\uE000\d+\uE001|\uE002\d+\uE003|\[[^\]\n]+\]\([^)\s]+\)|`[^`\n]+`|https?:\/\/[^\s<>]+)/g;
const sourceMacros = {
  "\\Q": "\\mathbb{Q}",
  "\\R": "\\mathbb{R}",
  "\\Z": "\\mathbb{Z}",
  "\\C": "\\mathbb{C}",
  "\\cO": "\\mathcal O",
  "\\re": "\\operatorname{Re}",
  "\\im": "\\operatorname{Im}",
};
export function ArchiveMath({
  tex,
  display = false,
}: {
  tex: string;
  display?: boolean;
}) {
  const html = katex.renderToString(tex, {
    displayMode: display,
    output: "htmlAndMathml",
    trust: false,
    throwOnError: false,
    strict: "ignore",
    macros: sourceMacros,
  });
  return (
    <span
      className={display ? "rh-math archive-display" : "rh-math"}
      data-display={display ? "block" : "inline"}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
}
function tokens(text: string, spans: MathSpan[], links: Links): ReactNode[] {
  return text.split(inline).map((token, i) => {
    const code = token.charCodeAt(0);
    if (code === 0xe000 || code === 0xe002) {
      const math = spans[Number(token.slice(1, -1))];
      return <ArchiveMath key={i} tex={math.tex} display={math.display} />;
    }
    const markdown = /^\[([^\]]+)\]\(([^)]+)\)$/.exec(token);
    if (markdown) {
      const url = target(markdown[2], links);
      const content = tokens(markdown[1], spans, links);
      return url ? (
        <a key={i} href={url}>
          {content}
        </a>
      ) : (
        <Fragment key={i}>{content}</Fragment>
      );
    }
    if (token.startsWith("`") && token.endsWith("`"))
      return <code key={i}>{token.slice(1, -1)}</code>;
    if (/^https?:\/\//i.test(token)) {
      const url = token.replace(/[.,;)]*$/, "");
      return (
        <Fragment key={i}>
          <a href={url}>{new URL(url).hostname}</a>
          {token.slice(url.length)}
        </Fragment>
      );
    }
    return token;
  });
}
export function Rich({ text, links }: { text: string; links: Links }) {
  const { text: escaped, spans } = protectMath(text);
  return <>{tokens(escaped, spans, links)}</>;
}

export function CitationLocator({ text, links }: { text: string; links: Links }) {
  const excerpt = splitUnclosedEnvironment(text);
  return (
    <>
      <Rich text={excerpt?.prose ?? text} links={links} />
      {excerpt && (
        <pre style={{ whiteSpace: "pre-wrap" }}>
          <code>{excerpt.tex}</code>
        </pre>
      )}
    </>
  );
}
