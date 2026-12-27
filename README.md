#  StockFlow – Inventory & Supply Chain Management System

**StockFlow** is a full-stack inventory and supply chain management platform designed for small and medium-sized businesses. It helps businesses manage products, suppliers, purchase orders, warehouse stock, inventory movements, and low-stock alerts through a centralized operations dashboard.

The platform focuses on accurate stock tracking, secure role-based access, transaction-safe inventory operations, and complete audit history.

##  Key Features

- **Product Management:** Create, update, search, and manage products.
- **Supplier Management:** Maintain supplier details and relationships.
- **Purchase Order Management:** Create, submit, approve, and receive purchase orders.
- **Inventory Tracking:** Monitor stock levels across warehouses.
- **Low-Stock Alerts:** Identify products that need restocking.
- **Warehouse Management:** Organize inventory across multiple warehouses.
- **Dashboard & Reports:** View inventory metrics and operational summaries.
- **Audit History:** Track administrative actions and stock movements.
- **Role-Based Access Control:** Restrict operations based on user permissions.
- **Secure Authentication:** JWT-based authentication and password hashing.

##  Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React 19, TypeScript |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Caching & Queues | Redis |
| Infrastructure | Docker, Docker Compose |
| Testing | pytest |
| Authentication | JWT, PBKDF2-SHA256 |

##  System Architecture

```text
                  Browser
                     |
                     v
             React + TypeScript
                     |
                     v
                REST API
                     |
                     v
                  FastAPI
                     |
          +----------+----------+
          |          |          |
          v          v          v
      PostgreSQL   Redis    Audit Records
          |
          v
    Inventory Data
    Stock Movements
    Purchase Orders
```

### Architecture Highlights

- RESTful API architecture.
- Transaction-safe inventory operations.
- SQLAlchemy-based relational database models.
- Stock movement records for inventory traceability.
- Server-side role-based authorization.
- Structured audit records for administrative activities.
- Redis infrastructure prepared for future caching and background jobs.

## 📸 Dashboard Preview

![StockFlow Dashboard](docs/dashboard.png)

##  Project Structure

```text
StockFlow/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── docs/
│   └── dashboard.png
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── docker-compose.yml
├── .env.example
└── README.md
```

##  Getting Started

### Prerequisites

Make sure you have installed:

- Docker Desktop
- Docker Compose
- Git

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd StockFlow
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Update the placeholder values in `.env` with secure credentials.

Configure:
- PostgreSQL credentials
- JWT secret
- Initial administrator password

### 3. Start the Application

```bash
docker compose up --build
```

### 4. Access the Application

| Service | URL |
|---|---|
| Frontend Dashboard | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Documentation | http://localhost:8000/docs |
| API Health Check | http://localhost:8000/health |

The initial administrator account is `admin@example.com`. Its password is configured through `ADMIN_SEED_PASSWORD`.

**Security:** Use a strong one-time password and unset the seed variable after initial account creation.

##  API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/login` | User authentication |
| GET | `/api/auth/me` | Get current user |
| GET / POST | `/api/products` | Manage products |
| GET / POST | `/api/suppliers` | Manage suppliers |
| GET / POST | `/api/categories` | Manage categories |
| GET / POST | `/api/warehouses` | Manage warehouses |
| GET / POST | `/api/stock/adjust` | Read and adjust stock |
| GET / POST | `/api/purchase-orders` | Manage purchase orders |
| POST | `/api/purchase-orders/{id}/submit` | Submit purchase order |
| POST | `/api/purchase-orders/{id}/approve` | Approve purchase order |
| POST | `/api/purchase-orders/{id}/receive` | Receive inventory |
| GET | `/api/reports/dashboard` | Dashboard analytics |
| GET | `/api/audit` | View audit history |

Explore interactive API documentation at `/docs`.

##  Testing

### Backend Tests

```bash
cd backend
python -m pytest -q
```

### Frontend Production Build

```bash
cd frontend
npm install
npm run build
```

The current API tests cover:

- User authentication failures.
- Product creation and searching.
- API health checks.
- Negative-stock rejection.

##  Running Without Docker

### Backend Setup

```bash
cd backend

python3 -m venv .venv

# Linux/macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate

pip install -r requirements.txt

uvicorn app.main:app --reload
```

Configure `ADMIN_SEED_PASSWORD` and `JWT_SECRET` before starting the backend.

SQLite is used by default when `DATABASE_URL` is not configured. PostgreSQL can be configured through the database URL.

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

##  Security

StockFlow incorporates the following security practices:

- Password hashing using PBKDF2-SHA256.
- Signed JWT bearer-token authentication.
- Server-side role-based authorization.
- Transaction-safe stock updates.
- Inventory movement tracking.
- Administrative audit logging.
- Environment-based secret management.
- Production HTTPS and restricted CORS configuration.

## Deployment

The application is designed for container-based deployment.

Recommended deployment steps:

1. Configure production environment variables.
2. Provision a PostgreSQL database.
3. Generate a high-entropy JWT secret.
4. Configure allowed CORS origins.
5. Build application Docker images.
6. Run database migrations.
7. Deploy behind an HTTPS reverse proxy.
8. Restrict database and Redis access to private networks.

Redis is currently infrastructure-ready for future caching and background processing. PostgreSQL remains the primary source of truth.

##  Future Enhancements

- Barcode and QR code scanning.
- Automated purchase recommendations.
- Email and real-time stock alerts.
- Advanced inventory analytics.
- Demand forecasting.
- Supplier performance analytics.
- Multi-branch inventory synchronization.
- Redis-powered background processing.

##  Project Objective

StockFlow demonstrates practical full-stack development skills through a business-oriented application involving inventory management, REST API development, relational database design, authentication, transaction management, testing, and containerization.


**Database:** PostgreSQL  
**Infrastructure:** Docker + Redis
