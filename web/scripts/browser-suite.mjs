// Run every published reading journey against the same built site, local or hosted.
import { readdirSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const directory = new URL("./", import.meta.url);
const journeys = readdirSync(directory)
  .filter((name) => name.endsWith("-journey.mjs") || name === "selection-flight.mjs")
  .sort();
for (const file of journeys) {
  console.log(file);
  const result = spawnSync(
    process.execPath,
    [fileURLToPath(new URL(file, directory)), ...process.argv.slice(2)],
    { stdio: "inherit" },
  );
  if (result.error) throw result.error;
  if (result.status !== 0) process.exit(result.status ?? 1);
}
