"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { useAuth } from "@/components/auth-provider";
import { api, ApiError } from "@/lib/api";
import type { GuideProfile } from "@/lib/types";

export function GuidesCtaLink() {
  const { user } = useAuth();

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

  if (!user) {
    return (
      <Link className="text-primary hover:underline" href="/login?next=/settings/guide">
        Sign in to become a guide
      </Link>
    );
  }

  return (
    <Link className="text-primary hover:underline" href="/settings/guide">
      {guideQ.data ? "Manage guide profile" : "Become a local guide"}
    </Link>
  );
}

