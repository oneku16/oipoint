"use client";

import * as React from "react";
import { ApiError, tokenStore } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

export type MediaEntityType =
  | "user_avatar"
  | "guide_profile"
  | "catalog_item"
  | "forum_thread"
  | "forum_answer"
  | "review";

export type UploadedMedia = {
  id: string;
  owner_user_id?: string;
  media_type: "image" | "video";
  secure_url: string;
  thumbnail_url: string | null;
  public_id: string;
  entity_type: MediaEntityType;
  entity_id: string | null;
};

type Props = {
  entityType: MediaEntityType;
  entityId?: string;
  allowedTypes: ("image" | "video")[];
  maxFiles?: number;
  title?: string;
  buttonLabel?: string;
  helperText?: string;
  onUploaded?: (m: UploadedMedia) => void;
};

export function MediaUploader({
  entityType,
  entityId,
  allowedTypes,
  maxFiles = 1,
  title = "Upload media",
  buttonLabel = "Choose file",
  helperText,
  onUploaded,
}: Props) {
  const [error, setError] = React.useState<string | null>(null);
  const [uploading, setUploading] = React.useState(false);
  const [previewUrl, setPreviewUrl] = React.useState<string | null>(null);
  const [previewKind, setPreviewKind] = React.useState<"image" | "video" | null>(null);
  const inputRef = React.useRef<HTMLInputElement | null>(null);

  const onPick = async (file: File) => {
    setError(null);
    if (!file) return;
    const isVideo = file.type.startsWith("video/");
    const kind: "image" | "video" = isVideo ? "video" : "image";
    if (!allowedTypes.includes(kind)) {
      setError("This file type is not allowed here.");
      return;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    setPreviewKind(kind);

    setUploading(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("entity_type", entityType);
      if (entityId) fd.append("entity_id", entityId);
      const access = tokenStore.getAccess();
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/v1/media/upload`, {
        method: "POST",
        body: fd,
        headers: access ? ({ Authorization: `Bearer ${access}` } satisfies HeadersInit) : undefined,
      });
      const env = (await res.json()) as { data: UploadedMedia | null; error: { message: string } | null };
      if (!res.ok || env.error || !env.data) {
        throw new ApiError(env.error?.message ?? "upload_failed", res.status);
      }
      onUploaded?.(env.data);
    } catch (e) {
      setError(e instanceof ApiError ? e.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  React.useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  return (
    <Card className="p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="text-sm font-medium">{title}</div>
        <div className="flex gap-2">
          <input
            ref={inputRef}
            type="file"
            className="hidden"
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) void onPick(f);
            }}
            accept={[
              allowedTypes.includes("image") ? "image/jpeg,image/png,image/webp" : "",
              allowedTypes.includes("video") ? "video/mp4,video/webm,video/quicktime" : "",
            ]
              .filter(Boolean)
              .join(",")}
          />
          <Button type="button" size="sm" variant="outline" onClick={() => inputRef.current?.click()} disabled={uploading}>
            {uploading ? "Uploading…" : buttonLabel}
          </Button>
        </div>
      </div>

      {previewUrl && previewKind === "image" ? (
        <img src={previewUrl} alt="Preview" className="mt-3 max-h-52 w-auto rounded-md border object-cover" />
      ) : null}
      {previewUrl && previewKind === "video" ? (
        <video src={previewUrl} className="mt-3 max-h-52 w-auto rounded-md border" controls />
      ) : null}

      {error ? <p className="mt-3 text-sm text-destructive">{error}</p> : null}
      <p className="mt-2 text-xs text-muted-foreground">
        {helperText ?? `Max files: ${maxFiles}. Images and videos supported.`}
      </p>
    </Card>
  );
}

