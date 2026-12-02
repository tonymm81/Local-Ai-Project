#!/bin/bash
set -euo pipefail

LOGFILE="/var/log/agent_reset.log"
TIMESTAMP() { date --iso-8601=seconds; }

echo "$(TIMESTAMP) RESET requested by ${SUDO_USER:-$USER}" >> "$LOGFILE"

# Oikeat konttinimet (päivitä tarvittaessa)
DOCKER_AGENTS=(
  "ollama-qwen"
  "ollama-qwen-backend"
  "ollama-dev-local"
  "ollama-local"
  "localai-agent"
  "ollama-gemma"
  "ollama-gemma-backend"
)

SYSTEMD_SERVICES=(
  "ollama-proxy"
)

echo "$(TIMESTAMP) Restarting Docker agents..." >> "$LOGFILE"

for AGENT in "${DOCKER_AGENTS[@]}"; do
    echo "$(TIMESTAMP) Restarting Docker container: $AGENT" >> "$LOGFILE"
    if docker ps -a --format '{{.Names}}' | grep -xq "$AGENT"; then
        if docker restart "$AGENT" >> "$LOGFILE" 2>&1; then
            echo "$(TIMESTAMP) Restarted $AGENT" >> "$LOGFILE"
        else
            echo "$(TIMESTAMP) ERROR restarting Docker container $AGENT" >> "$LOGFILE"
        fi
    else
        echo "$(TIMESTAMP) Container $AGENT not found, skipping" >> "$LOGFILE"
    fi
done

echo "$(TIMESTAMP) Restarting systemd services..." >> "$LOGFILE"

for SERVICE in "${SYSTEMD_SERVICES[@]}"; do
    echo "$(TIMESTAMP) Restarting systemd service: $SERVICE" >> "$LOGFILE"
    if systemctl restart "$SERVICE" >> "$LOGFILE" 2>&1; then
        echo "$(TIMESTAMP) Restarted service $SERVICE" >> "$LOGFILE"
    else
        echo "$(TIMESTAMP) ERROR restarting systemd service $SERVICE" >> "$LOGFILE"
    fi
done

# Lyhyt odotus ennen healthcheckejä
sleep 3

echo "$(TIMESTAMP) Running healthchecks..." >> "$LOGFILE"

# Healthcheck helper: yrittää useamman kerran
check_url() {
  local name="$1"; local url="$2"; local tries=6; local i=0
  while [ $i -lt $tries ]; do
    if curl -sS --max-time 5 "$url" >> "$LOGFILE" 2>&1; then
      echo "$(TIMESTAMP) healthcheck OK for $name ($url)" >> "$LOGFILE"
      return 0
    fi
    i=$((i+1))
    sleep 2
  done
  echo "$(TIMESTAMP) healthcheck failed for $name ($url)" >> "$LOGFILE"
  return 1
}

# Päivitä URLit vastaamaan docker ps -listaa (host portit)
check_url "ollama-qwen" "http://127.0.0.1:11440/health"
check_url "ollama-qwen-backend" "http://127.0.0.1:11439/api/tags"
check_url "ollama-dev-local" "http://127.0.0.1:7861/api/tags"
check_url "ollama" "http://127.0.0.1:11435/api/tags"
check_url "localai-agent" "http://127.0.0.1:7860/health"
check_url "ollama-proxy" "http://127.0.0.1:8080/health"
check_url "ollama-gemma" "http://127.0.0.1:11442/health"
check_url "ollama-gemma-backend" "http://127.0.0.1:11441/api/tags"

echo "$(TIMESTAMP) RESET finished" >> "$LOGFILE"
