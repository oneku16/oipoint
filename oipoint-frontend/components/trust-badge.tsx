import { ShieldCheck } from "lucide-react";
import { Badge } from "@/components/ui/badge";

export function VerifiedBadge() {
  return (
    <Badge variant="success" className="gap-1">
      <ShieldCheck className="h-3 w-3" /> Verified
    </Badge>
  );
}

export function AcceptedBadge() {
  return <Badge variant="secondary">Accepted</Badge>;
}
