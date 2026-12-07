"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api } from "@/lib/api";
import type { Complaint, Paginated } from "@/lib/types";
import { useApi } from "@/lib/use-api";

const schema = z.object({
  category: z.string().min(1, "Choose a category"),
  title: z.string().min(5, "At least 5 characters").max(255),
  description: z.string().min(10, "Describe the issue (at least 10 characters)").max(5000),
  address: z.string().max(512).optional(),
  latitude: z.string().optional(),
  longitude: z.string().optional()
}).refine((values) => (!values.latitude && !values.longitude) || (values.latitude && values.longitude), { message: "Provide both latitude and longitude, or neither", path: ["latitude"] });

type Values = z.infer<typeof schema>;

export function ReportForm({ onCreated }: { onCreated?: (complaint: Complaint) => void }) {
  const categories = useApi<Paginated<{ id: number; name: string }>>("/complaint-categories/");
  const [result, setResult] = useState<Complaint | null>(null);
  const [failure, setFailure] = useState<string | null>(null);
  const { register, handleSubmit, reset, formState: { errors, isSubmitting } } = useForm<Values>({ resolver: zodResolver(schema) });

  const submit = handleSubmit(async (values) => {
    setFailure(null);
    try {
      const payload = { category: Number(values.category), title: values.title, description: values.description, address: values.address ?? "", latitude: values.latitude || null, longitude: values.longitude || null };
      const complaint = await api.post<Complaint>("/complaints/", payload);
      setResult(complaint);
      onCreated?.(complaint);
      reset();
    } catch (error) {
      setFailure(error instanceof Error ? error.message : "Could not submit the complaint.");
    }
  });

  if (result) {
    return (
      <div className="rounded-lg border p-5" role="status">
        <p className="font-medium">Complaint submitted</p>
        <p className="mt-1 text-sm text-muted-foreground">Tracking number: <span className="font-mono">{result.tracking_number}</span></p>
        <Button className="mt-3" size="sm" variant="outline" onClick={() => setResult(null)}>Report another issue</Button>
      </div>
    );
  }

  return (
    <form onSubmit={submit} className="space-y-4" noValidate>
      <div>
        <label htmlFor="category" className="mb-1 block text-sm font-medium">Category</label>
        <select id="category" {...register("category")} className="h-10 w-full rounded-md border bg-transparent px-3 text-sm">
          <option value="">Select a category</option>
          {categories.data?.results.map((category) => <option key={category.id} value={category.id}>{category.name}</option>)}
        </select>
        {errors.category ? <p className="mt-1 text-xs text-destructive">{errors.category.message}</p> : null}
      </div>
      <div>
        <label htmlFor="title" className="mb-1 block text-sm font-medium">Title</label>
        <Input id="title" {...register("title")} aria-invalid={Boolean(errors.title)} />
        {errors.title ? <p className="mt-1 text-xs text-destructive">{errors.title.message}</p> : null}
      </div>
      <div>
        <label htmlFor="description" className="mb-1 block text-sm font-medium">Description</label>
        <textarea id="description" rows={4} {...register("description")} className="w-full rounded-md border bg-transparent p-3 text-sm" aria-invalid={Boolean(errors.description)} />
        {errors.description ? <p className="mt-1 text-xs text-destructive">{errors.description.message}</p> : null}
      </div>
      <div>
        <label htmlFor="address" className="mb-1 block text-sm font-medium">Address (optional)</label>
        <Input id="address" {...register("address")} />
      </div>
      <div className="grid gap-3 sm:grid-cols-2">
        <div>
          <label htmlFor="latitude" className="mb-1 block text-sm font-medium">Latitude (optional)</label>
          <Input id="latitude" inputMode="decimal" {...register("latitude")} placeholder="28.6139" />
        </div>
        <div>
          <label htmlFor="longitude" className="mb-1 block text-sm font-medium">Longitude (optional)</label>
          <Input id="longitude" inputMode="decimal" {...register("longitude")} placeholder="77.2090" />
        </div>
      </div>
      {errors.latitude ? <p className="text-xs text-destructive">{errors.latitude.message}</p> : null}
      {failure ? <p className="text-sm text-destructive" role="alert">{failure}</p> : null}
      <Button type="submit" disabled={isSubmitting}>{isSubmitting ? "Submitting..." : "Submit complaint"}</Button>
    </form>
  );
}
