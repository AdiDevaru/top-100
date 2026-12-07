"""Register API: finds or creates a guest, or upgrades one to a registered user."""
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated

from core.utils.auth import token_response, get_client_ip
from core.models import User, Movies
from core.serializers import UserRegisterSerializer, UserLoginSerializer

class UserUpdateView(APIView):
    """
    POST /api/auth/update-username/
    AUTHENTICATION: FALSE

    Sets username for a guest, or checks if a username is available for a registered user.
    """

    authentication_classes = []

    def post(self, request):
        username = request.data.get("username", "").strip()
        visitor_id = request.data.get("visitor_id", "").strip()
        email = request.data.get("email", "").strip()
        
        try:
            # Username validation
            if not username or len(username) > 150:
                return Response(
                    {"error": "Username must be 1 to 150 characters."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Fetch user instance
            if email: user = User.objects.filter(email__iexact=email).first()
            else: user = User.objects.filter(visitor_id=visitor_id, is_guest=True).first()
                
            if user is None:
                return Response(
                    {"error": "User not found."}, 
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # Check if the username is already taken by another user
            taken = User.objects.filter(username__iexact=username).exclude(pk=user.pk)
            if taken.exists():
                return Response(
                    {"error": "This username is already taken."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            
            # Set the username and save
            user.username = username
            user.save(update_fields=["username"])
            return Response(
                {"message": "Username set successfully."},
                status=status.HTTP_200_OK
            )
        
        except Exception as e:
            return Response(
                {"error": str(e)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class UserView(APIView):
    """GET /api/user/profile/"""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"user": request.user.to_profile()}, status=status.HTTP_200_OK)
        