"""
ASGI config for top100 project.

ASGI config: HTTP ---> Django | WebSockets ---> Channels.
"""

import os

from django.core.asgi import get_asgi_application


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'top100.settings')

django_asgi_app = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import OriginValidator

from core.routing import websocket_urlpatterns
from core.middleware import GameAuthMiddleware
from top100.settings import CORS_ALLOWED_ORIGINS

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": OriginValidator(
        GameAuthMiddleware(
            URLRouter(websocket_urlpatterns)
        ),
        CORS_ALLOWED_ORIGINS,
    ),
})