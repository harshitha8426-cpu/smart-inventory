# StockFlow

Inventory and supply chain management for small businesses.

StockFlow is a full-stack application for managing products, suppliers, purchase orders, stock levels, low-stock alerts, reports, and audit history.

## Technology

- React 19 and TypeScript for a responsive operations dashboard.
- FastAPI and Pydantic for typed REST APIs and request validation.
- PostgreSQL for durable relational inventory data.
- SQLAlchemy for database modeling and transactions.
- Redis for future caching and job-queue support.
- Docker Compose for repeatable local infrastructure.
- pytest for API and database behavior tests.

## Architecture

```text
Browser
  |
  v
React SPA -> REST /api -> FastAPI
                           |-> PostgreSQL
                           |-> Redis
                           `-> Structured audit records
```

Stock-changing operations use database transactions and create movement records. Purchase receiving updates each order item and the stock level in the same transaction. Server-side role dependencies prevent unauthorized operations.

## Dashboard

![StockFlow dashboard](docs/dashboard.png)

## Run locally

Requirements: Docker with Compose.

```bash
cp .env.example .env
docker compose up --build
```

Open:

- Frontend: http://localhost:5173
- API documentation: http://localhost:8000/docs
- API health: http://localhost:8000/health

Replace the placeholder values in `.env` with strong values before starting the stack. `ADMIN_SEED_PASSWORD` creates the initial administrator (`admin@example.com`) only if that account does not already exist; unset it after initial account creation.

## Run without Docker

Backend:

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export ADMIN_SEED_PASSWORD='choose-a-strong-one-time-password'
export JWT_SECRET='use-a-long-random-secret'
.venv/bin/uvicorn app.main:app --reload
```

Without `DATABASE_URL`, the backend uses a local SQLite database file. Set `DATABASE_URL` to a PostgreSQL URL when using PostgreSQL outside Docker.

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login` | Authenticate and receive a bearer token |
| GET | `/api/auth/me` | Read the authenticated user |
| GET/POST | `/api/products` | Search or create products |
| GET/POST | `/api/suppliers` | Manage suppliers |
| GET/POST | `/api/categories` | Manage categories |
| GET/POST | `/api/warehouses` | Manage warehouses |
| GET/POST | `/api/stock/adjust` | Read or adjust stock |
| GET/POST | `/api/purchase-orders` | Read or create purchase orders |
| POST | `/api/purchase-orders/{id}/submit` | Submit a draft order |
| POST | `/api/purchase-orders/{id}/approve` | Approve a submitted order |
| POST | `/api/purchase-orders/{id}/receive` | Receive and add stock |
| GET | `/api/reports/dashboard` | Read dashboard metrics |
| GET | `/api/audit` | Read audit history |

Interactive schemas and request examples are available at `/docs`.

## Testing

```bash
cd backend
.venv/bin/python -m pytest -q
cd ../frontend
npm run build
```

The API tests cover login failures, product creation/search, health, and negative-stock rejection.

## Deployment

1. Create production environment variables for PostgreSQL credentials, `JWT_SECRET`, and the one-time `ADMIN_SEED_PASSWORD`.
2. Use a high-entropy JWT secret and restrict CORS origins.
3. Replace SQLite with PostgreSQL in production.
4. Build images: `docker compose build`.
5. Deploy behind HTTPS using a reverse proxy or managed container platform.
6. Run database migrations before application startup.
7. Restrict database and Redis ports to private networks.

Redis is prepared for future caching and background tasks; it is not used as the source of truth.

## Project structure

```text
backend/
  app/
    api/          Route dependencies
    core/         Settings, database, security
    models/       SQLAlchemy entities
    schemas/      Pydantic request and response models
    services/     Service boundary for future domain logic
  tests/          API tests
frontend/
  src/            React application
docker-compose.yml
.github/workflows/ci.yml
```

## Security notes

- Passwords use PBKDF2-SHA256 hashes; legacy bcrypt hashes can also be verified.
- API routes use signed JWT bearer tokens.
- Authorization is checked server-side for every protected route.
- Audit records capture administrative and inventory actions.
- No passwords or secret keys are included in source code.
