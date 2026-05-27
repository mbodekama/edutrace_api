from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework.permissions import AllowAny

# =============================================================
# CONFIGURATION SWAGGER
# =============================================================
schema_view = get_schema_view(
    openapi.Info(
        title="API Suivi Scolaire",
        default_version="v1",
        description="""
        API REST pour la gestion et le suivi scolaire
        des écoles communautaires.

        ## Authentification
        Utiliser le endpoint `/api/auth/login/` pour obtenir
        un token JWT, puis l'inclure dans les headers :
        `Authorization: Bearer <token>`
        """,
        contact=openapi.Contact(email="admin@suivi-scolaire.com"),
        license=openapi.License(name="Privé"),
    ),
    public=True,
    permission_classes=[AllowAny],
)


# =============================================================
# URLS PRINCIPALES
# =============================================================
urlpatterns = [

    # Admin Django
    path('admin/', admin.site.urls),

    # Documentation API
    path('swagger/', schema_view.with_ui(
        'swagger', cache_timeout=0), name='swagger-ui'
    ),
    path('redoc/', schema_view.with_ui(
        'redoc', cache_timeout=0), name='redoc-ui'
    ),

    # Authentification JWT
    path('api/auth/', include('users.auth_urls')),

    # Modules métier
    path('api/', include('users.urls')),
    path('api/', include('ecoles.urls')),
    path('api/', include('annees_scolaires.urls')),
    path('api/', include('classes.urls')),
    path('api/', include('eleves.urls')),
    path('api/', include('admissions.urls')),
    path('api/', include('suivi.urls')),
    path('api/', include('documents.urls')),
    path('api/', include('dashboard.urls')),
    path('api/', include('audit.urls')),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)