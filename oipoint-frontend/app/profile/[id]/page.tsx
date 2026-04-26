import { notFound } from "next/navigation";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { serverApiGet } from "@/lib/server-api";
import { ErrorState } from "@/components/empty-state";
import { formatDate } from "@/lib/utils";
import type { Profile } from "@/lib/types";

interface PageProps {
  params: Promise<{ id: string }>;
}

export default async function ProfilePage({ params }: PageProps) {
  const { id } = await params;
  const result = await serverApiGet<Profile>(`/users/${id}`);
  if (!result.ok) {
    if (result.status === 404) notFound();
    return (
      <ErrorState
        title="Service unavailable"
        description="We couldn’t load this profile. The backend might be down or misconfigured."
      />
    );
  }
  const profile = result.data;

  return (
    <div className="space-y-6">
      <Card>
        <CardContent className="flex flex-wrap items-center gap-4 p-6">
          <Avatar className="h-16 w-16 text-lg">
            <AvatarFallback>{profile.name.slice(0, 1).toUpperCase()}</AvatarFallback>
          </Avatar>
          <div className="flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="text-2xl font-bold">{profile.name}</h1>
              <Badge variant="secondary">{profile.role}</Badge>
            </div>
            <p className="mt-1 text-sm text-muted-foreground">
              Member since {formatDate(profile.created_at)}
            </p>
            <div className="mt-2 inline-flex items-center gap-2 rounded-md border bg-muted/40 px-3 py-1 text-sm">
              <span className="font-semibold">{profile.reputation_score}</span>
              <span className="text-muted-foreground">reputation</span>
            </div>
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Contributions</CardTitle>
          </CardHeader>
          <CardContent className="grid grid-cols-2 gap-4 text-sm">
            <Stat label="Threads" value={profile.stats.threads} />
            <Stat label="Answers" value={profile.stats.answers} />
            <Stat label="Accepted answers" value={profile.stats.accepted_answers} />
            <Stat label="Reviews" value={profile.stats.reviews} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Badges</CardTitle>
          </CardHeader>
          <CardContent>
            {profile.badges.length === 0 ? (
              <p className="text-sm text-muted-foreground">
                No badges yet. Earn reputation by answering questions and getting upvotes.
              </p>
            ) : (
              <ul className="space-y-2">
                {profile.badges.map((b) => (
                  <li key={b.code} className="rounded-md border bg-muted/30 p-3">
                    <div className="flex items-center gap-2">
                      <Badge variant="success">{b.label}</Badge>
                      <span className="text-xs text-muted-foreground">
                        threshold: {b.threshold}
                      </span>
                    </div>
                    <p className="mt-1 text-sm text-muted-foreground">{b.description}</p>
                  </li>
                ))}
              </ul>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function Stat({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-md border bg-muted/30 p-3">
      <div className="text-2xl font-bold tabular-nums">{value}</div>
      <div className="text-xs uppercase tracking-wide text-muted-foreground">{label}</div>
    </div>
  );
}
