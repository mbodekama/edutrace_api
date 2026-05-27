from rest_framework import serializers
from .models import Classe, Niveau


class NiveauSerializer(serializers.ModelSerializer):

    class Meta:
        model = Niveau
        fields = '__all__'


class ClasseSerializer(serializers.ModelSerializer):
    niveau_nom = serializers.CharField(
        source='niveau.nom', read_only=True
    )
    ecole_nom = serializers.CharField(
        source='ecole.nom', read_only=True
    )
    annee_libelle = serializers.CharField(
        source='annee_scolaire.libelle', read_only=True
    )
    nombre_eleves = serializers.SerializerMethodField()

    class Meta:
        model = Classe
        fields = '__all__'
        read_only_fields = ['id', 'date_creation']

    def get_nombre_eleves(self, obj):
        return obj.suivis.count()