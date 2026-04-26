import Link from "next/link";
import { serverApiGet } from "@/lib/server-api";
import type { GuideListItem } from "@/lib/types";
import { EmptyState } from "@/components/empty-state";
import { GuideUserCard } from "@/components/guide-user-card";
import { COUNTRIES, countryLabel } from "@/lib/constants";
import { GuidesCtaLink } from "./guides-cta";

interface PageProps {
  searchParams: Promise<{ country?: string; city?: string; language?: string }>;
}

export default async function GuidesPage({ searchParams }: PageProps) {
  const sp = await searchParams;
  const result = await serverApiGet<GuideListItem[]>("/guides", {
    query: { country: sp.country, city: sp.city, language: sp.language, limit: 60 },
  });
  const guides = result.ok ? result.data : [];

  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Local guides</h1>
          <p className="text-sm text-muted-foreground">
            Guides are normal OiPoint users with guide profiles. Trust is shown via verification and reputation.
          </p>
        </div>
        <div className="text-sm">
          <GuidesCtaLink />
        </div>
      </header>

      <div className="flex flex-wrap gap-2">
        <Link
          href="/guides"
          className={`rounded-full border px-3 py-1 text-xs font-medium ${
            !sp.country ? "border-primary bg-primary text-primary-foreground" : "hover:bg-muted"
          }`}
        >
          All countries
        </Link>
        {COUNTRIES.map((c) => (
          <Link
            key={c.code}
            href={`/guides?country=${c.code}`}
            className={`rounded-full border px-3 py-1 text-xs font-medium ${
              sp.country === c.code
                ? "border-primary bg-primary text-primary-foreground"
                : "hover:bg-muted"
            }`}
          >
            {c.label}
          </Link>
        ))}
      </div>

      {guides.length === 0 ? (
        <EmptyState
          title="No guides found"
          description={sp.country ? `Try another country besides ${countryLabel(sp.country)}.` : "Try again later."}
          action={null}
        />
      ) : (
        <div className="grid gap-3 md:grid-cols-2">
          {guides.map((g) => (
            <GuideUserCard key={g.user_id} guide={g} />
          ))}
        </div>
      )}
    </div>
  );
}

