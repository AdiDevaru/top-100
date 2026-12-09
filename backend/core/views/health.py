"""Health check API: tells whether the server and the database are up."""
import redis

from django.db import Error, connection
from django.conf import settings
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

class HealthView(APIView):
    """GET /api/health/"""

    authentication_classes = []  # public: no token or visitor id needed
    throttle_classes = []  # monitors call this often

    def get(self, request):
        # Run a tiny query to prove the database connection works
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Error:
            return Response(
                {"status": "error", "database": "down"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        
        try:
            redis_client = redis.Redis.from_url(settings.REDIS_URL)
            redis_status = redis_client.ping()
            
            if not redis_status:
                return Response(
                    {"status": "error", "redis": "down"},
                    status=status.HTTP_503_SERVICE_UNAVAILABLE,
                )
            
        except Exception:
            return Response(
                {"status": "error", "redis": "down"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response({"status": "ok", "database": "up", "redis": "up"}, status=status.HTTP_200_OK)