from rest_framework import serializers
from .models import Eleve, Parent


class ParentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Parent
        fields = '__all__'
        read_only_fields = ['id', 'date_creation']


class EleveSerializer(serializers.ModelSerializer):
    parents = ParentSerializer(many=True, read_only=True)
    parents_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Parent.objects.all(),
        write_only=True,
        source='parents'
    )

    class Meta:
        model = Eleve
        fields = '__all__'
        read_only_fields = [
            'id', 'numero_identification',
            'date_creation', 'date_modification', 'cree_par'
        ]

    def create(self, validated_data):
        parents = validated_data.pop('parents', [])
        eleve = Eleve.objects.create(**validated_data)
        eleve.parents.set(parents)
        return eleve


class EleveListSerializer(serializers.ModelSerializer):
    """Sérialiseur allégé pour les listes"""

    class Meta:
        model = Eleve
        fields = [
            'id', 'numero_identification',
            'nom', 'prenom', 'sexe',
            'date_naissance', 'photo',
            'statut_dossier'
        ]