import type { Metadata } from "next";
import "./globals.css";
import Navbar from "./components/Navbar";
import Footer from "./components/Footer";

export const metadata: Metadata = {
  title: "Markizu — AI Voice Agents for Your Business",
  description: "Your Business. Always On. AI voice agents that answer calls, qualify leads, and handle FAQs 24/7 — powered by Markizu.",
  metadataBase: new URL("https://markizu.com"),
  alternates: {
    canonical: "/",
  },
  openGraph: {
    title: "Markizu — AI Voice Agents for Your Business",
    description: "Your Business. Always On. AI voice agents that answer calls, qualify leads, and handle FAQs 24/7.",
    type: "website",
    url: "https://markizu.com",
    siteName: "Markizu",
    images: [
      {
        url: "/og-image.png",
        width: 1200,
        height: 630,
        alt: "Markizu — AI Voice Agents for Your Business",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "Markizu — AI Voice Agents for Your Business",
    description: "Your Business. Always On. AI voice agents that answer calls 24/7.",
    images: ["/og-image.png"],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased">
        <Navbar />
        <main>{children}</main>
        <Footer />
      </body>
    </html>
  );
}
