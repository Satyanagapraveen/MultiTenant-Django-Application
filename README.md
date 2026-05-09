# Multi-Tenant Django Application: Architecture Comparison

This project is a containerized Django application that implements and benchmarks two distinct multi-tenancy architectures: **Row-Level Security (RLS)** and **Schema-per-Tenant Isolation**.

## 🚀 Setup & Execution

**Prerequisites:** Docker and Docker Compose must be installed.

1. Clone the repository.
2. Create your `.env` file from the provided template: `cp .env.example .env`
3. Spin up the infrastructure:
   ```bash
   docker-compose up -d --build
   ```
4. Run migrations to initialize the global identity tables:
   ```bash
   docker-compose exec app python manage.py migrate
   ```

## 🏗️ Provisioning Tenants

The system requires explicit provisioning for Schema Isolation mode. To generate a PostgreSQL schema and run migrations for a tenant:

```bash
docker-compose exec app python manage.py provision_tenant tenant_a
docker-compose exec app python manage.py provision_tenant tenant_b
```

## 📊 Benchmarking & Trade-offs

To generate dummy data (50,000 rows) and run the performance comparison:

```bash
docker-compose exec app python manage.py run_benchmarks
```

Results are saved to `results/benchmarks.json`.

## Architectural Findings

Based on our benchmark of 50,000 rows across 10 tenants:

RLS is easier to maintain operationally, but suffers from performance degradation at scale without proper composite indexing. Our benchmark showed a ~30% speed increase simply by adding a `(tenant_id, created_at)` index. However, the index size is significantly larger (1552 KB) because it contains all tenants.

Schema Isolation is the most secure and performant for read operations (38.98ms compared to indexed RLS at 44.54ms). The indexes are much smaller (128 KB) because each schema only contains one tenant's data.

The operational tax of executing `SET search_path` per request is negligible (~0.32ms), making Schema Isolation a highly viable solution for enterprise SaaS applications requiring strict data boundaries.
