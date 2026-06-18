try:
    from django_auth_ldap.backend import LDAPBackend
except ImportError:  # pragma: no cover - settings only enables this when installed.
    LDAPBackend = object

from django.contrib.auth.backends import ModelBackend

from .auth_utils import normalize_login_username


class LocalAdminBackend(ModelBackend):
    """Keep local emergency/admin login without allowing regular local users."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        user = super().authenticate(request, username=username, password=password, **kwargs)
        if user is None:
            return None
        if user.is_staff or user.is_superuser:
            return user
        return None


class ApprovalLDAPBackend(LDAPBackend):
    """Create AD users locally, but leave first access pending admin approval."""

    def ldap_to_django_username(self, username):
        username = super().ldap_to_django_username(username)
        return normalize_login_username(username)

    def get_or_build_user(self, username, ldap_user):
        user, built = super().get_or_build_user(username, ldap_user)
        if built:
            user.is_active = False
        return user, built
