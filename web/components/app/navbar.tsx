"use client";

import { Moon, Sun } from "lucide-react";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { useUIStore } from "@/stores/ui";

import { NotificationPanel } from "./notification-panel";
import { SearchBar } from "./search-bar";
import { MobileMenuButton } from "./sidebar";
import { UserProfile } from "./user-profile";

export function Navbar() {
  const { theme, toggleTheme } = useUIStore();
  const router = useRouter();
  return (
    <header className="sticky top-0 z-20 flex h-16 items-center gap-3 border-b bg-background/95 px-4 backdrop-blur">
      <MobileMenuButton />
      <div className="hidden max-w-md flex-1 sm:block">
        <SearchBar placeholder="Search complaints..." onSubmit={(value) => router.push(`/complaints?q=${encodeURIComponent(value)}`)} />
      </div>
      <div className="ml-auto flex items-center gap-1">
        <Button variant="ghost" size="icon" aria-label={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"} onClick={toggleTheme}>
          {theme === "dark" ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
        </Button>
        <NotificationPanel />
        <UserProfile />
      </div>
    </header>
  );
}
