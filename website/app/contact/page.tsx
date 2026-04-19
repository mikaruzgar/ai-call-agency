"use client";

import { useState, FormEvent } from "react";

type FormState = "idle" | "submitting" | "success" | "error";

export default function ContactPage() {
  const [state, setState] = useState<FormState>("idle");
  const [errorMsg, setErrorMsg] = useState("");

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setState("submitting");
    setErrorMsg("");

    const form = e.currentTarget;
    const data = {
      name: (form.elements.namedItem("name") as HTMLInputElement).value.trim(),
      email: (form.elements.namedItem("email") as HTMLInputElement).value.trim(),
      company: (form.elements.namedItem("company") as HTMLInputElement).value.trim(),
      phone: (form.elements.namedItem("phone") as HTMLInputElement).value.trim(),
      message: (form.elements.namedItem("message") as HTMLTextAreaElement).value.trim(),
    };

    try {
      const res = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });

      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.error ?? "Something went wrong. Please try again.");
      }

      setState("success");
    } catch (err: unknown) {
      setErrorMsg(err instanceof Error ? err.message : "Something went wrong.");
      setState("error");
    }
  }

  if (state === "success") {
    return (
      <div className="bg-navy min-h-screen pt-32 pb-24">
        <div className="section-container max-w-lg text-center">
          <div
            className="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6"
            style={{
              background: "rgba(0,102,255,0.15)",
              border: "1px solid rgba(0,102,255,0.3)",
              boxShadow: "0 0 24px rgba(0,102,255,0.2)",
            }}
          >
            <svg
              width="28"
              height="28"
              viewBox="0 0 24 24"
              fill="none"
              stroke="#60A5FA"
              strokeWidth="2"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M4.5 12.75l6 6 9-13.5"
              />
            </svg>
          </div>
          <h1 className="text-3xl font-bold mb-4" style={{ color: "#E8F0FF" }}>
            We&apos;ll be in touch
          </h1>
          <p className="text-lg leading-relaxed" style={{ color: "#8BA3CC" }}>
            Thanks for reaching out. We typically respond within a few hours
            during business hours (İstanbul time).
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-navy min-h-screen">
      {/* Hero */}
      <section
        className="relative pt-32 pb-16 overflow-hidden"
        style={{
          background:
            "radial-gradient(ellipse 60% 40% at 50% -10%, rgba(0,102,255,0.1) 0%, transparent 70%), #0A1628",
        }}
      >
        <div className="section-container text-center">
          <p
            className="text-xs font-semibold uppercase tracking-widest mb-4"
            style={{ color: "#4A6080" }}
          >
            Contact
          </p>
          <h1
            className="text-4xl sm:text-5xl font-extrabold mb-4"
            style={{ color: "#E8F0FF" }}
          >
            Book a Free Demo
          </h1>
          <p
            className="text-lg max-w-xl mx-auto"
            style={{ color: "#8BA3CC" }}
          >
            30 minutes. A live agent demo configured for your industry.
            No commitment, no sales pressure.
          </p>
        </div>
      </section>

      {/* Form + info */}
      <section className="py-16 pb-24">
        <div className="section-container">
          <div className="grid lg:grid-cols-5 gap-12 max-w-5xl mx-auto">
            {/* Left — info */}
            <div className="lg:col-span-2 space-y-8">
              <div>
                <h2
                  className="text-lg font-semibold mb-3"
                  style={{ color: "#E8F0FF" }}
                >
                  What happens after you submit
                </h2>
                <ol className="space-y-4">
                  {[
                    "We review your industry and use case",
                    "We configure a sample agent for you",
                    "We send a calendar link for a live 30-min demo",
                  ].map((step, i) => (
                    <li key={i} className="flex gap-3 text-sm">
                      <span
                        className="w-6 h-6 rounded-full flex-shrink-0 flex items-center justify-center text-xs font-bold mt-0.5"
                        style={{
                          background: "rgba(0,102,255,0.15)",
                          color: "#60A5FA",
                          border: "1px solid rgba(0,102,255,0.25)",
                        }}
                      >
                        {i + 1}
                      </span>
                      <span style={{ color: "#8BA3CC" }}>{step}</span>
                    </li>
                  ))}
                </ol>
              </div>

              <div
                className="rounded-xl p-5"
                style={{
                  background: "rgba(0,102,255,0.06)",
                  border: "1px solid rgba(0,102,255,0.15)",
                }}
              >
                <p
                  className="text-xs font-semibold uppercase tracking-widest mb-2"
                  style={{ color: "#4A6080" }}
                >
                  Based in Istanbul
                </p>
                <p className="text-sm" style={{ color: "#8BA3CC" }}>
                  We serve businesses across Turkey and the MENA region.
                  Demos available in Turkish and English.
                </p>
              </div>
            </div>

            {/* Right — form */}
            <div className="lg:col-span-3">
              <form
                onSubmit={handleSubmit}
                className="card space-y-5"
                noValidate
              >
                <div className="grid sm:grid-cols-2 gap-5">
                  <div>
                    <label
                      htmlFor="name"
                      className="block text-sm font-medium mb-1.5"
                      style={{ color: "#8BA3CC" }}
                    >
                      Full name <span style={{ color: "#0066FF" }}>*</span>
                    </label>
                    <input
                      id="name"
                      name="name"
                      type="text"
                      required
                      placeholder="Ahmet Yılmaz"
                      className="input-skeuo"
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="email"
                      className="block text-sm font-medium mb-1.5"
                      style={{ color: "#8BA3CC" }}
                    >
                      Email <span style={{ color: "#0066FF" }}>*</span>
                    </label>
                    <input
                      id="email"
                      name="email"
                      type="email"
                      required
                      placeholder="ahmet@company.com"
                      className="input-skeuo"
                    />
                  </div>
                </div>

                <div className="grid sm:grid-cols-2 gap-5">
                  <div>
                    <label
                      htmlFor="company"
                      className="block text-sm font-medium mb-1.5"
                      style={{ color: "#8BA3CC" }}
                    >
                      Company
                    </label>
                    <input
                      id="company"
                      name="company"
                      type="text"
                      placeholder="Your company name"
                      className="input-skeuo"
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="phone"
                      className="block text-sm font-medium mb-1.5"
                      style={{ color: "#8BA3CC" }}
                    >
                      Phone
                    </label>
                    <input
                      id="phone"
                      name="phone"
                      type="tel"
                      placeholder="+90 555 000 0000"
                      className="input-skeuo"
                    />
                  </div>
                </div>

                <div>
                  <label
                    htmlFor="message"
                    className="block text-sm font-medium mb-1.5"
                    style={{ color: "#8BA3CC" }}
                  >
                    Tell us about your business
                  </label>
                  <textarea
                    id="message"
                    name="message"
                    rows={4}
                    placeholder="Industry, number of calls per day, main use case..."
                    className="input-skeuo resize-none"
                  />
                </div>

                {state === "error" && (
                  <p
                    className="text-sm px-4 py-3 rounded-lg"
                    style={{
                      color: "#FCA5A5",
                      background: "rgba(239,68,68,0.08)",
                      border: "1px solid rgba(239,68,68,0.2)",
                    }}
                  >
                    {errorMsg}
                  </p>
                )}

                <button
                  type="submit"
                  disabled={state === "submitting"}
                  className="btn-primary w-full py-4 text-base"
                  style={{ opacity: state === "submitting" ? 0.7 : 1 }}
                >
                  {state === "submitting" ? "Sending…" : "Request Demo"}
                </button>

                <p className="text-xs text-center" style={{ color: "#4A6080" }}>
                  We respond within a few hours on business days.
                </p>
              </form>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
