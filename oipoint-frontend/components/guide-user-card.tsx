import Link from "next/link";
import { MapPin, BadgeCheck } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { countryLabel } from "@/lib/constants";
import type { GuideListItem } from "@/lib/types";

export function GuideUserCard({ guide }: { guide: GuideListItem }) {
  return (
    <Link href={`/guides/${guide.user_id}`} className="block">
      <Card className="transition-colors hover:border-primary/40">
        <CardContent className="space-y-2 p-4">
          <div className="flex items-center justify-between gap-3">
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <h3 className="truncate text-base font-semibold">{guide.name}</h3>
                {guide.verified ? (
                  <Badge variant="success" className="gap-1">
                    <BadgeCheck className="h-3 w-3" /> Verified guide
                  </Badge>
                ) : guide.trusted ? (
                  <Badge variant="secondary">Trusted</Badge>
                ) : null}
              </div>
              <div className="mt-1 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                <span className="inline-flex items-center gap-1">
                  <MapPin className="h-3 w-3" />
                  {countryLabel(guide.country_base)}
                </span>
                {guide.cities ? <span>· {guide.cities}</span> : null}
                {guide.languages ? <span>· {guide.languages}</span> : null}
              </div>
            </div>
            <div className="shrink-0 text-right">
              <div className="text-sm font-semibold tabular-nums">{guide.reputation_score}</div>
              <div className="text-[10px] uppercase tracking-wide text-muted-foreground">
                reputation
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}

