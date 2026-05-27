from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Eleve, Parent
from .serializers import (
    EleveSerializer,
    EleveListSerializer,
    ParentSerializer
)
from users.permissions import IsEnseignant, IsDirection


class EleveViewSet(viewsets.ModelViewSet):
    queryset = Eleve.objects.all().order_by('nom', 'prenom')
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ['nom', 'prenom', 'numero_identification']
    filterset_fields = ['sexe', 'statut_dossier']

    def get_serializer_class(self):
        if self.action == 'list':
            return EleveListSerializer
        return EleveSerializer

    def get_permissions(self):
        if self.action in ['destroy']:
            return [IsDirection()]
        return [IsEnseignant()]

    def perform_create(self, serializer):
        serializer.save(cree_par=self.request.user)

    @action(detail=True, methods=['get'])
    def historique(self, request, pk=None):
        """Retourne l'historique scolaire complet d'un élève"""
        eleve = self.get_object()
        from suivi.models import SuiviAnnuel
        from suivi.serializers import SuiviAnnuelSerializer
        suivis = SuiviAnnuel.objects.filter(
            eleve=eleve
        ).order_by('-annee_scolaire__date_debut')
        serializer = SuiviAnnuelSerializer(suivis, many=True)
        return Response(serializer.data)


class ParentViewSet(viewsets.ModelViewSet):
    queryset = Parent.objects.all()
    serializer_class = ParentSerializer
    permission_classes = [IsEnseignant]
    filter_backends = [filters.SearchFilter]
    search_fields = ['nom', 'prenom', 'telephone']