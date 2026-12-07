"use client";

import { AppShell } from "@/components/app/app-shell";
import { DashboardCard } from "@/components/app/dashboard-card";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import type { Paginated, User } from "@/lib/types";
import { useApi } from "@/lib/use-api";

interface AdminDashboard { users: number; cities: number; complaints_by_status: Record<string, number>; providers_active: number; sync_failures: number }

const ROLES = ["citizen", "moderator", "department_staff", "department_lead", "city_admin", "super_admin"];

export default function AdminPage() {
  const dashboard = useApi<AdminDashboard>("/admin/dashboard/");
  const users = useApi<Paginated<User>>("/admin/users/");

  const changeRole = async (id: number, role: string) => {
    await api.patch(`/admin/users/${id}/`, { role });
    users.reload();
  };

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">Administrator dashboard</h1>
      <p className="mb-4 text-sm text-muted-foreground">Restricted to administrator roles. Every mutation is audited.</p>
      {dashboard.loading ? <LoadingSkeleton rows={3} /> : null}
      {dashboard.error ? <ErrorState title="Access denied or unavailable" message={dashboard.error} retry={dashboard.reload} /> : null}
      {dashboard.data ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          <DashboardCard title="Users" value={dashboard.data.users} />
          <DashboardCard title="Active cities" value={dashboard.data.cities} />
          <DashboardCard title="Active providers" value={dashboard.data.providers_active} />
          <DashboardCard title="Sync failures" value={dashboard.data.sync_failures} tone={dashboard.data.sync_failures ? "text-destructive" : undefined} />
          <DashboardCard title="Resolved complaints" value={dashboard.data.complaints_by_status.resolved ?? 0} />
        </div>
      ) : null}
      <Card className="mt-4">
        <CardHeader><CardTitle className="text-base">Users and roles</CardTitle></CardHeader>
        <CardContent>
          {users.error ? <ErrorState message={users.error} retry={users.reload} /> : null}
          {users.data?.results.length ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead><tr className="text-left text-muted-foreground"><th className="py-2">Username</th><th>Email</th><th>Role</th><th>Active</th></tr></thead>
                <tbody>
                  {users.data.results.map((user) => (
                    <tr key={user.id} className="border-t">
                      <td className="py-2">{user.username}</td>
                      <td>{user.email}</td>
                      <td>
                        <select aria-label={`Role for ${user.username}`} className="h-8 rounded border bg-transparent px-2 text-sm" value={user.role} onChange={(event) => changeRole(user.id, event.target.value)}>
                          {ROLES.map((role) => <option key={role} value={role}>{role.replaceAll("_", " ")}</option>)}
                        </select>
                      </td>
                      <td>{user.is_active === undefined ? "unknown" : String(user.is_active)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : !users.loading ? <p className="text-sm text-muted-foreground">No users loaded.</p> : <LoadingSkeleton rows={2} />}
        </CardContent>
      </Card>
    </AppShell>
  );
}
