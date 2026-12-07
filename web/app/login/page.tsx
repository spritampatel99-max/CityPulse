"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";

const schema = z.object({ username: z.string().min(1, "Username is required"), password: z.string().min(1, "Password is required") });
type Values = z.infer<typeof schema>;

export default function LoginPage() {
  const router = useRouter();
  const [failure, setFailure] = useState<string | null>(null);
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<Values>({ resolver: zodResolver(schema) });

  const submit = handleSubmit(async (values) => {
    setFailure(null);
    try {
      await api.post("/auth/login/", values);
      router.push("/dashboard");
      router.refresh();
    } catch (error) {
      setFailure(error instanceof Error ? error.message : "Login failed.");
    }
  });

  return (
    <main className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-4">
      <h1 className="text-2xl font-bold">Sign in to CityPulse</h1>
      <p className="mt-1 text-sm text-muted-foreground">Use your citizen or staff account.</p>
      <form onSubmit={submit} className="mt-6 space-y-4" noValidate>
        <div>
          <label htmlFor="username" className="mb-1 block text-sm font-medium">Username</label>
          <Input id="username" autoComplete="username" {...register("username")} aria-invalid={Boolean(errors.username)} />
          {errors.username ? <p className="mt-1 text-xs text-destructive">{errors.username.message}</p> : null}
        </div>
        <div>
          <label htmlFor="password" className="mb-1 block text-sm font-medium">Password</label>
          <Input id="password" type="password" autoComplete="current-password" {...register("password")} aria-invalid={Boolean(errors.password)} />
          {errors.password ? <p className="mt-1 text-xs text-destructive">{errors.password.message}</p> : null}
        </div>
        {failure ? <p className="text-sm text-destructive" role="alert">{failure}</p> : null}
        <Button type="submit" className="w-full" disabled={isSubmitting}>{isSubmitting ? "Signing in..." : "Sign in"}</Button>
      </form>
      <p className="mt-4 text-sm text-muted-foreground">No account? <Link className="text-primary" href="/register">Create one</Link></p>
      <p className="mt-2 text-sm text-muted-foreground">Forgot your password? <Link className="text-primary" href="/forgot-password">Reset it</Link></p>
      <p className="mt-2 text-sm"><Link className="text-primary" href="/">Back to home</Link></p>
    </main>
  );
}
