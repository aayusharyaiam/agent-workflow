# Fastify + TypeScript

Copy this folder into a scratch project. Use Node 22.18+, 24+, or the installed Node 26.

```bash
npm ci
npm run typecheck
npm test
npm start
```

```bash
curl --fail http://127.0.0.1:3000/health
curl --fail -H 'content-type: application/json' --data '{"query":"{ health { status } }"}' \
  http://127.0.0.1:3000/graphql
```

The optional Postgres schema is independent of the health routes. With Docker Compose v2 or a configured `podman compose` provider, start Postgres bound to loopback and run the migration. The random password below is for this disposable local database only. Keep the same value for subsequent launches of the same Compose volume.

```bash
export LOCAL_POSTGRES_PASSWORD="$(openssl rand -hex 16)"
export DATABASE_URL="postgresql://starter:${LOCAL_POSTGRES_PASSWORD}@127.0.0.1:15432/starter"
docker compose up -d --wait db
npm run db:migrate
npm run db:check
```

After schema edits, `npm run db:generate` emits migration files. Review them before deploying. When finished, `docker compose down` stops the service and retains the volume. Keep project `.env` files and credentials out of version control.
