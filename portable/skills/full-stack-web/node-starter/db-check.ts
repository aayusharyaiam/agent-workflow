import { count } from 'drizzle-orm';
import { drizzle } from 'drizzle-orm/postgres-js';
import postgres from 'postgres';
import { notes } from './schema.ts';

const url = process.env.DATABASE_URL;
if (!url) throw new Error('Set DATABASE_URL for the local Postgres container');

const sql = postgres(url, { max: 1 });
try {
  const db = drizzle(sql);
  const [result] = await db.select({ count: count() }).from(notes);
  console.log(`Postgres ready; notes count: ${result.count}`);
} finally {
  await sql.end();
}
