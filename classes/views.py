from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import Classe, Niveau
from .serializers import ClasseSerializer, NiveauSerializer
from users.permissions import IsDirection, IsEnseignant


class NiveauViewSet(viewsets.ModelViewSet):
    queryset = Niveau.objects.all()
    serializer_class = NiveauSerializer
    permission_classes = [IsDirection]


class ClasseViewSet(viewsets.ModelViewSet):
    queryset = Classe.objects.select_related(
        'niveau', 'ecole', 'annee_scolaire'
    ).all()
    serializer_class = ClasseSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['ecole', 'annee_scolaire', 'niveau']
    search_fields = ['nom']

    def get_permissions(self):
        if self.action in ['create', 'update',
                           'partial_update', 'destroy']:
            return [IsDirection()]
        return [IsEnseignant()]