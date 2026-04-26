import { describe, expect, it, vi } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { Providers } from "@/components/providers";
import { MediaUploader } from "@/components/media-uploader";
import { tokenStore } from "@/lib/api";

describe("MediaUploader", () => {
  it("renders and shows image preview on pick", async () => {
    tokenStore.setTokens("access", "refresh");
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = vi.fn(async () => {
      return new Response(JSON.stringify({ data: { id: "1", media_type: "image", secure_url: "x", thumbnail_url: null, public_id: "p", entity_type: "catalog_item", entity_id: "e" }, error: null }), {
        status: 201,
        headers: { "Content-Type": "application/json" },
      });
    });
    const createUrl = vi.fn(() => "blob:preview");
    const revokeUrl = vi.fn();
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (URL as any).createObjectURL = createUrl;
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (URL as any).revokeObjectURL = revokeUrl;

    render(
      <Providers>
        <MediaUploader entityType="catalog_item" entityId="e" allowedTypes={["image"]} />
      </Providers>,
    );

    expect(screen.getByText("Upload media")).toBeInTheDocument();

    const input = document.querySelector('input[type="file"]') as HTMLInputElement;
    const file = new File(["abc"], "x.png", { type: "image/png" });
    fireEvent.change(input, { target: { files: [file] } });

    expect(await screen.findByAltText("Preview")).toBeInTheDocument();
  });

  it("shows video preview on pick", async () => {
    tokenStore.setTokens("access", "refresh");
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (globalThis as any).fetch = vi.fn(async () => {
      return new Response(JSON.stringify({ data: { id: "1", media_type: "video", secure_url: "x", thumbnail_url: null, public_id: "p", entity_type: "catalog_item", entity_id: "e" }, error: null }), {
        status: 201,
        headers: { "Content-Type": "application/json" },
      });
    });
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    (URL as any).createObjectURL = () => "blob:preview";

    render(
      <Providers>
        <MediaUploader entityType="catalog_item" entityId="e" allowedTypes={["video"]} />
      </Providers>,
    );

    const input = document.querySelector('input[type="file"]') as HTMLInputElement;
    const file = new File(["abc"], "x.mp4", { type: "video/mp4" });
    fireEvent.change(input, { target: { files: [file] } });

    await waitFor(() => {
      expect(document.querySelector("video")).not.toBeNull();
    });
  });
});

