from rest_framework import serializers
from .models import Ecole, AffectationUtilisateur


class EcoleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Ecole
        fields = '__all__'
        read_only_fields = ['id', 'date_creation', 'date_modification']


class AffectationSerializer(serializers.ModelSerializer):

    class Meta:
        model = AffectationUtilisateur
        fields = '__all__'
        read_only_fields = ['id', 'date_affectation']