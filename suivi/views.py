from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import SuiviAnnuel
from .serializers import SuiviAnnuelSerializer
from users.permissions import IsEnseignant, IsDirection


class SuiviAnnuelViewSet(viewsets.ModelViewSet):
    queryset = SuiviAnnuel.objects.all()
    serializer_class = SuiviAnnuelSerializer

    def get_permissions(self):
        if self.action in ['valider', 'destroy']:
            return [IsDirection()]
        return [IsEnseignant()]

    def perform_create(self, serializer):
        serializer.save(saisi_par=self.request.user)

    @action(detail=True, methods=['post'],
            permission_classes=[IsDirection])
    def valider(self, request, pk=None):
        """Validation administrative du suivi annuel"""
        suivi = self.get_object()
        if suivi.est_valide:
            return Response(
                {"message": "Ce suivi est déjà validé."},
                status=status.HTTP_400_BAD_REQUEST
            )
        suivi.est_valide = True
        suivi.date_validation = timezone.now()
        suivi.valide_par = request.user
        suivi.save()
        return Response(
            {"message": "Suivi validé avec succès."},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'],
            permission_classes=[IsDirection])
    def deverrouiller(self, request, pk=None):
        """Déverrouillage avec traçabilité"""
        suivi = self.get_object()
        suivi.est_valide = False
        suivi.date_validation = None
        suivi.valide_par = None
        suivi.save()

        # On enregistre dans le journal d'audit
        from audit.utils import journaliser
        journaliser(
            utilisateur=request.user,
            action='modification',
            modele='SuiviAnnuel',
            objet_id=str(suivi.id),
            description=f"Déverrouillage du suivi {suivi}",
            request=request
        )
        return Response(
            {"message": "Suivi déverrouillé."},
            status=status.HTTP_200_OK
        )