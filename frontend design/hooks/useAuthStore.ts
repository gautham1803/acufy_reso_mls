import { create } from "zustand";
import { persist } from "zustand/middleware";

/**
 * NOTE: If the target project already has its own auth store/context,
 * DO NOT add this file. Instead, adapt Navbar.tsx to read from the
 * existing store.
 *
 * This is a minimal reference store the design-system Navbar reads from.
 */

export type UserRole = "buyer" | "agent" | "builder" | "landlord" | "admin";

export interface SessionUser {
  id: number | string;
  email: string;
  name: string | null;
  role?: UserRole;
  avatar_url?: string | null;
}

interface AuthState {
  user: SessionUser | null;
  signIn: (user: SessionUser) => void;
  signOut: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      signIn: (user) => set({ user }),
      signOut: () => set({ user: null }),
    }),
    { name: "acufy-auth" },
  ),
);
