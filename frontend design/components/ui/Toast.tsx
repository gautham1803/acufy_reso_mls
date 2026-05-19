import { create } from "zustand";
import { AnimatePresence, motion } from "framer-motion";
import { CheckCircle2, AlertCircle, Info, X } from "lucide-react";
import { useEffect } from "react";
import { cn } from "../../lib/cn";

export type ToastVariant = "success" | "error" | "info";

interface ToastItem {
  id: string;
  variant: ToastVariant;
  title: string;
  description?: string;
}

interface ToastStore {
  items: ToastItem[];
  push: (t: Omit<ToastItem, "id">) => void;
  dismiss: (id: string) => void;
}

const useToastStore = create<ToastStore>((set) => ({
  items: [],
  push: (t) => {
    const id = `${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
    set((s) => ({ items: [...s.items, { id, ...t }] }));
  },
  dismiss: (id) => set((s) => ({ items: s.items.filter((i) => i.id !== id) })),
}));

export function useToast() {
  const push = useToastStore((s) => s.push);
  return {
    success: (title: string, description?: string) =>
      push({ variant: "success", title, description }),
    error: (title: string, description?: string) =>
      push({ variant: "error", title, description }),
    info: (title: string, description?: string) =>
      push({ variant: "info", title, description }),
  };
}

const variantConfig: Record<ToastVariant, { icon: typeof CheckCircle2; tone: string }> = {
  success: { icon: CheckCircle2, tone: "text-green-light" },
  error:   { icon: AlertCircle,  tone: "text-red-light" },
  info:    { icon: Info,         tone: "text-blue-light" },
};

/**
 * Mount <ToastViewport /> once near the root of the app (next to <App />).
 */
export function ToastViewport() {
  const items = useToastStore((s) => s.items);
  const dismiss = useToastStore((s) => s.dismiss);

  return (
    <div className="fixed top-4 right-4 z-[100] flex flex-col gap-2 w-full max-w-sm pointer-events-none">
      <AnimatePresence>
        {items.map((t) => (
          <ToastCard key={t.id} item={t} onDismiss={() => dismiss(t.id)} />
        ))}
      </AnimatePresence>
    </div>
  );
}

function ToastCard({ item, onDismiss }: { item: ToastItem; onDismiss: () => void }) {
  const { icon: Icon, tone } = variantConfig[item.variant];

  useEffect(() => {
    const t = setTimeout(onDismiss, 4500);
    return () => clearTimeout(t);
  }, [onDismiss]);

  return (
    <motion.div
      layout
      initial={{ opacity: 0, x: 24, scale: 0.96 }}
      animate={{ opacity: 1, x: 0, scale: 1 }}
      exit={{ opacity: 0, x: 24, transition: { duration: 0.2 } }}
      transition={{ duration: 0.3, ease: [0.4, 0, 0.2, 1] }}
      className={cn(
        "pointer-events-auto",
        "bg-elevated border border-line-warm rounded-md shadow-float",
        "p-4 flex items-start gap-3",
      )}
    >
      <Icon size={18} className={cn("mt-0.5 shrink-0", tone)} />
      <div className="flex-1 min-w-0">
        <p className="text-body-sm text-text">{item.title}</p>
        {item.description && (
          <p className="text-caption text-muted mt-1">{item.description}</p>
        )}
      </div>
      <button
        onClick={onDismiss}
        aria-label="Dismiss"
        className="text-muted hover:text-text"
      >
        <X size={14} />
      </button>
    </motion.div>
  );
}
