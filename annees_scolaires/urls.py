from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AnneeScolaireViewSet

router = DefaultRouter()
router.register('annees-scolaires', AnneeScolaireViewSet,
                basename='annee-scolaire')

urlpatterns = [
    path('', include(router.urls)),
]