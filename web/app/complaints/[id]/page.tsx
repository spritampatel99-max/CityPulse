"use client";

import { useParams } from "next/navigation";
import { useState } from "react";

import { AppShell } from "@/components/app/app-shell";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { StatusBadge } from "@/components/app/status-badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";
import type { Complaint, ComplaintComment, HistoryItem, Paginated, User } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

const NEXT_STATUS: Record<string, string[]> = { submitted: ["under_review", "rejected", "closed"], under_review: ["assigned", "rejected", "closed"], assigned: ["in_progress", "rejected", "closed"], in_progress: ["resolved", "rejected", "closed"], resolved: ["closed"], rejected: ["closed"], closed: [] };

export default function ComplaintDetailPage() {
  const params = useParams<{ id: string }>();
  const complaint = useApi<Complaint>(`/complaints/${params.id}/`);
  const history = useApi<HistoryItem[]>(`/complaints/${params.id}/history/`);
  const comments = useApi<Paginated<ComplaintComment> | ComplaintComment[]>(`/complaints/${params.id}/comments/`);
  const me = useApi<User>("/users/me/");
  const [comment, setComment] = useState("");
  const [status, setStatus] = useState("");
  const [upload, setUpload] = useState<File | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  const staff = me.data && ["moderator", "department_staff", "department_lead", "city_admin", "super_admin"].includes(me.data.role);

  const postComment = async () => {
    if (!comment.trim()) return;
    await api.post(`/complaints/${params.id}/comments/`, { body: comment });
    setComment("");
    comments.reload();
  };

  const updateStatus = async () => {
    if (!status) return;
    try {
      await api.patch(`/complaints/${params.id}/`, { status });
      setMessage("Status updated.");
      complaint.reload();
      history.reload();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Could not update status.");
    }
  };

  const uploadAttachment = async () => {
    if (!upload) return;
    const form = new FormData();
    form.append("file", upload);
    try {
      await api.upload(`/complaints/${params.id}/attachments/`, form);
      setMessage("Attachment uploaded.");
      setUpload(null);
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Upload failed.");
    }
  };

  const items = Array.isArray(comments.data) ? comments.data : comments.data?.results ?? [];

  return (
    <AppShell>
      {complaint.loading ? <LoadingSkeleton /> : null}
      {complaint.error ? <ErrorState message={complaint.error} retry={complaint.reload} /> : null}
      {complaint.data ? (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h1 className="text-2xl font-bold">{complaint.data.title}</h1>
            <StatusBadge status={complaint.data.status} />
          </div>
          <p className="text-sm text-muted-foreground">{complaint.data.tracking_number} · {complaint.data.category_name} · reported by {complaint.data.citizen_name} · {formatDateTime(complaint.data.created_at)}</p>
          <Card><CardHeader><CardTitle className="text-base">Details</CardTitle></CardHeader><CardContent className="space-y-2 text-sm">
            <p>{complaint.data.description}</p>
            {complaint.data.address ? <p><span className="text-muted-foreground">Address:</span> {complaint.data.address}</p> : null}
            {complaint.data.latitude && complaint.data.longitude ? <p><span className="text-muted-foreground">Location:</span> {complaint.data.latitude}, {complaint.data.longitude}</p> : null}
            <p><span className="text-muted-foreground">Department:</span> {complaint.data.department_name ?? "Not assigned"}</p>
            <p><span className="text-muted-foreground">Assigned staff:</span> {complaint.data.assigned_staff_name ?? "Not assigned"}</p>
            {complaint.data.duplicate_of ? <p className="text-amber-600">Possibly duplicates complaint #{complaint.data.duplicate_of}</p> : null}
            {complaint.data.resolved_at ? <p><span className="text-muted-foreground">Resolved:</span> {formatDateTime(complaint.data.resolved_at)}</p> : null}
          </CardContent></Card>

          {staff ? (
            <Card><CardHeader><CardTitle className="text-base">Staff workflow</CardTitle></CardHeader><CardContent className="flex flex-wrap items-center gap-2">
              <select aria-label="Next status" className="h-10 rounded-md border bg-transparent px-3 text-sm" value={status} onChange={(event) => setStatus(event.target.value)}>
                <option value="">Select next status</option>
                {(NEXT_STATUS[complaint.data.status] ?? []).map((value) => <option key={value} value={value}>{value.replaceAll("_", " ")}</option>)}
              </select>
              <Button size="sm" onClick={updateStatus} disabled={!status}>Update status</Button>
              {message ? <span className="text-sm text-muted-foreground">{message}</span> : null}
            </CardContent></Card>
          ) : null}

          <Card><CardHeader><CardTitle className="text-base">Status history</CardTitle></CardHeader><CardContent>
            {history.error ? <p className="text-sm text-muted-foreground">History is visible to the reporter and staff only.</p> : null}
            {history.data?.length ? <ol className="space-y-2 text-sm">{history.data.map((item) => <li key={item.id} className="border-l-2 pl-3"><p className="font-medium">{item.from_status || "new"} → {item.to_status}</p><p className="text-xs text-muted-foreground">{formatDateTime(item.created_at)} · {item.changed_by_name ?? "system"} {item.note ? `· ${item.note}` : ""}</p></li>)}</ol> : null}
          </CardContent></Card>

          <Card><CardHeader><CardTitle className="text-base">Comments</CardTitle></CardHeader><CardContent className="space-y-3">
            {items.length ? <ul className="space-y-2 text-sm">{items.map((item) => <li key={item.id} className="rounded border p-2"><p className="font-medium">{item.author_name} {item.is_internal ? <span className="text-xs text-amber-600">(internal)</span> : null}</p><p>{item.body}</p><p className="text-xs text-muted-foreground">{formatDateTime(item.created_at)}</p></li>)}</ul> : <p className="text-sm text-muted-foreground">No comments yet.</p>}
            {me.data ? <div className="flex gap-2"><Input aria-label="New comment" value={comment} onChange={(event) => setComment(event.target.value)} placeholder="Write a comment..." /><Button size="sm" onClick={postComment} disabled={!comment.trim()}>Post</Button></div> : <p className="text-sm text-muted-foreground">Sign in to comment.</p>}
          </CardContent></Card>

          {me.data ? (
            <Card><CardHeader><CardTitle className="text-base">Attachment</CardTitle></CardHeader><CardContent className="flex flex-wrap items-center gap-2">
              <input aria-label="Attachment file" type="file" accept="image/jpeg,image/png,image/webp" onChange={(event) => setUpload(event.target.files?.[0] ?? null)} className="text-sm" />
              <Button size="sm" variant="outline" onClick={uploadAttachment} disabled={!upload}>Upload image</Button>
              <span className="text-xs text-muted-foreground">JPEG, PNG or WebP up to 5 MB. Stored privately with randomized names.</span>
            </CardContent></Card>
          ) : null}
        </div>
      ) : null}
    </AppShell>
  );
}
