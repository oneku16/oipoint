import Link from "next/link";
import { Compass, Sparkles, MapPinned, MessageCircleQuestion, Users } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import TripPlannerMock from "./trip-planner-mock";

export default function TripPlannerPage() {
  return (
    <div className="space-y-6">
      <header className="space-y-2">
        <div className="flex flex-wrap items-center gap-2">
          <h1 className="text-2xl font-bold tracking-tight">AI Trip Planner</h1>
          <Badge variant="success" className="gap-1">
            <Sparkles className="h-3.5 w-3.5" />
            Coming soon
          </Badge>
        </div>
        <p className="text-sm text-muted-foreground">Plan trips using trusted local knowledge.</p>
      </header>

      <Card className="overflow-hidden border-primary/15 bg-gradient-to-b from-primary/5 to-background">
        <CardHeader className="space-y-2">
          <CardTitle className="flex items-center gap-2 text-base">
            <Compass className="h-4 w-4 text-primary" />
            Coming soon
          </CardTitle>
          <p className="text-sm text-muted-foreground">
            We are collecting verified travel data from guides, travelers, places, services, and forum discussions.
            Once we have enough trusted data, OiPoint will generate trip plans based on real community knowledge — not
            hallucinated answers.
          </p>
        </CardHeader>
        <CardContent className="space-y-4">
          <TripPlannerMock />

          <div className="flex flex-wrap gap-2">
            <Button asChild variant="outline" size="sm">
              <Link href="/catalog">
                <MapPinned className="mr-1 h-4 w-4" />
                Explore catalog
              </Link>
            </Button>
            <Button asChild variant="outline" size="sm">
              <Link href="/ask">
                <MessageCircleQuestion className="mr-1 h-4 w-4" />
                Ask community
              </Link>
            </Button>
            <Button asChild variant="outline" size="sm">
              <Link href="/guides">
                <Users className="mr-1 h-4 w-4" />
                Browse local guides
              </Link>
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

