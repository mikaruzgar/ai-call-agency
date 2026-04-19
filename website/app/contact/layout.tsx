import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Book a Demo — Markizu AI Voice Agents",
  description: "See Markizu in action. Book a 20-minute demo and watch an AI voice agent handle a real call for your business.",
  alternates: {
    canonical: "/contact",
  },
  openGraph: {
    title: "Book a Demo — Markizu AI Voice Agents",
    description: "See Markizu in action. Book a 20-minute demo for your business.",
    url: "https://markizu.com/contact",
  },
};

export default function ContactLayout({ children }: { children: React.ReactNode }) {
  return <>{children}</>;
}
