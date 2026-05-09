from rest_framework import viewsets
from .models import Project
from .serializers import ProjectSerializer
from .models import SchemaProject
from .serializers import SchemaProjectSerializer
class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    def get_queryset(self):
        # This function runs dynamically ON EVERY REQUEST
        return Project.objects.all()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
class SchemaProjectViewSet(viewsets.ModelViewSet):
    serializer_class = SchemaProjectSerializer

    def get_queryset(self):
        return SchemaProject.objects.all()