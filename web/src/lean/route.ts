/** Keep the exact paper or archive location underneath the source inspector. */
export function leanHref(
  name: string,
  line?: number,
  base = window.location.hash,
) {
  const [path, query = ""] = (base || "#/read/front").split("?");
  const args = new URLSearchParams(query);
  args.set("lean", name);
  if (line && Number.isSafeInteger(line) && line > 0)
    args.set("leanLine", String(line));
  else args.delete("leanLine");
  return path + "?" + args.toString();
}

export function leanLocation(hash: string) {
  const args = new URLSearchParams(hash.split("?")[1]);
  const number = Number(args.get("leanLine"));
  return {
    name: args.get("lean"),
    line: Number.isSafeInteger(number) && number > 0 ? number : undefined,
  };
}

export function closeLeanHref(hash: string) {
  const [path, query = ""] = hash.split("?");
  const args = new URLSearchParams(query);
  args.delete("lean");
  args.delete("leanLine");
  args.delete("leanTrail");
  return path + (args.size ? "?" + args : "");
}

export function trailHref(name: string, id: string, line?: number) {
  const [path, query] = leanHref(name, line).split("?");
  const args = new URLSearchParams(query);
  args.set("leanTrail", id);
  return path + "?" + args.toString();
}
