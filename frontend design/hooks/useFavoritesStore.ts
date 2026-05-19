import { create } from "zustand";
import { persist } from "zustand/middleware";

interface FavoritesState {
  ids: (number | string)[];
  hydrated: boolean;
  isFav: (id: number | string) => boolean;
  toggle: (id: number | string, opts?: { endpoint?: string }) => Promise<void>;
  setAll: (ids: (number | string)[]) => void;
  setHydrated: (b: boolean) => void;
}

/**
 * Local-first favorites store.
 *
 * - Optimistically updates the local list on toggle.
 * - Best-effort POST/DELETE to `opts.endpoint` (default "/api/favorites").
 * - Rolls back + throws if the API returns a non-401 error so the calling
 *   component can show a toast. 401 = not signed in, kept silently.
 *
 * Pass the target project's actual favorites endpoint via `opts.endpoint`
 * if it's different from /api/favorites.
 */
export const useFavoritesStore = create<FavoritesState>()(
  persist(
    (set, get) => ({
      ids: [],
      hydrated: false,

      isFav: (id) => get().ids.includes(id),

      toggle: async (id, opts) => {
        const endpoint = opts?.endpoint ?? "/api/favorites";
        const before = get().ids;
        const isCurrentlyFav = before.includes(id);
        const next = isCurrentlyFav
          ? before.filter((x) => x !== id)
          : [...before, id];
        set({ ids: next });
        try {
          const r = await fetch(endpoint, {
            method: isCurrentlyFav ? "DELETE" : "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ property_id: id }),
          });
          if (!r.ok && r.status !== 401) {
            throw new Error(`favorites api ${r.status}`);
          }
        } catch {
          set({ ids: before });
          throw new Error("Could not update favorites");
        }
      },

      setAll: (ids) => set({ ids }),
      setHydrated: (b) => set({ hydrated: b }),
    }),
    {
      name: "acufy-favorites",
      onRehydrateStorage: () => (state) => {
        state?.setHydrated(true);
      },
    },
  ),
);
