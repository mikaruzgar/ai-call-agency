# Markizu — Claude Code Guide

## Session efficiency rules
- At session start: read CLAUDE.md only, then wait for task
- Read files only when directly needed for the current task
- State which file you are reading and why before reading it
- Show diffs not full file contents
- Show audit results in tables not paragraphs
- Never read: node_modules/, .venv/, package-lock.json, __pycache__, *.pyc

## What Markizu is
AI automation company based in Istanbul, Turkey.
This repo contains:
1. FastAPI backend — AI voice agent platform (Twilio + Claude)
2. Website — markizu.com (Next.js, skeuomorphic, electric blue + navy)

## Backend Stack
- Python 3.11+, FastAPI, SQLAlchemy async, PostgreSQL
- Twilio Voice (TwiML, webhook-driven)
- Anthropic Claude haiku (voice + Noor chat proxy)
- n8n for workflow automation
- Pydantic v2 + pydantic-settings

## Website Stack
- Next.js 14 App Router
- Tailwind CSS + TypeScript strict
- No component libraries — custom skeuomorphic components only

## Website Design (NON-NEGOTIABLE)
- Style: Skeuomorphism — depth, shadows, beveled edges, tactile feel
- Background: Navy #0A1628
- Primary: Electric blue #0066FF
- Buttons: raised/3D, glow on hover, pressed state on active
- Cards: inner + outer shadow, beveled edge, subtle gradient
- Inputs: inset shadow (carved look), electric blue glow on focus
- NO flat design, NO white backgrounds, NO Material design

## High-end website standards
- Every section: clear visual hierarchy
- Micro-interactions on every button and card
- No layout shift on load (explicit image dimensions)
- No horizontal scroll on any screen size
- Consistent 8px spacing grid
- Shadows: minimum 2 layers (outer drop + inner highlight)
- Every CTA above the fold on mobile
- Lighthouse target: 90+ performance

## Active voice agent clients
- noor (Turkish, Polly.Burcu-Neural, tr-TR)
- acme_dental (English baseline)

## Critical backend rules
- BASE_URL must be set in production — never use request.url for Twilio callbacks
- Twilio signature validation on ALL voice routes in production
- canonical_url() for signature validation behind Railway/Render
- client_id must pass CLIENTID_RE regex before any file access (path traversal)
- BackgroundTasks not asyncio.create_task for n8n webhooks
- hmac.compare_digest for ALL token comparisons
- All model calls wrapped in try/except
- json.loads always defensive (try/except json.JSONDecodeError)
- lifespan context manager not on_event decorator (deprecated)
- Debug mode OFF in production
- Docs disabled in production (docsUrl=None)

## Required environment variables
- ANTHROPIC_API_KEY (server only)
- TWILIO_ACCOUNT_SID
- TWILIO_AUTH_TOKEN
- NOOR_CHAT_TOKEN
- BASE_URL (e.g. https://markizu.railway.app)
- DATABASE_URL (postgresql+asyncpg://...)
- ENV (development | production)

## Verification commands
- source .venv/bin/activate
- python3 -c "from app.main import app; print('OK')"
- npx tsc --noEmit (website)

## Do not
- Use request.url for Twilio callbacks in production
- Use asyncio.create_task for webhooks
- Use == for token comparison (use hmac.compare_digest)
- Let LLM exceptions propagate to Twilio webhooks
- Use on_event decorator (deprecated since FastAPI 0.93)
- Disable Twilio signature validation in production
- Log full transcripts or personal data
- Hardcode secrets anywhere
- Use flat design on the website
- Add component libraries to website
