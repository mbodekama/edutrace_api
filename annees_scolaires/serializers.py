from rest_framework import serializers
from .models import AnneeScolaire


class AnneeScolaireSerializer(serializers.ModelSerializer):

    class Meta:
        model = AnneeScolaire
        fields = '__all__'
        read_only_fields = ['id', 'date_creation']

    def validate(self, attrs):
        if attrs['date_debut'] >= attrs['date_fin']:
            raise serializers.ValidationError(
                "La date de début doit être avant la date de fin."
            )
        return attrs