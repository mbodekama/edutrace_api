from django.db import models
import uuid


class Parent(models.Model):

    class LienParente(models.TextChoices):
        PERE    = 'pere', 'Père'
        MERE    = 'mere', 'Mère'
        TUTEUR  = 'tuteur', 'Tuteur'
        AUTRE   = 'autre', 'Autre'

    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    lien_parente = models.CharField(
        max_length=20,
        choices=LienParente.choices
    )
    telephone = models.CharField(max_length=20)
    telephone_2 = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    adresse = models.TextField(blank=True)
    profession = models.CharField(max_length=100, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Parent / Tuteur'
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.get_lien_parente_display()})"


class Eleve(models.Model):

    class Sexe(models.TextChoices):
        MASCULIN = 'M', 'Masculin'
        FEMININ  = 'F', 'Féminin'

    class StatutDossier(models.TextChoices):
        EN_ATTENTE  = 'en_attente', 'En attente'
        VALIDE      = 'valide', 'Validé'
        REJETE      = 'rejete', 'Rejeté'
        TRANSFERE   = 'transfere', 'Transféré'

    # Identifiant unique généré automatiquement
    numero_identification = models.CharField(
        max_length=20,
        unique=True,
        editable=False
    )
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    sexe = models.CharField(
        max_length=1,
        choices=Sexe.choices
    )
    date_naissance = models.DateField()
    lieu_naissance = models.CharField(max_length=100)
    photo = models.ImageField(
        upload_to='eleves/photos/',
        null=True, blank=True
    )
    parents = models.ManyToManyField(
        Parent,
        related_name='eleves',
        blank=True
    )
    ecole_origine = models.CharField(max_length=200, blank=True)
    statut_dossier = models.CharField(
        max_length=20,
        choices=StatutDossier.choices,
        default=StatutDossier.EN_ATTENTE
    )
    observations_generales = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    cree_par = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='eleves_crees'
    )

    class Meta:
        verbose_name = 'Élève'
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.numero_identification})"

    def save(self, *args, **kwargs):
        # Génération automatique du numéro d'identification
        if not self.numero_identification:
            self.numero_identification = self._generer_numero()
        super().save(*args, **kwargs)

    def _generer_numero(self):
        from datetime import date
        annee = date.today().year
        uid = uuid.uuid4().hex[:6].upper()
        return f"EL-{annee}-{uid}"