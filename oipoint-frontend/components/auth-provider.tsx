"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { api, tokenStore } from "@/lib/api";
import type { AuthSuccess, User } from "@/lib/types";

interface AuthState {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, name: string) => Promise<void>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;
}

const AuthContext = React.createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = React.useState<User | null>(null);
  const [loading, setLoading] = React.useState(true);
  const router = useRouter();

  const refresh = React.useCallback(async () => {
    if (!tokenStore.getAccess()) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await api.get<User>("/auth/me", { auth: true });
      setUser(me);
      tokenStore.setUser(me);
    } catch {
      tokenStore.clear();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  React.useEffect(() => {
    const cached = tokenStore.getUser<User>();
    if (cached) setUser(cached);
    void refresh();
  }, [refresh]);

  const login = React.useCallback(
    async (email: string, password: string) => {
      const result = await api.post<AuthSuccess>("/auth/login", { email, password });
      tokenStore.setTokens(result.tokens.access_token, result.tokens.refresh_token);
      tokenStore.setUser(result.user);
      setUser(result.user);
    },
    [],
  );

  const register = React.useCallback(
    async (email: string, password: string, name: string) => {
      const result = await api.post<AuthSuccess>("/auth/register", { email, password, name });
      tokenStore.setTokens(result.tokens.access_token, result.tokens.refresh_token);
      tokenStore.setUser(result.user);
      setUser(result.user);
    },
    [],
  );

  const logout = React.useCallback(async () => {
    const refreshToken = tokenStore.getRefresh();
    try {
      if (refreshToken) {
        await api.post("/auth/logout", { refresh_token: refreshToken }, { auth: true });
      }
    } catch {
      // best-effort
    } finally {
      tokenStore.clear();
      setUser(null);
      router.push("/");
    }
  }, [router]);

  const value: AuthState = { user, loading, login, register, logout, refresh };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthState {
  const ctx = React.useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
}
