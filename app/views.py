from django.shortcuts import render
from .models import Project
from .serializers import ProjectSerializer
# Create your views here.
from rest_framework import viewsets
class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

    def perform_create(self, serializer):
        serializer.save(tenant=self.request.tenant)
