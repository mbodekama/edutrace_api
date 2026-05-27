from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import update_session_auth_hash
from .models import User
from .serializers import (
    UserSerializer,
    UserCreateSerializer,
    UserUpdateSerializer,
    ChangePasswordSerializer
)
from .permissions import IsAdminSysteme

from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from audit.utils import journaliser


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """
    Enrichit le token JWT avec les infos
    de l'utilisateur connecté
    """
    def validate(self, attrs):
        data = super().validate(attrs)

        # Ajout des infos utiles dans la réponse
        data['user'] = {
            'id': self.user.id,
            'username': self.user.username,
            'email': self.user.email,
            'nom_complet': self.user.get_full_name(),
            'role': self.user.role,
        }
        return data


class CustomTokenObtainPairView(TokenObtainPairView):
    """Login avec journalisation de la connexion"""
    serializer_class = CustomTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            # Récupérer l'utilisateur pour le journal
            from django.contrib.auth import get_user_model
            User = get_user_model()
            user = User.objects.get(
                username=request.data.get('username')
            )
            journaliser(
                utilisateur=user,
                action='connexion',
                modele='User',
                objet_id=str(user.id),
                description=f"Connexion de {user.username}",
                request=request
            )
        return response

    
class UserViewSet(viewsets.ModelViewSet):
    """
    CRUD complet sur les utilisateurs.
    Seul l'admin système peut créer/modifier/supprimer.
    """
    queryset = User.objects.all().order_by('-date_creation')

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        if self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ['create', 'destroy']:
            return [IsAdminSysteme()]
        return [IsAuthenticated()]

    @action(detail=False, methods=['get'],
            permission_classes=[IsAuthenticated])
    def moi(self, request):
        """Retourne le profil de l'utilisateur connecté"""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['post'],
            permission_classes=[IsAuthenticated])
    def changer_mot_de_passe(self, request):
        """Permet à un utilisateur de changer son mot de passe"""
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            if not user.check_password(
                serializer.validated_data['ancien_mot_de_passe']
            ):
                return Response(
                    {"ancien_mot_de_passe": "Mot de passe incorrect."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            user.set_password(
                serializer.validated_data['nouveau_mot_de_passe']
            )
            user.save()
            return Response(
                {"message": "Mot de passe modifié avec succès."},
                status=status.HTTP_200_OK
            )
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )