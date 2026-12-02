export function PeerGlyph({ size = 13 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 14 14"
      className="glyph glyph--peer"
      aria-hidden="true"
    >
      <rect
        x="1.2"
        y="2.5"
        width="5"
        height="9"
        rx="1"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.3"
      />
      <rect
        x="7.8"
        y="2.5"
        width="5"
        height="9"
        rx="1"
        fill="currentColor"
        stroke="currentColor"
        strokeWidth="1.3"
      />
    </svg>
  );
}

export function OutGlyph() {
  return (
    <svg
      width="10"
      height="10"
      viewBox="0 0 10 10"
      className="glyph glyph--out"
      aria-hidden="true"
    >
      <path
        d="M3.5 1.5h5v5M8.5 1.5 2 8"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.3"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}
