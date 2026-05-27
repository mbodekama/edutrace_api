from rest_framework import serializers
from .models import JournalAudit


class JournalAuditSerializer(serializers.ModelSerializer):
    utilisateur_nom = serializers.CharField(
        source='utilisateur.__str__', read_only=True
    )

    class Meta:
        model = JournalAudit
        fields = '__all__'