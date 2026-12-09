"""WebSocket routes."""
from django.urls import re_path

from core.consumers import GameConsumer

websocket_urlpatterns = [
    # GAME SESSION
    re_path(r"^(?P<session_id>[0-9a-fA-F-]{36})/?$", GameConsumer.as_asgi()),
    
]