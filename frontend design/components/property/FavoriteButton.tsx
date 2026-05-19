import { motion } from "framer-motion";
import { Heart } from "lucide-react";
import { useFavoritesStore } from "../../hooks/useFavoritesStore";
import { useToast } from "../ui/Toast";
import { cn } from "../../lib/cn";

export interface FavoriteButtonProps {
  propertyId: number | string;
  /** Override if the target's favorites endpoint isn't /api/favorites */
  endpoint?: string;
  size?: number;
  className?: string;
}

export function FavoriteButton({
  propertyId, endpoint, size = 16, className,
}: FavoriteButtonProps) {
  const isFav = useFavoritesStore((s) => s.isFav(propertyId));
  const toggle = useFavoritesStore((s) => s.toggle);
  const toast = useToast();

  async function onClick(e: React.MouseEvent) {
    e.preventDefault();
    e.stopPropagation();
    try {
      await toggle(propertyId, { endpoint });
    } catch {
      toast.error("Could not update favorites");
    }
  }

  return (
    <motion.button
      type="button"
      onClick={onClick}
      aria-label={isFav ? "Remove from favorites" : "Save to favorites"}
      aria-pressed={isFav}
      whileTap={{ scale: 0.85 }}
      animate={
        isFav
          ? { scale: [1, 0.7, 1.2, 1], transition: { duration: 0.35, times: [0, 0.2, 0.7, 1] } }
          : undefined
      }
      className={cn(
        "w-9 h-9 rounded-full flex items-center justify-center transition-colors",
        "bg-[rgba(10,9,6,0.65)] backdrop-blur-md border border-line",
        "hover:bg-[rgba(10,9,6,0.85)] hover:border-line-warm",
        className,
      )}
    >
      <Heart
        size={size}
        className={cn("transition-colors", isFav ? "text-gold fill-gold" : "text-text")}
      />
    </motion.button>
  );
}
