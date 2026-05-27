from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import (
    Count, Avg, Q, F
)
from django.db.models.functions import Round

from ecoles.models import Ecole
from eleves.models import Eleve
from admissions.models import Admission
from suivi.models import SuiviAnnuel
from classes.models import Classe
from annees_scolaires.models import AnneeScolaire
from users.models import User
from users.permissions import IsDirection, IsAdminSysteme

from .serializers import (
    StatGeneraleSerializer,
    StatEcoleSerializer,
    StatClasseSerializer,
    StatAdmissionSerializer,
    EvolutionEleveSerializer
)


class StatGeneraleView(APIView):
    """
    Vue d'ensemble globale de la plateforme.
    Accessible à la direction et l'admin.
    """
    permission_classes = [IsDirection]

    def get(self, request):
        # Année courante
        annee_courante = AnneeScolaire.objects.filter(
            est_courante=True
        ).first()
        annee_label = (
            annee_courante.libelle
            if annee_courante else "Non définie"
        )

        data = {
            'total_ecoles': Ecole.objects.filter(
                est_active=True
            ).count(),

            'total_eleves': Eleve.objects.filter(
                statut_dossier='valide'
            ).count(),

            'total_utilisateurs': User.objects.filter(
                est_actif=True
            ).count(),

            'total_admissions_en_attente': Admission.objects.filter(
                statut='en_attente'
            ).count(),

            'annee_courante': annee_label,
        }

        serializer = StatGeneraleSerializer(data)
        return Response(serializer.data)


class StatParEcoleView(APIView):
    """
    Statistiques détaillées par école
    pour une année scolaire donnée.
    """
    permission_classes = [IsDirection]

    def get(self, request):
        annee_id = request.query_params.get('annee_scolaire')

        # Filtrer sur l'année courante si non précisée
        if annee_id:
            annee = AnneeScolaire.objects.filter(
                pk=annee_id
            ).first()
        else:
            annee = AnneeScolaire.objects.filter(
                est_courante=True
            ).first()

        if not annee:
            return Response(
                {"message": "Aucune année scolaire trouvée."}
            )

        ecoles = Ecole.objects.filter(est_active=True)
        result = []

        for ecole in ecoles:
            suivis = SuiviAnnuel.objects.filter(
                ecole=ecole,
                annee_scolaire=annee
            )
            total = suivis.count()

            admis = suivis.filter(
                decision='admis', est_valide=True
            ).count()

            redoublants = suivis.filter(
                decision='redoublant', est_valide=True
            ).count()

            transferes = suivis.filter(
                decision='transfere'
            ).count()

            abandonnes = suivis.filter(
                decision='abandonne'
            ).count()

            en_attente = suivis.filter(
                decision='en_attente'
            ).count()

            taux = round(
                (admis / total * 100) if total > 0 else 0, 2
            )

            result.append({
                'ecole_id': ecole.id,
                'ecole_nom': ecole.nom,
                'total_eleves': total,
                'total_classes': Classe.objects.filter(
                    ecole=ecole,
                    annee_scolaire=annee
                ).count(),
                'admis': admis,
                'redoublants': redoublants,
                'transferes': transferes,
                'abandonnes': abandonnes,
                'en_attente': en_attente,
                'taux_reussite': taux,
            })

        serializer = StatEcoleSerializer(result, many=True)
        return Response(serializer.data)


