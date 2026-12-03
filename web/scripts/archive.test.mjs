import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import katex from "katex";
import { address, originalPlace, routeFrom } from "../src/archive/model.ts";
import {
  protectMath,
  splitUnclosedEnvironment,
} from "../src/archive/protectMath.ts";
const data = (name) =>
  JSON.parse(
    readFileSync(new URL("../../data/" + name + ".json", import.meta.url)),
  );
const outline = data("record/outline");

test("every archived note, comparison and graph neighbor has a round-trip reader address", () => {
  const noteIds = new Set(
    data("record/annotations").annotations.map((n) => n.anchor_id),
  );
  const results = data("record/result-comparisons").results;
  const graph = data("record/argument-graph");
  const nodeIds = new Set(graph.nodes.map((n) => n.id));
  for (const [kind, ids] of [
    ["notes", noteIds],
    ["comparisons", results.map((r) => r.result_id)],
    ["argument", nodeIds],
  ])
    for (const id of ids)
      assert.deepEqual(routeFrom(address(kind, id)), { kind, id });
  for (const edge of graph.edges) {
    assert.ok(nodeIds.has(edge.from) && nodeIds.has(edge.to), edge.id);
    assert.ok(originalPlace(outline, edge.from).title);
  }
  assert.ok(graph.route.every((s) => nodeIds.has(s.anchor_id)));
});
test("note and question links resolve to pinned evidence, original pages and source citations", () => {
  const declarations = data("declarations"),
    anchors = data("original/anchors");
  const notes = data("record/annotations").annotations;
  const ids = new Set(notes.map((n) => n.anchor_id));
  for (const note of notes) {
    for (const question of note.questions ?? []) {
      assert.deepEqual(
        routeFrom(address("notes", note.anchor_id, question.id)),
        { kind: "notes", id: note.anchor_id, question: question.id },
      );
    }

    assert.ok(
      anchors.pdf_marks.marks[note.anchor_id].boxes[0][0] > 0,
      note.anchor_id,
    );
    for (const link of JSON.stringify(note).matchAll(
      /\]\(#(mark|lean|ref):([^)]+)\)/g,
    )) {
      const [, kind, id] = link;
      if (kind === "mark") assert.ok(ids.has(id), id);
      if (kind === "lean")
        assert.ok(declarations[id]?.url.includes(outline.lean.revision), id);
      if (kind === "ref")
        assert.equal(anchors.bibliography[id].destination, "cite." + id);
    }
  }
});
test("the original reader keeps inline and display mathematics distinct inside an answer", () => {
  const { spans } = protectMath("Use $x^2$ to get $$F(s)=1/s.$$");
  assert.deepEqual(spans, [
    { tex: "x^2", display: false },
    { tex: "F(s)=1/s.", display: true },
  ]);
});

test("escaped TeX delimiters typeset outside code and leave incomplete spans literal", () => {
  const code = "`" + String.raw`\(x\)` + "`";
  const fence = "```tex\n" + String.raw`\[y\]` + "\n```";
  const unmatched = String.raw`\[unclosed`;
  const doubled = String.raw`\\(escaped\\)`;
  const { text, spans } = protectMath(
    [
      String.raw`\(x^2\)`,
      String.raw`\[F(s)=1/s.\]`,
      code,
      fence,
      unmatched,
      doubled,
    ].join("\n"),
  );
  assert.deepEqual(spans, [
    { tex: "x^2", display: false },
    { tex: "F(s)=1/s.", display: true },
  ]);
  for (const literal of [code, fence, unmatched, doubled])
    assert.ok(text.includes(literal));
});

test("citation locators typeset complete source formulas and preserve truncated TeX", () => {
  const notes = data("record/annotations").annotations;
  for (const [anchor, question, complete] of [
    ["eq:nsize", "r4-field-degree-floor", false],
    ["eq:nsize", "r5-source-level-lower-bound", true],
    ["eq:nsize", "r5-weyl-cross-block-pairs", true],
    ["eq:vdim", "literature-mass-level-dimension", false],
    ["eq:vdim", "class-count-mass-and-level", true],
  ]) {
    const item = notes.find((note) => note.anchor_id === anchor);
    const answer = item.questions.find((q) => q.id === question);
    const locator = answer.evidence.find(
      ({ locator }) => locator.includes("The quoted passage begins:"),
    ).locator;
    const excerpt = splitUnclosedEnvironment(locator);
    const { spans } = protectMath(locator);
    if (complete) {
      assert.equal(excerpt, undefined);
      assert.equal(spans.length, 1);
      assert.equal(spans[0].display, true);
      assert.match(
        katex.renderToString(spans[0].tex, { output: "mathml" }),
        /<math\b/,
      );
    } else {
      assert.equal(spans.length, 0);
      assert.match(excerpt.tex, /^\\begin\{equation\}/);
      assert.equal(excerpt.prose + excerpt.tex, locator);
    }
  }
});
