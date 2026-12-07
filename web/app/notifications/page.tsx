"use client";

import Link from "next/link";

import { AppShell } from "@/components/app/app-shell";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { NotificationItem, Paginated } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

export default function NotificationsPage() {
  const notifications = useApi<Paginated<NotificationItem>>("/notifications/");

  const markRead = async (id: number) => {
    await api.patch(`/notifications/${id}/read/`, {});
    notifications.reload();
  };

  const markAll = async () => {
    await api.patch("/notifications/read_all/", {});
    notifications.reload();
  };

  return (
    <AppShell>
      <div className="mb-4 flex items-center justify-between">
        <div><h1 className="text-2xl font-bold">Notifications</h1><p className="text-sm text-muted-foreground">Complaint updates, announcements and reminders. Email and realtime delivery are optional extras.</p></div>
        <Button variant="outline" size="sm" onClick={markAll}>Mark all read</Button>
      </div>
      {notifications.loading ? <LoadingSkeleton rows={3} /> : null}
      {notifications.error ? <ErrorState title="Notifications unavailable" message={<>{notifications.error} <Link className="underline" href="/login">Sign in</Link></>} retry={notifications.reload} /> : null}
      <div className="space-y-2">
        {notifications.data?.results.map((item) => (
          <Card key={item.id}>
            <CardContent className="flex items-start justify-between gap-3 pt-4">
              <div>
                <p className={item.read_at ? "text-muted-foreground" : "font-medium"}>{item.title}</p>
                {item.body ? <p className="text-sm text-muted-foreground">{item.body}</p> : null}
                <p className="mt-1 text-xs text-muted-foreground">{formatDateTime(item.created_at)}{item.read_at ? ` · read ${formatDateTime(item.read_at)}` : ""}</p>
              </div>
              {!item.read_at ? <Button size="sm" variant="ghost" onClick={() => markRead(item.id)}>Mark read</Button> : null}
            </CardContent>
          </Card>
        ))}
      </div>
      {notifications.data && notifications.data.results.length === 0 ? <p className="text-sm text-muted-foreground">No notifications.</p> : null}
    </AppShell>
  );
}
