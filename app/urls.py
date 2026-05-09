from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ProjectViewSet

router = DefaultRouter()
router.register(r'rls/projects', ProjectViewSet, basename='rls-project')

urlpatterns = [
    path('', include(router.urls)),
]