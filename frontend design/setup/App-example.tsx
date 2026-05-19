/**
 * Reference root component showing how to wire up the Acufy design package
 * in a plain React + Vite + React Router app.
 *
 * The migrating assistant should ADAPT this — do not just paste over the
 * target's existing root. Pull only the bits that aren't already wired up.
 */

import { BrowserRouter, Outlet, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

import { Navbar } from "./components/layout/Navbar";
import { Footer } from "./components/layout/Footer";
import { ToastViewport } from "./components/ui/Toast";
import { TooltipProvider } from "./components/ui/Tooltip";

// Replace these with the target project's actual page components.
function HomePage()      { return <div className="max-w-page mx-auto px-8 py-12"><h1 className="text-h1 font-display">Home</h1></div>; }
function SearchPage()    { return <div className="max-w-page mx-auto px-8 py-12"><h1 className="text-h1 font-display">Search</h1></div>; }
function NotFoundPage()  { return <div className="max-w-page mx-auto px-8 py-12"><h1 className="text-h1 font-display">404</h1></div>; }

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

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60_000,
      gcTime: 30 * 60_000,
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <TooltipProvider>
        <BrowserRouter>
          <Routes>
            <Route element={<RootLayout />}>
              <Route index element={<HomePage />} />
              <Route path="search" element={<SearchPage />} />
              {/* ...add all target project's routes here, keep their existing components */}
              <Route path="*" element={<NotFoundPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </TooltipProvider>
    </QueryClientProvider>
  );
}
