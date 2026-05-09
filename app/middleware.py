import threading
from django.http import JsonResponse
from django.db import connection
from .models import Tenant

_thread_locals = threading.local()

def get_current_tenant():
    return getattr(_thread_locals, 'tenant', None)

class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tenant_id = request.headers.get('X-Tenant-ID')
        
        if not tenant_id:
            return JsonResponse({'error': 'X-Tenant-ID header missing'}, status=400)
            
        try:
            tenant = Tenant.objects.get(tenant_id=tenant_id)
            _thread_locals.tenant = tenant
            request.tenant = tenant
        except Tenant.DoesNotExist:
            return JsonResponse({'error': 'Tenant not found'}, status=404)
            
        # --- NEW SCHEMA ISOLATION LOGIC ---
        is_schema_mode = request.path.startswith('/api/schema/')
        
        if is_schema_mode:
            with connection.cursor() as cursor:
                cursor.execute(f'SET search_path TO "{tenant.db_schema}"')
                
        response = self.get_response(request)
        
        # --- CRITICAL SECURITY CLEANUP ---
        if is_schema_mode:
            with connection.cursor() as cursor:
                cursor.execute('SET search_path TO "public"')
                
        if hasattr(_thread_locals, 'tenant'):
            del _thread_locals.tenant
            
        return response