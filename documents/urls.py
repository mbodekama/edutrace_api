from django.urls import path
from .views import (
    FicheEleveView,
    ReleveAnnuelView,
    HistoriqueScolaireView
)

urlpatterns = [
    path(
        'documents/fiche-eleve/<int:eleve_id>/',
        FicheEleveView.as_view(),
        name='fiche-eleve'
    ),
    path(
        'documents/releve-annuel/<int:suivi_id>/',
        ReleveAnnuelView.as_view(),
        name='releve-annuel'
    ),
    path(
        'documents/historique/<int:eleve_id>/',
        HistoriqueScolaireView.as_view(),
        name='historique-scolaire'
    ),
]