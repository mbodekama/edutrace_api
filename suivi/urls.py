from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SuiviAnnuelViewSet

router = DefaultRouter()
router.register('suivis', SuiviAnnuelViewSet, basename='suivi')

urlpatterns = [
    path('', include(router.urls)),
]