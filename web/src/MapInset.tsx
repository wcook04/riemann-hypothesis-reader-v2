import { lazy, Suspense } from "react";
const MapPreview = lazy(() => import("./map/MapPreview"));
export function MapInset({
  section,
  label,
}: {
  section?: string;
  label?: string;
}) {
  return (
    <Suspense fallback={null}>
      <MapPreview section={section} label={label} />
    </Suspense>
  );
}
