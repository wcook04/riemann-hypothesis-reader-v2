import { strict as assert } from "node:assert";
import { test } from "node:test";
import { href, locate, pdfPage, readRoute } from "../src/navigation.ts";

test("a link to a note inside an expansion restores both locations", () => {
  const index = {
    expansions: [{ id: "landau-measurable-proof", section: "sec-landau" }],
  };
  const route = locate(
    index,
    { kind: "expansion", id: "landau-measurable-proof" },
    { record: "02-n003", anchor: "at-02-n003" },
  );
  assert.deepEqual(readRoute(href(route)), {
    section: "sec-landau",
    expansion: "landau-measurable-proof",
    owner: "landau-measurable-proof",
    anchor: "at-02-n003",
    record: "02-n003",
  });
  assert.equal(locate(index, { kind: "expansion", id: "absent" }), undefined);
});
test("printed references retain their edition label and absent page mappings remain absent", () => {
  const route = locate(
    { expansions: [] },
    { kind: "section", id: "sec-det" },
    { label: "eq:one & two" },
  );
  assert.deepEqual(readRoute(href(route)), route);
  assert.equal(
    pdfPage("paper/full.pdf", "pages 3 to 4"),
    "paper/full.pdf#page=3",
  );
  assert.equal(pdfPage("paper/full.pdf"), "paper/full.pdf");
});
test("the title page and malformed section fragments are readable routes", () => {
  assert.deepEqual(readRoute(""), { section: "front" });
  assert.deepEqual(readRoute("#/read/%zz"), { section: "unknown" });
});

test("old reading modes preserve the passage and expansion in Context", () => {
  const original = "#/read/sec-landau?expansion=landau-measurable-proof&owner=landau-measurable-proof&anchor=at-02-n003&record=02-n003";
  for (const mode of ["context", "map", "sources", "compare"]) {
    assert.equal(href(readRoute(original + "&pane=" + mode)), original);
  }
});
