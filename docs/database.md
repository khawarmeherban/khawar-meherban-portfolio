# Database schema and exercises

## PostgreSQL

The course database is defined in
[`week-04/noor-foods-db/db/01-schema.sql`](../week-04/noor-foods-db/db/01-schema.sql)
and populated by `db/02-seed.sql`. The existing `compose.yaml` runs PostgreSQL
18 on host port `5433`, persists data in the named `noor-foods-data` volume,
and mounts initialization SQL read-only. The sample dataset is fictional.

Never delete or recreate the persistent volume as part of these exercises.
`docker compose stop` preserves it; `docker compose down -v` does not.

## Main entities and relationships

- `cities` is referenced by customers, suppliers, and riders.
- `customers` may refer to another customer through the self-referencing
  `referred_by` foreign key and place many orders.
- `categories` and `suppliers` each relate to many products.
- `products.attributes` is JSONB. A product belongs to one category and one
  supplier.
- `orders` belongs to a customer and may refer to a rider and discount code.
  `order_items` joins orders to products, with a composite primary key and a
  quantity and price snapshot.
- `payments` relates to orders; `reviews` relate to products and retain JSONB
  details. `rider_shifts` and `stock_deliveries` record operational activity.
- API-owned staff records support authenticated writes.

Primary keys, foreign keys, uniqueness, checks, and delete behavior are
defined in the SQL schema and SQLModel entities. Review both before changing a
relationship. Alembic migrations must not reset or reseed the course data.

## Safe SQL practice

Run `db/week-04-practice.sql` with `psql` against the existing database. It
demonstrates SELECT/INSERT/UPDATE/DELETE in a temporary-table transaction that
is rolled back, plus filtering, ordering, offset and keyset pagination,
aggregation, INNER and LEFT JOIN, and JSONB extraction. Queries against
Noor Foods are read-only.

The script was executed against the local `noor_foods` database with
`ON_ERROR_STOP=1`; the temporary DML transaction rolled back successfully.
Use DBeaver to repeat and inspect the same read-only queries if completing the
visual database-client exercise.

The API integration tests use `noor_foods_test`, distinct from the application
database. They create/rollback test rows and do not drop tables or volumes.
