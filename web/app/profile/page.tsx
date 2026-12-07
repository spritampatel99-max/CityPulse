"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { AppShell } from "@/components/app/app-shell";
import { ErrorState } from "@/components/app/error-state";
import { LoadingSkeleton } from "@/components/app/loading-skeleton";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";
import type { User } from "@/lib/types";
import { useApi } from "@/lib/use-api";

const schema = z.object({
  display_name: z.string().max(150),
  phone: z.string().max(40),
  timezone: z.string().min(1),
  preferred_language: z.string().min(2).max(10)
});
type Values = z.infer<typeof schema>;

export default function ProfilePage() {
  const me = useApi<User>("/users/me/");
  const [message, setMessage] = useState<string | null>(null);
  const { register, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm<Values>({ resolver: zodResolver(schema) });

  useEffect(() => {
    if (me.data) reset({ display_name: me.data.profile?.display_name ?? "", phone: "", timezone: me.data.profile?.timezone ?? "Asia/Kolkata", preferred_language: me.data.profile?.preferred_language ?? "en" });
  }, [me.data, reset]);

  const submit = handleSubmit(async (values) => {
    setMessage(null);
    try {
      await api.patch("/users/me/", values);
      setMessage("Profile updated.");
      me.reload();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Update failed.");
    }
  });

  return (
    <AppShell>
      <h1 className="text-2xl font-bold">Your profile</h1>
      <p className="mb-4 text-sm text-muted-foreground">Manage your display details. Personal data is kept minimal and can be deleted on request.</p>
      {me.loading ? <LoadingSkeleton rows={2} /> : null}
      {me.error ? <ErrorState title="Not signed in" message="Sign in to view your profile." /> : null}
      {me.data ? (
        <div className="grid gap-4 lg:grid-cols-2">
          <Card><CardHeader><CardTitle className="text-base">Account</CardTitle></CardHeader><CardContent className="space-y-1 text-sm">
            <p><span className="text-muted-foreground">Username:</span> {me.data.username}</p>
            <p><span className="text-muted-foreground">Email:</span> {me.data.email}</p>
            <p><span className="text-muted-foreground">Role:</span> {me.data.role.replaceAll("_", " ")}</p>
            <p><span className="text-muted-foreground">City:</span> {me.data.city ?? "not scoped"}</p>
            <p><span className="text-muted-foreground">Department:</span> {me.data.department ?? "not scoped"}</p>
          </CardContent></Card>
          <Card><CardHeader><CardTitle className="text-base">Edit profile</CardTitle></CardHeader><CardContent>
            <form onSubmit={submit} className="space-y-3" noValidate>
              <div><label htmlFor="display_name" className="mb-1 block text-sm font-medium">Display name</label><Input id="display_name" {...register("display_name")} />{errors.display_name ? <p className="text-xs text-destructive">{errors.display_name.message}</p> : null}</div>
              <div><label htmlFor="phone" className="mb-1 block text-sm font-medium">Phone (optional)</label><Input id="phone" {...register("phone")} /></div>
              <div><label htmlFor="timezone" className="mb-1 block text-sm font-medium">Timezone</label><Input id="timezone" {...register("timezone")} /></div>
              <div><label htmlFor="preferred_language" className="mb-1 block text-sm font-medium">Language</label><Input id="preferred_language" {...register("preferred_language")} /></div>
              {message ? <p className="text-sm text-muted-foreground">{message}</p> : null}
              <Button type="submit" disabled={isSubmitting}>{isSubmitting ? "Saving..." : "Save changes"}</Button>
            </form>
          </CardContent></Card>
        </div>
      ) : null}
    </AppShell>
  );
}
