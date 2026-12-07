"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

interface UIState {
  theme: "light" | "dark";
  sidebarOpen: boolean;
  reduceMotion: boolean;
  toggleTheme: () => void;
  setSidebar: (open: boolean) => void;
  toggleReduceMotion: () => void;
}

export const useUIStore = create<UIState>()(
  persist(
    (set) => ({
      theme: "light",
      sidebarOpen: false,
      reduceMotion: false,
      toggleTheme: () => set((state) => ({ theme: state.theme === "light" ? "dark" : "light" })),
      setSidebar: (sidebarOpen) => set({ sidebarOpen }),
      toggleReduceMotion: () => set((state) => ({ reduceMotion: !state.reduceMotion }))
    }),
    { name: "citypulse-ui" }
  )
);
