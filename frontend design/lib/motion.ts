import type { Variants, Transition } from "framer-motion";

const ease: [number, number, number, number] = [0.4, 0, 0.2, 1];

export const transitions = {
  fast:   { duration: 0.2, ease } as Transition,
  base:   { duration: 0.4, ease } as Transition,
  slow:   { duration: 0.7, ease } as Transition,
  spring: { type: "spring", stiffness: 300, damping: 24 } as Transition,
};

/* ─────────────────────── Entrance variants ─────────────────────── */

export const fadeUp: Variants = {
  hidden: { opacity: 0, y: 24 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.7, ease } },
};

export const fadeUpSm: Variants = {
  hidden: { opacity: 0, y: 12 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5, ease } },
};

export const fadeIn: Variants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1, transition: { duration: 0.5, ease } },
};

export const scaleIn: Variants = {
  hidden: { opacity: 0, scale: 0.96 },
  visible: { opacity: 1, scale: 1, transition: { duration: 0.5, ease } },
};

export const slideRight: Variants = {
  hidden: { opacity: 0, x: -16 },
  visible: { opacity: 1, x: 0, transition: { duration: 0.5, ease } },
};

export const slideLeft: Variants = {
  hidden: { opacity: 0, x: 24 },
  visible: { opacity: 1, x: 0, transition: { duration: 0.5, ease } },
};

/* ─────────────────────── Stagger containers ─────────────────────── */

export const staggerContainer: Variants = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.08, delayChildren: 0.05 } },
};

export const staggerContainerFast: Variants = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.04 } },
};

export const wordStagger: Variants = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.08 } },
};

export const wordChild: Variants = {
  hidden: { opacity: 0, y: 24 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.7, ease } },
};

/* ─────────────────────── Card hover ─────────────────────── */

export const cardHover: Variants = {
  rest:  { y: 0, borderColor: "var(--line)" },
  hover: { y: -3, borderColor: "var(--line-warm)" },
};

/* ─────────────────────── Page transition ─────────────────────── */

export const pageTransition: Variants = {
  initial: { opacity: 0, y: 16 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.4, ease } },
  exit:    { opacity: 0, y: -8, transition: { duration: 0.25, ease } },
};

/* ─────────────────────── Modal ─────────────────────── */

export const modalOverlay: Variants = {
  hidden:  { opacity: 0 },
  visible: { opacity: 1, transition: { duration: 0.2 } },
  exit:    { opacity: 0, transition: { duration: 0.15 } },
};

export const modalContent: Variants = {
  hidden:  { opacity: 0, scale: 0.95, y: 8 },
  visible: { opacity: 1, scale: 1, y: 0, transition: { duration: 0.25, ease } },
  exit:    { opacity: 0, scale: 0.95, transition: { duration: 0.15 } },
};

/* ─────────────────────── Mobile menu ─────────────────────── */

export const mobileMenuOverlay: Variants = {
  hidden:  { opacity: 0 },
  visible: { opacity: 1, transition: { duration: 0.25 } },
  exit:    { opacity: 0, transition: { duration: 0.2 } },
};

export const mobileMenuStagger: Variants = {
  hidden: {},
  visible: { transition: { staggerChildren: 0.06, delayChildren: 0.1 } },
};

export const mobileMenuItem: Variants = {
  hidden:  { opacity: 0, x: -24 },
  visible: { opacity: 1, x: 0, transition: { duration: 0.35, ease } },
};

/* ─────────────────────── Heart pop ─────────────────────── */

export const heartPop = {
  scale: [1, 0.7, 1.2, 1],
  transition: { duration: 0.35, times: [0, 0.2, 0.7, 1] },
};

/* ─────────────────────── Filter result swap ─────────────────────── */

export const resultEnter: Variants = {
  hidden:  { opacity: 0, scale: 0.96 },
  visible: { opacity: 1, scale: 1, transition: { duration: 0.3, ease } },
  exit:    { opacity: 0, scale: 0.96, transition: { duration: 0.2 } },
};

export const viewportOnce = { once: true, margin: "-80px" } as const;
