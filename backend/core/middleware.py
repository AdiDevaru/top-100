from http.cookies import SimpleCookie
from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware

from core.authentication import SafeJWTAuthentication
from core.models import User


class GameAuthMiddleware(BaseMiddleware):
    """Socket auth middleware."""
    """If nobody can be identified, the handshake gets HTTP 401."""

    async def __call__(self, scope, receive, send):
        if scope["type"] != "websocket":
            return await super().__call__(scope, receive, send)

        user = await self._get_user(scope)
        if user is None:
            return await self._deny(scope, receive, send)

        scope["user"] = user
        return await super().__call__(scope, receive, send)

    @database_sync_to_async
    def _get_user(self, scope):
        """JWT cookie first, then a guest matched by visitor_id. None if both fail."""
        headers = dict(scope["headers"])
        cookies = SimpleCookie(headers.get(b"cookie", b"").decode())
        token = cookies.get("access_token")

        if token:
            try:
                auth = SafeJWTAuthentication()
                return auth.get_user(auth.get_validated_token(token.value))
            except Exception:
                pass
            
        query = parse_qs(scope["query_string"].decode())
        visitor_id = (query.get("visitor_id") or [None])[0]
        if visitor_id:
            # Guests only, so a registered user's visitor_id can't be used to act as them
            return User.objects.defer("password").filter(visitor_id=visitor_id).first()
        return None

    @staticmethod
    async def _deny(scope, receive, send):
        """Reject the handshake with 401."""
        await receive()  # the websocket.connect event must be read first

        if "websocket.http.response" in scope.get("extensions", {}):
            body = b'{"error": "Authentication failed."}'
            await send({
                "type": "websocket.http.response.start",
                "status": 401,
                "headers": [
                    (b"content-type", b"application/json"),
                    (b"content-length", str(len(body)).encode()),
                ],
            })
            await send({"type": "websocket.http.response.body", "body": body})
        else:
            await send({"type": "websocket.close", "code": 4401})  # server without the extension