from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import AnneeScolaire
from .serializers import AnneeScolaireSerializer
from users.permissions import IsAdminSysteme, IsDirection


class AnneeScolaireViewSet(viewsets.ModelViewSet):
    queryset = AnneeScolaire.objects.all()
    serializer_class = AnneeScolaireSerializer

    def get_permissions(self):
        if self.action in ['create', 'update',
                           'partial_update', 'destroy']:
            return [IsAdminSysteme()]
        return [IsDirection()]

    @action(detail=False, methods=['get'])
    def courante(self, request):
        """Retourne l'année scolaire en cours"""
        try:
            annee = AnneeScolaire.objects.get(est_courante=True)
            return Response(AnneeScolaireSerializer(annee).data)
        except AnneeScolaire.DoesNotExist:
            return Response(
                {"message": "Aucune année scolaire en cours."},
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=True, methods=['post'],
            permission_classes=[IsAdminSysteme])
    def cloturer(self, request, pk=None):
        """Clôture une année scolaire"""
        annee = self.get_object()
        annee.statut = AnneeScolaire.Statut.CLOTUREE
        annee.est_courante = False
        annee.save()
        return Response(
            {"message": f"Année {annee.libelle} clôturée."}
        )