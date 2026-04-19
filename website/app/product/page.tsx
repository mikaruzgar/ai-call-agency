import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Product — Markizu AI Voice Agents",
  description: "See how Markizu AI voice agents handle inbound calls, qualify leads, and integrate with your existing tools — 24/7 without hiring.",
  alternates: {
    canonical: "/product",
  },
  openGraph: {
    title: "Product — Markizu AI Voice Agents",
    description: "See how Markizu AI voice agents handle inbound calls, qualify leads, and integrate with your existing tools.",
    url: "https://markizu.com/product",
  },
};

const features = [
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
        <path strokeLinecap="round" strokeLinejoin="round" d="M2.25 6.75c0 8.284 6.716 15 15 15h2.25a2.25 2.25 0 002.25-2.25v-1.372c0-.516-.351-.966-.852-1.091l-4.423-1.106c-.44-.11-.902.055-1.173.417l-.97 1.293c-.282.376-.769.542-1.21.38a12.035 12.035 0 01-7.143-7.143c-.162-.441.004-.928.38-1.21l1.293-.97c.363-.271.527-.734.417-1.173L6.963 3.102a1.125 1.125 0 00-1.091-.852H4.5A2.25 2.25 0 002.25 4.5v2.25z" />
      </svg>
    ),
    title: "Inbound call handling",
    body: "Picks up every call in under one second. Greets callers with a natural, human-sounding voice configured for your brand.",
  },
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
        <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12c0 1.268-.63 2.39-1.593 3.068a3.745 3.745 0 01-1.043 3.296 3.745 3.745 0 01-3.296 1.043A3.745 3.745 0 0112 21c-1.268 0-2.39-.63-3.068-1.593a3.745 3.745 0 01-3.296-1.043 3.745 3.745 0 01-1.043-3.296A3.745 3.745 0 013 12c0-1.268.63-2.39 1.593-3.068a3.745 3.745 0 011.043-3.296 3.745 3.745 0 013.296-1.043A3.745 3.745 0 0112 3c1.268 0 2.39.63 3.068 1.593a3.745 3.745 0 013.296 1.043 3.745 3.745 0 011.043 3.296A3.745 3.745 0 0121 12z" />
      </svg>
    ),
    title: "Lead qualification",
    body: "Asks structured questions, scores the lead, and hands off to your team only when the caller matches your criteria.",
  },
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
        <path strokeLinecap="round" strokeLinejoin="round" d="M8.625 12a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H8.25m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0H12m4.125 0a.375.375 0 11-.75 0 .375.375 0 01.75 0zm0 0h-.375M21 12c0 4.556-4.03 8.25-9 8.25a9.764 9.764 0 01-2.555-.337A5.972 5.972 0 015.41 20.97a5.969 5.969 0 01-.474-.065 4.48 4.48 0 00.978-2.025c.09-.457-.133-.901-.467-1.226C3.93 16.178 3 14.189 3 12c0-4.556 4.03-8.25 9-8.25s9 3.694 9 8.25z" />
      </svg>
    ),
    title: "FAQ handling",
    body: "Answers your most common questions instantly from a curated knowledge base — no hallucination, no guessing.",
  },
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
        <path strokeLinecap="round" strokeLinejoin="round" d="M7.5 21L3 16.5m0 0L7.5 12M3 16.5h13.5m0-13.5L21 7.5m0 0L16.5 12M21 7.5H7.5" />
      </svg>
    ),
    title: "Human transfer",
    body: "When a caller needs a human, the agent transfers the call instantly — with a full context handoff to your team.",
  },
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
        <path strokeLinecap="round" strokeLinejoin="round" d="M3 13.125C3 12.504 3.504 12 4.125 12h2.25c.621 0 1.125.504 1.125 1.125v6.75C7.5 20.496 6.996 21 6.375 21h-2.25A1.125 1.125 0 013 19.875v-6.75zM9.75 8.625c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125v11.25c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 01-1.125-1.125V8.625zM16.5 4.125c0-.621.504-1.125 1.125-1.125h2.25C20.496 3 21 3.504 21 4.125v15.75c0 .621-.504 1.125-1.125 1.125h-2.25a1.125 1.125 0 01-1.125-1.125V4.125z" />
      </svg>
    ),
    title: "Call analytics",
    body: "Every call logged. Duration, intent, outcome, and full transcript — searchable and exportable from your dashboard.",
  },
  {
    icon: (
      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
        <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 16.875h3.375m0 0h3.375m-3.375 0V13.5m0 3.375v3.375M6 10.5h2.25a2.25 2.25 0 002.25-2.25V6a2.25 2.25 0 00-2.25-2.25H6A2.25 2.25 0 003.75 6v2.25A2.25 2.25 0 006 10.5zm0 9.75h2.25A2.25 2.25 0 0010.5 18v-2.25a2.25 2.25 0 00-2.25-2.25H6a2.25 2.25 0 00-2.25 2.25V18A2.25 2.25 0 006 20.25zm9.75-9.75H18a2.25 2.25 0 002.25-2.25V6A2.25 2.25 0 0018 3.75h-2.25A2.25 2.25 0 0013.5 6v2.25a2.25 2.25 0 002.25 2.25z" />
      </svg>
    ),
    title: "CRM & n8n integration",
    body: "Push lead data, transcripts, and outcomes to your CRM, Slack, or email via n8n webhooks — automatically after every call.",
  },
];

