import { readFileSync } from "node:fs";
import katex from "katex";

const formulas = JSON.parse(readFileSync(0, "utf8"));
const markup = formulas.map(({ locator, displayMode, tex }) => {
  try {
    // Empty array edge spacing does not affect the formula and KaTeX does not accept it.
    const displayTex = tex.replace(/(\\begin\{array\}\{)@\{\}([^{}]*)@\{\}(?=\})/g, "$1$2");
    const rendered = katex.renderToString(displayTex, {
      displayMode,
      output: "htmlAndMathml",
      strict: "ignore",
      trust: false,
      throwOnError: true,
    });
    return `<span class="rh-math" data-display="${displayMode ? "block" : "inline"}">${rendered}</span>`;
  } catch (error) {
    throw new Error(`${locator}: ${error.message}`);
  }
});
process.stdout.write(JSON.stringify(markup));
