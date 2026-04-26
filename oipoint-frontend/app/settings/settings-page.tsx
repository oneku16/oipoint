"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import * as React from "react";
import { useAuth } from "@/components/auth-provider";
import { ApiError, api, tokenStore } from "@/lib/api";
import type { GuideProfile } from "@/lib/types";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";

export default function SettingsPage() {
  const { user, loading, refresh } = useAuth();
  const [avatarUploading, setAvatarUploading] = React.useState(false);
  const [avatarError, setAvatarError] = React.useState<string | null>(null);

  const guideQ = useQuery<GuideProfile | null>({
    queryKey: ["guides", "me"],
    queryFn: async () => {
      try {
        return await api.get<GuideProfile>("/guides/me", { auth: true });
      } catch (e) {
        if (e instanceof ApiError && e.status === 404) return null;
        throw e;
      }
    },
    enabled: !!user,
    retry: false,
  });

  if (loading) return null;

  const statusLabel =
    guideQ.data?.verification_status === "verified" ? "Verified guide" : guideQ.data ? "Unverified guide" : null;

  const cta = !user ? (
    <Button asChild>
      <Link href="/login?next=/settings">Sign in to become a guide</Link>
    </Button>
  ) : guideQ.data ? (
    <Button asChild>
      <Link href="/settings/guide">Manage guide profile</Link>
    </Button>
  ) : (
    <Button asChild>
      <Link href="/settings/guide">Create guide profile</Link>
    </Button>
  );

  return (
    <div className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold tracking-tight">Settings</h1>
        <p className="text-sm text-muted-foreground">Manage your account capabilities.</p>
      </header>

      <Card>
        <CardHeader>
          <CardTitle>Avatar</CardTitle>
          <CardDescription>Upload a profile picture.</CardDescription>
        </CardHeader>
        <CardContent>
          {!user ? (
            <p className="text-sm text-muted-foreground">Log in to upload an avatar.</p>
          ) : (
            <div className="flex flex-wrap items-center gap-4">
              <Avatar className="h-14 w-14">
                {user.avatar_url ? <AvatarImage src={user.avatar_url} alt={user.name} /> : null}
                <AvatarFallback>{user.name.slice(0, 1).toUpperCase()}</AvatarFallback>
              </Avatar>
              <div className="space-y-2">
                <input
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  disabled={avatarUploading}
                  onChange={async (e) => {
                    const file = e.target.files?.[0];
                    if (!file) return;
                    setAvatarError(null);
                    setAvatarUploading(true);
                    try {
                      const fd = new FormData();
                      fd.append("file", file);
                      const access = tokenStore.getAccess();
                      const res = await fetch(
                        `${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/v1/users/me/avatar`,
                        {
                          method: "POST",
                          body: fd,
                          headers: access ? ({ Authorization: `Bearer ${access}` } satisfies HeadersInit) : undefined,
                        },
                      );
                      const env = (await res.json()) as { data: unknown; error: { message: string } | null };
                      if (!res.ok || env.error) throw new ApiError(env.error?.message ?? "upload_failed", res.status);
                      await refresh();
                    } catch (err) {
                      setAvatarError(err instanceof ApiError ? err.message : "Upload failed");
                    } finally {
                      setAvatarUploading(false);
                      e.target.value = "";
                    }
                  }}
                />
                {avatarError ? <p className="text-sm text-destructive">{avatarError}</p> : null}
                <p className="text-xs text-muted-foreground">Images only. Max 5MB.</p>
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Become a local guide</CardTitle>
          <CardDescription>Create a guide profile so travelers can find you and contact you.</CardDescription>
        </CardHeader>
        <CardContent className="flex flex-wrap items-center justify-between gap-3">
          <div className="text-sm text-muted-foreground">{statusLabel ? `Status: ${statusLabel}` : null}</div>
          {cta}
        </CardContent>
      </Card>
    </div>
  );
}

