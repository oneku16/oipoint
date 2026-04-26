import Link from "next/link";
import { ArrowBigUp, MessageSquare, MapPin, CheckCircle2 } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { formatRelative } from "@/lib/utils";
import { countryLabel } from "@/lib/constants";
import type { Thread } from "@/lib/types";

export function ThreadCard({ thread }: { thread: Thread }) {
  return (
    <Card className="transition-colors hover:border-primary/40">
      <CardContent className="flex gap-4 p-4">
        <div className="flex w-12 shrink-0 flex-col items-center justify-start text-center text-muted-foreground">
          <ArrowBigUp className="h-5 w-5" />
          <span className="text-sm font-semibold tabular-nums">{thread.upvotes}</span>
          <span className="text-[10px] uppercase tracking-wider">votes</span>
        </div>
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
            {thread.country ? (
              <span className="inline-flex items-center gap-1">
                <MapPin className="h-3 w-3" />
                {countryLabel(thread.country)}
                {thread.city ? ` · ${thread.city}` : ""}
              </span>
            ) : null}
            <span>·</span>
            <span>{formatRelative(thread.created_at)}</span>
            {thread.has_accepted_answer ? (
              <span className="inline-flex items-center gap-1 text-emerald-600">
                <CheckCircle2 className="h-3 w-3" /> Answered
              </span>
            ) : null}
          </div>
          <Link href={`/threads/${thread.id}`} className="mt-1 block">
            <h3 className="line-clamp-2 text-base font-semibold leading-snug hover:text-primary">
              {thread.title}
            </h3>
          </Link>
          <p className="mt-1 line-clamp-2 text-sm text-muted-foreground">{thread.body}</p>
          <div className="mt-2 flex flex-wrap gap-1.5">
            {thread.tags.map((t) => (
              <Badge key={t.slug} variant="outline" className="font-normal">
                #{t.slug}
              </Badge>
            ))}
          </div>
        </div>
        <div className="hidden shrink-0 flex-col items-center justify-start text-center text-muted-foreground sm:flex">
          <MessageSquare className="h-5 w-5" />
          <span className="text-sm font-semibold tabular-nums">{thread.answer_count}</span>
          <span className="text-[10px] uppercase tracking-wider">answers</span>
        </div>
      </CardContent>
    </Card>
  );
}
