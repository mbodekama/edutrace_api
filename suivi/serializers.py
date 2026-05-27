from rest_framework import serializers
from .models import SuiviAnnuel


class SuiviAnnuelSerializer(serializers.ModelSerializer):
    eleve_nom = serializers.CharField(
        source='eleve.__str__', read_only=True
    )
    classe_nom = serializers.CharField(
        source='classe.__str__', read_only=True
    )
    annee_libelle = serializers.CharField(
        source='annee_scolaire.libelle', read_only=True
    )

    class Meta:
        model = SuiviAnnuel
        fields = '__all__'
        read_only_fields = [
            'id', 'est_valide', 'date_validation',
            'valide_par', 'date_creation',
            'date_modification', 'saisi_par'
        ]

    def validate(self, attrs):
        # Empêcher la modification d'un suivi déjà validé
        if self.instance and self.instance.est_valide:
            raise serializers.ValidationError(
                "Ce suivi est validé et ne peut plus être modifié."
            )
        return attrs