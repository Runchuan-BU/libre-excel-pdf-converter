#!/usr/bin/env bash
set -euo pipefail

# Setup LibreOffice profile directory
echo "Setting up LibreOffice user profile..."
LO_SIMPLE_PROFILE="/tmp/libreoffice-profile"
mkdir -p "$LO_SIMPLE_PROFILE"

echo "Starting LibreOffice UNO listener on port ${UNOPORT:-2002}..."

# Start LibreOffice UNO listener (headless) as root with simple profile
soffice --headless --nologo --nodefault --norestore \
  "-env:UserInstallation=file://$LO_SIMPLE_PROFILE" \
  --accept="socket,host=0.0.0.0,port=${UNOPORT:-2002};urp;" &
SOFFICE_PID=$!

echo "LibreOffice UNO listener started with PID: $SOFFICE_PID"

# Give LibreOffice time to start up
sleep 5

echo "Starting FastAPI worker on port 8080..."

# Start the webhook/worker API (FastAPI on :8080)
python3 -m app.main &
FASTAPI_PID=$!

echo "FastAPI worker started with PID: $FASTAPI_PID"

# Function to cleanup processes
cleanup() {
    echo "Shutting down services..."
    kill $FASTAPI_PID 2>/dev/null || true
    kill $SOFFICE_PID 2>/dev/null || true
    wait $FASTAPI_PID 2>/dev/null || true
    wait $SOFFICE_PID 2>/dev/null || true
    echo "Services stopped."
}

# Setup signal handlers
trap cleanup SIGTERM SIGINT

# Wait for any process to exit
wait -n

# If either process exits, cleanup and exit
cleanup
exit 1
