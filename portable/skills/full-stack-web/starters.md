# React, Next.js, auth and deployment

## Next.js App Router

Start in a new directory with `npx --yes create-next-app@16.5.0 web --ts --app --use-npm --yes --empty --disable-git --no-agent-feedback`. To try the following examples, place the files under the generated `app/` directory (or `src/app/` if the project uses that convention). Run `npm run dev` and visit `/` and `/api/health`.

`app/page.tsx` (server component):

```tsx
export default function Home() {
  return <main><h1>Web starter</h1><p>Replace this with the result of a server-side data read.</p></main>;
}
```

`app/api/health/route.ts`:

```ts
export function GET() {
  return Response.json({ status: 'ok' });
}
```

Keep server-only imports out of `"use client"` files. For a plain React SPA, the Vite React template is a smaller starting point; use a same-origin proxy or explicit CORS when it talks to a separate API.

## Authentication on Next.js

Add Better Auth only when there is no existing authentication system. Follow its [installation guide](https://www.better-auth.com/docs/installation) to create a server-side `auth` instance with the project's database and migrate its tables. Keep signing configuration in deployment environment variables.

`app/api/auth/[...all]/route.ts`, assuming the template's `@/` alias and `lib/auth.ts`:

```ts
import { toNextJsHandler } from 'better-auth/next-js';
import { auth } from '@/lib/auth';

export const { GET, POST } = toNextJsHandler(auth);
```

For an authenticated handler, `await auth.api.getSession({ headers: request.headers })` gets the session. Return 401 without a session and enforce authorization on the target resource using `session.user.id`. Browser UI state or navigation middleware alone cannot enforce resource authorization. Use cookie/origin settings appropriate for your trusted application origins, and exercise both permitted and denied requests with a test database.

## Deployment

Run type checks, API tests, a production build, and a browser smoke test before release. Next.js can deploy with `next build` / `next start` or to Vercel when access is already configured. Fastify and FastAPI can run in a container; configure the internal listen address, a non-root user, health checks, a built image, and a release-time migration job. Use a managed Postgres or a backup plan for self-hosted Postgres. Keep container services on a private network and set prod origins, ports and database pool limits explicitly. Never use development Compose credentials on a deployment.
