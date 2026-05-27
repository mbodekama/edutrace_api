from django.db import models


class JournalAudit(models.Model):
    """
    Enregistre toutes les actions sensibles
    pour la traçabilité complète
    """

    class Action(models.TextChoices):
        CREATION        = 'creation', 'Création'
        MODIFICATION    = 'modification', 'Modification'
        SUPPRESSION     = 'suppression', 'Suppression'
        VALIDATION      = 'validation', 'Validation'
        REJET           = 'rejet', 'Rejet'
        CONNEXION       = 'connexion', 'Connexion'
        DECONNEXION     = 'deconnexion', 'Déconnexion'
        EXPORT          = 'export', 'Export PDF'

    utilisateur = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='journal_actions'
    )
    action = models.CharField(
        max_length=20,
        choices=Action.choices
    )
    modele = models.CharField(max_length=100)   # ex: "Eleve"
    objet_id = models.CharField(max_length=50)  # ID de l'objet concerné
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    date_action = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Journal d\'audit'
        verbose_name_plural = 'Journal d\'audit'
        ordering = ['-date_action']

    def __str__(self):
        return (
            f"{self.utilisateur} — {self.get_action_display()} "
            f"sur {self.modele} ({self.date_action})"
        )