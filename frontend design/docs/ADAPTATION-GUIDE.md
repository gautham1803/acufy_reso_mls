# Next.js → React Adaptation Guide

This is a quick-reference cheat sheet for the migrating assistant. The files in this package have already been adapted (no `"use client"`, no `next/*` imports). If you encounter any further Acufy source code outside this folder and need to port it, use the table below.

## Import swaps

| Next.js | React (react-router-dom v6) |
|---|---|
| `import Link from "next/link"` | `import { Link } from "react-router-dom"` |
| `<Link href="/path">` | `<Link to="/path">` |
| `import { usePathname } from "next/navigation"` | `const { pathname } = useLocation()` from `"react-router-dom"` |
| `import { useRouter } from "next/navigation"` | `const navigate = useNavigate()` from `"react-router-dom"` |
| `router.push("/x")` | `navigate("/x")` |
| `router.replace("/x")` | `navigate("/x", { replace: true })` |
| `import { useSearchParams } from "next/navigation"` | `const [searchParams] = useSearchParams()` from `"react-router-dom"` |
| `searchParams.get("q")` | `searchParams.get("q")` — same API ✓ |
| `import Image from "next/image"` | Plain `<img>` (or whatever the target uses) |
| `next/font/google` Font import | `<link>` to Google Fonts CDN in index.html |
| `cookies()` from `next/headers` | Remove — client-only auth |
| `"use client"` directive | Remove — no-op in React |
| `export const dynamic = "force-dynamic"` | Remove — no-op |
| `notFound()` from `next/navigation` | `throw new Response("Not Found", { status: 404 })` if using React Router data routers, else `navigate("/404")` |

## File path → route

Next.js auto-routes from `src/app/foo/page.tsx` → `/foo`. In React Router you declare routes explicitly:

```tsx
// src/main.tsx (or App.tsx)
import { createBrowserRouter, RouterProvider } from "react-router-dom";

const router = createBrowserRouter([
  {
    path: "/",
    element: <RootLayout />,
    children: [
      { index: true, element: <HomePage /> },
      { path: "search", element: <SearchPage /> },
      { path: "property/:id", element: <PropertyDetailPage /> },
      // ... etc.
    ],
  },
]);
```

For dynamic route params (`[id]` in Next.js):

```tsx
// Next.js:  export default function Page({ params }: { params: { id: string } }) { ... }
// React:
import { useParams } from "react-router-dom";
export default function Page() {
  const { id } = useParams<{ id: string }>();
  // ...
}
```

## Layout / nested routes

Next.js `layout.tsx` files wrap children. The React Router equivalent is an `<Outlet />`-rendering route element:

```tsx
import { Outlet } from "react-router-dom";

function RootLayout() {
  return (
    <>
      <Navbar />
      <main className="pt-16">
        <Outlet />
      </main>
      <Footer />
      <ToastViewport />
    </>
  );
}
```

## Data fetching

Next.js server components fetch on the server. In React, do this client-side:

- For one-shot fetches: plain `fetch()` in a `useEffect`.
- For lists / cached data: use the existing project's data library. If none, add **TanStack React Query** — the Acufy app already uses it.

```tsx
import { useQuery } from "@tanstack/react-query";

const { data, isLoading } = useQuery({
  queryKey: ["favorites"],
  queryFn: () => fetch("/api/favorites").then((r) => r.json()),
});
```

## API routes

Next.js `app/api/*/route.ts` files don't exist in plain React. The target project has its own backend already — **use that backend's endpoints**. Just change the `fetch()` URLs in copied components to match the target's API.

The included `useFavoritesStore` already accepts an `endpoint` override:

```ts
toggle: async (id, opts) => {
  const endpoint = opts?.endpoint ?? "/api/favorites";
  // ...
}
```

And `FavoriteButton`:

```tsx
<FavoriteButton propertyId={123} endpoint="/api/v2/wishlist" />
```

## Theme bootstrap

Next.js can run scripts before paint. In plain React, inline a tiny script in `index.html` `<head>` BEFORE any stylesheet links. The contents are in `frontend design/setup/theme-bootstrap.js`. This avoids a "flash of wrong theme" on reload.

## Common gotchas

1. **Hydration mismatch** is a Next.js concern. In a plain React SPA there is no SSR, so the `mounted` guard pattern used in `ThemeToggle.tsx` is technically unnecessary — but it doesn't hurt and makes the component safe to use in a future SSR setup.

2. **Class collisions**: if the target project also uses Tailwind, audit `tailwind.config.ts` for conflicting `theme.extend.colors` entries. CSS variables defined in `globals.css` will only apply where the variable name doesn't already exist.

3. **z-index**: Acufy uses `z-40` for the navbar, `z-50` for the mobile menu, `z-100` for modals/toasts. If the target uses different scales, normalize so the navbar stays above page content but below modals.

4. **Scroll padding**: navbar is `fixed`, so the layout main must have `pt-16` (or 64px) to avoid content sliding under it.
