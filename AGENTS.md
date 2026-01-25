# AGENTS.md  
## University Management System (UMS)

This document defines **mandatory rules, context, and execution standards** for any AI agent or human developer working on this repository.

Failure to follow these instructions is considered a defect.

---

## 1. PROJECT OVERVIEW

This repository contains a **commercial-grade University Management System (UMS)** built to be:

- Finance-first
- Multi-tenant
- Customizable via configuration (not code)
- Upgrade-safe
- Resellable across multiple institutions

The system is **not a demo** and **not a one-off deployment**.

---

## 2. CORE PLATFORMS (NON-NEGOTIABLE)

### Backend
- Odoo 17 Community
- OpenEduCat (Core + LMS)
- PostgreSQL 15+
- Python 3.11+

### API Layer
- FastAPI (or equivalent modern Python API framework)
- JSON-RPC bridge to Odoo
- Redis (for caching, optional in V1)

### Frontend
- React 18
- TypeScript
- Vite
- TailwindCSS
- Axios
- Recharts

### Deployment
- Docker
- Docker Compose (single-server, V1)
- Nginx
- SSL termination

---

## 3. ABSOLUTE RULES

### 3.1 OpenEduCat Integrity
- **DO NOT modify OpenEduCat core code**
- **DO NOT fork OpenEduCat**
- **DO NOT monkey-patch Odoo internals**

All extensions must be implemented as:
- Custom Odoo addons
- API Gateway logic
- Frontend configuration

---

### 3.2 Customization Model (Critical)

All customization **MUST** be:
- Configuration-driven
- Stored in the database
- Applied at runtime
- Upgrade-safe

❌ No per-client code  
❌ No per-client branches  
❌ No per-client database schemas  

---

## 4. MULTI-TENANT MODEL (AUTHORITATIVE)

Each institution is a **tenant**.

### Mandatory Tables / Concepts
- tenant
- tenant_settings (key/value, typed JSON)
- tenant_theme
- tenant_features (feature flags)
- roles
- role_permissions
- workflows (data-driven state machines)

If a requirement can be solved via configuration:
> **DO NOT solve it with code**

---

## 5. FRONTEND ARCHITECTURE RULES

### 5.1 Structure (Required)

