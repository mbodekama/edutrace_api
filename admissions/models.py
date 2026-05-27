from django.db import models


class Admission(models.Model):

    class TypeAdmission(models.TextChoices):
        NOUVELLE    = 'nouvelle', 'Nouvelle admission'
        REINSCRIPTION = 'reinscription', 'Réinscription'
        TRANSFERT   = 'transfert', 'Transfert entrant'

    class Statut(models.TextChoices):
        EN_ATTENTE  = 'en_attente', 'En attente'
        VALIDEE     = 'validee', 'Validée'
        REJETEE     = 'rejetee', 'Rejetée'

    eleve = models.ForeignKey(
        'eleves.Eleve',
        on_delete=models.CASCADE,
        related_name='admissions'
    )
    ecole = models.ForeignKey(
        'ecoles.Ecole',
        on_delete=models.PROTECT,
        related_name='admissions'
    )
    annee_scolaire = models.ForeignKey(
        'annees_scolaires.AnneeScolaire',
        on_delete=models.PROTECT,
        related_name='admissions'
    )
    classe = models.ForeignKey(
        'classes.Classe',
        on_delete=models.PROTECT,
        related_name='admissions'
    )
    type_admission = models.CharField(
        max_length=20,
        choices=TypeAdmission.choices,
        default=TypeAdmission.NOUVELLE
    )
    statut = models.CharField(
        max_length=20,
        choices=Statut.choices,
        default=Statut.EN_ATTENTE
    )

    # Niveau déclaré par le parent vs historique réel
    niveau_declare = models.CharField(max_length=50, blank=True)
    incoherence_detectee = models.BooleanField(default=False)
    detail_incoherence = models.TextField(blank=True)

    # Validation ou rejet
    motif_rejet = models.TextField(blank=True)
    traite_par = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='admissions_traitees'
    )
    date_traitement = models.DateTimeField(null=True, blank=True)

    # Traçabilité
    soumis_par = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='admissions_soumises'
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Admission'
        verbose_name_plural = 'Admissions'
        # Un élève ne peut avoir qu'une admission
        # par année et par école
        unique_together = ('eleve', 'annee_scolaire', 'ecole')
        ordering = ['-date_creation']

    def __str__(self):
        return (
            f"{self.eleve} — {self.ecole} "
            f"({self.annee_scolaire}) [{self.get_statut_display()}]"
        )