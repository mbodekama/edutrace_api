from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from .models import Admission
from .serializers import (
    AdmissionSerializer,
    AdmissionTraitementSerializer
)
from users.permissions import IsDirection, IsEnseignant
from audit.utils import journaliser


class AdmissionViewSet(viewsets.ModelViewSet):
    queryset = Admission.objects.select_related(
        'eleve', 'ecole', 'annee_scolaire', 'classe'
    ).all()
    serializer_class = AdmissionSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['statut', 'type_admission',
                        'ecole', 'annee_scolaire']
    search_fields = [
        'eleve__nom', 'eleve__prenom',
        'eleve__numero_identification'
    ]

    def get_permissions(self):
        if self.action in ['traiter', 'destroy']:
            return [IsDirection()]
        return [IsEnseignant()]

    def perform_create(self, serializer):
        admission = serializer.save(soumis_par=self.request.user)
        journaliser(
            utilisateur=self.request.user,
            action='creation',
            modele='Admission',
            objet_id=str(admission.id),
            description=(
                f"Nouvelle admission pour "
                f"{admission.eleve} à {admission.ecole}"
            ),
            request=self.request
        )

    @action(detail=True, methods=['post'],
            permission_classes=[IsDirection])
    def traiter(self, request, pk=None):
        """
        Valider ou rejeter une admission.
        Si validée → crée automatiquement un SuiviAnnuel
        """
        admission = self.get_object()

        if admission.statut != Admission.Statut.EN_ATTENTE:
            return Response(
                {"message": "Cette admission a déjà été traitée."},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = AdmissionTraitementSerializer(
            data=request.data
        )
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        decision = serializer.validated_data['decision']

        if decision == 'valider':
            admission.statut = Admission.Statut.VALIDEE
            admission.traite_par = request.user
            admission.date_traitement = timezone.now()
            admission.save()

            # Mise à jour du statut du dossier élève
            eleve = admission.eleve
            eleve.statut_dossier = 'valide'
            eleve.save()

            # Création automatique du suivi annuel
            from suivi.models import SuiviAnnuel
            SuiviAnnuel.objects.get_or_create(
                eleve=admission.eleve,
                annee_scolaire=admission.annee_scolaire,
                ecole=admission.ecole,
                defaults={
                    'classe': admission.classe,
                    'saisi_par': request.user
                }
            )

            journaliser(
                utilisateur=request.user,
                action='validation',
                modele='Admission',
                objet_id=str(admission.id),
                description=(
                    f"Admission validée pour "
                    f"{admission.eleve}"
                ),
                request=request
            )
            return Response(
                {"message": "Admission validée. "
                            "Suivi annuel créé."},
                status=status.HTTP_200_OK
            )

        else:
            admission.statut = Admission.Statut.REJETEE
            admission.motif_rejet = (
                serializer.validated_data['motif_rejet']
            )
            admission.traite_par = request.user
            admission.date_traitement = timezone.now()
            admission.save()

            journaliser(
                utilisateur=request.user,
                action='rejet',
                modele='Admission',
                objet_id=str(admission.id),
                description=(
                    f"Admission rejetée pour "
                    f"{admission.eleve}. "
                    f"Motif : {admission.motif_rejet}"
                ),
                request=request
            )
            return Response(
                {"message": "Admission rejetée."},
                status=status.HTTP_200_OK
            )