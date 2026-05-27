from django.urls import path
from .views import (
    StatGeneraleView,
    StatParEcoleView,
    StatParClasseView,
    StatAdmissionsView,
    EvolutionElevesView,
    DossiersEnAttenteView
)

urlpatterns = [
    path(
        'dashboard/stats/',
        StatGeneraleView.as_view(),
        name='stats-generales'
    ),
    path(
        'dashboard/stats/ecoles/',
        StatParEcoleView.as_view(),
        name='stats-ecoles'
    ),
    path(
        'dashboard/stats/classes/',
        StatParClasseView.as_view(),
        name='stats-classes'
    ),
    path(
        'dashboard/stats/admissions/',
        StatAdmissionsView.as_view(),
        name='stats-admissions'
    ),
    path(
        'dashboard/evolution/',
        EvolutionElevesView.as_view(),
        name='evolution-eleves'
    ),
    path(
        'dashboard/dossiers-en-attente/',
        DossiersEnAttenteView.as_view(),
        name='dossiers-en-attente'
    ),
]