import Link from "next/link";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { EmptyState } from "@/components/empty-state";
import { serverApiGet } from "@/lib/server-api";
import { countryLabel } from "@/lib/constants";
import type { SearchResult } from "@/lib/types";

interface PageProps {
  searchParams: Promise<{ q?: string; scope?: string }>;
}

const SCOPES = [
  { value: "all", label: "All" },
  { value: "threads", label: "Threads" },
  { value: "guide", label: "Guides" },
  { value: "catalog", label: "Catalog" },
];

function hitHref(kind: string, id: string) {
  if (kind === "thread") return `/threads/${id}`;
  if (kind === "business") return `/catalog/${id}`;
  return `/guide`;
}

function hitKindLabel(kind: string, catalogKind?: string | null) {
  if (kind !== "business") return kind;
  if (catalogKind === "place") return "Place";
  if (catalogKind === "service") return "Service";
  return "Catalog";
}

export default async function SearchPage({ searchParams }: PageProps) {
  const sp = await searchParams;
  const q = (sp.q ?? "").trim();
  const scope = sp.scope ?? "all";

  const result = q
    ? await serverApiGet<SearchResult>("/search", { query: { q, scope, limit: 30 } })
    : null;
  const hits = result && result.ok ? result.data.hits : [];
  const provider = result && result.ok ? result.data.provider : null;

  return (
    <div className="space-y-5">
      <header>
        <h1 className="text-2xl font-bold tracking-tight">Smart search</h1>
        <p className="text-sm text-muted-foreground">
          Keyword + ranking across threads, guides, and catalog. Built on PostgreSQL FTS — designed
          to swap in an LLM provider later without changing the API.
        </p>
      </header>

      <form action="/search" method="get" className="flex max-w-xl gap-2">
        <input
          type="search"
          name="q"
          defaultValue={q}
          placeholder="Search…"
          className="flex h-10 w-full rounded-md border border-input bg-background px-3 text-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
        />
        {scope ? <input type="hidden" name="scope" value={scope} /> : null}
        <button
          type="submit"
          className="inline-flex h-10 items-center rounded-md bg-primary px-4 text-sm font-medium text-primary-foreground hover:bg-primary/90"
        >
          Search
        </button>
      </form>

      <div className="flex flex-wrap gap-2">
        {SCOPES.map((s) => {
          const params = new URLSearchParams();
          if (q) params.set("q", q);
          if (s.value !== "all") params.set("scope", s.value);
          const qs = params.toString();
          return (
            <Link
              key={s.value}
              href={qs ? `/search?${qs}` : "/search"}
              className={`rounded-full border px-3 py-1 text-xs font-medium ${
                scope === s.value
                  ? "border-primary bg-primary text-primary-foreground"
                  : "hover:bg-muted"
              }`}
            >
              {s.label}
            </Link>
          );
        })}
      </div>

      {!q ? (
        <EmptyState
          title="Type a query above"
          description="Try “Almaty bus”, “Uzbekistan visa”, or “best café Bishkek”."
        />
      ) : hits.length === 0 ? (
        <EmptyState
          title="No matches"
          description="Try fewer words, drop the quotes, or change scope."
        />
      ) : (
        <div className="space-y-2">
          {hits.map((h) => (
            <Link key={`${h.kind}-${h.id}`} href={hitHref(h.kind, h.id)} className="block">
              <Card className="transition-colors hover:border-primary/40">
                <CardContent className="space-y-1 p-4">
                  <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                    <Badge variant="outline">{hitKindLabel(h.kind, h.catalog_kind)}</Badge>
                    {h.country ? <span>{countryLabel(h.country)}</span> : null}
                    {h.city ? <span>· {h.city}</span> : null}
                    <span className="ml-auto tabular-nums">score {h.score.toFixed(2)}</span>
                  </div>
                  <h3 className="text-base font-semibold">{h.title}</h3>
                  <p className="line-clamp-2 text-sm text-muted-foreground">{h.snippet}</p>
                </CardContent>
              </Card>
            </Link>
          ))}
          <p className="text-xs text-muted-foreground">
            Provider: <code>{provider ?? "unknown"}</code>
          </p>
        </div>
      )}
    </div>
  );
}
