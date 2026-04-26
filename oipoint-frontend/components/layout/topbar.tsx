"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Search, LogOut, User as UserIcon, Shield } from "lucide-react";
import * as React from "react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/components/auth-provider";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";

export function TopBar() {
  const router = useRouter();
  const params = useSearchParams();
  const initialQ = params?.get("q") ?? "";
  const [q, setQ] = React.useState(initialQ);
  const { user, logout } = useAuth();

  const onSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const v = q.trim();
    if (!v) return;
    router.push(`/search?q=${encodeURIComponent(v)}`);
  };

  return (
    <header className="sticky top-0 z-30 border-b bg-background/90 backdrop-blur supports-[backdrop-filter]:bg-background/70">
      <div className="mx-auto flex h-14 max-w-7xl items-center gap-4 px-4">
        <Link href="/" className="flex items-center gap-2 font-semibold tracking-tight">
          <span className="inline-flex h-7 w-7 items-center justify-center rounded-md bg-primary text-primary-foreground">
            Oi
          </span>
          <span>OiPoint</span>
          <span className="hidden text-xs font-normal text-muted-foreground md:inline">
            · Central Asia travel intel
          </span>
        </Link>

        <form onSubmit={onSubmit} className="ml-2 flex flex-1 max-w-xl items-center gap-2">
          <div className="relative w-full">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder="Search threads, guides, places…"
              className="pl-9"
            />
          </div>
        </form>

        <nav className="flex items-center gap-2">
          {user?.role === "admin" || user?.role === "moderator" ? (
            <Button asChild variant="ghost" size="sm">
              <Link href="/admin">
                <Shield className="mr-1 h-4 w-4" /> Admin
              </Link>
            </Button>
          ) : null}
          {user ? (
            <div className="flex items-center gap-2">
              <Link href={`/profile/${user.id}`} className="flex items-center gap-2">
                <Avatar className="h-8 w-8">
                  {user.avatar_url ? <AvatarImage src={user.avatar_url} alt={user.name} /> : null}
                  <AvatarFallback>{user.name.slice(0, 1).toUpperCase()}</AvatarFallback>
                </Avatar>
                <span className="hidden text-sm font-medium md:inline">{user.name}</span>
              </Link>
              <Button variant="ghost" size="icon" onClick={() => void logout()} aria-label="Log out">
                <LogOut className="h-4 w-4" />
              </Button>
            </div>
          ) : (
            <>
              <Button asChild variant="ghost" size="sm">
                <Link href="/login">
                  <UserIcon className="mr-1 h-4 w-4" /> Log in
                </Link>
              </Button>
              <Button asChild size="sm">
                <Link href="/register">Sign up</Link>
              </Button>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
