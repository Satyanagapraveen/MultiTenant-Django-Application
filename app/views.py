from rest_framework import viewsets
from .models import Project
from .serializers import ProjectSerializer

class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    def get_queryset(self):
        # This function runs dynamically ON EVERY REQUEST
        return Project.objects.all()

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)