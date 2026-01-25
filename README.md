# APEX - OpenEduCat Education Management System

Modern, multi-tenant education management platform built on Odoo 17 + OpenEduCat with a React frontend and FastAPI gateway.

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local frontend development)
- Python 3.11+ (for local backend development)

### Development Setup

1. **Clone and configure**

   ```bash
   cd apex
   cp .env.example .env
   # Edit .env with your settings
   ```

2. **Start all services**

   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - Frontend: <http://localhost:3000>
   - API Docs: <http://localhost:8000/docs>
   - Odoo Admin: <http://localhost:8069>

### Local Development

**Backend (FastAPI):**

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend (React):**

```bash
cd frontend
npm install
npm run dev
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      React 18 Frontend                       │
│              (TypeScript, Vite, TailwindCSS)                │
└─────────────────────────┬───────────────────────────────────┘
                          │ REST API
┌─────────────────────────┴───────────────────────────────────┐
│                    FastAPI Gateway                           │
│          (Auth, Tenant Resolution, Caching)                  │
└─────────────────────────┬───────────────────────────────────┘
                          │ JSON-RPC
┌─────────────────────────┴───────────────────────────────────┐
│                 Odoo 17 + OpenEduCat                         │
│                    (Core ERP)                                │
└─────────────────────────┬───────────────────────────────────┘
                          │
                    PostgreSQL
```

## Project Structure

```
apex/
├── backend/          # FastAPI API Gateway
│   ├── app/
│   │   ├── api/      # API endpoints
│   │   ├── core/     # Config, security, database
│   │   ├── models/   # SQLAlchemy models
│   │   ├── services/ # Business logic
│   │   └── integrations/  # Odoo, Payment gateways
│   └── tests/
├── frontend/         # React 18 Application
│   ├── src/
│   │   ├── api/      # Axios client
│   │   ├── components/
│   │   ├── pages/
│   │   ├── stores/   # Zustand state
│   │   └── styles/
│   └── tests/
├── odoo/             # Odoo customizations
│   ├── addons/
│   └── config/
├── nginx/            # Reverse proxy
└── scripts/          # Deployment & backup
```

## Features

- **Multi-tenant**: Single codebase serving multiple institutions
- **Configuration-driven**: No per-client code forks
- **Role-based access**: Owner, Admin, Finance, Teacher, Student, Parent
- **Dynamic theming**: CSS variables for per-tenant branding
- **Payment integration**: Paystack, Flutterwave support

## Modules

| Module | Status | Description |
|--------|--------|-------------|
| Dashboard | ✅ | Owner/Executive KPIs |
| Finance | ✅ | Invoices, Payments, Installments |
| Students | ✅ | Student records & enrollment |
| Portal | ✅ | Student/Parent self-service |
| Admin | ✅ | Settings, Branding, Roles |
| Reports | 🔲 | CSV exports |
| Payments | ✅ | Gateway integration |

## Payment Gateway Configuration

To enable payment processing with Paystack or Flutterwave, configure your API keys in the `.env` file:

```bash
# Paystack
PAYSTACK_SECRET_KEY=sk_test_xxxxxxxxxxxxxxxxxxxxx
PAYSTACK_PUBLIC_KEY=pk_test_xxxxxxxxxxxxxxxxxxxxx

# Flutterwave
FLUTTERWAVE_SECRET_KEY=FLWSECK_TEST-xxxxxxxxxxxxxxxxxxxxx
FLUTTERWAVE_PUBLIC_KEY=FLWPUBK_TEST-xxxxxxxxxxxxxxxxxxxxx
```

**For detailed setup instructions, see [PAYMENT_GATEWAY_SETUP.md](./PAYMENT_GATEWAY_SETUP.md)**

## Deployment

1. Configure production `.env` (including payment gateway keys)
2. Run deployment script:

   ```bash
   chmod +x scripts/deploy.sh
   ./scripts/deploy.sh production
   ```

3. Set up SSL certificates in `nginx/ssl/`
4. Configure backup cron job:

   ```bash
   0 2 * * * /path/to/apex/scripts/backup.sh
   ```

## License

Commercial. OpenEduCat modules under LGPL.
