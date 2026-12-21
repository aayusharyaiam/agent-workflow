---
name: full-stack-web
description: Build React or Next.js with TypeScript, Fastify REST and GraphQL, PostgreSQL with Drizzle, authentication, tests, containerized development, deployment, or FastAPI services.
---

<!-- shared-runtime-guidance -->
## Shared runtime guidance

This skill is available to every agent and provider. Resolve paths relative to this skill directory. Treat provider names in examples as integration context, not an agent identity requirement. Discover actual tools and permissions before acting; map operations to equivalent supported tools without inventing tool names or results. Provider-specific APIs, formats and approval requirements still apply when using that integration. If a required capability is absent, report it and use a supported alternative only when it preserves the requested outcome. Never claim a feature exists merely because this skill is installed.
<!-- /shared-runtime-guidance -->


# Full-stack web

- Use the project's existing framework and package manager. In Next.js App Router, keep data access in server components and place interactivity behind small client boundaries. Use a route handler for an HTTP API. See [starters](starters.md) for a health route and a server-backed page.
- In Fastify, define request and response contracts, keep I/O out of route adapters, and test with `app.inject`. REST and GraphQL resolvers should share domain functions. Batch repeated resolver lookups and paginate unbounded lists. Use FastAPI when the service needs Python libraries; expose typed response models and test via `TestClient`.
- Keep Postgres schema and migration files in version control. Drizzle `generate` creates a reviewable SQL migration; `migrate` applies it. Use constraints for invariants and transactions for mutations that must succeed together. Prefer a connection pool for request concurrency.
- Keep the existing authentication provider. For a new Next.js app, see the Better Auth integration in [starters](starters.md). Check the authenticated user and resource ownership on the server for every protected route, resolver or action. Cover unauthenticated and unauthorized paths in tests.
- Use an app/unit test, an isolated database integration test when applicable, and a Playwright MCP smoke test for user-facing behavior. Use a loopback container for local Postgres with Compose, and a health/readiness check plus migrations as a separately tracked deployment step.

Runnable service starters: [Fastify + TypeScript](node-starter/README.md) and [FastAPI](python-starter/README.md). Browser proof: `browser-verification`.
