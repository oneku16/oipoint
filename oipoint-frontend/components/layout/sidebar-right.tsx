import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";

export function SidebarRight() {
  return (
    <aside className="hidden w-72 shrink-0 border-l p-4 lg:block">
      <Card>
        <CardHeader className="pb-2">
          <CardTitle className="text-base">Why OiPoint</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-muted-foreground">
          <p>
            Trustworthy travel intel for Central Asia. Real answers from locals
            and verified businesses — not affiliate spam.
          </p>
          <ul className="list-inside list-disc space-y-1">
            <li>Reddit-style Q&amp;A with accepted answers.</li>
            <li>Country guides for visas, transport, food, safety.</li>
            <li>Verified guides, hotels, cafés, rentals.</li>
          </ul>
        </CardContent>
      </Card>

      <Card className="mt-4">
        <CardHeader className="pb-2">
          <CardTitle className="text-base">Trust signals</CardTitle>
        </CardHeader>
        <CardContent className="flex flex-wrap gap-2 text-sm">
          <Badge variant="success">Verified business</Badge>
          <Badge variant="secondary">Accepted answer</Badge>
          <Badge variant="outline">Top contributor</Badge>
        </CardContent>
      </Card>

      <Card className="mt-4">
        <CardHeader className="pb-2">
          <CardTitle className="text-base">Get involved</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 text-sm">
          <Link className="block text-primary hover:underline" href="/ask">
            Ask the community
          </Link>
          <Link className="block text-primary hover:underline" href="/guide">
            Read country guides
          </Link>
          <Link className="block text-primary hover:underline" href="/catalog">
            Browse the catalog
          </Link>
        </CardContent>
      </Card>
    </aside>
  );
}
