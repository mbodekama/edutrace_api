from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Modèle utilisateur personnalisé.
    On étend AbstractUser pour garder
    tout ce que Django fournit (password, is_active, etc.)
    """

    class Role(models.TextChoices):
        ADMIN_SYSTEME       = 'admin_systeme', 'Administrateur Système'
        DIRECTION           = 'direction', 'Administration / Direction'
        ENSEIGNANT          = 'enseignant', 'Enseignant'
        RESPONSABLE_SUIVI   = 'responsable_suivi', 'Responsable Suivi Numérique'
        PARENT              = 'parent', 'Parent / Tuteur'

    role = models.CharField(
        max_length=30,
        choices=Role.choices,
        default=Role.ENSEIGNANT
    )
    telephone = models.CharField(max_length=20, blank=True)
    photo = models.ImageField(
        upload_to='users/photos/',
        null=True, blank=True
    )
    est_actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_role_display()})"