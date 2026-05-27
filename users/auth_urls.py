from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenVerifyView,
)
from .views import CustomTokenObtainPairView

urlpatterns = [
    # Login → retourne access + refresh token
    path('login/', CustomTokenObtainPairView.as_view(),
         name='token_obtain_pair'),

    # Rafraîchir le token
    path('refresh/', TokenRefreshView.as_view(),
         name='token_refresh'),

    # Vérifier la validité d'un token
    path('verify/', TokenVerifyView.as_view(),
         name='token_verify'),
]