import Link from "next/link";
import { notFound } from "next/navigation";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ErrorState } from "@/components/empty-state";
import { serverApiGet } from "@/lib/server-api";
import { countryLabel } from "@/lib/constants";
import { formatDate } from "@/lib/utils";
import type { GuideDetail } from "@/lib/types";

interface PageProps {
  params: Promise<{ id: string }>;
}

export default async function GuideDetailPage({ params }: PageProps) {
  const { id } = await params;
  const result = await serverApiGet<GuideDetail>(`/guides/${id}`);
  if (!result.ok) {
    if (result.status === 404) notFound();
    return (
      <ErrorState
        title="Service unavailable"
        description="We couldn’t load this guide profile. The backend might be down or misconfigured."
      />
    );
  }
  const g = result.data;
  const p = g.profile;

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-xs uppercase tracking-wide text-muted-foreground">Guide profile</p>
          <h1 className="text-2xl font-bold tracking-tight">{g.name}</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Based in {countryLabel(p.country_base)}
            {p.cities ? ` · ${p.cities}` : ""} {p.languages ? ` · ${p.languages}` : ""}
          </p>
        </div>
        <Link href="/guides" className="text-sm text-muted-foreground hover:text-foreground">
          ← All guides
        </Link>
      </header>

      <Card>
        <CardHeader className="pb-2">
          <div className="flex flex-wrap items-center gap-2">
            {g.verified ? <Badge variant="success">Verified guide</Badge> : null}
            {!g.verified && g.trusted ? <Badge variant="secondary">Trusted</Badge> : null}
            <Badge variant="outline">{g.reputation_score} reputation</Badge>
          </div>
          <CardTitle className="text-base">About</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3 text-sm">
          <p className="whitespace-pre-wrap">{p.bio}</p>
          {p.contact_links ? (
            <div className="rounded-md border bg-muted/20 p-3">
              <div className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                Contact
              </div>
              <div className="mt-1 break-words">{p.contact_links}</div>
            </div>
          ) : null}
          <p className="text-xs text-muted-foreground">
            Profile updated {formatDate(p.updated_at)}
          </p>
        </CardContent>
      </Card>
    </div>
  );
}

