"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/components/auth-provider";
import { api } from "@/lib/api";

type Overview = {
  total_users: number;
  total_places: number;
  total_services: number;
  total_threads: number;
  total_answers: number;
};

type Activity = {
  active_users_7d: number;
  new_users_7d: number;
  new_listings_7d: number;
};

type LocationRow = { country: string; city: string | null; listings: number; views: number };
type ServiceRow = {
  id: string;
  name: string;
  country: string;
  city: string | null;
  type: string;
  views: number;
  contacts: number;
};
type ForumOut = {
  trending_topics_7d: { tag: string; threads: number }[];
  most_answered_threads_7d: { id: string; title: string; country: string | null; city: string | null; answers_7d: number }[];
};
type GuideRow = { user_id: string; name: string; reputation_score: number; answers: number; accepted_answers: number };

export default function AdminAnalyticsPage() {
  const router = useRouter();
  const { user, loading } = useAuth();
  const isAdmin = user?.role === "admin";

  React.useEffect(() => {
    if (!loading) {
      if (!user) router.push("/login?next=/admin/analytics");
      else if (!isAdmin) router.push("/");
    }
  }, [loading, user, isAdmin, router]);

  const overviewQ = useQuery<Overview>({
    queryKey: ["admin", "analytics", "overview"],
    queryFn: () => api.get<Overview>("/admin/analytics/overview", { auth: true }),
    enabled: !!isAdmin,
  });
  const activityQ = useQuery<Activity>({
    queryKey: ["admin", "analytics", "activity"],
    queryFn: () => api.get<Activity>("/admin/analytics/activity", { auth: true }),
    enabled: !!isAdmin,
  });
  const locationsQ = useQuery<LocationRow[]>({
    queryKey: ["admin", "analytics", "locations"],
    queryFn: () => api.get<LocationRow[]>("/admin/analytics/locations", { auth: true }),
    enabled: !!isAdmin,
  });
  const servicesQ = useQuery<ServiceRow[]>({
    queryKey: ["admin", "analytics", "services"],
    queryFn: () => api.get<ServiceRow[]>("/admin/analytics/services", { auth: true }),
    enabled: !!isAdmin,
  });
  const forumQ = useQuery<ForumOut>({
    queryKey: ["admin", "analytics", "forum"],
    queryFn: () => api.get<ForumOut>("/admin/analytics/forum", { auth: true }),
    enabled: !!isAdmin,
  });
  const guidesQ = useQuery<GuideRow[]>({
    queryKey: ["admin", "analytics", "guides"],
    queryFn: () => api.get<GuideRow[]>("/admin/analytics/guides", { auth: true }),
    enabled: !!isAdmin,
  });

  if (loading || !isAdmin) return null;

  const overview = overviewQ.data;
  const activity = activityQ.data;
  const anyError =
    overviewQ.isError ||
    activityQ.isError ||
    locationsQ.isError ||
    servicesQ.isError ||
    forumQ.isError ||
    guidesQ.isError;

  return (
    <div className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Admin analytics</h1>
          <p className="text-sm text-muted-foreground">Internal overview of platform activity.</p>
        </div>
        <Button asChild variant="outline" size="sm">
          <Link href="/admin">Back to admin</Link>
        </Button>
      </header>

      {anyError ? (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Could not load analytics.</CardTitle>
            <CardDescription>Check the API, auth, or try again later.</CardDescription>
          </CardHeader>
        </Card>
      ) : null}

      <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-5">
        <StatCard title="Users" value={overview?.total_users} />
        <StatCard title="Places" value={overview?.total_places} />
        <StatCard title="Services" value={overview?.total_services} />
        <StatCard title="Threads" value={overview?.total_threads} />
        <StatCard title="Answers" value={overview?.total_answers} />
      </div>

      <div className="grid gap-3 md:grid-cols-3">
        <StatCard title="Active users (7d)" value={activity?.active_users_7d} />
        <StatCard title="New users (7d)" value={activity?.new_users_7d} />
        <StatCard title="New listings (7d)" value={activity?.new_listings_7d} />
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <TableCard
          title="Top locations"
          description="By listings (and views if tracked)."
          loading={locationsQ.isLoading}
        >
          <SimpleTable
            columns={["Country", "City", "Listings", "Views"]}
            rows={(locationsQ.data ?? []).slice(0, 15).map((r) => [
              r.country,
              r.city ?? "—",
              String(r.listings),
              String(r.views),
            ])}
          />
        </TableCard>

        <TableCard title="Top services" description="By views / contacts." loading={servicesQ.isLoading}>
          <SimpleTable
            columns={["Name", "Country", "City", "Views", "Contacts"]}
            rows={(servicesQ.data ?? []).slice(0, 15).map((r) => [
              r.name,
              r.country,
              r.city ?? "—",
              String(r.views),
              String(r.contacts),
            ])}
          />
        </TableCard>

        <TableCard title="Trending topics" description="Threads created in last 7 days by tag." loading={forumQ.isLoading}>
          <SimpleTable
            columns={["Tag", "Threads (7d)"]}
            rows={(forumQ.data?.trending_topics_7d ?? []).slice(0, 15).map((t) => [t.tag, String(t.threads)])}
          />
        </TableCard>

        <TableCard title="Top guides" description="By reputation + answer activity." loading={guidesQ.isLoading}>
          <SimpleTable
            columns={["Guide", "Reputation", "Answers", "Accepted"]}
            rows={(guidesQ.data ?? []).slice(0, 15).map((g) => [
              g.name,
              String(g.reputation_score),
              String(g.answers),
              String(g.accepted_answers),
            ])}
          />
        </TableCard>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Most answered threads (7d)</CardTitle>
          <CardDescription>Threads receiving the most answers in the last 7 days.</CardDescription>
        </CardHeader>
        <CardContent>
          <SimpleTable
            columns={["Thread", "Country", "City", "Answers (7d)"]}
            rows={(forumQ.data?.most_answered_threads_7d ?? []).slice(0, 15).map((t) => [
              t.title,
              t.country ?? "—",
              t.city ?? "—",
              String(t.answers_7d),
            ])}
          />
        </CardContent>
      </Card>
    </div>
  );
}

function StatCard({ title, value }: { title: string; value: number | undefined }) {
  return (
    <Card>
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
      </CardHeader>
      <CardContent className="flex items-end justify-between">
        <div className="text-3xl font-bold tabular-nums">{value ?? "—"}</div>
        <Badge variant="outline">internal</Badge>
      </CardContent>
    </Card>
  );
}

function TableCard({
  title,
  description,
  loading,
  children,
}: {
  title: string;
  description: string;
  loading: boolean;
  children: React.ReactNode;
}) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">{title}</CardTitle>
        <CardDescription>{description}</CardDescription>
      </CardHeader>
      <CardContent>{loading ? <p className="text-sm text-muted-foreground">Loading…</p> : children}</CardContent>
    </Card>
  );
}

function SimpleTable({ columns, rows }: { columns: string[]; rows: string[][] }) {
  if (rows.length === 0) {
    return <p className="text-sm text-muted-foreground">No data yet.</p>;
  }
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b text-left text-xs text-muted-foreground">
            {columns.map((c) => (
              <th key={c} className="py-2 pr-3 font-medium">
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, idx) => (
            <tr key={idx} className="border-b last:border-b-0">
              {r.map((cell, j) => (
                <td key={j} className="py-2 pr-3">
                  {cell}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

