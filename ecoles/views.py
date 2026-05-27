from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from .models import Ecole, AffectationUtilisateur
from .serializers import EcoleSerializer, AffectationSerializer
from users.permissions import IsAdminSysteme, IsDirection


class EcoleViewSet(viewsets.ModelViewSet):
    queryset = Ecole.objects.all().order_by('nom')
    serializer_class = EcoleSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['nom', 'code']

    def get_permissions(self):
        if self.action in ['create', 'update',
                           'partial_update', 'destroy']:
            return [IsDirection()]
        return [IsAuthenticated()]


class AffectationViewSet(viewsets.ModelViewSet):
    queryset = AffectationUtilisateur.objects.all()
    serializer_class = AffectationSerializer
    permission_classes = [IsAdminSysteme]