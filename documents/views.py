from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.http import FileResponse
from eleves.models import Eleve
from suivi.models import SuiviAnnuel
from audit.utils import journaliser
from .utils import (
    generer_fiche_eleve,
    generer_releve_annuel,
    generer_historique_scolaire
)


class FicheEleveView(APIView):
    """Génère la fiche PDF d'un élève"""
    permission_classes = [IsAuthenticated]

    def get(self, request, eleve_id):
        try:
            eleve = Eleve.objects.prefetch_related(
                'parents'
            ).get(pk=eleve_id)
        except Eleve.DoesNotExist:
            return Response(
                {"message": "Élève introuvable."},
                status=status.HTTP_404_NOT_FOUND
            )

        buffer = generer_fiche_eleve(eleve)
        journaliser(
            utilisateur=request.user,
            action='export',
            modele='Eleve',
            objet_id=str(eleve.id),
            description=f"Export fiche PDF : {eleve}",
            request=request
        )
        return FileResponse(
            buffer,
            as_attachment=True,
            filename=f"fiche_{eleve.numero_identification}.pdf"
        )


class ReleveAnnuelView(APIView):
    """Génère le relevé annuel PDF d'un suivi"""
    permission_classes = [IsAuthenticated]

    def get(self, request, suivi_id):
        try:
            suivi = SuiviAnnuel.objects.select_related(
                'eleve', 'classe', 'classe__niveau',
                'ecole', 'annee_scolaire', 'valide_par'
            ).get(pk=suivi_id)
        except SuiviAnnuel.DoesNotExist:
            return Response(
                {"message": "Suivi introuvable."},
                status=status.HTTP_404_NOT_FOUND
            )

        buffer = generer_releve_annuel(suivi)
        journaliser(
            utilisateur=request.user,
            action='export',
            modele='SuiviAnnuel',
            objet_id=str(suivi.id),
            description=f"Export relevé PDF : {suivi}",
            request=request
        )
        eleve = suivi.eleve
        return FileResponse(
            buffer,
            as_attachment=True,
            filename=(
                f"releve_{eleve.numero_identification}"
                f"_{suivi.annee_scolaire.libelle}.pdf"
            )
        )


class HistoriqueScolaireView(APIView):
    """Génère l'historique scolaire complet en PDF"""
    permission_classes = [IsAuthenticated]

    def get(self, request, eleve_id):
        try:
            eleve = Eleve.objects.get(pk=eleve_id)
        except Eleve.DoesNotExist:
            return Response(
                {"message": "Élève introuvable."},
                status=status.HTTP_404_NOT_FOUND
            )

        suivis = SuiviAnnuel.objects.filter(
            eleve=eleve
        ).select_related(
            'annee_scolaire', 'ecole', 'classe'
        ).order_by('-annee_scolaire__date_debut')

        buffer = generer_historique_scolaire(eleve, suivis)
        journaliser(
            utilisateur=request.user,
            action='export',
            modele='Eleve',
            objet_id=str(eleve.id),
            description=(
                f"Export historique scolaire PDF : {eleve}"
            ),
            request=request
        )
        return FileResponse(
            buffer,
            as_attachment=True,
            filename=(
                f"historique_{eleve.numero_identification}.pdf"
            )
        )