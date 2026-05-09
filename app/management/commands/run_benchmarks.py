import time
import json
import os
from django.core.management.base import BaseCommand
from django.db import connection, transaction
from app.models import Tenant, Project, SchemaProject

class Command(BaseCommand):
    help = 'Runs performance benchmarks for RLS vs Schema Isolation'

    def handle(self, *args, **options):
        self.stdout.write("Starting benchmark suite...")
        
        # 1. Setup Data
        self.setup_data()

        results = {
            "row_level": {"query_time_ms": {}, "index_size_kb": 0},
            "schema_isolation": {"query_time_ms": 0, "index_size_kb": 0},
            "connection_overhead_ms": {}
        }

        tenant = Tenant.objects.first()

        # 2. RLS Benchmarking (Without Index)
        self.drop_rls_index()
        results["row_level"]["query_time_ms"]["without_index"] = self.measure_rls_query(tenant)

        # 3. RLS Benchmarking (With Index)
        self.create_rls_index()
        results["row_level"]["query_time_ms"]["with_index"] = self.measure_rls_query(tenant)
        results["row_level"]["index_size_kb"] = self.get_index_size('projects_tenant_created_idx')

        # 4. Schema Isolation Benchmarking
        results["schema_isolation"]["query_time_ms"] = self.measure_schema_query(tenant)
        
        # Get schema index size (Default Primary Key index size for app_project)
        with connection.cursor() as cursor:
            cursor.execute(f'SET search_path TO "{tenant.db_schema}"')
            results["schema_isolation"]["index_size_kb"] = self.get_index_size('app_project_pkey')
            cursor.execute('SET search_path TO "public"')

        # 5. Connection Overhead
        results["connection_overhead_ms"]["set_search_path"] = self.measure_overhead()

        # 6. Save Results
        os.makedirs('results', exist_ok=True)
        with open('results/benchmarks.json', 'w') as f:
            json.dump(results, f, indent=2)

        self.stdout.write(self.style.SUCCESS("Benchmarks complete! Results saved to results/benchmarks.json"))

    def setup_data(self):
        self.stdout.write("Seeding 50,000 rows (this may take a minute)...")
        Project.all_objects.all().delete()
        
        # Ensure we have 10 tenants
        for i in range(10):
            t_id = f'bench_tenant_{i}'
            schema_name = f'schema_{t_id}'
            Tenant.objects.get_or_create(tenant_id=t_id, defaults={'name': f'Tenant {i}', 'db_schema': schema_name})
            
            # Ensure schema exists
            with connection.cursor() as cursor:
                cursor.execute(f'CREATE SCHEMA IF NOT EXISTS "{schema_name}"')
                cursor.execute(f'SET search_path TO "{schema_name}"')
            
            from django.core import management
            management.call_command('migrate', 'app', interactive=False, verbosity=0)
            
            with connection.cursor() as cursor:
                cursor.execute('SET search_path TO "public"')

        # Bulk Insert Data
        tenants = list(Tenant.objects.all()[:10])
        for tenant in tenants:
            # Generate RLS Projects
            Project.all_objects.bulk_create(
                [Project(tenant=tenant, name=f'RLS {tenant.tenant_id} {j}') for j in range(5000)]
            )
            # Generate Schema Projects
            with connection.cursor() as cursor:
                cursor.execute(f'SET search_path TO "{tenant.db_schema}"')
            SchemaProject.objects.bulk_create(
                [SchemaProject(name=f'Schema {tenant.tenant_id} {j}') for j in range(5000)]
            )
            with connection.cursor() as cursor:
                cursor.execute('SET search_path TO "public"')

    def drop_rls_index(self):
        with connection.cursor() as cursor:
            cursor.execute("DROP INDEX IF EXISTS projects_tenant_created_idx;")

    def create_rls_index(self):
        with connection.cursor() as cursor:
            cursor.execute("CREATE INDEX projects_tenant_created_idx ON projects (tenant_id, created_at DESC);")

    def measure_rls_query(self, tenant):
        start = time.perf_counter()
        # Force evaluation by converting to list, sorting by created_at to trigger memory sort vs index usage
        list(Project.all_objects.filter(tenant=tenant).order_by('-created_at'))
        end = time.perf_counter()
        return round((end - start) * 1000, 2)

    def measure_schema_query(self, tenant):
        with connection.cursor() as cursor:
            cursor.execute(f'SET search_path TO "{tenant.db_schema}"')
            start = time.perf_counter()
            list(SchemaProject.objects.all().order_by('-created_at'))
            end = time.perf_counter()
            cursor.execute('SET search_path TO "public"')
        return round((end - start) * 1000, 2)

    def measure_overhead(self):
        start = time.perf_counter()
        with connection.cursor() as cursor:
            for _ in range(1000):
                cursor.execute('SET search_path TO "schema_tenant_a"')
            cursor.execute('SET search_path TO "public"')
        end = time.perf_counter()
        return round(((end - start) * 1000) / 1000, 4)

    def get_index_size(self, index_name):
        with connection.cursor() as cursor:
            try:
                cursor.execute(f"SELECT pg_relation_size('{index_name}');")
                size_bytes = cursor.fetchone()[0]
                return round(size_bytes / 1024, 2)
            except Exception:
                return 0.0