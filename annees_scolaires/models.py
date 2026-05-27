from django.db import models


class AnneeScolaire(models.Model):

    class Statut(models.TextChoices):
        EN_PREPARATION  = 'en_preparation', 'En préparation'
        EN_COURS        = 'en_cours', 'En cours'
        CLOTUREE        = 'cloturee', 'Clôturée'

    libelle = models.CharField(
        max_length=20,
        unique=True
    )  # ex: "2024-2025"
    date_debut = models.DateField()
    date_fin = models.DateField()
    statut = models.CharField(
        max_length=20,
        choices=Statut.choices,
        default=Statut.EN_PREPARATION
    )
    est_courante = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Année scolaire'
        verbose_name_plural = 'Années scolaires'
        ordering = ['-date_debut']

    def __str__(self):
        return self.libelle

    def save(self, *args, **kwargs):
        # Une seule année courante à la fois
        if self.est_courante:
            AnneeScolaire.objects.exclude(pk=self.pk).update(
                est_courante=False
            )
        super().save(*args, **kwargs)