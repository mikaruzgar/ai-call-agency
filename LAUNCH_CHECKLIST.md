# AI Call Agency — Launch Checklist

Last updated: 2026-04-19  
Status: **24/7 SAFE FOR FIRST CLIENT** (pending Phase D live QA and production deploy)

---

## PHASE A — Pre-Deploy (do once, in order)

### Credentials
- [ ] Rotate Anthropic API key if it was ever committed to git
- [ ] Rotate Twilio credentials if they were ever committed to git
- [ ] Generate a strong NOOR_CHAT_TOKEN: `openssl rand -hex 32`
- [ ] Update NOOR_CHAT_TOKEN in both the server env AND `src/constants/proxyConfig.ts` in the Noor app

### Environment Variables — set ALL of these in your cloud provider
```
ENV=production
ANTHROPIC_API_KEY=<rotated key>
TWILIO_ACCOUNT_SID=<your account SID>
TWILIO_AUTH_TOKEN=<your auth token>
BASE_URL=https://<your-deployed-app-url>        # no trailing slash
DATABASE_URL=postgresql+asyncpg://<connection>  # Postgres for production
NOOR_CHAT_TOKEN=<generated secret>
LLM_MODEL=claude-haiku-4-5-20251001
LLM_TIMEOUT=4                           # must be < Twilio's 5 s webhook timeout
CLIENTS_DIR=./clients
```

### Database
- [ ] Provision a Postgres database (Railway: add a Postgres plugin; Render: add a Postgres service)
- [ ] Set DATABASE_URL to the Postgres connection string
- [ ] Note: tables are created automatically on startup (no migrations needed for v1 SQLite→Postgres)

---

## PHASE B — Deploy

### Option A: Railway (recommended — simpler, auto-deploys from git)

```bash
# 1. Install Railway CLI
npm install -g @railway/cli

# 2. Login
railway login

# 3. Create project and link repo
railway init
railway link

# 4. Set env vars (repeat for each variable above)
railway variables set ENV=production
railway variables set ANTHROPIC_API_KEY=sk-ant-...
railway variables set TWILIO_ACCOUNT_SID=AC...
railway variables set TWILIO_AUTH_TOKEN=...
railway variables set BASE_URL=https://<your-project>.railway.app
railway variables set DATABASE_URL=postgresql+asyncpg://...
railway variables set NOOR_CHAT_TOKEN=...

# 5. Deploy
railway up

# 6. Get your public URL
railway open
```

After first deploy, Railway assigns a URL like `https://ai-call-agency-production.up.railway.app`.
Set `BASE_URL` to that exact value.

### Option B: Render

```bash
# 1. Push repo to GitHub (required for Render)
# 2. Go to https://render.com → New → Web Service → connect GitHub repo
# 3. Render auto-detects render.yaml — confirm the settings
# 4. Set the "sync: false" env vars manually in the Render dashboard
# 5. Click Deploy
```

Render assigns a URL like `https://ai-call-agency.onrender.com`.
Set `BASE_URL` to that exact value.

**Railway vs Render — recommendation: Railway**
- Railway has zero cold-starts on the Starter plan ($5/month)
- Render free tier sleeps after 15 minutes of inactivity — fatal for a 24/7 call agency
- Railway's postgres plugin is one click
- Railway auto-deploys on git push with no config

---

## PHASE C — Twilio Console Configuration

After the app is deployed and BASE_URL is set:

For EACH client Twilio phone number:

1. Go to Twilio Console → Phone Numbers → Manage → Active Numbers
2. Click the number
3. Under "Voice & Fax" → "A Call Comes In":
   - Method: HTTP POST
   - URL: `https://<BASE_URL>/call/inbound?client_id=<client_id>`
4. Under "Call Status Changes":
   - Method: HTTP POST
   - URL: `https://<BASE_URL>/call/status?client_id=<client_id>`
5. Save

Verify Twilio can reach your endpoint:
```bash
curl -X POST https://<BASE_URL>/live
# Should return: {"status":"live"}
```

---

## PHASE D — Live Twilio QA (manual, required before client go-live)

These paths cannot be tested in-repo. Run them against the deployed production instance.

### D1 — Inbound Answer Flow
- [ ] Call the Twilio number
- [ ] Verify greeting plays correctly in the configured language
- [ ] Verify `<Gather>` opens (call does not hang up)
- [ ] Check logs: `[client_id/CA...] Inbound call from +...` appears

### D2 — AI Response Path
- [ ] Ask a general question
- [ ] Verify AI responds in the correct language within ~3 seconds
- [ ] Verify response is spoken correctly (TTS voice, language)
- [ ] Check DB: Turn rows created for user + assistant

### D3 — FAQ Handling
- [ ] Ask a question matching a configured FAQ
- [ ] Verify the answer matches the FAQ content
- [ ] Verify intent logged as `faq`

### D4 — Lead Capture Path
- [ ] Provide name/contact information mid-conversation
- [ ] Verify LLM returns `lead_capture` intent
- [ ] Check DB: Lead row created with correct fields

