"use client";

import { Bell } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";

import { Button } from "@/components/ui/button";
import { api } from "@/lib/api";
import type { NotificationItem, Paginated } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

export function NotificationPanel() {
  const [open, setOpen] = useState(false);
  const [items, setItems] = useState<NotificationItem[]>([]);
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    if (!open) return;
    api.get<Paginated<NotificationItem>>("/notifications/?page_size=5").then((payload) => {
      setItems(payload.results);
      setMessage(null);
    }).catch(() => setMessage("Sign in to see notifications."));
  }, [open]);

  const unread = items.filter((item) => !item.read_at).length;

  const markAll = async () => {
    await api.patch("/notifications/read_all/", {});
    setItems((current) => current.map((item) => ({ ...item, read_at: item.read_at ?? new Date().toISOString() })));
  };

  return (
    <div className="relative">
      <Button variant="ghost" size="icon" aria-label="Notifications" aria-expanded={open} onClick={() => setOpen((value) => !value)}>
        <span className="relative"><Bell className="h-5 w-5" />{unread > 0 ? <span className="absolute -right-1 -top-1 h-2 w-2 rounded-full bg-destructive" /> : null}</span>
      </Button>
      {open ? (
        <div className="absolute right-0 z-50 mt-2 w-80 rounded-lg border bg-card p-3 shadow-lg">
          <div className="flex items-center justify-between">
            <p className="text-sm font-semibold">Notifications</p>
            <button type="button" className="text-xs text-primary" onClick={markAll}>Mark all read</button>
          </div>
          {message ? <p className="mt-2 text-sm text-muted-foreground">{message}</p> : null}
          {!message && items.length === 0 ? <p className="mt-2 text-sm text-muted-foreground">No notifications yet.</p> : null}
          <ul className="mt-2 space-y-2">
            {items.map((item) => (
              <li key={item.id} className="rounded border p-2 text-sm">
                <p className={item.read_at ? "text-muted-foreground" : "font-medium"}>{item.title}</p>
                <p className="text-xs text-muted-foreground">{formatDateTime(item.created_at)}</p>
              </li>
            ))}
          </ul>
          <Link href="/notifications" className="mt-2 block text-xs text-primary" onClick={() => setOpen(false)}>View all notifications</Link>
        </div>
      ) : null}
    </div>
  );
}
