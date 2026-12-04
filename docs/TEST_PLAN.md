# Acceptance tests and results

## Static/source checks performed in this package
- Valid Python source parse for Django backend/migration/utility modules.
- Valid fixture JSON with exactly 50 unique `DH-LIST-###` references and 64-character source SHA-256s.
- Django models include referential constraints for facts, source evidence, documents, jobs and outbox.
- Job and outbound idempotency keys are unique at database schema level; external deliverability remains blocked.
- Slide geometry/financial tier/model selection rules can be exercised using plain Python, with Django installed for ORM rule suite.

## Outstanding live execution tests (not marked passed)
- Install pinned Django/Postgres/Celery dependencies; run `manage.py check`, migration consistency and Django tests.
- Run PostgreSQL 17 + Redis 7 staging, import 50 examples, repeat import to check idempotency; view via staff-only browser.
- Create/switch roles and test cross-company/cross-deal access, record source facts and block publications with unresolved evidence or QC defects.
- Run Celery broker failure, duplicate delivery, crash after checkpoint, lease expiry, stalled job recovery tests.
- Run huge/malicious file rejection, virus scan, retention, download and unauthorized file tests.
- Verify outbound provider dedup/timeout reconciliation, calendar write collision, CIM page rendering and full visual editor acceptance.
- Complete encrypted off-Droplet backup and **actual** restore drill, record RTO/RPO.
- Deploy staging and full broker→seller→CIM→listing→admin E2E.
