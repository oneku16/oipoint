"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { useAuth } from "@/components/auth-provider";
import { api, ApiError } from "@/lib/api";
import { COUNTRIES } from "@/lib/constants";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import type { GuideProfile } from "@/lib/types";

export default function GuideSettingsPage() {
  const router = useRouter();
  const { user, loading } = useAuth();
  const qc = useQueryClient();

  const guideQ = useQuery<GuideProfile | null>({
    queryKey: ["guides", "me"],
    queryFn: async () => {
      try {
        return await api.get<GuideProfile>("/guides/me", { auth: true });
      } catch (e) {
        if (e instanceof ApiError && e.status === 404) return null;
        throw e;
      }
    },
    enabled: !!user,
    retry: false,
  });

  const [displayName, setDisplayName] = React.useState("");
  const [countryBase, setCountryBase] = React.useState<string>("");
  const [regions, setRegions] = React.useState("");
  const [cities, setCities] = React.useState("");
  const [languages, setLanguages] = React.useState("");
  const [yearsOfExperience, setYearsOfExperience] = React.useState("");
  const [experienceItems, setExperienceItems] = React.useState("");
  const [certificates, setCertificates] = React.useState("");
  const [bio, setBio] = React.useState("");
  const [contactWhatsapp, setContactWhatsapp] = React.useState("");
  const [contactPhone, setContactPhone] = React.useState("");
  const [contactLinks, setContactLinks] = React.useState("");

  React.useEffect(() => {
    const p = guideQ.data;
    if (!p) return;
    setDisplayName(p.display_name ?? "");
    setCountryBase(p.country_base ?? "");
    setRegions(p.regions ?? "");
    setCities(p.cities ?? "");
    setLanguages(p.languages ?? "");
    setYearsOfExperience(p.years_of_experience === null ? "" : String(p.years_of_experience));
    setExperienceItems(p.experience_items ?? "");
    setCertificates(p.certificates ?? "");
    setBio(p.bio ?? "");
    setContactWhatsapp(p.contact_whatsapp ?? "");
    setContactPhone(p.contact_phone ?? "");
    setContactLinks(p.contact_links ?? "");
  }, [guideQ.data]);

  const saveMutation = useMutation({
    mutationFn: async () => {
      if (!user) throw new Error("not_authenticated");
      const body = {
        display_name: displayName,
        country_base: countryBase,
        regions,
        cities,
        languages,
        years_of_experience: yearsOfExperience ? Number(yearsOfExperience) : null,
        experience_items: experienceItems,
        certificates,
        bio,
        contact_whatsapp: contactWhatsapp,
        contact_phone: contactPhone,
        contact_links: contactLinks,
      };
      return guideQ.data
        ? api.patch<GuideProfile>("/guides/me", body, { auth: true })
        : api.post<GuideProfile>("/guides/me", body, { auth: true });
    },
    onSuccess: async (profile) => {
      toast.success(guideQ.data ? "Guide profile saved" : "Guide profile created");
      await qc.invalidateQueries({ queryKey: ["guides", "me"] });
      router.push(`/guides/${profile.user_id}`);
    },
    onError: (err) => {
      toast.error(err instanceof ApiError ? err.message : "Could not save profile");
    },
  });

  if (loading) return null;

  if (!user) {
    return (
      <div className="mx-auto max-w-2xl">
        <Card>
          <CardHeader>
            <CardTitle>Become a local guide</CardTitle>
            <CardDescription>Create a guide profile so travelers can find you and contact you.</CardDescription>
          </CardHeader>
          <CardContent>
            <Button asChild>
              <Link href="/login?next=/settings/guide">Sign in to become a guide</Link>
            </Button>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-2xl">
      <Card>
        <CardHeader>
          <CardTitle>{guideQ.data ? "Guide profile" : "Become a local guide"}</CardTitle>
          <CardDescription>
            Create a guide profile so travelers can find you and contact you.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {guideQ.isLoading ? (
            <p className="text-sm text-muted-foreground">Loading…</p>
          ) : guideQ.isError ? (
            <p className="text-sm text-destructive">Could not load your guide profile.</p>
          ) : (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                saveMutation.mutate();
              }}
              className="space-y-4"
            >
              {guideQ.data ? (
                <p className="text-sm text-muted-foreground">
                  Status:{" "}
                  {guideQ.data.verification_status === "verified"
                    ? "Verified guide"
                    : "Unverified guide"}
                </p>
              ) : null}

              <div className="space-y-1.5">
                <Label htmlFor="displayName">Display name</Label>
                <Input
                  id="displayName"
                  value={displayName}
                  onChange={(e) => setDisplayName(e.target.value)}
                  required
                />
              </div>

            <div className="space-y-1.5">
              <Label>Country base</Label>
              <Select value={countryBase} onValueChange={setCountryBase}>
                <SelectTrigger>
                  <SelectValue placeholder="Pick your base country" />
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
              <Label htmlFor="regions">Regions (comma-separated)</Label>
              <Input
                id="regions"
                value={regions}
                onChange={(e) => setRegions(e.target.value)}
                placeholder="e.g. Issyk-Kul, Naryn, Karakol"
              />
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="cities">Cities (comma-separated)</Label>
              <Input
                id="cities"
                value={cities}
                onChange={(e) => setCities(e.target.value)}
                placeholder="e.g. Bishkek, Cholpon-Ata, Karakol"
              />
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="languages">Languages (comma-separated)</Label>
              <Input
                id="languages"
                value={languages}
                onChange={(e) => setLanguages(e.target.value)}
                placeholder="e.g. ru, en"
              />
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="yoe">Years of experience (optional)</Label>
              <Input
                id="yoe"
                inputMode="numeric"
                value={yearsOfExperience}
                onChange={(e) => setYearsOfExperience(e.target.value)}
                placeholder="e.g. 5"
              />
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="bio">Bio</Label>
              <Textarea
                id="bio"
                value={bio}
                onChange={(e) => setBio(e.target.value)}
                minLength={20}
                required
                rows={7}
                placeholder="What do you specialize in? Issyk-Kul day trips, trekking, transport logistics, etc."
              />
              <p className="text-xs text-muted-foreground">Minimum 20 characters.</p>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="experienceItems">Experience (optional)</Label>
              <Textarea
                id="experienceItems"
                value={experienceItems}
                onChange={(e) => setExperienceItems(e.target.value)}
                rows={4}
                placeholder="Trips, routes, specialties, certifications, etc."
              />
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="certificates">Certificates (optional)</Label>
              <Textarea
                id="certificates"
                value={certificates}
                onChange={(e) => setCertificates(e.target.value)}
                rows={3}
                placeholder="List any relevant certificates (one per line or comma-separated)."
              />
            </div>

            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="whatsapp">WhatsApp (optional)</Label>
                <Input
                  id="whatsapp"
                  value={contactWhatsapp}
                  onChange={(e) => setContactWhatsapp(e.target.value)}
                  placeholder="+996..."
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="phone">Phone (optional)</Label>
                <Input
                  id="phone"
                  value={contactPhone}
                  onChange={(e) => setContactPhone(e.target.value)}
                  placeholder="+996..."
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="contactLinks">Contact links (optional)</Label>
              <Textarea
                id="contactLinks"
                value={contactLinks}
                onChange={(e) => setContactLinks(e.target.value)}
                rows={3}
                placeholder="Telegram, website, email, etc."
              />
            </div>

            <Button
              type="submit"
              disabled={
                saveMutation.isPending || !displayName.trim() || !countryBase || bio.trim().length < 20
              }
            >
              {saveMutation.isPending ? "Saving…" : guideQ.data ? "Save profile" : "Create guide profile"}
            </Button>
          </form>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

