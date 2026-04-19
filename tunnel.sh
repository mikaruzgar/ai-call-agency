#!/bin/bash
# tunnel.sh — Start cloudflared tunnel and auto-update Twilio webhook URLs

set -e

LOG=/tmp/cloudflared-tunnel.log
ENV_FILE="$(dirname "$0")/.env"

# Load env
export $(grep -v '^#' "$ENV_FILE" | xargs)

PHONE_SID=""  # Will be fetched from Twilio
CLIENT_ID="acme_dental"

echo "[tunnel] Starting cloudflared tunnel on port 8001..."
/opt/homebrew/bin/cloudflared tunnel --url http://localhost:8001 > "$LOG" 2>&1 &
TUNNEL_PID=$!

echo "[tunnel] Waiting for URL..."
for i in $(seq 1 20); do
    URL=$(grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' "$LOG" 2>/dev/null | head -1)
    if [ -n "$URL" ]; then
        break
    fi
    sleep 1
done

if [ -z "$URL" ]; then
    echo "[tunnel] ERROR: Could not get tunnel URL after 20s"
    cat "$LOG"
    exit 1
fi

echo "[tunnel] Got URL: $URL"

# Update Twilio webhook via API
INBOUND_URL="${URL}/call/inbound?client_id=${CLIENT_ID}"
STATUS_URL="${URL}/call/status?client_id=${CLIENT_ID}"

echo "[tunnel] Fetching Twilio phone number SID for $TWILIO_PHONE_NUMBER..."
PHONE_SID=$(curl -s -X GET \
    "https://api.twilio.com/2010-04-01/Accounts/${TWILIO_ACCOUNT_SID}/IncomingPhoneNumbers.json?PhoneNumber=${TWILIO_PHONE_NUMBER}" \
    -u "${TWILIO_ACCOUNT_SID}:${TWILIO_AUTH_TOKEN}" \
    | python3 -c "import sys,json; data=json.load(sys.stdin); print(data['incoming_phone_numbers'][0]['sid'])")

if [ -z "$PHONE_SID" ]; then
    echo "[tunnel] ERROR: Could not get phone number SID from Twilio"
    exit 1
fi

echo "[tunnel] Phone SID: $PHONE_SID"
echo "[tunnel] Setting voice URL: $INBOUND_URL"

curl -s -X POST \
    "https://api.twilio.com/2010-04-01/Accounts/${TWILIO_ACCOUNT_SID}/IncomingPhoneNumbers/${PHONE_SID}.json" \
    -u "${TWILIO_ACCOUNT_SID}:${TWILIO_AUTH_TOKEN}" \
    --data-urlencode "VoiceUrl=${INBOUND_URL}" \
    --data-urlencode "VoiceMethod=POST" \
    --data-urlencode "StatusCallback=${STATUS_URL}" \
    --data-urlencode "StatusCallbackMethod=POST" \
    > /dev/null

echo "[tunnel] ✅ Twilio updated successfully"
echo "[tunnel] Inbound: $INBOUND_URL"
echo "[tunnel] Status:  $STATUS_URL"
echo "[tunnel] Tunnel PID: $TUNNEL_PID — running. Ctrl+C to stop."

wait $TUNNEL_PID
