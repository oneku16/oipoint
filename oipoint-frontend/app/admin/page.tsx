"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { ShieldCheck, Trash2, CheckCircle2, XCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { useAuth } from "@/components/auth-provider";
import { api, ApiError } from "@/lib/api";
import { formatRelative } from "@/lib/utils";
import { VerifiedBadge } from "@/components/trust-badge";
import type { Business, Report } from "@/lib/types";

export default function AdminPage() {
  const router = useRouter();
  const { user, loading } = useAuth();
  const isAdmin = user?.role === "admin";

  React.useEffect(() => {
    if (!loading) {
      if (!user) router.push("/login?next=/admin");
      else if (!isAdmin) router.push("/");
    }
  }, [loading, user, isAdmin, router]);

  if (loading || !isAdmin) return null;

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold tracking-tight">Admin</h1>
        <p className="text-sm text-muted-foreground">
          Triage reports, verify businesses, and remove abusive content.
        </p>
        <div className="mt-2">
          <Button asChild size="sm" variant="outline">
            <Link href="/admin/analytics">Analytics</Link>
          </Button>
        </div>
      </header>
      <ReportsQueue />
      <VerifyBusinesses />
      <DangerZone />
    </div>
  );
}

function ReportsQueue() {
  const qc = useQueryClient();
  const { data: reports, isLoading } = useQuery<Report[]>({
    queryKey: ["admin", "reports", "open"],
    queryFn: () => api.get<Report[]>("/admin/reports", { auth: true, query: { status: "open" } }),
  });

  const resolve = useMutation({
    mutationFn: ({ id, status }: { id: string; status: "resolved" | "dismissed" }) =>
      api.post(`/admin/reports/${id}/resolve`, { status }, { auth: true }),
    onSuccess: () => {
      toast.success("Report updated");
      void qc.invalidateQueries({ queryKey: ["admin", "reports", "open"] });
    },
  });

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Open reports</CardTitle>
        <CardDescription>Decide whether each flagged item stays.</CardDescription>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <p className="text-sm text-muted-foreground">Loading…</p>
        ) : !reports || reports.length === 0 ? (
          <p className="text-sm text-muted-foreground">No open reports.</p>
        ) : (
          <ul className="space-y-3">
            {reports.map((r) => (
              <li key={r.id} className="rounded-md border bg-muted/20 p-3">
                <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                  <Badge variant="outline">{r.target_type}</Badge>
                  <code className="rounded bg-background px-1 py-0.5 text-[11px]">{r.target_id}</code>
                  <span>·</span>
                  <span>filed {formatRelative(r.created_at)}</span>
                  <Link href={`/profile/${r.reporter_id}`} className="text-primary hover:underline">
                    by reporter
                  </Link>
                </div>
                <p className="mt-1 text-sm">{r.reason}</p>
                <div className="mt-2 flex gap-2">
                  <Button
                    size="sm"
                    onClick={() => resolve.mutate({ id: r.id, status: "resolved" })}
                  >
                    <CheckCircle2 className="mr-1 h-4 w-4" /> Resolve
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => resolve.mutate({ id: r.id, status: "dismissed" })}
                  >
                    <XCircle className="mr-1 h-4 w-4" /> Dismiss
                  </Button>
                  {r.target_type === "thread" ? (
                    <Button
                      size="sm"
                      variant="destructive"
                      onClick={async () => {
                        try {
                          await api.del(`/admin/threads/${r.target_id}`, { auth: true });
                          toast.success("Thread deleted");
                          await api.post(
                            `/admin/reports/${r.id}/resolve`,
                            { status: "resolved" },
                            { auth: true },
                          );
                          void qc.invalidateQueries({ queryKey: ["admin", "reports", "open"] });
                        } catch (err) {
                          toast.error(
                            err instanceof ApiError ? err.message : "Could not delete",
                          );
                        }
                      }}
                    >
                      <Trash2 className="mr-1 h-4 w-4" /> Delete thread
                    </Button>
                  ) : null}
                </div>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}

function VerifyBusinesses() {
  const qc = useQueryClient();
  const { data: businesses } = useQuery<Business[]>({
    queryKey: ["admin", "businesses"],
    queryFn: () => api.get<Business[]>("/catalog", { query: { limit: 60 } }),
  });

  const verify = useMutation({
    mutationFn: ({ id, on }: { id: string; on: boolean }) =>
      api.post(`/admin/businesses/${id}/${on ? "verify" : "unverify"}`, undefined, { auth: true }),
    onSuccess: () => {
      toast.success("Updated");
      void qc.invalidateQueries({ queryKey: ["admin", "businesses"] });
    },
  });

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Verify businesses</CardTitle>
        <CardDescription>Toggle the verification badge.</CardDescription>
      </CardHeader>
      <CardContent>
        {!businesses || businesses.length === 0 ? (
          <p className="text-sm text-muted-foreground">Nothing to verify.</p>
        ) : (
          <ul className="space-y-2">
            {businesses.slice(0, 30).map((b) => (
              <li
                key={b.id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-md border bg-muted/20 p-3"
              >
                <div className="min-w-0">
                  <div className="flex items-center gap-2">
                    <Link href={`/catalog/${b.id}`} className="font-medium hover:text-primary">
                      {b.name}
                    </Link>
                    {b.verified ? <VerifiedBadge /> : null}
                  </div>
                  <div className="text-xs text-muted-foreground">
                    {b.type} · {b.country}
                    {b.city ? ` · ${b.city}` : ""}
                  </div>
                </div>
                {b.verified ? (
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => verify.mutate({ id: b.id, on: false })}
                  >
                    Unverify
                  </Button>
                ) : (
                  <Button size="sm" onClick={() => verify.mutate({ id: b.id, on: true })}>
                    <ShieldCheck className="mr-1 h-4 w-4" /> Verify
                  </Button>
                )}
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}

function DangerZone() {
  const [threadId, setThreadId] = React.useState("");
  const [answerId, setAnswerId] = React.useState("");
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-base">Direct removal</CardTitle>
        <CardDescription>Paste an ID to delete a thread or answer.</CardDescription>
      </CardHeader>
      <CardContent className="grid gap-3 md:grid-cols-2">
        <form
          className="flex gap-2"
          onSubmit={async (e) => {
            e.preventDefault();
            if (!threadId) return;
            try {
              await api.del(`/admin/threads/${threadId}`, { auth: true });
              toast.success("Thread deleted");
              setThreadId("");
            } catch (err) {
              toast.error(err instanceof ApiError ? err.message : "Failed");
            }
          }}
        >
          <Input
            placeholder="Thread UUID"
            value={threadId}
            onChange={(e) => setThreadId(e.target.value)}
          />
          <Button type="submit" variant="destructive">
            Delete thread
          </Button>
        </form>
        <form
          className="flex gap-2"
          onSubmit={async (e) => {
            e.preventDefault();
            if (!answerId) return;
            try {
              await api.del(`/admin/answers/${answerId}`, { auth: true });
              toast.success("Answer deleted");
              setAnswerId("");
            } catch (err) {
              toast.error(err instanceof ApiError ? err.message : "Failed");
            }
          }}
        >
          <Input
            placeholder="Answer UUID"
            value={answerId}
            onChange={(e) => setAnswerId(e.target.value)}
          />
          <Button type="submit" variant="destructive">
            Delete answer
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
