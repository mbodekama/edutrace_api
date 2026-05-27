from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import JournalAuditViewSet

router = DefaultRouter()
router.register('audit', JournalAuditViewSet, basename='audit')

urlpatterns = [
    path('', include(router.urls)),
]