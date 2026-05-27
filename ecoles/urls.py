from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EcoleViewSet, AffectationViewSet

router = DefaultRouter()
router.register('ecoles', EcoleViewSet, basename='ecole')
router.register('affectations', AffectationViewSet,
                basename='affectation')

urlpatterns = [
    path('', include(router.urls)),
]