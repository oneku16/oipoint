"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowBigUp, ArrowBigDown, CheckCircle2, MapPin, MessageSquare, Trash2 } from "lucide-react";
import { toast } from "sonner";
import { useQuery, useMutation } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { AcceptedBadge } from "@/components/trust-badge";
import { useAuth } from "@/components/auth-provider";
import { api, ApiError } from "@/lib/api";
import { formatRelative, cn } from "@/lib/utils";
import { countryLabel } from "@/lib/constants";
import type { ThreadDetail, Answer } from "@/lib/types";
import { MediaUploader, type UploadedMedia } from "@/components/media-uploader";

export function ThreadDetailView({ initial }: { initial: ThreadDetail }) {
  const router = useRouter();
  const { user } = useAuth();

  const { data: detail, refetch } = useQuery<ThreadDetail>({
    queryKey: ["thread", initial.thread.id],
    queryFn: () => api.get<ThreadDetail>(`/threads/${initial.thread.id}`),
    initialData: initial,
  });

  const thread = detail.thread;
  const answers = detail.answers;
  const isAuthor = user?.id === thread.author_id;
  const isAdmin = user?.role === "admin";

  const threadMediaQ = useQuery<UploadedMedia[]>({
    queryKey: ["media", "forum_thread", thread.id],
    queryFn: () => api.get<UploadedMedia[]>("/media", { query: { entity_type: "forum_thread", entity_id: thread.id } }),
  });
  const deleteMedia = useMutation({
    mutationFn: (id: string) => api.del(`/media/${id}`, { auth: true }),
    onSuccess: () => void threadMediaQ.refetch(),
    onError: (err) => toast.error(err instanceof ApiError ? err.message : "Could not delete media"),
  });

  const [body, setBody] = React.useState("");
  const postAnswer = useMutation({
    mutationFn: () =>
      api.post<Answer>(`/threads/${thread.id}/answers`, { body }, { auth: true }),
    onSuccess: () => {
      setBody("");
      toast.success("Answer posted");
      void refetch();
    },
    onError: (err) => {
      const msg = err instanceof ApiError ? err.message : "Could not post answer";
      toast.error(msg);
    },
  });

  const voteThread = useMutation({
    mutationFn: (value: 1 | -1 | 0) =>
      api.post(`/threads/${thread.id}/vote`, { value }, { auth: true }),
    onSuccess: () => void refetch(),
    onError: () => toast.error("Vote failed"),
  });
  const voteAnswer = useMutation({
    mutationFn: ({ id, value }: { id: string; value: 1 | -1 | 0 }) =>
      api.post(`/answers/${id}/vote`, { value }, { auth: true }),
    onSuccess: () => void refetch(),
    onError: () => toast.error("Vote failed"),
  });
  const acceptAnswer = useMutation({
    mutationFn: (id: string) => api.post(`/answers/${id}/accept`, undefined, { auth: true }),
    onSuccess: () => {
      toast.success("Answer accepted");
      void refetch();
    },
    onError: (err) => {
      const msg = err instanceof ApiError ? err.message : "Could not accept";
      toast.error(msg);
    },
  });
  const adminDeleteThread = useMutation({
    mutationFn: () => api.del(`/admin/threads/${thread.id}`, { auth: true }),
    onSuccess: () => {
      toast.success("Thread removed");
      router.push("/");
    },
  });

  const requireAuth = (cb: () => void) => {
    if (!user) {
      router.push(`/login?next=/threads/${thread.id}`);
      return;
    }
    cb();
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader className="space-y-2 pb-3">
          <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
            {thread.country ? (
              <span className="inline-flex items-center gap-1">
                <MapPin className="h-3 w-3" />
                {countryLabel(thread.country)}
                {thread.city ? ` · ${thread.city}` : ""}
              </span>
            ) : null}
            <span>·</span>
            <span>asked {formatRelative(thread.created_at)}</span>
            <Link
              href={`/profile/${thread.author_id}`}
              className="text-primary hover:underline"
            >
              by author
            </Link>
            {thread.has_accepted_answer ? (
              <span className="inline-flex items-center gap-1 text-emerald-600">
                <CheckCircle2 className="h-3 w-3" /> Answered
              </span>
            ) : null}
          </div>
          <h1 className="text-2xl font-bold leading-tight">{thread.title}</h1>
          <div className="flex flex-wrap gap-1.5">
            {thread.tags.map((t) => (
              <Badge key={t.slug} variant="outline" className="font-normal">
                #{t.slug}
              </Badge>
            ))}
          </div>
        </CardHeader>
        <CardContent className="flex gap-4 pt-0">
          <div className="flex w-12 shrink-0 flex-col items-center text-muted-foreground">
            <button
              type="button"
              aria-label="Upvote thread"
              className="rounded-md p-1 hover:bg-muted"
              onClick={() => requireAuth(() => voteThread.mutate(1))}
            >
              <ArrowBigUp className="h-5 w-5" />
            </button>
            <span className="text-sm font-semibold tabular-nums">{thread.upvotes}</span>
            <button
              type="button"
              aria-label="Downvote thread"
              className="rounded-md p-1 hover:bg-muted"
              onClick={() => requireAuth(() => voteThread.mutate(-1))}
            >
              <ArrowBigDown className="h-5 w-5" />
            </button>
          </div>
          <div className="prose prose-sm max-w-none whitespace-pre-wrap text-sm text-foreground">
            {thread.body}
          </div>
        </CardContent>

        <CardContent id="media" className="pt-0">
          <div className="mt-2 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="text-sm font-semibold">Media</div>
              {!user ? (
                <Link
                  href={`/login?next=/threads/${thread.id}#media`}
                  className="text-sm text-primary hover:underline"
                >
                  Sign in to add photo/video
                </Link>
              ) : null}
            </div>

            {user && (isAuthor || isAdmin) ? (
              <MediaUploader
                entityType="forum_thread"
                entityId={thread.id}
                allowedTypes={["image", "video"]}
                maxFiles={6}
                title="Add photo/video"
                buttonLabel="Add photo/video"
                onUploaded={() => void threadMediaQ.refetch()}
              />
            ) : null}

            {threadMediaQ.isLoading ? (
              <p className="text-sm text-muted-foreground">Loading media…</p>
            ) : threadMediaQ.isError ? (
              <p className="text-sm text-destructive">Could not load media.</p>
            ) : (threadMediaQ.data?.length ?? 0) === 0 ? (
              <p className="text-sm text-muted-foreground">No media uploaded yet.</p>
            ) : (
              <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                {threadMediaQ.data?.map((m) => {
                  const canDelete =
                    !!user && (isAdmin || (m.owner_user_id ? m.owner_user_id === user.id : false));
                  return (
                    <div key={m.id} className="rounded-md border bg-muted/20 p-2">
                      {m.media_type === "image" ? (
                        // eslint-disable-next-line @next/next/no-img-element
                        <img
                          src={m.thumbnail_url ?? m.secure_url}
                          alt=""
                          className="h-40 w-full rounded object-cover"
                        />
                      ) : (
                        <video src={m.secure_url} className="h-40 w-full rounded object-cover" controls />
                      )}
                      {canDelete ? (
                        <div className="mt-2 flex justify-end">
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => deleteMedia.mutate(m.id)}
                            disabled={deleteMedia.isPending}
                          >
                            Remove
                          </Button>
                        </div>
                      ) : null}
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </CardContent>
        {isAdmin ? (
          <div className="flex justify-end gap-2 border-t bg-muted/40 px-6 py-2">
            <Button
              size="sm"
              variant="destructive"
              onClick={() => adminDeleteThread.mutate()}
              disabled={adminDeleteThread.isPending}
            >
              <Trash2 className="mr-1 h-4 w-4" /> Delete (admin)
            </Button>
          </div>
        ) : null}
      </Card>

      <section>
        <div className="mb-3 flex items-center gap-2">
          <MessageSquare className="h-4 w-4 text-muted-foreground" />
          <h2 className="text-lg font-semibold">
            {answers.length} {answers.length === 1 ? "answer" : "answers"}
          </h2>
        </div>
        <div className="space-y-3">
          {answers.length === 0 ? (
            <p className="rounded-lg border border-dashed bg-muted/30 p-6 text-center text-sm text-muted-foreground">
              No answers yet. Be the first to help.
            </p>
          ) : (
            answers.map((a) => (
              <Card
                key={a.id}
                className={cn(a.is_accepted && "border-emerald-500/40 bg-emerald-500/5")}
              >
                <CardContent className="flex gap-4 p-4">
                  <div className="flex w-12 shrink-0 flex-col items-center text-muted-foreground">
                    <button
                      type="button"
                      aria-label="Upvote answer"
                      className="rounded-md p-1 hover:bg-muted"
                      onClick={() =>
                        requireAuth(() => voteAnswer.mutate({ id: a.id, value: 1 }))
                      }
                    >
                      <ArrowBigUp className="h-5 w-5" />
                    </button>
                    <span className="text-sm font-semibold tabular-nums">{a.upvotes}</span>
                    <button
                      type="button"
                      aria-label="Downvote answer"
                      className="rounded-md p-1 hover:bg-muted"
                      onClick={() =>
                        requireAuth(() => voteAnswer.mutate({ id: a.id, value: -1 }))
                      }
                    >
                      <ArrowBigDown className="h-5 w-5" />
                    </button>
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="mb-1 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                      <Link
                        href={`/profile/${a.author_id}`}
                        className="text-primary hover:underline"
                      >
                        author
                      </Link>
                      <span>·</span>
                      <span>{formatRelative(a.created_at)}</span>
                      {a.is_accepted ? <AcceptedBadge /> : null}
                    </div>
                    <div className="whitespace-pre-wrap text-sm">{a.body}</div>
                    {isAuthor && !a.is_accepted ? (
                      <div className="mt-3">
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => acceptAnswer.mutate(a.id)}
                        >
                          <CheckCircle2 className="mr-1 h-4 w-4" /> Accept this answer
                        </Button>
                      </div>
                    ) : null}
                  </div>
                </CardContent>
              </Card>
            ))
          )}
        </div>
      </section>

      <Card>
        <CardHeader>
          <h3 className="text-base font-semibold">Your answer</h3>
        </CardHeader>
        <CardContent>
          {user ? (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                postAnswer.mutate();
              }}
              className="space-y-3"
            >
              <Textarea
                value={body}
                onChange={(e) => setBody(e.target.value)}
                required
                minLength={5}
                rows={6}
                placeholder="Share what you know. Cite sources where possible."
              />
              <Button type="submit" disabled={postAnswer.isPending || body.length < 5}>
                {postAnswer.isPending ? "Posting…" : "Post answer"}
              </Button>
            </form>
          ) : (
            <p className="text-sm text-muted-foreground">
              <Link href={`/login?next=/threads/${thread.id}`} className="text-primary hover:underline">
                Log in
              </Link>{" "}
              to post an answer.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
