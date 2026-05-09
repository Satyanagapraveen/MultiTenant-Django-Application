from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProjectViewSet, SchemaProjectViewSet # Import the new viewset

router = DefaultRouter()
router.register(r'rls/projects', ProjectViewSet, basename='rls-project')
router.register(r'schema/projects', SchemaProjectViewSet, basename='schema-project') # ADD THIS LINE

urlpatterns = [
    path('', include(router.urls)),
]