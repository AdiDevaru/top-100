"""Game API: start a new game session."""
import secrets
import string

from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from core.models import GamePlayer, GameSession


class StartGameView(APIView):
    """
    POST /api/game/start/
    AUTHENTICATION: FALSE

    Creates the game session and adds the user to it as the host.
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        visitor_id = str(request.data.get("visitor_id") or "").strip()
        category = request.data.get("category")
        mode = request.data.get("mode")

        # Basic checks
        if category not in GameSession.Category.values:
            return self._error("Invalid category.", status.HTTP_400_BAD_REQUEST)
        if mode not in GameSession.Mode.values:
            return self._error("Mode must be singleplayer or multiplayer.", status.HTTP_400_BAD_REQUEST)
        
        user = request.user 
        if user is None:
            return self._error("User not found.", status.HTTP_404_NOT_FOUND)
        
        print(f"USERNAME: {user.username}, VISITOR_ID: {visitor_id}")

        is_single = mode == GameSession.Mode.SINGLE

        # Session and its host player are created together
        with transaction.atomic():
            session = GameSession.objects.create(
                host=user,
                category=category,
                mode=mode,
                status=GameSession.Status.IN_PROGRESS if is_single else GameSession.Status.WAITING,
                started_at=timezone.now() if is_single else None,
                join_code=None if is_single else self._create_room_key(),
            )
            GamePlayer.objects.create(session=session, user=user, is_host=True)

        return Response(
            {
                "session_id": str(session.id),
                "host": user.username,
                "category": session.category,
                "mode": session.mode,
                "status": session.status,
                "join_code": session.join_code,
            },
            status=status.HTTP_201_CREATED,
        )

    def _create_room_key(self):
        """Create a random 5 character join code (capital letters and digits), retried if already used."""
        chars = string.ascii_uppercase + string.digits
        while True:
            code = "".join(secrets.choice(chars) for _ in range(5))
            if not GameSession.objects.filter(join_code=code).exists():
                return code
    
    @staticmethod
    def _error(message, code):
        return Response({"error": message}, status=code)