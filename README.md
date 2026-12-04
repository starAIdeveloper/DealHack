# DealHack — Django/PostgreSQL architecture starter

**Status:** Development migration scaffold, **not** a production-ready replacement for the previously delivered React/Express/MongoDB application. It implements Django models, templates/admin, reference-data import, some business rule and layout checks, and durable-job skeletons. The original React client is preserved unchanged under `legacy_react_client/`, but its API still targets Express and **is not yet connected to Django**. Do not deploy to a real seller or import confidential data before security review.

## Architecture decision
- **One isolated DigitalOcean Droplet** with separate OS service accounts and network restrictions; no Sonic Wake service, secret, account, storage, database or logging shared with DealHack.
- **Django 5.2 LTS + PostgreSQL** for modular backend, server-rendered internal reference tools, Django admin, migrations and transactional integrity. Retain React UI source for phased adapter migration, or replace individual views with Django templates when it reduces total maintenance.
- **Redis + Celery worker + Celery beat** for checkpoints, review jobs, PPTX creation, research and large import tasks. Never claim exactly-once external email without provider-level deduplication and reconciliation.
- **Private files** outside web root; separate encrypted backup destination, verified restore, retention and least-privilege download authorization. Filesystem private storage in development; production provider selection still pending.
- **Fact/source provenance** makes approved, identifiable inputs mandatory for publication. Quality gates require actual rendered pages, automated layout review and sign-off before release.
- **Task-based model selection** informed by benchmark and permitted data handling; no allocation percentages or unapproved 'free tier' data reuse.

## Local development (when Python/Docker dependencies are available)
```bash
cd DealHack_Django_Postgres_Architecture_Starter
cp .env.example .env
# Edit .env; generate fresh, strong values. Never commit the file.
docker compose up --build -d db redis web worker scheduler
# First migration is included; do NOT use makemigrations on a running production deployment.
docker compose exec web python manage.py migrate
# Create a staff account to see reference library; never use these credentials in production.
docker compose exec web python manage.py createsuperuser
# Idempotent import of the client-supplied 50 reference examples.
docker compose exec web python manage.py import_listing_examples /app/fixtures/listing_examples.json
```
Visit `http://localhost:8088/admin/` for Django admin or `http://localhost:8088/references/` for the read-only internal reference library. The dev port is bound only to `127.0.0.1`. For production, **do not use this compose file unchanged**; follow `docs/DROPLET_DEPLOYMENT.md`.

## Verification and constraints
- Run `python manage.py check` and `python manage.py test` after dependency installation. Run staging PostgreSQL and worker integration tests before changing live systems.
- This environment did **not** provide Django, PostgreSQL or Celery dependencies, so live framework execution and DB migrations **have not been verified** here. Source and fixture checks were run instead. Database is not prepopulated; command imports on local machine.
- The template views and Django admin work after successful installation. Broker/seller React workflows, full access policy, malware scanning, SSO, operational email, payments, real AI research, PDF/PPTX full rendering, Google Sheets, and complete E2E are **not implemented**.

Documentation:
- `docs/ARCHITECTURE.md` — boundaries, model design and migration phases
- `docs/DROPLET_DEPLOYMENT.md` — security, GitHub, environment parity, service lifecycle
- `docs/BACKUPS_RESTORE.md` — backup/restore runbook and drill
- `docs/PROVENANCE_AND_QA.md` — hard release gates
- `docs/MIGRATION_MATRIX.md` — Node/Mongo to Django/Postgres work map
- `docs/TEST_PLAN.md` — acceptance plan and what remains unverified
- `docs/CHANGE_SUMMARY.md` — requirement-by-requirement implemented vs pending

## Source control
The `.github/workflows/ci.yml` file is an example for a **future private GitHub repository**; it does not create the repository, enable branch protection, or configure a secret store. Replace CODEOWNERS placeholders with real teams and require checks in repository rules. Dependency ranges in `requirements.txt` are not a fully resolved lockfile; generate a reviewed, hashed lock before production.
