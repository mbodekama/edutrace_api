from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """Lecture d'un utilisateur"""

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email',
            'first_name', 'last_name',
            'role', 'telephone', 'photo',
            'est_actif', 'date_creation'
        ]
        read_only_fields = ['id', 'date_creation']


class UserCreateSerializer(serializers.ModelSerializer):
    """Création d'un utilisateur avec mot de passe"""
    password = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            'username', 'email',
            'first_name', 'last_name',
            'role', 'telephone', 'photo',
            'password', 'password_confirm'
        ]

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError(
                {"password": "Les mots de passe ne correspondent pas."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    """Mise à jour d'un utilisateur"""

    class Meta:
        model = User
        fields = [
            'email', 'first_name', 'last_name',
            'role', 'telephone', 'photo', 'est_actif'
        ]


class ChangePasswordSerializer(serializers.Serializer):
    """Changement de mot de passe"""
    ancien_mot_de_passe = serializers.CharField(write_only=True)
    nouveau_mot_de_passe = serializers.CharField(
        write_only=True,
        validators=[validate_password]
    )
    confirmation = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs['nouveau_mot_de_passe'] != attrs['confirmation']:
            raise serializers.ValidationError(
                {"confirmation": "Les mots de passe ne correspondent pas."}
            )
        return attrs