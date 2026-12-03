# Technical decisions

## Reuse the course PostgreSQL service

**Decision:** Keep the existing PostgreSQL Compose project, named volume,
schema, and seed data.
**Reason:** The course API is designed around the supplied Noor Foods data.
Creating or resetting a second volume risks data loss and adds no value.
**Trade-off:** API and database projects have separate configuration and Git
boundaries; run commands from the correct project directory.

## Keep order writes authenticated

**Decision:** The storefront signs in staff and sends the existing bearer
token; the API still validates order stock and commits atomically.
**Reason:** The API treats order placement as a staff operation. CORS is not
authorization, and a public order endpoint would bypass the business rule.
**Trade-off:** An account must be provisioned with the separate registration
key before the form can submit an order.

## Add keyset paging without removing offsets

**Decision:** Keep the existing offset/limit behavior and add
`before_order_id` as an optional cursor for descending order lists.
**Reason:** Existing callers retain their contract while cursor callers can
page deterministically without increasing offsets. Stable ordering uses the
order primary key.

## Use direct Gemini REST behind an optional module

**Decision:** Use the provider's documented `generateContent` REST API via
the already-declared `httpx` dependency, with Pydantic validation and bounded
retries. Default to the stable `gemini-3.6-flash` model listed in the
[current model catalog](https://ai.google.dev/gemini-api/docs/models). Do not
add a provider SDK or expose a new public endpoint.
**Reason:** The course's Week 7 lessons are unpublished, and this isolates the
clearly labeled supplementary exercise while keeping credentials optional.
**Trade-off:** Live provider compatibility and model availability still need
verification with an authorized key.

## Restrict agent side effects

**Decision:** Keep project instructions, explicit `.env` protections, a
read-only migration reviewer, and ask-before-write command permissions.
Database migrations, Docker operations, dependency changes, and Git writes
require approval.
**Reason:** This workspace contains multiple Git repositories and a persistent
database.
**Trade-off:** The hook covers Claude Code file tools, not arbitrary shell
commands; users must still review every command and the final diff.
