import Link from "next/link";
import { Plus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ThreadCard } from "@/components/thread-card";
import { CountryFilter } from "@/components/country-filter";
import { EmptyState } from "@/components/empty-state";
import { serverApiGet } from "@/lib/server-api";
import { countryLabel } from "@/lib/constants";
import type { Thread } from "@/lib/types";

interface PageProps {
  searchParams: Promise<{ country?: string; tag?: string; q?: string }>;
}

export default async function HomePage({ searchParams }: PageProps) {
  const sp = await searchParams;
  const threadsResult = await serverApiGet<Thread[]>("/threads", {
    query: { country: sp.country, tag: sp.tag, q: sp.q, limit: 30 },
  });
  const threads = threadsResult.ok ? threadsResult.data : [];

  return (
    <div className="space-y-5">
      <section>
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">
              {sp.country ? countryLabel(sp.country) : "Latest from the community"}
            </h1>
            <p className="text-sm text-muted-foreground">
              Real questions, real answers. Filter by country to focus your trip.
            </p>
          </div>
          <Button asChild size="sm">
            <Link href="/ask">
              <Plus className="mr-1 h-4 w-4" /> Ask question
            </Link>
          </Button>
        </div>
        <div className="mt-3">
          <CountryFilter basePath="/" />
        </div>
      </section>

      {threads.length === 0 ? (
        <EmptyState
          title="No threads yet"
          description="Be the first to ask a question for this filter."
          action={
            <Button asChild>
              <Link href="/ask">Ask the first question</Link>
            </Button>
          }
        />
      ) : (
        <div className="grid gap-3">
          {threads.map((t) => (
            <ThreadCard key={t.id} thread={t} />
          ))}
        </div>
      )}
    </div>
  );
}
