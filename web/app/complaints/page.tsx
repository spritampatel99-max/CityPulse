"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useState } from "react";

import { AppShell } from "@/components/app/app-shell";
import { ErrorState } from "@/components/app/error-state";
import { FilterPanel } from "@/components/app/filter-panel";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { Pagination } from "@/components/app/pagination";
import { ReportForm } from "@/components/app/report-form";
import { StatusBadge } from "@/components/app/status-badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { Complaint, Paginated, User } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

function ComplaintsContent() {
  const searchParams = useSearchParams();
  const [status, setStatus] = useState("");
  const [page, setPage] = useState(1);
  const query = searchParams.get("q") ?? "";
  const me = useApi<User>("/users/me/");
  const complaints = useApi<Paginated<Complaint>>(`/complaints/?page=${page}&status=${status}${query ? `&search=${encodeURIComponent(query)}` : ""}`);

  return (
    <>
      <h1 className="text-2xl font-bold">Public complaints</h1>
      <p className="mb-6 text-sm text-muted-foreground">Track city issues from submission to resolution. Reporters can only edit their own eligible complaints; staff manage assigned ones.</p>
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="space-y-3">
          <FilterPanel label="Status" value={status} onChange={(value) => { setStatus(value); setPage(1); }} options={[{ value: "submitted", label: "Submitted" }, { value: "under_review", label: "Under review" }, { value: "assigned", label: "Assigned" }, { value: "in_progress", label: "In progress" }, { value: "resolved", label: "Resolved" }, { value: "rejected", label: "Rejected" }, { value: "closed", label: "Closed" }]} />
          {complaints.loading ? <LoadingSkeleton rows={3} /> : null}
          {complaints.error ? <ErrorState message={complaints.error} retry={complaints.reload} /> : null}
          {complaints.data?.results.map((complaint) => (
            <Card key={complaint.id}>
              <CardContent className="pt-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <Link className="font-medium hover:underline" href={`/complaints/${complaint.id}`}>{complaint.title}</Link>
                  <StatusBadge status={complaint.status} />
                </div>
                <p className="mt-1 text-xs text-muted-foreground">{complaint.tracking_number} · {complaint.category_name} · {formatDateTime(complaint.created_at)}</p>
              </CardContent>
            </Card>
          ))}
          {complaints.data && complaints.data.results.length === 0 ? <p className="text-sm text-muted-foreground">No complaints match this filter.</p> : null}
          {complaints.data ? <Pagination page={page} hasNext={Boolean(complaints.data.next)} hasPrevious={Boolean(complaints.data.previous)} onPage={setPage} /> : null}
        </div>
        <Card>
          <CardHeader><CardTitle className="text-base">Report an issue</CardTitle></CardHeader>
          <CardContent>
            {me.data ? <ReportForm onCreated={() => complaints.reload()} /> : <p className="text-sm text-muted-foreground"><Link className="text-primary underline" href="/login">Sign in</Link> to submit a complaint.</p>}
          </CardContent>
        </Card>
      </div>
    </>
  );
}

export default function ComplaintsPage() {
  return <AppShell><Suspense fallback={<LoadingSkeleton />}><ComplaintsContent /></Suspense></AppShell>;
}
