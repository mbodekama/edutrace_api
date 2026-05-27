from django.db import models


class SuiviAnnuel(models.Model):
    """
    Historique annuel d'un élève :
    une entrée par élève, par année, par établissement
    """

    class Decision(models.TextChoices):
        ADMIS           = 'admis', 'Admis(e)'
        REDOUBLANT      = 'redoublant', 'Redoublant(e)'
        TRANSFERE       = 'transfere', 'Transféré(e)'
        ABANDONNE       = 'abandonne', 'A abandonné'
        EN_ATTENTE      = 'en_attente', 'En attente'

    eleve = models.ForeignKey(
        'eleves.Eleve',
        on_delete=models.CASCADE,
        related_name='suivis'
    )
    annee_scolaire = models.ForeignKey(
        'annees_scolaires.AnneeScolaire',
        on_delete=models.PROTECT,
        related_name='suivis'
    )
    classe = models.ForeignKey(
        'classes.Classe',
        on_delete=models.PROTECT,
        related_name='suivis'
    )
    ecole = models.ForeignKey(
        'ecoles.Ecole',
        on_delete=models.PROTECT,
        related_name='suivis'
    )

    # Résultats
    moyenne_annuelle = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True, blank=True
    )
    decision = models.CharField(
        max_length=20,
        choices=Decision.choices,
        default=Decision.EN_ATTENTE
    )
    observations = models.TextField(blank=True)

    # Validation
    est_valide = models.BooleanField(default=False)
    date_validation = models.DateTimeField(null=True, blank=True)
    valide_par = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='suivis_valides'
    )

    # Traçabilité
    saisi_par = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='suivis_saisis'
    )
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Suivi annuel'
        verbose_name_plural = 'Suivis annuels'
        # Un seul suivi par élève, par année et par école
        unique_together = ('eleve', 'annee_scolaire', 'ecole')
        ordering = ['-annee_scolaire__date_debut']

    def __str__(self):
        return (
            f"{self.eleve} — {self.annee_scolaire} "
            f"({self.get_decision_display()})"
        )