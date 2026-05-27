from rest_framework import serializers
from .models import Admission
from eleves.serializers import EleveListSerializer


class AdmissionSerializer(serializers.ModelSerializer):
    eleve_detail = EleveListSerializer(
        source='eleve', read_only=True
    )
    ecole_nom = serializers.CharField(
        source='ecole.nom', read_only=True
    )
    annee_libelle = serializers.CharField(
        source='annee_scolaire.libelle', read_only=True
    )
    classe_nom = serializers.CharField(
        source='classe.__str__', read_only=True
    )

    class Meta:
        model = Admission
        fields = '__all__'
        read_only_fields = [
            'id', 'statut', 'incoherence_detectee',
            'detail_incoherence', 'traite_par',
            'date_traitement', 'soumis_par',
            'date_creation', 'date_modification'
        ]

    def validate(self, attrs):
        """
        Détecte les incohérences entre le niveau
        déclaré et l'historique réel de l'élève
        """
        eleve = attrs.get('eleve')
        niveau_declare = attrs.get('niveau_declare', '')
        type_admission = attrs.get('type_admission')

        if (type_admission == 'reinscription' and
                eleve and niveau_declare):
            from suivi.models import SuiviAnnuel

            # Récupérer le dernier suivi validé
            dernier_suivi = SuiviAnnuel.objects.filter(
                eleve=eleve,
                est_valide=True
            ).order_by('-annee_scolaire__date_debut').first()

            if dernier_suivi:
                niveau_reel = dernier_suivi.classe.niveau.nom
                if (niveau_declare.lower() !=
                        niveau_reel.lower()):
                    attrs['incoherence_detectee'] = True
                    attrs['detail_incoherence'] = (
                        f"Niveau déclaré : {niveau_declare}. "
                        f"Niveau selon historique : {niveau_reel}."
                    )
        return attrs


class AdmissionTraitementSerializer(serializers.Serializer):
    """Pour valider ou rejeter une admission"""
    decision = serializers.ChoiceField(
        choices=['valider', 'rejeter']
    )
    motif_rejet = serializers.CharField(
        required=False, allow_blank=True
    )

    def validate(self, attrs):
        if (attrs['decision'] == 'rejeter' and
                not attrs.get('motif_rejet')):
            raise serializers.ValidationError(
                {"motif_rejet": "Le motif est obligatoire "
                                "pour un rejet."}
            )
        return attrs