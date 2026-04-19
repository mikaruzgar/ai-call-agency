import Link from "next/link";

const stats = [
  { value: "24/7", label: "Always available" },
  { value: "<1s", label: "Response time" },
  { value: "100%", label: "Calls answered" },
  { value: "0", label: "Staff required" },
];

const howItWorks = [
  {
    step: "01",
    title: "We configure your agent",
    body: "We map your FAQs, business hours, and workflows into a config. Done in hours, not weeks.",
  },
  {
    step: "02",
    title: "Your number goes live",
    body: "Point your Twilio number at Markizu. Every inbound call is handled instantly by your AI agent.",
  },
  {
    step: "03",
    title: "Leads qualify themselves",
    body: "The agent asks the right questions, extracts key info, and escalates hot leads to your team.",
  },
  {
    step: "04",
    title: "You review the data",
    body: "Every call is logged. Transcripts, lead scores, and summaries land in your CRM automatically.",
  },
];

const useCases = [
  {
    icon: "🦷",
    industry: "Dental Clinics",
    title: "Never miss a patient",
    body: "Book appointments, answer insurance questions, handle cancellations — while your staff focuses on patients in the chair.",
  },
  {
    icon: "🏡",
    industry: "Real Estate",
    title: "Qualify every lead",
    body: "Capture buyer intent, budget, and timeline from every inquiry. Only warm leads reach your agents.",
  },
  {
    icon: "⚖️",
    industry: "Law Firms",
    title: "Intake while you work",
    body: "Collect case details, check conflicts, and schedule consultations without anyone picking up the phone.",
  },
  {
    icon: "🔧",
    industry: "Home Services",
    title: "Book jobs automatically",
    body: "Handle service requests, dispatch queries, and follow-ups 24/7. More jobs booked, fewer calls missed.",
  },
];

const testimonials = [
  {
    quote: "We went from missing 40% of after-hours calls to answering every single one. Three new clients in the first week.",
    name: "Dr. A. Yılmaz",
    role: "Dental Clinic Owner, İstanbul",
  },
  {
    quote: "Setup took one afternoon. The agent sounds natural, qualifies leads correctly, and my team only talks to people who are ready to buy.",
    name: "M. Kaya",
    role: "Real Estate Agency, Ankara",
  },
];

