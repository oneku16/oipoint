import Link from "next/link";
import { BusinessCard } from "@/components/business-card";
import { CountryFilter } from "@/components/country-filter";
import { EmptyState } from "@/components/empty-state";
import { Button } from "@/components/ui/button";
import { serverApiGet } from "@/lib/server-api";
import { PLACE_TYPES, SERVICE_TYPES } from "@/lib/constants";
import type { Business } from "@/lib/types";

interface PageProps {
  searchParams: Promise<{
    catalog_kind?: string;
    country?: string;
    type?: string;
    verified?: string;
  }>;
}

export default async function CatalogPage({ searchParams }: PageProps) {
  const sp = await searchParams;
  const catalogKind = sp.catalog_kind === "service" ? "service" : "place";
  const typeOptions = catalogKind === "place" ? PLACE_TYPES : SERVICE_TYPES;
  const ctaLabel = catalogKind === "place" ? "Suggest a place" : "Add your service";
  const ctaHref = `/settings/business?kind=${catalogKind}`;
  const businessesResult = await serverApiGet<Business[]>("/catalog", {
    query: {
      catalog_kind: catalogKind,
      country: sp.country,
      type: sp.type,
      verified_only: sp.verified === "1" ? true : undefined,
      limit: 60,
    },
  });
  const businesses = businessesResult.ok ? businessesResult.data : [];

  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Catalog</h1>
          <p className="text-sm text-muted-foreground">
            Discover places to visit and services to contact across Central Asia. Verified listings
            are marked with a shield.
          </p>
        </div>
        <Button asChild size="sm">
          <Link href={ctaHref}>{ctaLabel}</Link>
        </Button>
      </header>

      <CountryFilter basePath="/catalog" />

      <div className="flex flex-wrap gap-2">
        {(["place", "service"] as const).map((k) => {
          const next = new URLSearchParams();
          next.set("catalog_kind", k);
          if (sp.country) next.set("country", sp.country);
          if (sp.type) next.set("type", sp.type);
          if (sp.verified) next.set("verified", sp.verified);
          const qs = next.toString();
          return (
            <Link
              key={k}
              href={`/catalog?${qs}`}
              className={`rounded-full border px-3 py-1 text-xs font-medium ${
                catalogKind === k
                  ? "border-primary bg-primary text-primary-foreground"
                  : "hover:bg-muted"
              }`}
            >
              {k === "place" ? "Places" : "Services"}
            </Link>
          );
        })}
      </div>

      <div className="flex flex-wrap gap-2">
        <Link
          href={(() => {
            const next = new URLSearchParams();
            next.set("catalog_kind", catalogKind);
            if (sp.country) next.set("country", sp.country);
            if (sp.verified) next.set("verified", sp.verified);
            const qs = next.toString();
            return qs ? `/catalog?${qs}` : "/catalog";
          })()}
          className={`rounded-full border px-3 py-1 text-xs font-medium ${
            !sp.type ? "border-primary bg-primary text-primary-foreground" : "hover:bg-muted"
          }`}
        >
          All types
        </Link>
        {typeOptions.map((bt) => {
          const next = new URLSearchParams();
          next.set("catalog_kind", catalogKind);
          if (sp.country) next.set("country", sp.country);
          if (sp.verified) next.set("verified", sp.verified);
          next.set("type", bt.value);
          return (
            <Link
              key={bt.value}
              href={`/catalog?${next.toString()}`}
              className={`rounded-full border px-3 py-1 text-xs font-medium ${
                sp.type === bt.value
                  ? "border-primary bg-primary text-primary-foreground"
                  : "hover:bg-muted"
              }`}
            >
              {bt.label}
            </Link>
          );
        })}
        <Link
          href={(() => {
            const next = new URLSearchParams();
            next.set("catalog_kind", catalogKind);
            if (sp.country) next.set("country", sp.country);
            if (sp.type) next.set("type", sp.type);
            if (sp.verified === "1") {
              // toggle off
            } else {
              next.set("verified", "1");
            }
            const qs = next.toString();
            return qs ? `/catalog?${qs}` : "/catalog";
          })()}
          className={`rounded-full border px-3 py-1 text-xs font-medium ${
            sp.verified === "1"
              ? "border-emerald-600 bg-emerald-500/10 text-emerald-700"
              : "hover:bg-muted"
          }`}
        >
          Verified only
        </Link>
      </div>

      {businesses.length === 0 ? (
        <EmptyState
          title={catalogKind === "place" ? "No places found." : "No services found."}
          description="Try adjusting filters."
          action={
            <Button asChild size="sm">
              <Link href={ctaHref}>{ctaLabel}</Link>
            </Button>
          }
        />
      ) : (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {businesses.map((b) => (
            <BusinessCard key={b.id} business={b} />
          ))}
        </div>
      )}
    </div>
  );
}
