from django.db import models


class Ecole(models.Model):
    nom = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    adresse = models.TextField(blank=True)
    telephone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    directeur = models.CharField(max_length=200, blank=True)
    logo = models.ImageField(
        upload_to='ecoles/logos/',
        null=True, blank=True
    )
    est_active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'École'
        verbose_name_plural = 'Écoles'
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} ({self.code})"


class AffectationUtilisateur(models.Model):
    """Lie un utilisateur à une ou plusieurs écoles"""
    utilisateur = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='affectations'
    )
    ecole = models.ForeignKey(
        Ecole,
        on_delete=models.CASCADE,
        related_name='affectations'
    )
    date_affectation = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ('utilisateur', 'ecole')
        verbose_name = 'Affectation utilisateur'

    def __str__(self):
        return f"{self.utilisateur} → {self.ecole}"