import { Link } from "react-router-dom";

/**
 * Bare-bones Acufy-styled footer. Adapt the link groups to the target
 * project's actual pages.
 */
const SECTIONS: Array<{ title: string; links: Array<{ label: string; to: string }> }> = [
  {
    title: "Buy",
    links: [
      { label: "Search homes", to: "/search?listing_type=sale" },
      { label: "New construction", to: "/new-construction" },
      { label: "Open houses", to: "/open-houses" },
    ],
  },
  {
    title: "Sell",
    links: [
      { label: "Sell with an agent", to: "/sell" },
      { label: "Sell by owner", to: "/sell/fsbo" },
      { label: "Home value", to: "/home-value" },
    ],
  },
  {
    title: "Resources",
    links: [
      { label: "Market reports", to: "/market" },
      { label: "Mortgage calculator", to: "/mortgage" },
      { label: "Find an agent", to: "/agents" },
    ],
  },
  {
    title: "Company",
    links: [
      { label: "About", to: "/about" },
      { label: "Privacy", to: "/privacy" },
      { label: "Terms", to: "/terms" },
    ],
  },
];

export function Footer() {
  return (
    <footer className="border-t border-line mt-24">
      <div className="max-w-page mx-auto px-5 md:px-8 py-12 grid grid-cols-2 md:grid-cols-4 gap-8">
        {SECTIONS.map((section) => (
          <div key={section.title}>
            <p className="text-label mb-4">{section.title}</p>
            <ul className="space-y-2">
              {section.links.map((l) => (
                <li key={l.to}>
                  <Link
                    to={l.to}
                    className="text-body-sm text-muted hover:text-gold transition-colors"
                  >
                    {l.label}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </div>
      <div className="border-t border-line">
        <div className="max-w-page mx-auto px-5 md:px-8 py-6 flex items-center justify-between flex-wrap gap-3">
          <p className="text-caption text-dim font-mono">
            © {new Date().getFullYear()} Acufy. All rights reserved.
          </p>
          <p className="text-caption text-dim font-mono">
            v1.0 · Real estate, reinvented.
          </p>
        </div>
      </div>
    </footer>
  );
}
