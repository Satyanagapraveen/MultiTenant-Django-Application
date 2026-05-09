from rest_framework import serializers
from .models import Project
from .models import SchemaProject
class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model=Project
        fields = ['id', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']
class SchemaProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchemaProject
        fields = ['id', 'name', 'created_at']
        read_only_fields = ['id', 'created_at']