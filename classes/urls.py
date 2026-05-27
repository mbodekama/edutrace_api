from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ClasseViewSet, NiveauViewSet

router = DefaultRouter()
router.register('niveaux', NiveauViewSet, basename='niveau')
router.register('classes', ClasseViewSet, basename='classe')

urlpatterns = [
    path('', include(router.urls)),
]