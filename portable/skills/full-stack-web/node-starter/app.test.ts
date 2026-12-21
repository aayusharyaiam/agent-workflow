import assert from 'node:assert/strict';
import { test } from 'node:test';
import { buildApp } from './app.ts';

test('REST health endpoint returns the service status', async (context) => {
  const app = buildApp();
  context.after(() => app.close());
  const response = await app.inject({ method: 'GET', url: '/health' });
  assert.equal(response.statusCode, 200);
  assert.deepEqual(response.json(), { status: 'ok' });
});

test('GraphQL exposes the same service status', async (context) => {
  const app = buildApp();
  context.after(() => app.close());
  const response = await app.inject({
    method: 'POST', url: '/graphql', payload: { query: '{ health { status } }' },
  });
  assert.equal(response.statusCode, 200);
  assert.deepEqual(response.json(), { data: { health: { status: 'ok' } } });
});
