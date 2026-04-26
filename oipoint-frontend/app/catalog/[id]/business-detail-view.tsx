"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMutation, useQuery } from "@tanstack/react-query";
import { toast } from "sonner";
import { MapPin, Star, ShieldCheck } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { VerifiedBadge } from "@/components/trust-badge";
import { useAuth } from "@/components/auth-provider";
import { api, ApiError } from "@/lib/api";
import { formatRelative } from "@/lib/utils";
import { countryLabel, PLACE_TYPES, SERVICE_TYPES } from "@/lib/constants";
import type { BusinessDetail, Review } from "@/lib/types";
import { MediaUploader, type UploadedMedia } from "@/components/media-uploader";

const TYPE_LABEL = Object.fromEntries(
  [...PLACE_TYPES, ...SERVICE_TYPES].map((t) => [t.value, t.label]),
);
const REVIEW_MIN_LEN = 10;

export function BusinessDetailView({ initial }: { initial: BusinessDetail }) {
  const router = useRouter();
  const { user } = useAuth();

  const { data: detail, refetch } = useQuery<BusinessDetail>({
    queryKey: ["business", initial.business.id],
    queryFn: () => api.get<BusinessDetail>(`/catalog/${initial.business.id}`),
    initialData: initial,
  });

  const business = detail.business;
  const reviews = detail.reviews;
  const isAdmin = user?.role === "admin";
  const isOwner = !!user && !!business.created_by && business.created_by === user.id;
  const canManageMedia = isAdmin || isOwner;
  const isPlace = business.catalog_kind === "place";
  const canUploadHere = !!user && (isPlace || canManageMedia);

  const mediaQ = useQuery<UploadedMedia[]>({
    queryKey: ["media", "catalog_item", business.id],
    queryFn: () => api.get<UploadedMedia[]>("/media", { query: { entity_type: "catalog_item", entity_id: business.id } }),
  });

  const deleteMedia = useMutation({
    mutationFn: (id: string) => api.del(`/media/${id}`, { auth: true }),
    onSuccess: () => void mediaQ.refetch(),
    onError: (err) => toast.error(err instanceof ApiError ? err.message : "Could not delete media"),
  });

  const [rating, setRating] = React.useState(5);
  const [content, setContent] = React.useState("");
  const canSubmit = content.trim().length >= REVIEW_MIN_LEN;

  const postReview = useMutation({
    mutationFn: () =>
      api.post<Review>(
        `/catalog/${business.id}/reviews`,
        { rating, content },
        { auth: true },
      ),
    onSuccess: () => {
      setContent("");
      toast.success("Review posted");
      void refetch();
    },
    onError: (err) => {
      toast.error(err instanceof ApiError ? err.message : "Could not post review");
    },
  });

  const verify = useMutation({
    mutationFn: () =>
      api.post(`/admin/businesses/${business.id}/verify`, undefined, { auth: true }),
    onSuccess: () => {
      toast.success("Business verified");
      void refetch();
    },
  });
  const unverify = useMutation({
    mutationFn: () =>
      api.post(`/admin/businesses/${business.id}/unverify`, undefined, { auth: true }),
    onSuccess: () => {
      toast.success("Verification removed");
      void refetch();
    },
  });

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader className="space-y-2">
          <div className="flex flex-wrap items-center gap-2">
            <Badge variant="secondary">
              {business.catalog_kind === "place" ? "Place" : "Service"}
            </Badge>
            <Badge variant="outline">{TYPE_LABEL[business.type] ?? business.type}</Badge>
            {business.verified ? <VerifiedBadge /> : null}
            {business.verified_at ? (
              <Badge variant="outline">Verified {formatRelative(business.verified_at)}</Badge>
            ) : null}
            {isOwner && business.catalog_kind === "service" ? (
              <Badge variant="secondary">You own this listing</Badge>
            ) : null}
            {isOwner && business.catalog_kind === "place" ? (
              <Badge variant="secondary">You suggested this place</Badge>
            ) : null}
          </div>
          <CardTitle className="text-2xl">{business.name}</CardTitle>
          <div className="flex flex-wrap items-center gap-3 text-sm text-muted-foreground">
            <span className="inline-flex items-center gap-1">
              <MapPin className="h-4 w-4" />
              {countryLabel(business.country)}
              {business.city ? ` · ${business.city}` : ""}
            </span>
            <span className="inline-flex items-center gap-1">
              <Star className="h-4 w-4 fill-amber-400 text-amber-400" />
              {business.rating_count > 0 ? business.rating_avg.toFixed(2) : "no ratings"} (
              {business.rating_count} reviews)
            </span>
          </div>
        </CardHeader>
        <CardContent>
          <p className="whitespace-pre-wrap text-sm leading-relaxed">{business.description}</p>

          {business.contact_whatsapp || business.contact_phone || business.website ? (
            <div className="mt-4 flex flex-wrap gap-2">
              {business.contact_whatsapp ? (
                <Button
                  size="sm"
                  variant="outline"
                  onClick={async () => {
                    const wa = business.contact_whatsapp ?? "";
                    try {
                      await api.post(`/catalog/${business.id}/contact-click`);
                    } catch {
                      // best-effort
                    } finally {
                      window.open(`https://wa.me/${wa.replace(/[^\d]/g, "")}`, "_blank");
                    }
                  }}
                >
                  WhatsApp
                </Button>
              ) : null}
              {business.contact_phone ? (
                <Button
                  size="sm"
                  variant="outline"
                  onClick={async () => {
                    try {
                      await api.post(`/catalog/${business.id}/contact-click`);
                    } catch {
                      // best-effort
                    } finally {
                      window.location.href = `tel:${business.contact_phone}`;
                    }
                  }}
                >
                  Call
                </Button>
              ) : null}
              {business.website ? (
                <Button
                  size="sm"
                  variant="outline"
                  onClick={async () => {
                    const url = business.website ?? undefined;
                    try {
                      await api.post(`/catalog/${business.id}/contact-click`);
                    } catch {
                      // best-effort
                    } finally {
                      if (url) window.open(url, "_blank");
                    }
                  }}
                >
                  Website
                </Button>
              ) : null}
            </div>
          ) : null}
        </CardContent>
        {isAdmin ? (
          <div className="flex justify-end gap-2 border-t bg-muted/40 px-6 py-2">
            {business.verified ? (
              <Button size="sm" variant="outline" onClick={() => unverify.mutate()}>
                Remove verification
              </Button>
            ) : (
              <Button size="sm" onClick={() => verify.mutate()}>
                <ShieldCheck className="mr-1 h-4 w-4" /> Verify
              </Button>
            )}
          </div>
        ) : null}
      </Card>

      <Card id="media">
        <CardHeader className="space-y-1">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <CardTitle className="text-base">Media</CardTitle>
            {isPlace ? (
              user ? (
                <span className="text-sm text-muted-foreground">Add photo/video below</span>
              ) : (
                <Link
                  href={`/login?next=/catalog/${business.id}#media`}
                  className="text-sm text-primary hover:underline"
                >
                  Sign in to add photo/video
                </Link>
              )
            ) : canManageMedia ? (
              <span className="text-sm text-muted-foreground">Manage media below</span>
            ) : null}
          </div>
        </CardHeader>
        <CardContent className="space-y-3">
          {canUploadHere ? (
            <MediaUploader
              entityType="catalog_item"
              entityId={business.id}
              allowedTypes={["image", "video"]}
              maxFiles={6}
              title={isPlace ? "Add photo/video" : "Manage media"}
              buttonLabel={isPlace ? "Add photo/video" : "Manage media"}
              helperText={isPlace ? "Add photos/videos for this place" : "Add photos/videos for your service"}
              onUploaded={() => void mediaQ.refetch()}
            />
          ) : null}

          {mediaQ.isLoading ? (
            <p className="text-sm text-muted-foreground">Loading media…</p>
          ) : mediaQ.isError ? (
            <p className="text-sm text-destructive">Could not load media.</p>
          ) : (mediaQ.data?.length ?? 0) === 0 ? (
            <p className="text-sm text-muted-foreground">No media uploaded yet.</p>
          ) : (
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {mediaQ.data?.map((m) => {
                const canDelete =
                  !!user && (isAdmin || isOwner || (m.owner_user_id ? m.owner_user_id === user.id : false));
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
        </CardContent>
      </Card>

      <section>
        <h2 className="mb-3 text-lg font-semibold">Reviews</h2>
        <div className="space-y-3">
          {reviews.length === 0 ? (
            <p className="rounded-lg border border-dashed bg-muted/30 p-6 text-center text-sm text-muted-foreground">
              No reviews yet.
            </p>
          ) : (
            reviews.map((r) => (
              <Card key={r.id}>
                <CardContent className="space-y-1.5 p-4">
                  <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
                    <span className="inline-flex items-center gap-1 font-medium text-amber-600">
                      <Star className="h-3 w-3 fill-amber-400 text-amber-400" /> {r.rating}/5
                    </span>
                    <Link
                      href={`/profile/${r.user_id}`}
                      className="text-primary hover:underline"
                    >
                      reviewer
                    </Link>
                    {r.is_owner_review ? <Badge variant="secondary">Owner</Badge> : null}
                    <span>·</span>
                    <span>{formatRelative(r.created_at)}</span>
                  </div>
                  <p className="text-sm">{r.content}</p>
                </CardContent>
              </Card>
            ))
          )}
        </div>
      </section>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Leave a review</CardTitle>
        </CardHeader>
        <CardContent>
          {user ? (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                postReview.mutate();
              }}
              className="space-y-3"
            >
              <div className="space-y-1.5">
                <Label htmlFor="rating">Rating</Label>
                <div className="flex gap-1">
                  {[1, 2, 3, 4, 5].map((n) => (
                    <button
                      key={n}
                      type="button"
                      onClick={() => setRating(n)}
                      aria-label={`Rate ${n}`}
                      className="p-1"
                    >
                      <Star
                        className={
                          n <= rating
                            ? "h-6 w-6 fill-amber-400 text-amber-400"
                            : "h-6 w-6 text-muted-foreground"
                        }
                      />
                    </button>
                  ))}
                </div>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="content">Your review</Label>
                <Textarea
                  id="content"
                  value={content}
                  onChange={(e) => setContent(e.target.value)}
                  required
                  minLength={REVIEW_MIN_LEN}
                  rows={5}
                  placeholder="What worked, what didn't, what should the next traveler know?"
                />
              </div>
              <Button type="submit" disabled={postReview.isPending || !canSubmit}>
                {postReview.isPending ? "Posting…" : "Post review"}
              </Button>
            </form>
          ) : (
            <p className="text-sm text-muted-foreground">
              <button
                type="button"
                onClick={() => router.push(`/login?next=/catalog/${business.id}`)}
                className="text-primary hover:underline"
              >
                Log in
              </button>{" "}
              to post a review.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
