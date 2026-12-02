import assert from "node:assert/strict";
import { test } from "node:test";
import { excerpt, prepare, rank } from "./rank.ts";

const rows = [
  [
    "Short paper",
    "The smoothed prime-power sum",
    "Chebyshev’s estimate for the average.",
  ],
  [
    "Lean comparison",
    "New.IsPolar.landau",
    "The simple-pole hypothesis fixes the sign of a residue.",
  ],
  [
    "Question",
    "Why is the simple pole needed?",
    "Negative residue prevents Landau’s argument.",
  ],
  ["Proof map", "Landau’s lemma", "lem:landau"],
  [
    "Lean source",
    "New.IsPolar.landau",
    "Published declaration in the pinned proof.",
  ],
].map(([kind, title, text], i) => ({
  kind,
  title,
  text,
  context: "",
  url: "#" + i,
}));
const index = prepare(rows);

test("the exact dotted Lean name sorts above incidental prose", () => {
  const hits = rank(index, "New.IsPolar.landau", "All");
  assert.equal(hits[0].title, "New.IsPolar.landau");
  assert.equal(hits.length, 2);
});
test("search respects corpus boundaries and matches punctuation and accents", () => {
  assert.deepEqual(rank(index, "Chébyshev", "All"), [rows[0]]);
  assert.deepEqual(rank(index, "simple pole", "Full record"), [rows[2]]);
  assert.deepEqual(rank(index, "landau", "Maps"), [rows[3]]);
  assert.deepEqual(rank(index, "IsPolar", "Lean"), [rows[4]]);
});
test("a long explanation shows context at the matching phrase", () => {
  const row = {
    ...rows[0],
    text: "A long preamble. ".repeat(35) + "Matched phrase here.",
  };
  const snippet = excerpt(row, "matched phrase");
  assert.match(snippet, /^…/);
  assert.match(snippet, /Matched phrase/);
});

import { topicAddress } from "./rank.ts";
test("result accents use the classified backend ID on every surface", () => {
  const check = (kind, url, want, title = "") =>
    assert.deepEqual(
      topicAddress({ kind, url, title, context: "", text: "" }),
      want,
    );
  check("Short paper", "#/read/sec-box", ["section", "sec-box"]);
  check("Expansion", "#/read/sec-box?expansion=integral", [
    "expansion",
    "integral",
  ]);
  check("Lean comparison", "#/read/sec-box?anchor=words&record=01-t001", [
    "record",
    "01-t001",
  ]);
  check("Question", "#archive/notes/eq%3Aalpha/question/q1", [
    "anchor",
    "eq:alpha",
  ]);
  check("Short question", "#questions/short%3A01-n002%2F1", [
    "record",
    "01-n002",
  ]);
  check("Question", "#questions/outline%3Alem%3Alandau%2Fsign-is-needed", [
    "anchor",
    "lem:landau",
  ]);
  check("Evidence map", "#map/evidence/lean%3Afoo", ["evidence", "lean:foo"]);
  check(
    "Lean source",
    "https://github.com/lsernau/grh-lean/blob/abc/Main.lean",
    ["lean", "foo"],
    "foo",
  );
});
