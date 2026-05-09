CREATE TABLE IF NOT EXISTS tenants(
    id SERIAL PRIMARY KEY,
    name varchar(255) NOT NULL,
    tenant_id varchar(100) UNIQUE NOT NULL,
    db_schema varchar(100) UNIQUE NOT NULL,
)

INSERT INTO tenants (name, tenant_id, db_schema) VALUES
('Tenant A', 'tenant_a', 'schema_tenant_a'),
('Tenant B', 'tenant_b', 'schema_tenant_b')
ON CONFLICT (tenant_id) DO NOTHING;