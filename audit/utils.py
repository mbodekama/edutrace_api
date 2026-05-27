from .models import JournalAudit


def journaliser(utilisateur, action, modele,
                objet_id, description, request=None):
    """
    Fonction utilitaire pour enregistrer
    une action dans le journal d'audit
    """
    ip = None
    if request:
        ip = request.META.get('HTTP_X_FORWARDED_FOR')
        if ip:
            ip = ip.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')

    JournalAudit.objects.create(
        utilisateur=utilisateur,
        action=action,
        modele=modele,
        objet_id=str(objet_id),
        description=description,
        ip_address=ip
    )