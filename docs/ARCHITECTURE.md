# Architecture decision record — 2026-12-04

## Principles and scope
The supplied deployment requirements supersede the previously proposed Express/MongoDB server choices. Existing React components may be reused **only as frontend code**; choose Django server-rendered templates for internal/admin pages when simpler. Never share infrastructure, environment variables, logs, encryption keys, credentials, volumes, queues or storage with Sonic Wake.

## Single Droplet service layout
```
Internet → DigitalOcean Cloud Firewall → Nginx TLS → Gunicorn → Django modular app
                                                   ↘ PostgreSQL (private socket/localhost)
                                                   ↘ Redis (private socket/localhost)
                                                   ↘ Celery queue → isolated worker(s)
                                                              ↘ private file store
                            Celery beat → recovery/re-dispatch task
Backups: PostgreSQL + private artifacts → encrypted off-Droplet repository
```
Django serves templates/admin and same-origin `/api/` endpoints. No direct public database, broker, Redis or worker access. The `docker-compose.yml` in this repository is for loopback-only development. On a Droplet, use systemd processes for Gunicorn/Celery/beat and Nginx for TLS; DB and Redis can be native local services, simplifying isolation and backup. Use project-specific Unix user `dealhack`; never share with any other application.

## Modules and interfaces
- `accounts/`: Django auth; broker, seller, admin, owner RBAC; object-level deal permissions (NOT yet implemented)
- `deals/`: companies, brands, contacts, status and revision history
- `research/`: evidence intake, source hashes, provenance and verified fact store
- `interviews/`: Word interview authoring, seller answers, approvals, autosave, follow-ups
- `financials/`: audited financial line items, adjustments, reconciliation and source attachment
- `cim/`: reusable slide layouts, page render, QA, editorial review and immutable versions
- `listings/`: marketplace content, overview, 140/70/70 constraints, BBS tiers, admin handoff
- `jobs/`: idempotency keys, durable checkpoints and transactional outbox
- `governance/`: model benchmarks, data treatment, review, audit, controlled changes

**Current scaffold:** minimal shared models are placed in one `dealhack` Django app to reduce initial migrations. Split into independently migrated apps only after interfaces and object-level permissions are stabilized. The listing reference browser and importer are functional *in source*; most production modules remain designs or data-model placeholders.

## Data integrity and provenance
- `SourceRecord`: deal-scoped source with content hash, private artifact key, locator and review status.
- `Fact`: typed JSON value, specific source/locator, reviewer, approval status/time. Financial values need unit, period, currency, accounting basis and equation metadata in future schema.
- `DocumentVersion`: references approved fact IDs, immutable snapshot and quality findings. Before approval, run release gate and preserve prior versions.
- `WorkflowJob`: `idempotency_key` unique, status, lease, attempts, checkpoint; worker persists progress before advancing.
- `OutboundMessage`: dedup key and separate provider acceptance/open/submit timestamps; no fake sent state.
- `AuditEvent`: actor, action, deal, timestamp and structured non-secret details.

## Frontend migration approach
Existing React source is stored under `legacy_react_client/` as a visual/reference baseline, NOT as an operational Django-connected frontend. Migrate one module at a time (intake → interview → seller → CIM → listings → admin) to Django API+CSRF+session. Version API endpoints; tests must include actual React builds and E2E with a real PostgreSQL database. Existing HTML/CSS components may be repurposed within Django templates where simpler.

## Model selection
No predetermined cheap/free/premium percentages. Required task benchmark threshold, contract/protection validation, accuracy/cost/latency measurements and data sensitivity determine the permitted model. Prevent confidential input to endpoints whose terms permit training/reuse or retention beyond approval. Inference calls require source retention policy, audit and budget ceilings. Fail closed when no approved model passes the task benchmark.

## What is not yet shipped
Full CRUD/role permissions for deals; private authenticated file-streaming; MIME/virus checks; seller link issuance; complete interviews; financial reconciliation; external research; PPTX full layout/render/visual QC; provider email; actual backup encryption and restore tests; Sheets integration; staging deployment. These are explicit acceptance gates, not cosmetic polish.
