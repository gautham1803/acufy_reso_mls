import * as Dialog from "@radix-ui/react-dialog";
import { AnimatePresence, motion } from "framer-motion";
import { X } from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "../../lib/cn";
import { modalContent, modalOverlay } from "../../lib/motion";

export interface ModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  title?: string;
  description?: string;
  children: ReactNode;
  size?: "sm" | "md" | "lg" | "xl" | "full";
  className?: string;
  hideClose?: boolean;
}

const sizeClass: Record<NonNullable<ModalProps["size"]>, string> = {
  sm:   "max-w-md",
  md:   "max-w-lg",
  lg:   "max-w-2xl",
  xl:   "max-w-4xl",
  full: "max-w-[95vw] max-h-[92vh]",
};

export function Modal({
  open, onOpenChange, title, description, children, size = "md", className, hideClose,
}: ModalProps) {
  return (
    <AnimatePresence>
      {open && (
        <Dialog.Root open={open} onOpenChange={onOpenChange}>
          <Dialog.Portal forceMount>
            <Dialog.Overlay asChild forceMount>
              <motion.div
                variants={modalOverlay}
                initial="hidden"
                animate="visible"
                exit="exit"
                className="fixed inset-0 z-[100] bg-black/70 backdrop-blur-sm"
              />
            </Dialog.Overlay>
            <Dialog.Content asChild forceMount>
              <motion.div
                variants={modalContent}
                initial="hidden"
                animate="visible"
                exit="exit"
                className="fixed inset-0 z-[101] flex items-center justify-center pointer-events-none"
              >
                <div
                  className={cn(
                    "bg-elevated border border-line-warm rounded-lg shadow-float pointer-events-auto",
                    "w-[92vw]",
                    sizeClass[size],
                    "p-6 overflow-y-auto max-h-[90vh]",
                    className,
                  )}
                >
                  {(title || !hideClose) && (
                    <div className="flex items-start justify-between mb-4 gap-4">
                      <div className="flex-1 min-w-0">
                        {title && (
                          <Dialog.Title className="text-h3 font-display text-text">
                            {title}
                          </Dialog.Title>
                        )}
                        {description && (
                          <Dialog.Description className="text-muted text-body-sm mt-1">
                            {description}
                          </Dialog.Description>
                        )}
                      </div>
                      {!hideClose && (
                        <Dialog.Close asChild>
                          <button
                            aria-label="Close"
                            className="text-muted hover:text-text transition-colors p-1 rounded-md hover:bg-[rgba(255,255,255,0.06)]"
                          >
                            <X size={20} />
                          </button>
                        </Dialog.Close>
                      )}
                    </div>
                  )}
                  {children}
                </div>
              </motion.div>
            </Dialog.Content>
          </Dialog.Portal>
        </Dialog.Root>
      )}
    </AnimatePresence>
  );
}
