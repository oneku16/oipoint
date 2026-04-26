import type { Metadata } from "next";
import { Suspense } from "react";
import "./globals.css";
import { Providers } from "@/components/providers";
import { TopBar } from "@/components/layout/topbar";
import { SidebarLeft } from "@/components/layout/sidebar-left";
import { SidebarRight } from "@/components/layout/sidebar-right";

export const metadata: Metadata = {
  title: "OiPoint — Travel intelligence for Central Asia",
  description:
    "Trustworthy answers, country guides, and verified businesses for traveling Central Asia.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen bg-background text-foreground antialiased">
        <Providers>
          <Suspense fallback={null}>
            <TopBar />
          </Suspense>
          <div className="mx-auto flex max-w-7xl">
            <SidebarLeft />
            <main className="flex-1 px-4 py-6 md:px-6">{children}</main>
            <SidebarRight />
          </div>
        </Providers>
      </body>
    </html>
  );
}
