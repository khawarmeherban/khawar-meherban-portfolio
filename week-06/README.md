# Week 6 — engineering with AI agents

Project instructions and safe agent configuration are in
[`week-04/noor-foods-db/noor-foods-api/CLAUDE.md`](../week-04/noor-foods-db/noor-foods-api/CLAUDE.md).
The API project also contains a scoped read-only migration reviewer, an
`.env`-protection hook, and approval rules for database, Docker, dependency,
and Git writes.

## Workflow used

For significant changes, the workflow is: understand the request; inspect the
current code and callers; decide the affected files; implement a narrow
change; inspect the complete diff; run focused and project tests; report
verified results and blockers. The work in this workspace also included
Pylance signature checks, the PostgreSQL-backed API suite, Ruff, mypy, and
browser checks.

## Checkpoint answers

1. A coding agent repeatedly calls tools to inspect and change files or run
   commands; a chat assistant only reasons over the text supplied to it.
2. Long sessions lose detail as context fills or is summarized. Finish a
   bounded task, start fresh, and make durable project rules explicit and
   testable.
3. Put ordinary conventions in the project brief; use deny/ask permissions for
   sensitive access; use hooks for rules that must run automatically.
4. “Add a discount” is underspecified until the discount rules, affected
   totals, authorization, data changes, verification cases, and stop condition
   are clear.
5. Read the full diff including test changes, then run the checks independently
   and verify the requested behavior rather than trusting a success message.
6. Ask for neutral alternatives with known constraints, check important
   claims, and record the selected trade-offs.
7. Hidden instructions in untrusted content are prompt injection. Do not obey
   them; protect secrets with permissions and hooks, review commands, and
   keep access narrow.

## Going-further exercise evidence

- `.claude/hooks/block-env.py` rejects `.env` and other secret environment
  files but allows `.env.example`; its exit codes were checked directly.
- `.claude/agents/migration-reviewer.md` defines a bounded, read-only
  subagent. Its instruction set is present; it was not run because no new
  migration was needed.
- **Ask:** `git push`, because it publishes changes outside the local
  workspace. **Allow:** `git status --short`, because it only reports state.
- An MCP database server is not configured. The course example requires a
  separate read-only PostgreSQL role and a trusted server package; neither was
  provisioned without explicit approval.

## Limits

This work was performed with Copilot in VS Code, not Claude Code. The
`CLAUDE.md` and `.claude/` files provide the course-compatible project brief
and configuration, but Claude-specific runtime behavior has not been
verified.
