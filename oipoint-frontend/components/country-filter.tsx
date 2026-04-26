"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { COUNTRIES } from "@/lib/constants";
import { cn } from "@/lib/utils";

export function CountryFilter({ basePath = "/" }: { basePath?: string }) {
  const params = useSearchParams();
  const current = params?.get("country") ?? "";
  const buildUrl = (code: string) => {
    const next = new URLSearchParams(params?.toString() ?? "");
    if (!code) next.delete("country");
    else next.set("country", code);
    const qs = next.toString();
    return qs ? `${basePath}?${qs}` : basePath;
  };
  return (
    <div className="flex flex-wrap gap-1.5">
      <Link
        href={buildUrl("")}
        className={cn(
          "rounded-full border px-3 py-1 text-xs font-medium transition-colors",
          !current
            ? "border-primary bg-primary text-primary-foreground"
            : "hover:bg-muted",
        )}
      >
        All countries
      </Link>
      {COUNTRIES.map((c) => (
        <Link
          key={c.code}
          href={buildUrl(c.code)}
          className={cn(
            "rounded-full border px-3 py-1 text-xs font-medium transition-colors",
            current === c.code
              ? "border-primary bg-primary text-primary-foreground"
              : "hover:bg-muted",
          )}
        >
          {c.label}
        </Link>
      ))}
    </div>
  );
}
