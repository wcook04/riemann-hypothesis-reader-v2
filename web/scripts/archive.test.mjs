import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { address, originalPlace, routeFrom } from "../src/archive/model.ts";
import { protectMath } from "../src/archive/protectMath.ts";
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
