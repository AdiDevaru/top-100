"""DRF authentication: simplejwt's JWTAuthentication."""
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed, InvalidToken
from rest_framework_simplejwt.settings import api_settings

from core.models import User


class SafeJWTAuthentication(JWTAuthentication):
    """JWT Authentication, request.user is loaded without the password."""

    def get_user(self, validated_token):
        """Fetch the user instance"""
        try:
            user_id = validated_token[api_settings.USER_ID_CLAIM]
        except KeyError:
            raise InvalidToken("Token has no user id.")

        user = User.objects.defer("password").filter(pk=user_id).first()
        if user is None:
            raise AuthenticationFailed("User not found.", code="user_not_found")
        if not user.is_active:
            raise AuthenticationFailed("User is inactive.", code="user_inactive")
        return user