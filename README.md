# AI Call Agency — MVP

Reusable AI inbound call platform. One backend, one config file per client.

## Stack

- **FastAPI** — core backend, TwiML generation, LLM orchestration
- **Twilio** — telephony, STT (Gather), TTS (Polly voices)
- **OpenAI gpt-4o-mini** — intent detection and conversation
- **SQLite (dev) / Postgres (prod)** — call records, turns, leads
- **n8n** — post-call webhooks (CRM, Slack, email)

## Quickstart

```bash
# 1. Clone and enter project
cd ai-call-agency

# 2. Create virtual environment
python -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env: set OPENAI_API_KEY at minimum

# 5. Run the server
uvicorn app.main:app --reload --port 8000
```

## Adding a New Client

1. Create `clients/<client_id>.yaml` (copy `clients/acme_dental.yaml`)
2. Edit: greeting, system_prompt, FAQs, handoff_number, n8n_webhook_url
3. In Twilio console: set webhook URL for the client's number to:
   `https://yourdomain.com/call/inbound?client_id=<client_id>`
4. Set status callback to:
   `https://yourdomain.com/call/status?client_id=<client_id>`

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/call/inbound?client_id=X` | Twilio inbound call entry |
| POST | `/call/gather?client_id=X` | STT result + LLM response |
| POST | `/call/status?client_id=X` | Call end status callback |
| POST | `/call/transfer?client_id=X` | Manual human transfer |
| GET  | `/health` | Health check |

## Local Testing with ngrok

```bash
# Terminal 1: start server
uvicorn app.main:app --reload --port 8000

# Terminal 2: expose to internet
ngrok http 8000

# In Twilio console:
# Voice webhook: https://<ngrok-id>.ngrok.io/call/inbound?client_id=acme_dental
# Status callback: https://<ngrok-id>.ngrok.io/call/status?client_id=acme_dental
```

Then call your Twilio number. Watch logs in Terminal 1.

## Deploy to Production

```bash
# Set DATABASE_URL to Postgres in .env
# Set ENV=production

# Railway / Render: add build command
pip install -r requirements.txt

# Start command
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```
