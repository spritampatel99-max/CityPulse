"use client";

import { LogOut, UserCircle } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import type { User } from "@/lib/types";

export function UserProfile() {
  const [user, setUser] = useState<User | null>(null);
  const [open, setOpen] = useState(false);
  const router = useRouter();

  useEffect(() => {
    api.get<User>("/users/me/").then(setUser).catch(() => setUser(null));
  }, []);

  const logout = async () => {
    await api.post("/auth/logout/");
    setUser(null);
    router.push("/login");
    router.refresh();
  };

  return (
    <div className="relative">
      <Button variant="ghost" size="icon" aria-label="Account menu" aria-expanded={open} onClick={() => setOpen((value) => !value)}><UserCircle className="h-5 w-5" /></Button>
      {open ? (
        <div className="absolute right-0 z-50 mt-2 w-56 rounded-lg border bg-card p-3 text-sm shadow-lg">
          {user ? <p className="font-medium">{user.profile?.display_name || user.username}</p> : <p className="text-muted-foreground">Not signed in</p>}
          {user ? <p className="text-xs text-muted-foreground">{user.role.replaceAll("_", " ")}</p> : null}
          <div className="mt-2 space-y-1">
            <Link className="block rounded px-2 py-1 hover:bg-muted" href="/profile" onClick={() => setOpen(false)}>Profile</Link>
            {user?.role === "city_admin" || user?.role === "super_admin" ? <Link className="block rounded px-2 py-1 hover:bg-muted" href="/admin" onClick={() => setOpen(false)}>Administration</Link> : null}
            {user ? <button type="button" className="flex w-full items-center gap-2 rounded px-2 py-1 text-left hover:bg-muted" onClick={logout}><LogOut className="h-4 w-4" />Sign out</button> : <Link className="block rounded px-2 py-1 hover:bg-muted" href="/login" onClick={() => setOpen(false)}>Sign in</Link>}
          </div>
        </div>
      ) : null}
    </div>
  );
}
