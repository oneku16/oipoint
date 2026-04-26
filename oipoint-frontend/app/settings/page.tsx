import { Suspense } from "react";
import SettingsPage from "./settings-page";

export default function SettingsRoute() {
  return (
    <Suspense fallback={<p className="text-sm text-muted-foreground">Loading…</p>}>
      <SettingsPage />
    </Suspense>
  );
}

