# AI Call Agency

Reusable AI inbound call platform. One backend, one YAML config file per client.
Answers calls, qualifies leads, handles FAQs, and transfers to humans — 24/7.

## Stack

- **FastAPI** — core backend, TwiML generation, LLM orchestration
- **Twilio** — telephony, STT (Gather), TTS (Polly Neural voices)
- **Anthropic Claude** — intent detection, conversation, lead extraction
- **SQLite (dev) / Postgres (prod)** — call records, turns, leads
- **n8n** — optional post-call webhooks (CRM, Slack, email)

## Quickstart

```bash
# 1. Create and activate virtual environment
python -m venv .venv && source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env — set ANTHROPIC_API_KEY at minimum

# 4. Run
uvicorn app.main:app --reload --port 8000
```

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | **Yes** | Claude API key |
| `ENV` | Yes | `development` or `production` |
| `BASE_URL` | Production | Public URL, e.g. `https://your-app.railway.app` — required for correct Twilio callback URLs and signature validation |
| `TWILIO_ACCOUNT_SID` | Production | Twilio account SID |
| `TWILIO_AUTH_TOKEN` | Production | Twilio auth token (enables signature validation) |
| `DATABASE_URL` | Yes | SQLite for dev, Postgres for prod |
| `NOOR_CHAT_TOKEN` | If using Noor | Shared secret for Noor chat proxy |
| `LLM_MODEL` | No | Default: `claude-haiku-4-5-20251001` |
| `LLM_TIMEOUT` | No | LLM response timeout in seconds (default: 6) |
| `CLIENTS_DIR` | No | Path to YAML configs (default: `./clients`) |

## Endpoints

| Method | Path | Description |
|---|---|---|
| POST | `/call/inbound?client_id=X` | Twilio inbound call entry |
| POST | `/call/gather?client_id=X` | STT result + LLM response |
| POST | `/call/status?client_id=X` | Call end status callback |
| POST | `/call/transfer?client_id=X` | Manual human transfer |
| POST | `/api/chat` | Noor app chat proxy |
| GET | `/live` | Liveness probe |
| GET | `/ready` | Readiness probe (DB check) |
| GET | `/health` | Basic health check |

## Adding a Client

1. Create `clients/<client_id>.yaml` (copy `clients/acme_dental.yaml`)
2. Set: `name`, `greeting`, `system_prompt`, `faqs`, `handoff_number`, `voice`, `language`
3. In Twilio Console, set the number's webhooks:
   - Voice: `https://<BASE_URL>/call/inbound?client_id=<client_id>`
   - Status callback: `https://<BASE_URL>/call/status?client_id=<client_id>`

`client_id` must match `^[a-z0-9_]{1,50}$` (enforced server-side).

## Local Testing

```bash
# Expose local server (use Cloudflare Tunnel or ngrok)
cloudflared tunnel --url http://localhost:8000

# In Twilio Console: set webhook URL to tunnel address
# Call your Twilio number and watch the logs
```

## Deploy to Production

See `LAUNCH_CHECKLIST.md` for the full pre-launch checklist.

**Railway (recommended):**
```bash
railway login && railway init && railway link
railway variables set ENV=production ANTHROPIC_API_KEY=... BASE_URL=https://...
railway up
```

**Render:** `render.yaml` is included — connect your repo in the Render dashboard.

## Running Tests

```bash
pip install -r requirements-dev.txt
pytest
```

45 tests covering: health endpoints, Noor chat auth/rate-limit/validation,
client_id security (path traversal), Twilio URL reconstruction.

## Architecture Notes

- **In-memory conversation state** — acceptable for single-instance MVP.
  Replace `services/conversation.py` with Redis for horizontal scaling.
- **Twilio signature validation** — enabled in production, skipped in dev.
  Set `ENV=production` and `TWILIO_AUTH_TOKEN` to enable.
- **Noor chat proxy** — `X-Noor-Token` is obfuscation only (embedded in app bundle).
  Real abuse protection is the 100 req/device/day server-side rate limit.
