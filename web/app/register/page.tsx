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

const schema = z.object({
  username: z.string().min(3, "At least 3 characters").max(150).regex(/^[\w.@+-]+$/, "Letters, digits and @/./+/-/_ only"),
  email: z.string().email("Enter a valid email"),
  password: z.string().min(10, "At least 10 characters"),
  display_name: z.string().max(150).optional()
});
type Values = z.infer<typeof schema>;

export default function RegisterPage() {
  const router = useRouter();
  const [failure, setFailure] = useState<string | null>(null);
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<Values>({ resolver: zodResolver(schema) });

  const submit = handleSubmit(async (values) => {
    setFailure(null);
    try {
      await api.post("/auth/register/", values);
      await api.post("/auth/login/", { username: values.username, password: values.password });
      router.push("/dashboard");
      router.refresh();
    } catch (error) {
      setFailure(error instanceof Error ? error.message : "Registration failed.");
    }
  });

  return (
    <main className="mx-auto flex min-h-screen max-w-md flex-col justify-center px-4">
      <h1 className="text-2xl font-bold">Create a CityPulse account</h1>
      <p className="mt-1 text-sm text-muted-foreground">Report issues and follow your city.</p>
      <form onSubmit={submit} className="mt-6 space-y-4" noValidate>
        <div>
          <label htmlFor="username" className="mb-1 block text-sm font-medium">Username</label>
          <Input id="username" autoComplete="username" {...register("username")} aria-invalid={Boolean(errors.username)} />
          {errors.username ? <p className="mt-1 text-xs text-destructive">{errors.username.message}</p> : null}
        </div>
        <div>
          <label htmlFor="email" className="mb-1 block text-sm font-medium">Email</label>
          <Input id="email" type="email" autoComplete="email" {...register("email")} aria-invalid={Boolean(errors.email)} />
          {errors.email ? <p className="mt-1 text-xs text-destructive">{errors.email.message}</p> : null}
        </div>
        <div>
          <label htmlFor="display_name" className="mb-1 block text-sm font-medium">Display name (optional)</label>
          <Input id="display_name" {...register("display_name")} />
        </div>
        <div>
          <label htmlFor="password" className="mb-1 block text-sm font-medium">Password</label>
          <Input id="password" type="password" autoComplete="new-password" {...register("password")} aria-invalid={Boolean(errors.password)} />
          {errors.password ? <p className="mt-1 text-xs text-destructive">{errors.password.message}</p> : null}
        </div>
        {failure ? <p className="text-sm text-destructive" role="alert">{failure}</p> : null}
        <Button type="submit" className="w-full" disabled={isSubmitting}>{isSubmitting ? "Creating..." : "Create account"}</Button>
      </form>
      <p className="mt-4 text-sm text-muted-foreground">Already registered? <Link className="text-primary" href="/login">Sign in</Link></p>
    </main>
  );
}
