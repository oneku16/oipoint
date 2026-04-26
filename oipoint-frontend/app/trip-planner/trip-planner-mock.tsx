"use client";

import * as React from "react";
import { toast } from "sonner";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";

export default function TripPlannerMock() {
  const [destination, setDestination] = React.useState("");
  const [days, setDays] = React.useState("");
  const [budget, setBudget] = React.useState("");
  const [interests, setInterests] = React.useState("");
  const [travelStyle, setTravelStyle] = React.useState("");
  const [unavailable, setUnavailable] = React.useState<string | null>(null);

  const onGenerate = (e: React.FormEvent) => {
    e.preventDefault();
    const msg =
      "AI trip planning is not available yet. We are currently collecting and verifying travel data to make future plans reliable.";
    setUnavailable(msg);
    toast.message(msg);
  };

  return (
    <Card className="p-4">
      <form onSubmit={onGenerate} className="space-y-4">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div className="space-y-1.5">
            <Label htmlFor="destination">Destination</Label>
            <Input
              id="destination"
              value={destination}
              onChange={(e) => setDestination(e.target.value)}
              placeholder="e.g. Kyrgyzstan, Issyk-Kul"
            />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="days">Number of days</Label>
            <Input
              id="days"
              inputMode="numeric"
              value={days}
              onChange={(e) => setDays(e.target.value)}
              placeholder="e.g. 7"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div className="space-y-1.5">
            <Label htmlFor="budget">Budget</Label>
            <Input
              id="budget"
              value={budget}
              onChange={(e) => setBudget(e.target.value)}
              placeholder="e.g. $600"
            />
          </div>
          <div className="space-y-1.5">
            <Label htmlFor="travelStyle">Travel style</Label>
            <Input
              id="travelStyle"
              value={travelStyle}
              onChange={(e) => setTravelStyle(e.target.value)}
              placeholder="e.g. comfort, backpacking, family"
            />
          </div>
        </div>

        <div className="space-y-1.5">
          <Label htmlFor="interests">Interests</Label>
          <Textarea
            id="interests"
            value={interests}
            onChange={(e) => setInterests(e.target.value)}
            rows={3}
            placeholder="e.g. lakes, hiking, local food, culture"
          />
        </div>

        <Button type="submit">Generate plan</Button>
        {unavailable ? <p className="text-sm text-muted-foreground">{unavailable}</p> : null}
      </form>
    </Card>
  );
}

