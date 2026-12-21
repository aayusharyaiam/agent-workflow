import Fastify from 'fastify';
import mercurius from 'mercurius';

const readHealth = () => ({ status: 'ok' });

export function buildApp() {
  const app = Fastify();
  app.get('/health', {
    schema: {
      response: {
        200: { type: 'object', required: ['status'], properties: { status: { type: 'string' } } },
      },
    },
  }, readHealth);
  app.register(mercurius, {
    schema: 'type Health { status: String! } type Query { health: Health! }',
    resolvers: { Query: { health: readHealth } },
  });
  return app;
}
