from rest_framework import serializers


class StatGeneraleSerializer(serializers.Serializer):
    """Statistiques globales de la plateforme"""
    total_ecoles = serializers.IntegerField()
    total_eleves = serializers.IntegerField()
    total_utilisateurs = serializers.IntegerField()
    total_admissions_en_attente = serializers.IntegerField()
    annee_courante = serializers.CharField()


class StatEcoleSerializer(serializers.Serializer):
    """Statistiques par école"""
    ecole_id = serializers.IntegerField()
    ecole_nom = serializers.CharField()
    total_eleves = serializers.IntegerField()
    total_classes = serializers.IntegerField()
    admis = serializers.IntegerField()
    redoublants = serializers.IntegerField()
    transferes = serializers.IntegerField()
    abandonnes = serializers.IntegerField()
    en_attente = serializers.IntegerField()
    taux_reussite = serializers.FloatField()


class StatClasseSerializer(serializers.Serializer):
    """Statistiques par classe"""
    classe_id = serializers.IntegerField()
    classe_nom = serializers.CharField()
    niveau = serializers.CharField()
    total_eleves = serializers.IntegerField()
    garcons = serializers.IntegerField()
    filles = serializers.IntegerField()
    moyenne_classe = serializers.FloatField(allow_null=True)
    admis = serializers.IntegerField()
    redoublants = serializers.IntegerField()
    taux_reussite = serializers.FloatField()


class StatAdmissionSerializer(serializers.Serializer):
    """Statistiques des admissions"""
    total = serializers.IntegerField()
    nouvelles = serializers.IntegerField()
    reinscriptions = serializers.IntegerField()
    transferts = serializers.IntegerField()
    validees = serializers.IntegerField()
    rejetees = serializers.IntegerField()
    en_attente = serializers.IntegerField()
    avec_incoherence = serializers.IntegerField()


class EvolutionEleveSerializer(serializers.Serializer):
    """Evolution des élèves par année scolaire"""
    annee = serializers.CharField()
    total_eleves = serializers.IntegerField()
    admis = serializers.IntegerField()
    redoublants = serializers.IntegerField()