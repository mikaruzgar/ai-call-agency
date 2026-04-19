import Link from "next/link";

const footerLinks = [
  { href: "/", label: "Home" },
  { href: "/product", label: "Product" },
  { href: "/contact", label: "Contact" },
];

export default function Footer() {
  return (
    <footer
      className="mt-24"
      style={{
        background: "linear-gradient(180deg, #060F1E 0%, #030810 100%)",
        borderTop: "1px solid rgba(255,255,255,0.06)",
      }}
    >
      <div className="section-container py-12">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-8">
          {/* Brand */}
          <div className="flex flex-col gap-2">
            <span
              className="text-2xl font-bold"
              style={{
                background: "linear-gradient(135deg, #60A5FA 0%, #0066FF 60%, #A78BFA 100%)",
                WebkitBackgroundClip: "text",
                WebkitTextFillColor: "transparent",
                backgroundClip: "text",
              }}
            >
              Markizu
            </span>
            <p className="text-sm" style={{ color: "#4A6080" }}>
              Your Business. Always On.
            </p>
            <p className="text-sm mt-1" style={{ color: "#4A6080" }}>
              İstanbul, Turkey
            </p>
          </div>

          {/* Nav links */}
          <nav>
            <ul className="flex flex-wrap gap-x-6 gap-y-2">
              {footerLinks.map((link) => (
                <li key={link.href}>
                  <Link
                    href={link.href}
                    className="text-sm transition-colors duration-150 hover:text-ink-primary"
                    style={{ color: "#4A6080" }}
                  >
                    {link.label}
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        </div>

        <hr className="divider my-8" />

        <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-xs" style={{ color: "#4A6080" }}>
            © {new Date().getFullYear()} Markizu. All rights reserved.
          </p>
          <p className="text-xs" style={{ color: "#4A6080" }}>
            AI voice automation · İstanbul
          </p>
        </div>
      </div>
    </footer>
  );
}
