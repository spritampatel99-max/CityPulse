"use client";

import Link from "next/link";
import { useState } from "react";

import { AppShell } from "@/components/app/app-shell";
import { ErrorState } from "@/components/app/error-state";
import { FilterPanel } from "@/components/app/filter-panel";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { StatusBadge } from "@/components/app/status-badge";
import { Card, CardContent } from "@/components/ui/card";
import type { Complaint, Paginated } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

export default function DepartmentPage() {
  const [status, setStatus] = useState("assigned");
  const queue = useApi<Paginated<Complaint>>(`/complaints/?status=${status}&page_size=50`);

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">Department queue</h1>
      <p className="mb-4 text-sm text-muted-foreground">Staff view of complaints. Department staff are scoped to their assigned complaints; administrators can see the whole city.</p>
      <div className="mb-4"><FilterPanel label="Status" value={status} onChange={setStatus} options={[{ value: "assigned", label: "Assigned" }, { value: "in_progress", label: "In progress" }, { value: "resolved", label: "Resolved" }, { value: "rejected", label: "Rejected" }]} /></div>
      {queue.loading ? <LoadingSkeleton rows={3} /> : null}
      {queue.error ? <ErrorState message={queue.error} retry={queue.reload} /> : null}
      <div className="space-y-2">
        {queue.data?.results.map((complaint) => (
          <Card key={complaint.id}>
            <CardContent className="flex flex-wrap items-center justify-between gap-2 pt-4">
              <div>
                <Link href={`/complaints/${complaint.id}`} className="font-medium hover:underline">{complaint.title}</Link>
                <p className="text-xs text-muted-foreground">{complaint.tracking_number} · {complaint.category_name} · {complaint.department_name ?? "unassigned"} · {formatDateTime(complaint.created_at)}</p>
              </div>
              <StatusBadge status={complaint.status} />
            </CardContent>
          </Card>
        ))}
      </div>
      {queue.data && queue.data.results.length === 0 ? <p className="text-sm text-muted-foreground">No complaints in this state.</p> : null}
    </AppShell>
  );
}
