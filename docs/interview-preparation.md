# Interview Preparation

## Project and architecture

1. Why did you choose FastAPI over Django or Express?
2. How does React communicate with the backend?
3. Why should PostgreSQL be used instead of Redis for inventory records?
4. What is the purpose of SQLAlchemy relationships and transactions?
5. How would you scale the dashboard and report queries?

## Database

1. Explain the relationship between products, warehouses, and stock levels.
2. Why is `sku` unique?
3. How would you prevent negative inventory?
4. How would you add partial purchase-order receipts?
5. How should audit history be separated from business data?

## API and security

1. Where is authorization enforced?
2. What is the difference between authentication and authorization?
3. Why are passwords hashed and not encrypted?
4. How can JWT expiry and secret rotation be managed?
5. How would you prevent duplicate purchase orders?

## Debugging scenarios

- A stock adjustment succeeds but no movement appears: inspect transaction commit and movement creation.
- An order is received twice: verify status transitions and received quantities.
- A user can access an admin route: inspect the FastAPI role dependency.
- Dashboard values are stale: determine whether Redis caching or stale reporting is involved.
- PostgreSQL is unavailable: verify health checks, connection retries, and startup behavior.

## Real-world improvements

- Partial receiving and over-receiving limits.
- Warehouse-to-warehouse transfers.
- Supplier lead-time forecasting.
- Background low-stock notifications.
- Database migrations with Alembic.
- Optimistic locking for concurrent stock updates.
- Pagination and server-side filtering.
- Multi-tenancy for multiple businesses.
