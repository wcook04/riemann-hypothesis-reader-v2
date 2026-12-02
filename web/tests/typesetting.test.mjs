import assert from "node:assert/strict";
import { test } from "node:test";
import { breakForms, splitDisplay } from "../src/typesetting/texBreaks.ts";
import { scaleToFit } from "../src/typesetting/layout.ts";

test("a printed tag retains its own width before any equation scaling", () => {
  assert.deepEqual(scaleToFit(200, 30, 300), { scale: 1, start: false });
  assert.deepEqual(scaleToFit(235, 30, 300), { scale: 1, start: true });
  assert.ok(scaleToFit(350, 30, 300).scale < 0.8);
});

test("paper line breaks preserve grouped signs, matrices, and the printed tag", () => {
  const expression = String.raw`\begin{equation}A+\left(B-C\right)=D,\qquad E=F+G-H.\tag{8.3}\end{equation}`;
  const parts = splitDisplay(expression);
  assert.equal(parts.tag, String.raw`\tag{8.3}`);
  const forms = breakForms(expression, { number: false });
  assert.ok(forms.length);
  for (const form of forms) {
    assert.ok(form.includes(String.raw`\left(B-C\right)`));
    assert.ok(!form.includes("\\tag"));
    assert.match(form, /A\+/);
    assert.match(form, /H\./);
  }
  assert.deepEqual(
    breakForms(String.raw`\begin{pmatrix}a&b\\c&d\end{pmatrix}`),
    [],
  );
});
