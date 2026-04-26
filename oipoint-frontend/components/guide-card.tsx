import Link from "next/link";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatDate } from "@/lib/utils";
import { countryLabel } from "@/lib/constants";
import type { GuideArticle } from "@/lib/types";

const CATEGORY_LABEL: Record<string, string> = {
  visa: "Visa",
  transport: "Transport",
  food: "Food",
  safety: "Safety",
  routes: "Routes",
};

export function GuideCard({ article }: { article: GuideArticle }) {
  return (
    <Link href={`/guide/${article.country}#${article.id}`} className="block">
      <Card className="transition-colors hover:border-primary/40">
        <CardContent className="space-y-2 p-4">
          <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
            <Badge variant="secondary">{CATEGORY_LABEL[article.category] ?? article.category}</Badge>
            <span>{countryLabel(article.country)}</span>
            {article.city ? <span>· {article.city}</span> : null}
            <span>·</span>
            <span>updated {formatDate(article.last_updated)}</span>
          </div>
          <h3 className="text-base font-semibold leading-snug">{article.title}</h3>
          <p className="line-clamp-3 text-sm text-muted-foreground">{article.content}</p>
        </CardContent>
      </Card>
    </Link>
  );
}
