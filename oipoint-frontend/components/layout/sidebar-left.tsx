"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Home, MessageCircleQuestion, BookOpen, Building2, Search, Users, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";
import { COUNTRIES } from "@/lib/constants";

const NAV = [
  { href: "/", label: "Home", icon: Home },
  { href: "/ask", label: "Ask question", icon: MessageCircleQuestion },
  { href: "/guides", label: "Local guides", icon: Users },
  { href: "/guide", label: "Country guides", icon: BookOpen },
  { href: "/catalog", label: "Catalog", icon: Building2 },
  { href: "/trip-planner", label: "AI Trip Planner", icon: Sparkles },
  { href: "/search", label: "Search", icon: Search },
  { href: "/settings/business", label: "My businesses", icon: Building2 },
];

export function SidebarLeft() {
  const pathname = usePathname();

  return (
    <aside className="hidden w-60 shrink-0 border-r bg-muted/30 p-4 md:block">
      <nav className="flex flex-col gap-1">
        {NAV.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href || (item.href !== "/" && pathname?.startsWith(item.href));
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                active
                  ? "bg-background text-foreground shadow-sm"
                  : "text-muted-foreground hover:bg-background hover:text-foreground",
              )}
            >
              <Icon className="h-4 w-4" />
              {item.label}
            </Link>
          );
        })}
      </nav>
      <div className="mt-6">
        <p className="px-3 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
          Countries
        </p>
        <div className="mt-2 flex flex-col gap-1">
          {COUNTRIES.map((c) => (
            <Link
              key={c.code}
              href={`/?country=${c.code}`}
              className="rounded-md px-3 py-1.5 text-sm text-muted-foreground hover:bg-background hover:text-foreground"
            >
              {c.label}
            </Link>
          ))}
        </div>
      </div>
    </aside>
  );
}