class StatParClasseView(APIView):
    """
    Statistiques détaillées par classe.
    Filtrable par école et année scolaire.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        ecole_id = request.query_params.get('ecole')
        annee_id = request.query_params.get('annee_scolaire')

        suivis = SuiviAnnuel.objects.select_related(
            'classe', 'classe__niveau', 'eleve'
        )

        if ecole_id:
            suivis = suivis.filter(ecole_id=ecole_id)
        if annee_id:
            suivis = suivis.filter(annee_scolaire_id=annee_id)
        else:
            annee = AnneeScolaire.objects.filter(
                est_courante=True
            ).first()
            if annee:
                suivis = suivis.filter(annee_scolaire=annee)

        # Grouper par classe
        classes = Classe.objects.filter(
            suivis__in=suivis
        ).distinct()

        result = []
        for classe in classes:
            suivis_classe = suivis.filter(classe=classe)
            total = suivis_classe.count()

            garcons = suivis_classe.filter(
                eleve__sexe='M'
            ).count()

            filles = suivis_classe.filter(
                eleve__sexe='F'
            ).count()

            moyenne = suivis_classe.filter(
                moyenne_annuelle__isnull=False
            ).aggregate(
                moy=Avg('moyenne_annuelle')
            )['moy']

            admis = suivis_classe.filter(
                decision='admis', est_valide=True
            ).count()

            redoublants = suivis_classe.filter(
                decision='redoublant', est_valide=True
            ).count()

            taux = round(
                (admis / total * 100) if total > 0 else 0, 2
            )

            result.append({
                'classe_id': classe.id,
                'classe_nom': classe.nom,
                'niveau': classe.niveau.nom,
                'total_eleves': total,
                'garcons': garcons,
                'filles': filles,
                'moyenne_classe': (
                    round(float(moyenne), 2)
                    if moyenne else None
                ),
                'admis': admis,
                'redoublants': redoublants,
                'taux_reussite': taux,
            })

        serializer = StatClasseSerializer(result, many=True)
        return Response(serializer.data)


class StatAdmissionsView(APIView):
    """
    Statistiques sur les admissions.
    Filtrable par école et année scolaire.
    """
    permission_classes = [IsDirection]

    def get(self, request):
        ecole_id = request.query_params.get('ecole')
        annee_id = request.query_params.get('annee_scolaire')

        admissions = Admission.objects.all()

        if ecole_id:
            admissions = admissions.filter(ecole_id=ecole_id)
        if annee_id:
            admissions = admissions.filter(
                annee_scolaire_id=annee_id
            )
        else:
            annee = AnneeScolaire.objects.filter(
                est_courante=True
            ).first()
            if annee:
                admissions = admissions.filter(
                    annee_scolaire=annee
                )

        data = {
            'total': admissions.count(),
            'nouvelles': admissions.filter(
                type_admission='nouvelle'
            ).count(),
            'reinscriptions': admissions.filter(
                type_admission='reinscription'
            ).count(),
            'transferts': admissions.filter(
                type_admission='transfert'
            ).count(),
            'validees': admissions.filter(
                statut='validee'
            ).count(),
            'rejetees': admissions.filter(
                statut='rejetee'
            ).count(),
            'en_attente': admissions.filter(
                statut='en_attente'
            ).count(),
            'avec_incoherence': admissions.filter(
                incoherence_detectee=True
            ).count(),
        }

        serializer = StatAdmissionsSerializer(data)
        return Response(serializer.data)


class EvolutionElevesView(APIView):
    """
    Evolution du nombre d'élèves
    sur toutes les années scolaires.
    Utile pour les graphiques de tendance.
    """
    permission_classes = [IsDirection]

    def get(self, request):
        ecole_id = request.query_params.get('ecole')

        annees = AnneeScolaire.objects.all().order_by(
            'date_debut'
        )
        result = []

        for annee in annees:
            suivis = SuiviAnnuel.objects.filter(
                annee_scolaire=annee
            )
            if ecole_id:
                suivis = suivis.filter(ecole_id=ecole_id)

            result.append({
                'annee': annee.libelle,
                'total_eleves': suivis.count(),
                'admis': suivis.filter(
                    decision='admis', est_valide=True
                ).count(),
                'redoublants': suivis.filter(
                    decision='redoublant', est_valide=True
                ).count(),
            })

        serializer = EvolutionEleveSerializer(
            result, many=True
        )
        return Response(serializer.data)


class DossiersEnAttenteView(APIView):
    """
    Liste des dossiers en attente de validation.
    Pour la direction : action rapide depuis le dashboard.
    """
    permission_classes = [IsDirection]

    def get(self, request):
        ecole_id = request.query_params.get('ecole')

        admissions = Admission.objects.filter(
            statut='en_attente'
        ).select_related(
            'eleve', 'ecole',
            'annee_scolaire', 'classe'
        )

        if ecole_id:
            admissions = admissions.filter(ecole_id=ecole_id)

        data = []
        for a in admissions:
            data.append({
                'id': a.id,
                'eleve': f"{a.eleve.nom} {a.eleve.prenom}",
                'numero': a.eleve.numero_identification,
                'ecole': a.ecole.nom,
                'classe': a.classe.nom,
                'type': a.get_type_admission_display(),
                'incoherence': a.incoherence_detectee,
                'detail_incoherence': a.detail_incoherence,
                'date_soumission': a.date_creation.strftime(
                    '%d/%m/%Y'
                ),
            })

        return Response(data)