"""Small helper functions for USER AUTHENTICATION"""
import ipaddress

from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.response import Response

def token_response(user, user_data, status_code):
    """Reply with JWT tokens plus basic user info (registered users only)."""
    refresh = RefreshToken.for_user(user)
    return Response(
        {"access": str(refresh.access_token), "refresh": str(refresh), "user": user_data},
        status=status_code,
    )
    

def get_client_ip(request):
    """Return the caller's IP, or None if it cannot be read.

    TRUSTED_PROXY_COUNT = proxies of yours in front of Django (0 locally).
    Only the IPs those proxies added are trusted, so users cannot fake theirs.
    """
    ip = request.META.get("REMOTE_ADDR", "")

    proxies = settings.TRUSTED_PROXY_COUNT
    if proxies:
        hops = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")
        hops = [hop.strip() for hop in hops if hop.strip()]
        if len(hops) >= proxies:
            ip = hops[-proxies]  # count from the right: those entries are ours

    try:
        return str(ipaddress.ip_address(ip))
    except ValueError:
        return None