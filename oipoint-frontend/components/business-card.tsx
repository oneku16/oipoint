import Link from "next/link";
import { MapPin, Star } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { VerifiedBadge } from "@/components/trust-badge";
import { countryLabel, PLACE_TYPES, SERVICE_TYPES } from "@/lib/constants";
import { formatRelative } from "@/lib/utils";
import type { Business } from "@/lib/types";

const TYPE_LABEL = Object.fromEntries(
  [...PLACE_TYPES, ...SERVICE_TYPES].map((t) => [t.value, t.label]),
);

export function BusinessCard({
  business,
  showCreatedAt = false,
}: {
  business: Business;
  showCreatedAt?: boolean;
}) {
  return (
    <Link href={`/catalog/${business.id}`} className="block">
      <Card className="h-full transition-colors hover:border-primary/40">
        <CardContent className="space-y-2 p-4">
          <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
            <Badge variant="secondary">
              {business.catalog_kind === "place" ? "Place" : "Service"}
            </Badge>
            <Badge variant="outline">{TYPE_LABEL[business.type] ?? business.type}</Badge>
            {business.verified ? <VerifiedBadge /> : null}
            {showCreatedAt ? (
              <span className="ml-auto tabular-nums">Created {formatRelative(business.created_at)}</span>
            ) : null}
          </div>
          <h3 className="text-base font-semibold leading-snug">{business.name}</h3>
          <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
            <span className="inline-flex items-center gap-1">
              <MapPin className="h-3 w-3" />
              {countryLabel(business.country)}
              {business.city ? ` · ${business.city}` : ""}
            </span>
            <span>·</span>
            <span className="inline-flex items-center gap-1">
              <Star className="h-3 w-3 fill-amber-400 text-amber-400" />
              {business.rating_count > 0 ? business.rating_avg.toFixed(1) : "—"} (
              {business.rating_count})
            </span>
          </div>
          <p className="line-clamp-2 text-sm text-muted-foreground">{business.description}</p>
        </CardContent>
      </Card>
    </Link>
  );
}
