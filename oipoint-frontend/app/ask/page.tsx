"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/components/auth-provider";
import { api, ApiError } from "@/lib/api";
import { COUNTRIES } from "@/lib/constants";
import type { Thread } from "@/lib/types";

export default function AskPage() {
  const router = useRouter();
  const { user, loading } = useAuth();
  const [title, setTitle] = React.useState("");
  const [body, setBody] = React.useState("");
  const [country, setCountry] = React.useState<string>("");
  const [city, setCity] = React.useState("");
  const [tags, setTags] = React.useState("");
  const [submitting, setSubmitting] = React.useState(false);

  React.useEffect(() => {
    if (!loading && !user) router.push("/login?next=/ask");
  }, [loading, user, router]);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const tagList = tags
        .split(",")
        .map((t) => t.trim().toLowerCase())
        .filter(Boolean);
      const thread = await api.post<Thread>(
        "/threads",
        {
          title,
          body,
          country: country || null,
          city: city || null,
          tags: tagList,
        },
        { auth: true },
      );
      toast.success("Question posted");
      router.push(`/threads/${thread.id}#media`);
    } catch (err) {
      const msg = err instanceof ApiError ? err.message : "Could not post question";
      toast.error(msg);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading || !user) return null;

  return (
    <div className="mx-auto max-w-2xl">
      <Card>
        <CardHeader>
          <CardTitle>Ask the community</CardTitle>
          <CardDescription>
            Be specific — short title, detailed body. The more context, the better the answers.
            See <Link href="/" className="text-primary hover:underline">existing threads</Link> first.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={onSubmit} className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="title">Title</Label>
              <Input
                id="title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                required
                minLength={8}
                maxLength={200}
                placeholder="e.g. How to get from Almaty to Bishkek by bus?"
              />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="body">Details</Label>
              <Textarea
                id="body"
                value={body}
                onChange={(e) => setBody(e.target.value)}
                required
                minLength={10}
                maxLength={8000}
                rows={8}
                placeholder="Share dates, budget, what you've already tried, anything specific."
              />
            </div>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              <div className="space-y-1.5">
                <Label>Country</Label>
                <Select value={country} onValueChange={setCountry}>
                  <SelectTrigger>
                    <SelectValue placeholder="Pick a country" />
                  </SelectTrigger>
                  <SelectContent>
                    {COUNTRIES.map((c) => (
                      <SelectItem key={c.code} value={c.code}>
                        {c.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="city">City (optional)</Label>
                <Input
                  id="city"
                  value={city}
                  onChange={(e) => setCity(e.target.value)}
                  placeholder="e.g. Almaty"
                />
              </div>
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="tags">Tags (comma-separated, max 6)</Label>
              <Input
                id="tags"
                value={tags}
                onChange={(e) => setTags(e.target.value)}
                placeholder="visa, transport, food"
              />
            </div>
            <Button type="submit" disabled={submitting}>
              {submitting ? "Posting…" : "Post question"}
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
