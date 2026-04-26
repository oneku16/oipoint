import Link from "next/link";
import { notFound } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { EmptyState } from "@/components/empty-state";
import { serverApiGet } from "@/lib/server-api";
import { COUNTRIES, GUIDE_CATEGORIES, countryLabel } from "@/lib/constants";
import { formatDate } from "@/lib/utils";
import type { GuideArticle } from "@/lib/types";

interface PageProps {
  params: Promise<{ country: string }>;
  searchParams: Promise<{ category?: string }>;
}

export default async function GuideCountryPage({ params, searchParams }: PageProps) {
  const { country } = await params;
  const { category } = await searchParams;
  if (!COUNTRIES.find((c) => c.code === country)) notFound();

  const articlesResult = await serverApiGet<GuideArticle[]>("/guide", {
    query: { country, category, limit: 100 },
  });
  const articles = articlesResult.ok ? articlesResult.data : [];

  const grouped = new Map<string, GuideArticle[]>();
  for (const a of articles) {
    const list = grouped.get(a.category) ?? [];
    list.push(a);
    grouped.set(a.category, list);
  }

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs uppercase tracking-wide text-muted-foreground">Country guide</p>
          <h1 className="text-2xl font-bold tracking-tight">{countryLabel(country)}</h1>
        </div>
        <Link
          href="/guide"
          className="text-sm text-muted-foreground hover:text-foreground"
        >
          ← All countries
        </Link>
      </header>

      <div className="flex flex-wrap gap-2">
        <Link
          href={`/guide/${country}`}
          className={`rounded-full border px-3 py-1 text-xs font-medium ${
            !category ? "border-primary bg-primary text-primary-foreground" : "hover:bg-muted"
          }`}
        >
          All
        </Link>
        {GUIDE_CATEGORIES.map((cat) => (
          <Link
            key={cat.value}
            href={`/guide/${country}?category=${cat.value}`}
            className={`rounded-full border px-3 py-1 text-xs font-medium ${
              category === cat.value
                ? "border-primary bg-primary text-primary-foreground"
                : "hover:bg-muted"
            }`}
          >
            {cat.label}
          </Link>
        ))}
      </div>

      {articles.length === 0 ? (
        <EmptyState
          title={`No ${countryLabel(country)} articles yet`}
          description="Check back soon — guides are added regularly."
        />
      ) : (
        <div className="space-y-6">
          {GUIDE_CATEGORIES.filter(
            (cat) => !category || cat.value === category,
          ).map((cat) => {
            const list = grouped.get(cat.value) ?? [];
            if (list.length === 0) return null;
            return (
              <section key={cat.value}>
                <h2 className="mb-2 text-lg font-semibold">{cat.label}</h2>
                <div className="grid gap-3">
                  {list.map((a) => (
                    <Card key={a.id} id={a.id}>
                      <CardHeader className="pb-2">
                        <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                          <Badge variant="secondary">{cat.label}</Badge>
                          {a.city ? <span>{a.city}</span> : null}
                          <span>·</span>
                          <span>updated {formatDate(a.last_updated)}</span>
                        </div>
                        <CardTitle>{a.title}</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="whitespace-pre-wrap text-sm leading-relaxed text-foreground">
                          {a.content}
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </section>
            );
          })}
        </div>
      )}
    </div>
  );
}
