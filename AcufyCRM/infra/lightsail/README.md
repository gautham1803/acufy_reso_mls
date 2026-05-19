# Acufy CRM — AWS Lightsail Deployment

> **SKELETON — Phase 5**

## Overview

Pilot deployment targets a single AWS Lightsail instance with Docker Compose.

## Recommended Instance

| Spec | Value |
|------|-------|
| Instance type | `4 GB RAM / 2 vCPU` (Lightsail bundle: `medium`) |
| OS | Amazon Linux 2023 or Ubuntu 22.04 LTS |
| Storage | 80 GB SSD |
| Region | `us-east-1` (or nearest to users) |

## Deployment Steps (Phase 5)

1. Provision Lightsail instance
2. Attach static IP
3. Point domain DNS to static IP
4. SSH into instance and run `bootstrap.sh`
5. Copy `.env.prod` to instance (via `scp` or AWS SSM)
6. Run `docker compose -f infra/docker-compose.prod.yml up -d`
7. Run `docker compose exec backend alembic upgrade head`

## Estimated Monthly Cost

| Service | Cost |
|---------|------|
| Lightsail 4GB instance | ~$20/mo |
| Lightsail static IP | Free (attached) |
| Data transfer (3 TB) | Included |
| Auth0 free tier | $0 |
| Groq free tier | $0 |
| SendGrid free tier | $0 |
| **Total** | **~$20/mo** |

## Security Checklist (Phase 5)

- [ ] Enable automatic OS updates
- [ ] Configure UFW: allow only 22, 80, 443
- [ ] Rotate all secrets in `.env.prod`
- [ ] Enable Lightsail managed backups
- [ ] Set `APP_DEBUG=false` in production
- [ ] Review Auth0 tenant settings
