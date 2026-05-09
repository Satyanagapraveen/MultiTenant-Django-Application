from django.db import models

class Tenant(models.Model):
    name = models.CharField(max_length=255)
    tenant_id = models.CharField(max_length=100, unique=True)
    db_schema = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = 'tenants'