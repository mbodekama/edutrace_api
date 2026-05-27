from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EleveViewSet, ParentViewSet

router = DefaultRouter()
router.register('eleves', EleveViewSet, basename='eleve')
router.register('parents', ParentViewSet, basename='parent')

urlpatterns = [
    path('', include(router.urls)),
]