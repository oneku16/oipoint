import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { GuideCard } from "@/components/guide-card";
import { EmptyState } from "@/components/empty-state";
import { serverApiGet } from "@/lib/server-api";
import { COUNTRIES, GUIDE_CATEGORIES } from "@/lib/constants";
import type { GuideArticle } from "@/lib/types";

interface PageProps {
  searchParams: Promise<{ category?: string }>;
}

export default async function GuidePage({ searchParams }: PageProps) {
  const sp = await searchParams;
  const articlesResult = await serverApiGet<GuideArticle[]>("/guide", {
    query: { category: sp.category, limit: 100 },
  });
  const articles = articlesResult.ok ? articlesResult.data : [];

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold tracking-tight">Country guides</h1>
        <p className="text-sm text-muted-foreground">
          Practical, current intel on visas, transport, food, safety, and routes — written by
          locals and travelers.
        </p>
      </header>

      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base">Pick a country</CardTitle>
        </CardHeader>
        <CardContent className="grid grid-cols-2 gap-2 sm:grid-cols-3 md:grid-cols-5">
          {COUNTRIES.map((c) => (
            <Link
              key={c.code}
              href={`/guide/${c.code}`}
              className="rounded-md border bg-background px-3 py-2 text-sm font-medium transition-colors hover:border-primary/40 hover:bg-muted"
            >
              {c.label}
            </Link>
          ))}
        </CardContent>
      </Card>

      <section>
        <div className="mb-3 flex flex-wrap gap-2">
          <Link
            href="/guide"
            className={`rounded-full border px-3 py-1 text-xs font-medium ${
              !sp.category ? "border-primary bg-primary text-primary-foreground" : "hover:bg-muted"
            }`}
          >
            All categories
          </Link>
          {GUIDE_CATEGORIES.map((cat) => (
            <Link
              key={cat.value}
              href={`/guide?category=${cat.value}`}
              className={`rounded-full border px-3 py-1 text-xs font-medium ${
                sp.category === cat.value
                  ? "border-primary bg-primary text-primary-foreground"
                  : "hover:bg-muted"
              }`}
            >
              {cat.label}
            </Link>
          ))}
        </div>

        {articles.length === 0 ? (
          <EmptyState title="No articles yet" description="Try another category or country." />
        ) : (
          <div className="grid gap-3 md:grid-cols-2">
            {articles.map((a) => (
              <GuideCard key={a.id} article={a} />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
