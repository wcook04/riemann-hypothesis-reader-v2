import { repo, useFile } from "../api";
import { OutGlyph } from "../glyphs";
import "./certificates.css";

type Card = {
  title: string;
  input: string;
  check: string;
  result: string;
  command: string;
  source: string;
  evidence?: string;
  evidenceLabel?: string;
};
type Context = { record?: string; expansion?: string; anchor?: string };
type Catalog = {
  receipt: string;
  cards: Record<string, Card>;
  by: Record<keyof Context, Record<string, string[]>>;
};

// Use the reader's native source disclosure and source card, as the literature
// comparisons do. Each one appears at a curated phrase or inside its expansion.
export function CertificateLinks({ record, expansion, anchor }: Context) {
  const data = useFile<Catalog>("./data/certificates.json")?.value;
  if (!data) return null;
  const keys = data.by.record[record ?? ""] ??
    data.by.expansion[expansion ?? ""] ?? data.by.anchor[anchor ?? ""];
  if (!keys?.length) return null;
  return (
    <section className="calculation-links" aria-label="Numerical evidence">
      {keys.map((key) => {
        const card = data.cards[key];
        return (
          <details className="source-quote calculation" data-calculation={key} key={key}>
            <summary><span>Check this calculation</span><strong>{card.title}</strong></summary>
            <div className="source-card calculation-result">
              <p>{card.result}</p>
              <dl>
                <dt>Inputs</dt><dd>{card.input}</dd>
                <dt>Method</dt><dd>{card.check}</dd>
                <dt>Replay from the repository</dt><dd><code>{card.command}</code></dd>
              </dl>
              <ul className="reference-links">
                <li><a href={"./" + data.receipt} target="_blank" rel="noopener">Original verification record <OutGlyph /></a></li>
                {card.evidence && <li><a href={"./" + card.evidence} target="_blank" rel="noopener">{card.evidenceLabel} <OutGlyph /></a></li>}
                <li><a href={repo + "/blob/main/" + card.source} target="_blank" rel="noopener">Verification code <OutGlyph /></a></li>
              </ul>
            </div>
          </details>
        );
      })}
    </section>
  );
}