const techStack = [
  { name: "Twilio Voice", role: "Telephony & STT" },
  { name: "Amazon Polly Neural", role: "Natural TTS voices" },
  { name: "Anthropic Claude", role: "Intent & conversation AI" },
  { name: "FastAPI", role: "Reliable backend" },
  { name: "PostgreSQL", role: "Call records & leads" },
  { name: "n8n", role: "Workflow automation" },
];

const differentiators = [
  {
    us: "Live in hours",
    them: "Weeks of integration",
  },
  {
    us: "One YAML config per client",
    them: "Custom code per deployment",
  },
  {
    us: "Turkish + English, day one",
    them: "English-only tools",
  },
  {
    us: "Transparent per-call pricing",
    them: "Opaque enterprise contracts",
  },
  {
    us: "Your number, your brand",
    them: "Vendor-branded experience",
  },
];

export default function ProductPage() {
  return (
    <div className="bg-navy">
      {/* Hero */}
      <section
        className="relative pt-32 pb-20 overflow-hidden"
        style={{
          background:
            "radial-gradient(ellipse 60% 40% at 50% -10%, rgba(0,102,255,0.12) 0%, transparent 70%), #0A1628",
        }}
      >
        <div className="section-container text-center">
          <p
            className="text-xs font-semibold uppercase tracking-widest mb-4"
            style={{ color: "#4A6080" }}
          >
            Product
          </p>
          <h1
            className="text-4xl sm:text-5xl lg:text-6xl font-extrabold leading-tight mb-6 tracking-tight"
            style={{ color: "#E8F0FF" }}
          >
            One platform.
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
              Every call handled.
            </span>
          </h1>
          <p
            className="text-lg max-w-2xl mx-auto leading-relaxed"
            style={{ color: "#8BA3CC" }}
          >
            Markizu is a fully managed AI voice agent platform. We configure,
            deploy, and maintain your agent — you get the calls answered and the
            leads delivered.
          </p>
        </div>
      </section>

      {/* Features */}
      <section className="py-24">
        <div className="section-container">
          <div className="text-center mb-16">
            <h2
              className="text-3xl sm:text-4xl font-bold mb-4"
              style={{ color: "#E8F0FF" }}
            >
              Everything your phone needs to do
            </h2>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((f) => (
              <div
                key={f.title}
                className="card transition-all duration-200 cursor-default"
              >
                <div
                  className="w-10 h-10 rounded-lg flex items-center justify-center mb-4 flex-shrink-0"
                  style={{
                    background: "rgba(0,102,255,0.12)",
                    border: "1px solid rgba(0,102,255,0.2)",
                    color: "#60A5FA",
                    boxShadow: "inset 0 1px 0 rgba(255,255,255,0.08)",
                  }}
                >
                  {f.icon}
                </div>
                <h3
                  className="text-base font-semibold mb-2"
                  style={{ color: "#E8F0FF" }}
                >
                  {f.title}
                </h3>
                <p
                  className="text-sm leading-relaxed"
                  style={{ color: "#8BA3CC" }}
                >
                  {f.body}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How a call works — deep dive */}
      <section
        className="py-24"
        style={{
          background:
            "linear-gradient(180deg, #0A1628 0%, #0D1F3C 50%, #0A1628 100%)",
        }}
      >
        <div className="section-container">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            <div>
              <p
                className="text-xs font-semibold uppercase tracking-widest mb-4"
                style={{ color: "#4A6080" }}
              >
                Under the hood
              </p>
              <h2
                className="text-3xl sm:text-4xl font-bold mb-6"
                style={{ color: "#E8F0FF" }}
              >
                What happens in the first second of a call
              </h2>
              <div className="space-y-6">
                {[
                  {
                    ms: "0ms",
                    event: "Call received",
                    detail:
                      "Twilio routes the call to Markizu. Your agent answers before the caller hears a second ring.",
                  },
                  {
                    ms: "200ms",
                    event: "Greeting played",
                    detail:
                      "Amazon Polly Neural voice delivers your branded greeting in natural speech.",
                  },
                  {
                    ms: "Continuous",
                    event: "Speech-to-text",
                    detail:
                      "Every utterance is transcribed in real time and passed to Claude for intent analysis.",
                  },
                  {
                    ms: "< 1s",
                    event: "AI response",
                    detail:
                      "Claude determines intent, selects the right response, and Polly speaks it back — the caller hears no lag.",
                  },
                  {
                    ms: "End of call",
                    event: "Lead delivered",
                    detail:
                      "Full transcript + structured lead data pushed to your CRM or Slack via n8n.",
                  },
                ].map((step) => (
                  <div key={step.ms} className="flex gap-4">
                    <div
                      className="w-16 flex-shrink-0 text-xs font-mono font-bold pt-0.5"
                      style={{ color: "#0066FF" }}
                    >
                      {step.ms}
                    </div>
                    <div>
                      <p
                        className="text-sm font-semibold"
                        style={{ color: "#E8F0FF" }}
                      >
                        {step.event}
                      </p>
                      <p
                        className="text-sm leading-relaxed mt-1"
                        style={{ color: "#8BA3CC" }}
                      >
                        {step.detail}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Tech stack */}
            <div className="card">
              <p
                className="text-xs font-semibold uppercase tracking-widest mb-6"
                style={{ color: "#4A6080" }}
              >
                Technology stack
              </p>
              <div className="space-y-3">
                {techStack.map((t) => (
                  <div
                    key={t.name}
                    className="flex items-center justify-between py-3 px-4 rounded-lg"
                    style={{
                      background: "rgba(0,0,0,0.2)",
                      border: "1px solid rgba(255,255,255,0.04)",
                      boxShadow: "inset 0 1px 2px rgba(0,0,0,0.4)",
                    }}
                  >
                    <span
                      className="text-sm font-medium"
                      style={{ color: "#E8F0FF" }}
                    >
                      {t.name}
                    </span>
                    <span
                      className="text-xs"
                      style={{ color: "#4A6080" }}
                    >
                      {t.role}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Comparison */}
      <section className="py-24">
        <div className="section-container max-w-3xl">
          <div className="text-center mb-16">
            <h2
              className="text-3xl sm:text-4xl font-bold mb-4"
              style={{ color: "#E8F0FF" }}
            >
              Why Markizu over the alternatives
            </h2>
          </div>

          <div
            className="rounded-xl overflow-hidden"
            style={{
              border: "1px solid rgba(255,255,255,0.06)",
              boxShadow: "0 4px 24px rgba(0,0,0,0.5)",
            }}
          >
            {/* Header row */}
            <div
              className="grid grid-cols-2 py-3 px-6 text-xs font-semibold uppercase tracking-widest"
              style={{
                background: "#081220",
                borderBottom: "1px solid rgba(255,255,255,0.06)",
                color: "#4A6080",
              }}
            >
              <span>Markizu</span>
              <span>Traditional alternatives</span>
            </div>

            {differentiators.map((d, i) => (
              <div
                key={i}
                className="grid grid-cols-2 py-4 px-6 gap-4"
                style={{
                  background: i % 2 === 0 ? "rgba(0,0,0,0.15)" : "transparent",
                  borderBottom:
                    i < differentiators.length - 1
                      ? "1px solid rgba(255,255,255,0.04)"
                      : undefined,
                }}
              >
                <div className="flex items-center gap-2">
                  <span
                    className="w-4 h-4 rounded-full flex-shrink-0 flex items-center justify-center text-xs"
                    style={{
                      background: "rgba(0,102,255,0.15)",
                      color: "#60A5FA",
                    }}
                  >
                    ✓
                  </span>
                  <span className="text-sm" style={{ color: "#E8F0FF" }}>
                    {d.us}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <span
                    className="w-4 h-4 rounded-full flex-shrink-0 flex items-center justify-center text-xs"
                    style={{
                      background: "rgba(255,255,255,0.04)",
                      color: "#4A6080",
                    }}
                  >
                    ✗
                  </span>
                  <span className="text-sm" style={{ color: "#4A6080" }}>
                    {d.them}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section
        className="py-24"
        style={{
          background:
            "linear-gradient(135deg, rgba(0,102,255,0.08) 0%, rgba(0,102,255,0.03) 100%)",
          borderTop: "1px solid rgba(0,102,255,0.1)",
        }}
      >
        <div className="section-container text-center">
          <h2
            className="text-3xl sm:text-4xl font-bold mb-4"
            style={{ color: "#E8F0FF" }}
          >
            See it live in 30 minutes
          </h2>
          <p
            className="text-lg mb-8 max-w-xl mx-auto"
            style={{ color: "#8BA3CC" }}
          >
            We&apos;ll demo a real agent answering real calls — configured for your
            industry, in your language.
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
