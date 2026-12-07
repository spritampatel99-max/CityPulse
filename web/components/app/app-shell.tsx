"use client";

import { useEffect } from "react";

import { useUIStore } from "@/stores/ui";

import { Navbar } from "./navbar";
import { Sidebar } from "./sidebar";

export function AppShell({ children }: { children: React.ReactNode }) {
  const theme = useUIStore((state) => state.theme);
  useEffect(() => {
    document.documentElement.classList.toggle("dark", theme === "dark");
  }, [theme]);
  return (
    <div className="min-h-screen">
      <Sidebar />
      <div className="md:pl-64">
        <Navbar />
        <main className="mx-auto w-full max-w-7xl p-4 md:p-6" id="main-content">{children}</main>
      </div>
    </div>
  );
}
