"use client";

import * as React from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { EmptyState, ErrorState } from "@/components/empty-state";
import { BusinessCard } from "@/components/business-card";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useAuth } from "@/components/auth-provider";
import { api } from "@/lib/api";
import { COUNTRIES, PLACE_TYPES, SERVICE_TYPES } from "@/lib/constants";
import type { Business, GuideProfile } from "@/lib/types";

export default function MyBusinessesPage() {
  const router = useRouter();
  const params = useSearchParams();
  const { user, loading } = useAuth();
  const qc = useQueryClient();
  const [open, setOpen] = React.useState(false);

  const [name, setName] = React.useState("");
  const [catalogKind, setCatalogKind] = React.useState<"place" | "service">("service");
  const typeOptions = catalogKind === "place" ? PLACE_TYPES : SERVICE_TYPES;
  const [type, setType] = React.useState<string>("tour");
  const [description, setDescription] = React.useState("");
  const [country, setCountry] = React.useState<string>("kg");
  const [city, setCity] = React.useState("");
  const [address, setAddress] = React.useState("");
  const [contactPhone, setContactPhone] = React.useState("");
  const [contactWhatsapp, setContactWhatsapp] = React.useState("");
  const [website, setWebsite] = React.useState("");
  const [priceRange, setPriceRange] = React.useState("");
  const [latitude, setLatitude] = React.useState("");
  const [longitude, setLongitude] = React.useState("");

  const openCreate = React.useCallback(
    (kind: "place" | "service") => {
      setCatalogKind(kind);
      setOpen(true);
    },
    [setCatalogKind, setOpen],
  );

  React.useEffect(() => {
    if (!loading && !user) router.push("/login?next=/settings/business");
  }, [loading, user, router]);

  React.useEffect(() => {
    const kind = params?.get("kind");
    if (kind === "place" || kind === "service") {
      openCreate(kind);
    }
  }, [params, openCreate]);

  React.useEffect(() => {
    // Keep type valid when switching catalog kind.
    if (!typeOptions.some((t) => t.value === type)) {
      setType(typeOptions[0]?.value ?? "other");
    }
  }, [catalogKind]); // eslint-disable-line react-hooks/exhaustive-deps

  const q = useQuery<Business[]>({
    queryKey: ["catalog", "mine"],
    queryFn: () => api.get<Business[]>("/catalog/mine", { auth: true }),
    enabled: !!user,
  });

  const guideQ = useQuery<GuideProfile>({
    queryKey: ["guides", "me"],
    queryFn: () => api.get<GuideProfile>("/guides/me", { auth: true }),
    enabled: !!user,
    retry: false,
  });

  const createListing = useMutation({
    mutationFn: () =>
      api.post<Business>(
        "/catalog",
        {
          name,
          catalog_kind: catalogKind,
          type,
          description,
          country,
          city,
          address: address || undefined,
          contact_phone: contactPhone || undefined,
          contact_whatsapp: contactWhatsapp || undefined,
          website: website || undefined,
          price_range: priceRange || undefined,
          latitude: latitude ? Number(latitude) : undefined,
          longitude: longitude ? Number(longitude) : undefined,
        },
        { auth: true },
      ),
    onSuccess: async (created) => {
      toast.success("Listing created");
      setOpen(false);
      setName("");
      setDescription("");
      setCity("");
      setAddress("");
      setContactPhone("");
      setContactWhatsapp("");
      setWebsite("");
      setPriceRange("");
      setLatitude("");
      setLongitude("");
      await qc.invalidateQueries({ queryKey: ["catalog", "mine"] });
      router.push(`/catalog/${created.id}#media`);
    },
    onError: (err) => {
      toast.error(err instanceof Error ? err.message : "Could not create listing");
    },
  });

  if (loading || !user) return null;

  if (q.isLoading) {
    return <p className="text-sm text-muted-foreground">Loading…</p>;
  }
  if (q.isError) {
    return <ErrorState title="Couldn’t load your businesses" />;
  }

  const rows = q.data ?? [];
  const canSubmit =
    name.trim().length >= 2 &&
    description.trim().length >= 20 &&
    city.trim().length >= 1 &&
    !!catalogKind &&
    !!type &&
    !!country;
  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">My businesses</h1>
          <p className="text-sm text-muted-foreground">
            Manage services you own and places you suggested.
          </p>
          <p className="mt-1 text-sm text-muted-foreground">
            {guideQ.data ? (
              <Link className="text-primary hover:underline" href="/settings/guide">
                Manage guide profile
              </Link>
            ) : (
              <Link className="text-primary hover:underline" href="/settings/guide">
                Offer tours? Create a guide profile
              </Link>
            )}
          </p>
        </div>
        <div className="flex gap-2">
          <Button size="sm" variant="outline" onClick={() => openCreate("place")}>
            Add place
          </Button>
          <Button size="sm" onClick={() => openCreate("service")}>
            Add service
          </Button>
          <Button asChild size="sm" variant="outline">
            <Link href="/catalog">Browse catalog</Link>
          </Button>
        </div>
      </header>

      {open ? (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Create a listing</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="name">Name</Label>
                <Input id="name" value={name} onChange={(e) => setName(e.target.value)} required />
              </div>
              <div className="space-y-1.5">
                <Label>Catalog kind</Label>
                <Select value={catalogKind} onValueChange={(v) => setCatalogKind(v as "place" | "service")}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="place">Place</SelectItem>
                    <SelectItem value="service">Service</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-1.5">
                <Label>Type</Label>
                <Select value={type} onValueChange={setType}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    {typeOptions.map((t) => (
                      <SelectItem key={t.value} value={t.value}>
                        {t.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div className="space-y-1.5">
                <Label>Country</Label>
                <Select value={country} onValueChange={setCountry}>
                  <SelectTrigger>
                    <SelectValue />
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
                <Label htmlFor="city">City</Label>
                <Input id="city" value={city} onChange={(e) => setCity(e.target.value)} required />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="address">Address (optional)</Label>
                <Input id="address" value={address} onChange={(e) => setAddress(e.target.value)} />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="description">Description</Label>
              <Textarea
                id="description"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                minLength={20}
                rows={5}
                required
                placeholder="What should a traveler know? What's included? Any tips?"
              />
            </div>

            <div className="grid gap-4 md:grid-cols-2">
              <div className="space-y-1.5">
                <Label htmlFor="contactPhone">Contact phone (optional)</Label>
                <Input
                  id="contactPhone"
                  value={contactPhone}
                  onChange={(e) => setContactPhone(e.target.value)}
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="contactWhatsapp">WhatsApp (optional)</Label>
                <Input
                  id="contactWhatsapp"
                  value={contactWhatsapp}
                  onChange={(e) => setContactWhatsapp(e.target.value)}
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="website">Website (optional)</Label>
                <Input id="website" value={website} onChange={(e) => setWebsite(e.target.value)} />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="priceRange">Price range (optional)</Label>
                <Input
                  id="priceRange"
                  value={priceRange}
                  onChange={(e) => setPriceRange(e.target.value)}
                  placeholder="e.g. $20–$40 per person"
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="latitude">Latitude (optional)</Label>
                <Input
                  id="latitude"
                  inputMode="decimal"
                  value={latitude}
                  onChange={(e) => setLatitude(e.target.value)}
                  placeholder="42.8746"
                />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="longitude">Longitude (optional)</Label>
                <Input
                  id="longitude"
                  inputMode="decimal"
                  value={longitude}
                  onChange={(e) => setLongitude(e.target.value)}
                  placeholder="74.5698"
                />
              </div>
            </div>

            <div className="flex justify-end gap-2">
              <Button type="button" variant="outline" onClick={() => setOpen(false)}>
                Cancel
              </Button>
              <Button
                type="button"
                disabled={!canSubmit || createListing.isPending}
                onClick={() => createListing.mutate()}
              >
                {createListing.isPending ? "Creating…" : "Create listing"}
              </Button>
            </div>
          </CardContent>
        </Card>
      ) : null}

      {rows.length === 0 ? (
        <EmptyState
          title="You don’t have any listings yet."
          description="Create your first listing and it will appear here."
          action={
            <div className="flex flex-wrap justify-center gap-2">
              <Button size="sm" variant="outline" onClick={() => openCreate("place")}>
                Add place
              </Button>
              <Button size="sm" onClick={() => openCreate("service")}>
                Add service
              </Button>
            </div>
          }
        />
      ) : (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {rows.map((b) => (
            <div key={b.id} className="space-y-2">
              <BusinessCard business={b} showCreatedAt />
              <div className="flex flex-wrap gap-2">
                <Button asChild size="sm" variant="outline">
                  <Link href={`/catalog/${b.id}`}>View</Link>
                </Button>
                <Button asChild size="sm" variant="outline">
                  <Link href={`/catalog/${b.id}#media`}>Manage media</Link>
                </Button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
