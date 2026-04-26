import { Suspense } from "react";
import MyBusinessesPage from "./my-businesses-page";

export default function SettingsBusinessPage() {
  return (
    <Suspense fallback={<p className="text-sm text-muted-foreground">Loading…</p>}>
      <MyBusinessesPage />
    </Suspense>
  );
}
