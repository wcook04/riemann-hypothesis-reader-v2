// The reference-only paper adapter to the shared topic palette, from lean-exposition.
import { readFileSync } from "node:fs";
import {
  palette,
  relatedness,
  type FamilyIn,
  type TopicIn,
  type PhraseIn,
} from "../src/topics/palette.ts";

const input = JSON.parse(readFileSync(0, "utf8")) as {
  families: FamilyIn[];
  topics: TopicIn[];
  phrases: PhraseIn[];
};
process.stdout.write(
  JSON.stringify(
    palette({
      families: input.families,
      topics: input.topics,
      related: relatedness(
        input.topics.map((topic) => topic.id),
        input.phrases,
      ),
    }),
  ),
);
