import { notFound } from "next/navigation";
import { BusinessDetailView } from "./business-detail-view";
import { serverApiGet } from "@/lib/server-api";
import { ErrorState } from "@/components/empty-state";
import type { BusinessDetail } from "@/lib/types";

interface PageProps {
  params: Promise<{ id: string }>;
}

export default async function CatalogDetailPage({ params }: PageProps) {
  const { id } = await params;
  const result = await serverApiGet<BusinessDetail>(`/catalog/${id}`);
  if (!result.ok) {
    if (result.status === 404) notFound();
    return (
      <ErrorState
        title="Service unavailable"
        description="We couldn’t load this business. The backend might be down or misconfigured."
      />
    );
  }
  return <BusinessDetailView initial={result.data} />;
}
