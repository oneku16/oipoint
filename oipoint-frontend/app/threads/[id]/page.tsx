import { notFound } from "next/navigation";
import { ThreadDetailView } from "./thread-detail-view";
import { serverApiGet } from "@/lib/server-api";
import { ErrorState } from "@/components/empty-state";
import type { ThreadDetail } from "@/lib/types";

interface PageProps {
  params: Promise<{ id: string }>;
}

export default async function ThreadPage({ params }: PageProps) {
  const { id } = await params;
  const result = await serverApiGet<ThreadDetail>(`/threads/${id}`);
  if (!result.ok) {
    if (result.status === 404) notFound();
    return (
      <ErrorState
        title="Service unavailable"
        description="We couldn’t load this thread. The backend might be down or misconfigured."
      />
    );
  }
  return <ThreadDetailView initial={result.data} />;
}
