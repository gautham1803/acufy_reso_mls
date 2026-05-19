# Acufy Design System — Port Package

This folder is a self-contained port of the Acufy design system (originally built in Next.js) ready to be applied to **any React (Vite/CRA) project** that already has its own backend and routing.

The goal is to apply Acufy's visual design **without breaking the target project's functionality, routes, auth, or API contracts.**

---

## 🎯 The Prompt to Give to Claude Opus 4.7

Copy everything between the `─── PROMPT START ───` and `─── PROMPT END ───` markers and paste it into a fresh Claude Opus 4.7 conversation in the target project's root directory. Make sure this entire `frontend design/` folder is present in that root.

> **Note about the folder name:** This folder is named `frontend design` (with a space). When the migrating assistant runs shell commands, the path must be quoted — e.g. `cp "frontend design/lib/cn.ts" src/lib/cn.ts` or `Copy-Item "frontend design\lib\cn.ts"` in PowerShell. Within import statements / TypeScript, this folder isn't imported from directly — its files get copied INTO the target project's own `src/` tree, so the space never reaches application code.

```
─── PROMPT START ───

You are migrating a React application's visual design to use the Acufy design
system. The source design lives entirely inside the `frontend design/` folder at the
repository root. The target application is a React (NOT Next.js) project that
already has working routes, authentication, and a backend API.

═══════════════════════════════════════════════════════════════
HARD RULES — NON-NEGOTIABLE
═══════════════════════════════════════════════════════════════

1. DO NOT break any existing functionality. Every existing route, button,
   form, network call, redirect, and state update must continue to work
   exactly as it does today after the migration.

2. DO NOT replace the project's routing library, state library, auth flow,
   or API client. Keep using whatever the project already uses (React
   Router, Redux/Zustand/Context, axios/fetch, etc.).

3. DO NOT delete features. If the target project has top-bar items, pages,
   or widgets that aren't in this design package, RE-IMPLEMENT them using
   the Acufy visual language (gold accent, dark luxury palette, Playfair
   display font, mono labels). Never drop a feature to match the source.

4. DO NOT introduce Next.js APIs. The source uses `next/link`,
   `next/navigation`, `next/image`, `next/font`, `"use client"`. Convert
   every one of these to plain-React equivalents:
     - `next/link` → `react-router-dom` `<Link to=...>`
     - `usePathname()` → `useLocation().pathname`
     - `useRouter().push()` → `useNavigate()(...)`
     - `useSearchParams()` → `useSearchParams()` from react-router-dom
     - `next/image` → plain `<img>` (or whatever image lib the target uses)
     - `next/font/google` → Google Fonts CDN `<link>` in index.html
     - `"use client"` directives → remove entirely (no-ops in React)
     - `cookies()` from `next/headers` → remove; auth lives on the client

5. DO NOT modify the target project's backend. All API calls must keep
   their existing URLs, methods, headers, and request/response shapes.

6. DO NOT use absolute imports like `@/lib/cn` unless the target project
   already has a path alias configured. Default to relative imports.

═══════════════════════════════════════════════════════════════
EXECUTION PLAN — FOLLOW IN ORDER
═══════════════════════════════════════════════════════════════

STEP 1 · Inventory the target project
  - List every page/route, every nav item in the current top bar, every
    Zustand/Redux store, and every API endpoint the frontend calls.
  - Read package.json. Note: routing lib, state lib, styling system,
    icon lib, HTTP client.
  - Read existing global styles, theme config, fonts.

STEP 2 · Install dependencies
  Required runtime packages (only add what's missing):
    - tailwindcss + postcss + autoprefixer (dev)
    - clsx
    - framer-motion
    - lucide-react
    - zustand
    - @radix-ui/react-tooltip
    - @radix-ui/react-dialog
    - @radix-ui/react-checkbox
    - @radix-ui/react-dropdown-menu
    - @radix-ui/react-tabs
    - @radix-ui/react-popover
    - @radix-ui/react-select
    - @radix-ui/react-slider
    - @radix-ui/react-switch
    - @radix-ui/react-accordion

  If the target uses CSS Modules, styled-components, or another system,
  do NOT rip it out. Tailwind can coexist — just scope it to the new
  Acufy components.

STEP 3 · Install design tokens
  - Copy `frontend design/design-system/tailwind.config.ts` to the project root
    (or merge with existing tailwind.config). Make sure `content` globs
    match the project's source directory.
  - Copy `frontend design/design-system/postcss.config.js` to the project root.
  - Import `frontend design/design-system/globals.css` from the app entry
    (main.tsx / index.tsx / App.tsx — whichever loads first).
  - Add Google Font links to index.html (see "Fonts" section below).
  - Add the theme bootstrap script from `frontend design/setup/theme-bootstrap.js`
    to index.html `<head>` so dark/light theme survives reloads without
    flashing.

STEP 4 · Install lib and hooks
  - Copy `frontend design/lib/cn.ts`, `motion.ts`, `formatters.ts` into the
    project's lib/utils folder.
  - Copy `frontend design/hooks/*.ts` into the project's hooks folder.
  - If the target already has an auth store, DO NOT add useAuthStore.
    Instead, map Acufy components to read from the existing auth store.
  - useThemeStore, useFavoritesStore, useUIStore are safe to add — they
    won't conflict.

STEP 5 · Install UI primitives
  Copy every file in `frontend design/components/ui/` to the project's
  components folder. These are framework-agnostic and have no Next.js
  dependencies. They should compile as-is.

  Mount `<ToastViewport />` once at the root of the app (next to
  `<App />` or inside the root layout).

  Wrap the entire app in `<TooltipProvider>` from `Tooltip.tsx`.

STEP 6 · Port the Navbar
  - Read `frontend design/components/layout/Navbar.tsx`. It is already converted
    to React Router (`react-router-dom`).
  - Compare the source Navbar items (Buy / Rent / Sell / Mortgage /
    Agents / Market) to the TARGET project's existing nav items.
  - The target has MORE items than the source. Keep ALL target items.
    Re-skin them using the Acufy nav-link styling. Do not drop any.
  - Re-map href values from Acufy paths to the target project's actual
    route paths.
  - Map the right-cluster icons (AI Search, Theme, Favorites, Bookmarks,
    Bell, Avatar) only IF the target has these features. Skip any that
    don't exist. For any target-only top-bar features (e.g. a chat
    button, cart, locale switcher), add them using the same `NavIconLink`
    + `Tooltip` pattern shown in the file.

STEP 7 · Re-skin pages, one at a time
  Go through every existing page in the target project and re-skin using
  Acufy primitives. For each page:
    a. Replace raw <button> with <Button> from ui/Button.tsx
    b. Replace raw <input> with <Input> from ui/Input.tsx
    c. Replace headings with the `.text-h1`, `.text-h2`, `.text-h3`
       utility classes (defined in globals.css)
    d. Replace cards/containers with the `.acufy-card` utility class
    e. Use Tailwind tokens for colors: bg-bg, bg-card, text-text,
       text-muted, border-line, text-gold, etc.
    f. Wrap entrance content in framer-motion <motion.div> using
       variants from lib/motion.ts (fadeUp, staggerContainer, etc.)
    g. DO NOT change the page's logic — only the markup and classes.

STEP 8 · Verify functionality
  After re-skinning each section, manually test the corresponding
  feature. Confirm:
    - Forms still submit to the same endpoint
    - Auth still gates the same routes
    - Data still loads from the same API
    - All navigation still works
  If anything is broken, revert the visual change for that area and
  flag it in your final report.

STEP 9 · Final report
  Output a short summary listing:
    - Files added (frontend design/* copied in)
    - Files modified (existing files re-skinned)
    - Features re-implemented from scratch in Acufy style (target had,
      source didn't)
    - Any feature you couldn't migrate cleanly and why

═══════════════════════════════════════════════════════════════
FONTS — index.html SETUP
═══════════════════════════════════════════════════════════════

Add to <head>:

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link
      href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400..900;1,400..900&family=DM+Sans:wght@400;500;600;700&family=DM+Mono:wght@400;500&display=swap"
      rel="stylesheet">

The CSS variables in globals.css already reference these families.

═══════════════════════════════════════════════════════════════
KEY DESIGN PRINCIPLES — KEEP THESE TIGHT
═══════════════════════════════════════════════════════════════

  ▸ Dark luxury aesthetic. Background is near-black (#0d0b08), accents
    are warm gold (#d4ac5c). Use `text-gold` sparingly — for CTAs,
    active states, and brand moments only.

  ▸ Typography hierarchy:
      Headings → font-display (Playfair Display, serif)
      Body → font-body (DM Sans)
      Labels, numbers, MLS IDs → font-mono (DM Mono, uppercase,
      letter-spaced)

  ▸ Borders are thin and subtle. Use `border-line` for neutral edges,
    `border-line-warm` for warm gold-tinted edges around active /
    hovered surfaces.

  ▸ Motion is calm and intentional. Use the easing curve [0.4, 0, 0.2, 1]
    everywhere. Stagger child elements into view rather than dropping
    them in at once. See lib/motion.ts presets.

  ▸ Icons: lucide-react only. Default size 16-20px. strokeWidth 1.5-1.8
    for thin elegant lines.

  ▸ Buttons: ALL primary CTAs are filled gold on dark bg. Secondary
    actions are bordered ghost buttons that warm up on hover.

  ▸ Light theme is supported via [data-theme="light"] on <html>. The
    `ThemeToggle` component handles this automatically.

  ▸ Hover lifts cards by 3px and warms the border. See `.acufy-card`.

  ▸ All numbers in UI use `font-mono` and `formatters.ts` helpers
    (formatPrice, formatBeds, formatBaths, formatSqft, etc.).

═══════════════════════════════════════════════════════════════
ANTI-PATTERNS — REJECT IF YOU SEE THESE
═══════════════════════════════════════════════════════════════

  ✗ Bright pure-white backgrounds. Use bg-bg or bg-card.
  ✗ Sans-serif headings. Headings are always Playfair (font-display).
  ✗ Drop shadows that feel "Material UI". Use shadow-card and
    shadow-float defined in tailwind.config.ts.
  ✗ Hard-coded color hex values inline. Always use Tailwind tokens
    that resolve to CSS variables so light theme works.
  ✗ Removing existing target functionality "because it doesn't fit".
    Re-skin it instead.
  ✗ "use client" directives in any new file.
  ✗ Importing from `next/*` anywhere.

═══════════════════════════════════════════════════════════════
START
═══════════════════════════════════════════════════════════════

Begin with Step 1. Output your inventory of the target project before
touching any file. After I confirm the inventory, proceed step by step,
checking in after each major page is re-skinned.

─── PROMPT END ───
```

---

## 📁 What's in this folder

| Folder | Contents |
|---|---|
| `design-system/` | `tailwind.config.ts`, `globals.css`, `postcss.config.js` — the design token layer |
| `setup/` | `theme-bootstrap.js`, `index-html-snippets.html` — drop-ins for the host app shell |
| `lib/` | `cn.ts`, `motion.ts`, `formatters.ts` — framework-agnostic utilities |
| `hooks/` | Zustand stores (`useAuthStore`, `useThemeStore`, `useFavoritesStore`, `useUIStore`) |
| `components/ui/` | Button, IconButton, Input, Badge, Tooltip, Toast, Modal, Skeleton, Checkbox, ThemeToggle |
| `components/layout/` | Navbar (already ported to react-router-dom), Footer |
| `components/property/` | FavoriteButton — example of a feature component using the store + UI |

---

## 🎨 Quick design language reference

| Token | Value | Use for |
|---|---|---|
| `bg` | `#0d0b08` | Page background |
| `bg-card` | `#1c1916` | Card surfaces |
| `bg-elevated` | `#24201b` | Modals, popovers, dropdowns |
| `text` | `#f5f1e8` | Primary text |
| `muted` | `#c4b9a6` | Secondary text |
| `dim` | `#8e8270` | Disabled, captions |
| `gold` | `#d4ac5c` | Brand accent, CTAs, active states |
| `line` | `rgba(255,240,220,0.14)` | Subtle borders |
| `line-warm` | `rgba(220,180,100,0.32)` | Active/hovered borders |

Light theme (toggled via `data-theme="light"` on `<html>`) inverts these to a cream/ivory palette with desaturated gold.

---

## ⚠️ Known target-project differences to watch for

If the target project uses any of these, the migration assistant must adapt accordingly:

- **Routing:** the Navbar assumes `react-router-dom` v6. If target uses Tanstack Router, Wouter, or React Location, swap the `<Link>` imports and route hook names.
- **State:** if the target has its own auth store, *don't* mount `useAuthStore`. Map the Navbar's `user` to whatever store/context the target uses.
- **Image library:** Acufy components use plain `<img>` after the port. If the target uses next/image, react-image, or a CDN image component, swap accordingly in PropertyCard.
- **Icon library:** if the target already has its own icons (Heroicons, Feather, custom SVG), keep using them — just match the size and stroke width conventions Acufy uses.
