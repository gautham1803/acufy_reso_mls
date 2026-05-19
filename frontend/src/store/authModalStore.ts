import { create } from 'zustand'

type Trigger = 'save' | 'tour' | 'sell' | 'general'

interface AuthModalStore {
  open: boolean
  trigger: Trigger
  openModal: (trigger?: Trigger) => void
  closeModal: () => void
}

export const useAuthModal = create<AuthModalStore>((set) => ({
  open: false,
  trigger: 'general',
  openModal: (trigger = 'general') => set({ open: true, trigger }),
  closeModal: () => set({ open: false }),
}))
