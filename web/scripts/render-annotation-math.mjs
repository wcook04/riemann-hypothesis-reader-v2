import { readFileSync } from "node:fs";
import katex from "katex";

const formulas = JSON.parse(readFileSync(0, "utf8"));
const markup = formulas.map(({ locator, displayMode, tex }) => {
  try {
    // Empty array edge spacing does not affect the formula and KaTeX does not accept it.
    const displayTex = tex.replace(/(\\begin\{array\}\{)@\{\}([^{}]*)@\{\}(?=\})/g, "$1$2");
    const rendered = katex.renderToString(displayTex, {
      displayMode,
      output: "mathml",
      strict: "ignore",
      trust: false,
      throwOnError: true,
    });
    const match = /^<span class="katex"><math([^>]*)>([\s\S]*)<\/math><\/span>$/.exec(rendered);
    if (!match) throw new Error("Expected a single MathML formula from KaTeX");

    // Keep the math element directly in the prose for the reader's formula fitter.
    const attributes = match[1].replace(' display="block"', "");
    return `<math display="${displayMode ? "block" : "inline"}"${attributes} data-math-renderer="katex">${match[2]}</math>`;
  } catch (error) {
    throw new Error(`${locator}: ${error.message}`);
  }
});
process.stdout.write(JSON.stringify(markup));
