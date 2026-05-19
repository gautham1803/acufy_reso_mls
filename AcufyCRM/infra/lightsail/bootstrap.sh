#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════════════════════
# Acufy CRM — AWS Lightsail Bootstrap Script
# SKELETON — Phase 5
# ═══════════════════════════════════════════════════════════════════════════════
# Usage: bash bootstrap.sh
# Tested on: Amazon Linux 2023 / Ubuntu 22.04

set -euo pipefail

echo "==> [Phase 5 SKELETON] Acufy CRM Lightsail bootstrap"
echo "==> TODO: Implement full bootstrap in Phase 5"

# TODO Phase 5 — Steps to implement:
# 1. Install Docker + Docker Compose v2
# 2. Install Caddy
# 3. Configure UFW firewall (allow 80, 443, 22)
# 4. Pull ACufy images from container registry
# 5. Load .env.prod from secure parameter store
# 6. Run docker compose -f infra/docker-compose.prod.yml up -d
# 7. Run alembic upgrade head
# 8. Setup logrotate for container logs
# 9. Setup automatic cert renewal (Caddy handles this)
# 10. Setup daily DB backup to S3/MinIO

# ── Docker install (Amazon Linux 2023) ────────────────────────────────────────
# dnf update -y
# dnf install -y docker git
# systemctl enable --now docker
# usermod -aG docker ec2-user

# ── Docker Compose v2 ─────────────────────────────────────────────────────────
# mkdir -p /usr/local/lib/docker/cli-plugins
# curl -SL "https://github.com/docker/compose/releases/latest/download/docker-compose-linux-x86_64" \
#   -o /usr/local/lib/docker/cli-plugins/docker-compose
# chmod +x /usr/local/lib/docker/cli-plugins/docker-compose

echo "==> Bootstrap skeleton complete. Implement Phase 5 before running in production."
