"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";

const schema = z
  .object({
    password: z.string().min(10, "At least 10 characters"),
    confirm: z.string()
  })
  .refine((values) => values.password === values.confirm, { path: ["confirm"], message: "Passwords do not match" });
type Values = z.infer<typeof schema>;

export default function ResetPasswordPage() {
  const params = useParams<{ uid: string; token: string }>();
  const router = useRouter();
  const [failure, setFailure] = useState<string | null>(null);
  const [done, setDone] = useState(false);
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<Values>({ resolver: zodResolver(schema) });

  const submit = handleSubmit(async (values) => {
    setFailure(null);
    try {
      await api.post("/auth/password-reset/confirm/", { uid: params.uid, token: params.token, password: values.password });
      setDone(true);
      setTimeout(() => router.push("/login"), 1500);
    } catch (error) {
      setFailure(error instanceof Error ? error.message : "Reset failed.");
    }
  });

  return (
    <main className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-4">
      <h1 className="text-2xl font-bold">Choose a new password</h1>
      {done ? (
        <p className="mt-6 rounded border p-3 text-sm" role="status">Password updated. Redirecting to sign in...</p>
      ) : (
        <form onSubmit={submit} className="mt-6 space-y-4" noValidate>
          <div>
            <label htmlFor="password" className="mb-1 block text-sm font-medium">New password</label>
            <Input id="password" type="password" autoComplete="new-password" {...register("password")} aria-invalid={Boolean(errors.password)} />
            {errors.password ? <p className="mt-1 text-xs text-destructive">{errors.password.message}</p> : null}
          </div>
          <div>
            <label htmlFor="confirm" className="mb-1 block text-sm font-medium">Confirm password</label>
            <Input id="confirm" type="password" autoComplete="new-password" {...register("confirm")} aria-invalid={Boolean(errors.confirm)} />
            {errors.confirm ? <p className="mt-1 text-xs text-destructive">{errors.confirm.message}</p> : null}
          </div>
          {failure ? <p className="text-sm text-destructive" role="alert">{failure}</p> : null}
          <Button type="submit" className="w-full" disabled={isSubmitting}>{isSubmitting ? "Saving..." : "Set new password"}</Button>
        </form>
      )}
      <p className="mt-4 text-sm text-muted-foreground"><Link className="text-primary" href="/login">Back to sign in</Link></p>
    </main>
  );
}