export default function HomePage() {
  return (
    <div className="bg-navy">
      {/* Hero */}
      <section
        className="relative pt-32 pb-24 overflow-hidden"
        style={{
          background:
            "radial-gradient(ellipse 80% 50% at 50% -10%, rgba(0,102,255,0.15) 0%, transparent 70%), #0A1628",
        }}
      >
        <div
          className="absolute top-0 left-1/2 -translate-x-1/2 w-[600px] h-[300px] pointer-events-none"
          style={{
            background:
              "radial-gradient(ellipse, rgba(0,102,255,0.12) 0%, transparent 70%)",
            filter: "blur(40px)",
          }}
          aria-hidden="true"
        />

        <div className="section-container relative z-10 text-center">
          <div
            className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full text-xs font-semibold uppercase tracking-widest mb-8"
            style={{
              background: "rgba(0,102,255,0.1)",
              border: "1px solid rgba(0,102,255,0.25)",
              color: "#60A5FA",
              boxShadow: "0 0 12px rgba(0,102,255,0.15)",
            }}
          >
            <span
              className="w-1.5 h-1.5 rounded-full animate-pulse"
              style={{ background: "#0066FF" }}
            />
            AI Voice Agents · Powered by Claude
          </div>

          <h1 className="text-5xl sm:text-6xl lg:text-7xl font-extrabold leading-tight mb-6 tracking-tight">
            <span style={{ color: "#E8F0FF" }}>Your Business.</span>
            <br />
            <span
              style={{
                background:
                  "linear-gradient(135deg, #60A5FA 0%, #0066FF 50%, #A78BFA 100%)",
                WebkitBackgroundClip: "text",
                WebkitTextFillColor: "transparent",
                backgroundClip: "text",
              }}
            >
              Always On.
            </span>
          </h1>

          <p
            className="text-lg sm:text-xl max-w-2xl mx-auto mb-10 leading-relaxed"
            style={{ color: "#8BA3CC" }}
          >
            AI voice agents that answer every call, qualify every lead, and handle
            every FAQ — 24 hours a day, 7 days a week, without adding headcount.
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <Link href="/contact" className="btn-primary text-base px-10 py-4">
              Book a Free Demo
            </Link>
            <Link href="/product" className="btn-ghost text-base px-10 py-4">
              See How It Works
            </Link>
          </div>

          <p className="mt-6 text-sm" style={{ color: "#4A6080" }}>
            İstanbul merkezli · Türkçe ve İngilizce destek
          </p>
        </div>
      </section>

      {/* Stats bar */}
      <section
        className="py-8 border-y"
        style={{
          borderColor: "rgba(255,255,255,0.06)",
          background: "linear-gradient(135deg, #0D1F3C 0%, #0A1628 100%)",
        }}
      >
        <div className="section-container">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {stats.map((s) => (
              <div key={s.label} className="text-center">
                <p className="text-3xl font-bold" style={{ color: "#0066FF" }}>
                  {s.value}
                </p>
                <p className="text-sm mt-1" style={{ color: "#8BA3CC" }}>
                  {s.label}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="py-24">
        <div className="section-container">
          <div className="text-center mb-16">
            <h2
              className="text-3xl sm:text-4xl font-bold mb-4"
              style={{ color: "#E8F0FF" }}
            >
              Live in one day
            </h2>
            <p
              className="text-lg max-w-xl mx-auto"
              style={{ color: "#8BA3CC" }}
            >
              No custom development. No months of integration. One afternoon to
              configure, one click to deploy.
            </p>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {howItWorks.map((item) => (
              <div
                key={item.step}
                className="card transition-all duration-200 cursor-default"
              >
                <span
                  className="text-4xl font-black block mb-4"
                  style={{ color: "rgba(0,102,255,0.3)" }}
                >
                  {item.step}
                </span>
                <h3
                  className="text-base font-semibold mb-2"
                  style={{ color: "#E8F0FF" }}
                >
                  {item.title}
                </h3>
                <p
                  className="text-sm leading-relaxed"
                  style={{ color: "#8BA3CC" }}
                >
                  {item.body}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Use cases */}
      <section
        className="py-24"
        style={{
          background:
            "linear-gradient(180deg, #0A1628 0%, #0D1F3C 50%, #0A1628 100%)",
        }}
      >
        <div className="section-container">
          <div className="text-center mb-16">
            <h2
              className="text-3xl sm:text-4xl font-bold mb-4"
              style={{ color: "#E8F0FF" }}
            >
              Built for businesses that can&apos;t afford to miss a call
            </h2>
            <p
              className="text-lg max-w-xl mx-auto"
              style={{ color: "#8BA3CC" }}
            >
              Every missed call is a missed opportunity. Markizu agents handle
              them all.
            </p>
          </div>

          <div className="grid sm:grid-cols-2 gap-6">
            {useCases.map((uc) => (
              <div
                key={uc.industry}
                className="card transition-all duration-200 cursor-default"
              >
                <div className="flex items-start gap-4">
                  <span
                    className="text-3xl flex-shrink-0"
                    role="img"
                    aria-label={uc.industry}
                  >
                    {uc.icon}
                  </span>
                  <div>
                    <p
                      className="text-xs font-semibold uppercase tracking-widest mb-1"
                      style={{ color: "#4A6080" }}
                    >
                      {uc.industry}
                    </p>
                    <h3
                      className="text-lg font-semibold mb-2"
                      style={{ color: "#E8F0FF" }}
                    >
                      {uc.title}
                    </h3>
                    <p
                      className="text-sm leading-relaxed"
                      style={{ color: "#8BA3CC" }}
                    >
                      {uc.body}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Testimonials */}
      <section className="py-24">
        <div className="section-container">
          <div className="text-center mb-16">
            <h2
              className="text-3xl sm:text-4xl font-bold mb-4"
              style={{ color: "#E8F0FF" }}
            >
              Results our clients see
            </h2>
          </div>

          <div className="grid md:grid-cols-2 gap-6 max-w-4xl mx-auto">
            {testimonials.map((t, i) => (
              <figure
                key={i}
                className="card"
                style={{ borderLeft: "3px solid rgba(0,102,255,0.4)" }}
              >
                <blockquote
                  className="text-base leading-relaxed mb-4"
                  style={{ color: "#C8D8F0" }}
                >
                  &ldquo;{t.quote}&rdquo;
                </blockquote>
                <figcaption>
                  <p
                    className="text-sm font-semibold"
                    style={{ color: "#E8F0FF" }}
                  >
                    {t.name}
                  </p>
                  <p className="text-xs mt-0.5" style={{ color: "#4A6080" }}>
                    {t.role}
                  </p>
                </figcaption>
              </figure>
            ))}
          </div>
        </div>
      </section>

      {/* Final CTA */}
      <section
        className="py-24"
        style={{
          background:
            "linear-gradient(135deg, rgba(0,102,255,0.08) 0%, rgba(0,102,255,0.03) 100%)",
          borderTop: "1px solid rgba(0,102,255,0.1)",
          borderBottom: "1px solid rgba(0,102,255,0.1)",
        }}
      >
        <div className="section-container text-center">
          <h2
            className="text-3xl sm:text-4xl font-bold mb-4"
            style={{ color: "#E8F0FF" }}
          >
            Ready to stop missing calls?
          </h2>
          <p
            className="text-lg mb-8 max-w-xl mx-auto"
            style={{ color: "#8BA3CC" }}
          >
            Book a 30-minute demo. We&apos;ll show you a live agent configured for
            your industry — no commitment, no sales pressure.
          </p>
          <Link
            href="/contact"
            className="btn-primary text-base px-12 py-4 inline-flex"
          >
            Book a Free Demo
          </Link>
        </div>
      </section>
    </div>
  );
}
