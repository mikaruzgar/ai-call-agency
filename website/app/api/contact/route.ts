import { NextRequest, NextResponse } from "next/server";

interface ContactPayload {
  name: string;
  email: string;
  company?: string;
  phone?: string;
  message?: string;
}

function isValidEmail(email: string): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

export async function POST(req: NextRequest) {
  let body: unknown;
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid request body" }, { status: 400 });
  }

  const payload = body as ContactPayload;

  if (!payload.name || typeof payload.name !== "string" || payload.name.trim().length < 2) {
    return NextResponse.json({ error: "Name is required" }, { status: 422 });
  }

  if (!payload.email || typeof payload.email !== "string" || !isValidEmail(payload.email.trim())) {
    return NextResponse.json({ error: "A valid email is required" }, { status: 422 });
  }

  const lead = {
    name: payload.name.trim(),
    email: payload.email.trim(),
    company: payload.company?.trim() ?? "",
    phone: payload.phone?.trim() ?? "",
    message: (payload.message?.trim() ?? "").slice(0, 1000),
    ts: new Date().toISOString(),
  };

  console.log("[contact] New demo request", lead);

  const webhookUrl = process.env.CONTACT_WEBHOOK_URL;
  if (webhookUrl) {
    try {
      const res = await fetch(webhookUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(lead),
      });
      if (!res.ok) {
        console.error("[contact] Webhook delivery failed", res.status);
      }
    } catch (err) {
      console.error("[contact] Webhook error", err);
    }
  }

  return NextResponse.json({ ok: true }, { status: 200 });
}
