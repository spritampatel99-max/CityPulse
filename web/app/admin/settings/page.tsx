"use client";

import { AppShell } from "@/components/app/app-shell";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { Paginated } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";
import { useApi } from "@/lib/use-api";

interface Provider { id: number; name: string; slug: string; category: string; auth_type: string; secret_ref: string; license: string; attribution: string; is_active: boolean }
interface SyncJob { id: number; provider_name: string; job_name: string; last_run_at: string | null; last_status: string; last_error: string; records_processed: number }
interface Setting { id: number; key: string; value: unknown; description: string; is_secret_ref: boolean; updated_at: string }

export default function AdminSettingsPage() {
  const providers = useApi<Paginated<Provider>>("/admin/providers/");
  const jobs = useApi<Paginated<SyncJob>>("/admin/sync-jobs/");
  const settings = useApi<Paginated<Setting>>("/admin/settings/");

  const toggle = async (provider: Provider) => {
    await api.patch(`/admin/providers/${provider.id}/`, { is_active: !provider.is_active });
    providers.reload();
  };

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">System settings</h1>
      <p className="mb-4 text-sm text-muted-foreground">Providers store secret references only, never secret values. Real credentials live in the server environment or a secret manager.</p>
      <Card className="mb-4">
        <CardHeader><CardTitle className="text-base">Data providers</CardTitle></CardHeader>
        <CardContent>
          {providers.loading ? <LoadingSkeleton rows={2} /> : null}
          {providers.error ? <ErrorState message={providers.error} retry={providers.reload} /> : null}
          {providers.data?.results.length ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead><tr className="text-left text-muted-foreground"><th className="py-2">Provider</th><th>Category</th><th>Auth</th><th>Secret ref</th><th>License</th><th>Active</th></tr></thead>
                <tbody>
                  {providers.data.results.map((provider) => (
                    <tr key={provider.id} className="border-t">
                      <td className="py-2">{provider.name}</td>
                      <td>{provider.category}</td>
                      <td>{provider.auth_type}</td>
                      <td className="font-mono text-xs">{provider.secret_ref || "none"}</td>
                      <td className="text-xs">{provider.license || "verify"}</td>
                      <td><Button size="sm" variant={provider.is_active ? "outline" : "default"} onClick={() => toggle(provider)}>{provider.is_active ? "Disable" : "Enable"}</Button></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : !providers.loading ? <p className="text-sm text-muted-foreground">No providers configured.</p> : null}
        </CardContent>
      </Card>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card><CardHeader><CardTitle className="text-base">Synchronisation jobs</CardTitle></CardHeader><CardContent>
          {jobs.loading ? <LoadingSkeleton rows={2} /> : null}
          {jobs.data?.results.length ? <ul className="space-y-2 text-sm">{jobs.data.results.map((job) => <li key={job.id} className="rounded border p-2"><p className="font-medium">{job.provider_name} · {job.job_name}</p><p className="text-xs text-muted-foreground">Status: {job.last_status || "not run"} · Last run: {formatDateTime(job.last_run_at)} · Records: {job.records_processed}</p>{job.last_error ? <p className="text-xs text-destructive">{job.last_error}</p> : null}</li>)}</ul> : !jobs.loading ? <p className="text-sm text-muted-foreground">No sync jobs yet.</p> : null}
        </CardContent></Card>
        <Card><CardHeader><CardTitle className="text-base">Platform settings</CardTitle></CardHeader><CardContent>
          {settings.loading ? <LoadingSkeleton rows={2} /> : null}
          {settings.data?.results.length ? <ul className="space-y-2 text-sm">{settings.data.results.map((setting) => <li key={setting.id} className="rounded border p-2"><p className="font-mono text-xs">{setting.key}</p><p className="text-muted-foreground">{setting.description || "No description"} {setting.is_secret_ref ? "· secret reference" : ""}</p><p className="text-xs text-muted-foreground">Updated {formatDateTime(setting.updated_at)}</p></li>)}</ul> : !settings.loading ? <p className="text-sm text-muted-foreground">No platform settings defined.</p> : null}
        </CardContent></Card>
      </div>
    </AppShell>
  );
}
