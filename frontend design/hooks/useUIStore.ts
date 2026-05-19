import { create } from "zustand";

interface UIState {
  notificationCount: number;
  savedHomesCount: number;
  sidebarCollapsed: boolean;
  compareList: number[];
  activeModal: string | null;
  mobileMenuOpen: boolean;

  setNotificationCount: (n: number) => void;
  setSavedHomesCount: (n: number) => void;
  toggleSidebar: () => void;
  toggleCompare: (id: number) => void;
  clearCompare: () => void;
  setActiveModal: (id: string | null) => void;
  setMobileMenuOpen: (open: boolean) => void;
}

export const useUIStore = create<UIState>((set, get) => ({
  notificationCount: 0,
  savedHomesCount: 0,
  sidebarCollapsed: false,
  compareList: [],
  activeModal: null,
  mobileMenuOpen: false,

  setNotificationCount: (n) => set({ notificationCount: n }),
  setSavedHomesCount: (n) => set({ savedHomesCount: n }),
  toggleSidebar: () => set({ sidebarCollapsed: !get().sidebarCollapsed }),
  toggleCompare: (id) => {
    const list = get().compareList;
    if (list.includes(id)) {
      set({ compareList: list.filter((x) => x !== id) });
    } else if (list.length < 4) {
      set({ compareList: [...list, id] });
    }
  },
  clearCompare: () => set({ compareList: [] }),
  setActiveModal: (id) => set({ activeModal: id }),
  setMobileMenuOpen: (open) => set({ mobileMenuOpen: open }),
}));
