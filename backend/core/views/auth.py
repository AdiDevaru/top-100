"""Register API: finds or creates a guest, or upgrades one to a registered user."""
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.utils.auth import token_response, get_client_ip
from core.models import User
from core.serializers import UserRegisterSerializer, UserLoginSerializer


class RegisterView(APIView):
    """
    POST /api/auth/register/
    AUTHENTICATION: FALSE

    Guest:      {"username", "visitor_id"}
    Registered: {"username", "visitor_id", "email", "password"}
    """

    authentication_classes = []

    def post(self, request):
        # A guest already saved for this browser (None if it is a new visitor)
        visitor_id = str(request.data.get("visitor_id") or "").strip()
        guest = User.objects.filter(visitor_id=visitor_id, is_guest=True).first()
        
        serializer = UserRegisterSerializer(
            guest, data=request.data, context={"ip": get_client_ip(request)}
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        code = status.HTTP_201_CREATED if guest is None else status.HTTP_200_OK
        if user.is_guest:
            return Response({"user": serializer.data}, status=code)  # no token
        return token_response(user, serializer.data, code)


class LoginView(APIView):
    """
    POST /auth/login/
    AUTHENTICATION: FALSE
    
    POST /api/auth/login/  {"email", "password"}
    """

    authentication_classes = []  # nobody is logged in yet, ignore any old token

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        # Refresh last login, and the IP if it can be read
        user.last_login = timezone.now()
        update_fields = ["last_login"]
        
        ip = get_client_ip(request)
        if ip:
            user.ip_address = ip
            update_fields.append("ip_address")
        user.save(update_fields=update_fields)

        # Same user fields as the register reply
        user_data = UserRegisterSerializer(user).data
        return token_response(user, user_data, status.HTTP_200_OK)