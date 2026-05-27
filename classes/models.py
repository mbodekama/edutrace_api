from django.db import models


class Niveau(models.Model):
    """CP, CE1, CE2, CM1, CM2..."""
    nom = models.CharField(max_length=50, unique=True)
    ordre = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = 'Niveau'
        ordering = ['ordre']

    def __str__(self):
        return self.nom


class Classe(models.Model):
    nom = models.CharField(max_length=100)
    niveau = models.ForeignKey(
        Niveau,
        on_delete=models.PROTECT,
        related_name='classes'
    )
    ecole = models.ForeignKey(
        'ecoles.Ecole',
        on_delete=models.CASCADE,
        related_name='classes'
    )
    annee_scolaire = models.ForeignKey(
        'annees_scolaires.AnneeScolaire',
        on_delete=models.CASCADE,
        related_name='classes'
    )
    enseignant_principal = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='classes_principales'
    )
    capacite_max = models.PositiveIntegerField(default=40)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Classe'
        unique_together = ('nom', 'ecole', 'annee_scolaire')
        ordering = ['niveau__ordre', 'nom']

    def __str__(self):
        return f"{self.nom} — {self.ecole} ({self.annee_scolaire})"