import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface User {
  id: string
  name: string
  role?: string
  email?: string
  team_id?: string
  agent_type?: string | null
}

interface UserState {
  user: User | null
  setUser: (u: User | null) => void
}

export const useUserStore = create<UserState>()(
  persist(
    (set) => ({
      user: null,
      setUser: (u) => set({ user: u }),
    }),
    { name: 'acufy-user' },
  ),
)

export function initialsForName(name?: string) {
  if (!name) return 'U'
  return name.split(' ').map((n) => n[0]).slice(0, 2).join('').toUpperCase()
}
