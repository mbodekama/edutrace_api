from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from .models import JournalAudit
from .serializers import JournalAuditSerializer
from users.permissions import IsAdminSysteme


class JournalAuditViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Journal d'audit en lecture seule.
    Seul l'admin système peut consulter.
    """
    queryset = JournalAudit.objects.all()
    permission_classes = [IsAdminSysteme]
    filter_backends = [filters.SearchFilter]
    search_fields = ['modele', 'action', 'description']