### D5 — Transfer / Human Handoff
- [ ] Ask to speak to a human (or trigger handoff phrase)
- [ ] Verify pre-transfer message plays
- [ ] Verify call is dialed to `handoff_number` in client config
- [ ] Check DB: `handoff_triggered=true` on the Call row

### D6 — Error / Fallback Path
- [ ] Stay silent for two consecutive prompts
- [ ] Verify fallback message plays and call ends or transfers
- [ ] Simulate LLM timeout (temporary): verify fallback message, call does not crash

### D7 — Status Callback
- [ ] End a call
- [ ] Check DB: `call.status = completed`, `call.ended_at` is set
- [ ] If n8n is configured: verify webhook payload received

### D8 — Twilio Signature Validation (production only)
- [ ] Set ENV=production in deployed env
- [ ] Make a raw curl POST to /call/inbound WITHOUT X-Twilio-Signature → must get 403
- [ ] Make a legit call via Twilio → must succeed

---

## PHASE E — Noor Chat Proxy QA

- [ ] Update `NOOR_CHAT_TOKEN` in `src/constants/proxyConfig.ts` to match server value
- [ ] Update `PROXY_URL` in `src/constants/proxyConfig.ts` to match BASE_URL + `/api/chat`
- [ ] Build and install Noor app
- [ ] Open Sohbet tab → send a message → verify response arrives
- [ ] Send 21 messages → verify session limit triggers (client-side guard)
- [ ] Verify bundle does NOT contain `ANTHROPIC_API_KEY`: `grep -r "ANTHROPIC" dist/`

---

## PHASE E2 — Monitoring (required before 24/7)

Railway has auto-restart on failure (`restartPolicyType = "ON_FAILURE"`). Add an external uptime monitor so you know when the app is down before your clients tell you.

### Option A: UptimeRobot (free tier)
1. Create account at uptimerobot.com
2. Add monitor → HTTP(S)
3. URL: `https://<BASE_URL>/ready`
4. Interval: 5 minutes
5. Alert contacts: your email/phone
6. Save

### Option B: Better Stack (free tier, better dashboards)
1. Create account at betterstack.com
2. New monitor → URL: `https://<BASE_URL>/ready`
3. Check interval: 3 minutes
4. Notification: email + SMS

### Why `/ready` not `/live`?
`/live` only checks if the process is up. `/ready` also checks DB connectivity. A live-but-broken DB means every call fails silently — you want to know about that.

---

## PHASE F — Adding a New Client

1. Create `clients/<client_id>.yaml` (copy `clients/acme_dental.yaml`)
2. Fill in: `name`, `greeting`, `system_prompt`, `faqs`, `handoff_number`, `voice`, `language`, `stt_language`
3. Provision a Twilio phone number for the client
4. Set the voice webhook + status callback URLs in Twilio Console (see Phase C)
5. Redeploy (or use `reload_client_config(client_id)` if you add an admin endpoint)
6. Run live QA (Phase D) on the new number

---

## Known Limitations (v1)

| Limitation | Impact | Mitigation |
|---|---|---|
| In-memory conversation state | Lost on restart; no horizontal scaling | Stale state TTL-GC added (6 h). Acceptable for single-instance. Migrate to Redis at 2+ workers |
| In-memory rate limiter (Noor chat) | Resets on restart | Acceptable for v1; migrate to Redis for scale |
| SQLite auto-create (no migrations) | Schema changes require manual intervention | Use Postgres from day 1; add Alembic before first schema change |
| Twilio sig validation skipped in dev | Dev environment has no auth | Never expose dev server to internet |
| No admin UI | Can't view calls/leads without DB access | Add after first paying client |
| n8n webhook no auth | Any caller can observe n8n is connected | Low risk; add Bearer token to webhook if needed |
| Single worker (--workers 1) | One concurrent LLM call at a time; second call waits | Async FastAPI + Anthropic async client: handles 10+ concurrent calls. Scale workers only when LLM latency is measured to be the bottleneck |

---

## Readiness Verdict

**24/7 SAFE FOR FIRST CLIENT** — pending Phase D (live Twilio QA).

### What was fixed (2026-04-19):
- **CRITICAL**: LLM timeout reduced 6 s → 4 s (was exceeding Twilio's 5 s webhook deadline)
- **CRITICAL**: Removed FK constraint from `Call.client_id` (was a fatal error on PostgreSQL)
- **SECURITY**: Twilio auth bypass when `TWILIO_AUTH_TOKEN` missing → now hard 403
- **SECURITY**: `BASE_URL` missing in production → now hard startup error (not warning)
- **OPERATIONAL**: Added TTL-based GC for stale conversation states (prevents memory leak on crashed calls)
- **NOISE**: Cleared placeholder n8n/handoff URLs from `acme_dental.yaml`

### What is still deferred (acceptable until first paying client):
- No Postgres migration (Alembic) — acceptable since DB is fresh on every new deploy
- No monitoring/alerting — add UptimeRobot/Better Stack before go-live (Phase E2)
- No admin UI — query DB directly until second client
- Live phone call flow (Phase D) — must be done manually
