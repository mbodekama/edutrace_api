from rest_framework.permissions import BasePermission
from .models import User


class IsAdminSysteme(BasePermission):
    """Seul l'administrateur système a accès"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role == User.Role.ADMIN_SYSTEME
        )


class IsDirection(BasePermission):
    """Direction et admin système"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.Role.ADMIN_SYSTEME,
                User.Role.DIRECTION
            ]
        )


class IsEnseignant(BasePermission):
    """Enseignant, direction et admin"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.Role.ADMIN_SYSTEME,
                User.Role.DIRECTION,
                User.Role.ENSEIGNANT,
                User.Role.RESPONSABLE_SUIVI
            ]
        )


class IsResponsableSuivi(BasePermission):
    """Responsable suivi, direction et admin"""
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            request.user.role in [
                User.Role.ADMIN_SYSTEME,
                User.Role.DIRECTION,
                User.Role.RESPONSABLE_SUIVI
            ]
        )