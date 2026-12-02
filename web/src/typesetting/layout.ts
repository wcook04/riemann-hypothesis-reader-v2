// Policy from the shared mathematical reader's PaperBody.tsx: keep the original
// form, then try coarser-to-finer breaks before reducing the reading size.
export const FIT_FLOOR = 0.88;
export const NUMBER_GAP = 12;

export interface FormFit {
  scale: number;
  start: boolean;
}

export function scaleToFit(
  formula: number,
  tag: number,
  available: number,
): FormFit {
  if (!formula) return { scale: 1, start: false };
  if (tag && formula + 2 * (tag + NUMBER_GAP) <= available) {
    return { scale: 1, start: false };
  }
  const room = Math.max(1, available - (tag ? tag + NUMBER_GAP : 0));
  return { scale: Math.min(1, room / formula), start: tag > 0 };
}

/** Stack pairs of alignment columns within their original numbered row. */
export function stackAlignment(table: Element): Element | undefined {
  if (table.localName !== "mtable") return;
  const oldRows = Array.from(table.children);
  if (
    !oldRows.length ||
    oldRows.some(
      (row) =>
        row.localName !== "mtr" ||
        row.children.length < 4 ||
        row.children.length % 2 !== 0,
    )
  )
    return;
  const result = table.cloneNode(false) as Element;
  result.setAttribute("columnalign", "right left");
  result.setAttribute("columnspacing", "0em");
  for (const [rowIndex, original] of oldRows.entries()) {
    const cells = Array.from(original.children);
    for (let i = 0; i < cells.length; i += 2) {
      const row = original.cloneNode(false) as Element;
      row.setAttribute("data-equation-row", String(rowIndex));
      row.append(cells[i].cloneNode(true), cells[i + 1].cloneNode(true));
      result.append(row);
    }
  }
  return result;
}
