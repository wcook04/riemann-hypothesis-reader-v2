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
