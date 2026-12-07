"use client";

import { AlertTriangle } from "lucide-react";
import type { ReactNode } from "react";

import { Button } from "@/components/ui/button";

export function ErrorState({ title = "Something went wrong", message, retry }: { title?: string; message?: ReactNode; retry?: () => void }) {
  return (
    <div className="rounded-lg border border-destructive/40 bg-destructive/5 p-5" role="alert">
      <div className="flex items-center gap-2 font-medium"><AlertTriangle className="h-4 w-4" aria-hidden="true" />{title}</div>
      {message ? <p className="mt-2 text-sm text-muted-foreground">{message}</p> : null}
      {retry ? <Button className="mt-3" size="sm" variant="outline" onClick={retry}>Try again</Button> : null}
    </div>
  );
}
