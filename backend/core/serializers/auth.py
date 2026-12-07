"""Serializer that checks, creates and updates users (guest or registered)."""
from django.contrib.auth import password_validation
from django.utils import timezone
from rest_framework import serializers

from core.models import User


class UserRegisterSerializer(serializers.ModelSerializer):
    """Checks the input and creates or updates the user.

    Required: visitor_id (and the IP, passed in the context).
    Optional: username, and email + password together (which makes a registered user).
    No username means a temporary one: guestuser_<visitor_id>.
    If an instance is passed in (the guest matched by visitor_id), it is updated.
    """

    username = serializers.CharField(max_length=150, required=False)
    visitor_id = serializers.CharField(write_only=True, max_length=128)
    email = serializers.EmailField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "visitor_id", "is_guest")
        read_only_fields = ("id", "is_guest")

    def validate_username(self, value):
        """Username must be free (ignore the guest we are updating)."""
        taken = User.objects.filter(username__iexact=value)
        if self.instance:
            taken = taken.exclude(pk=self.instance.pk)
        if taken.exists():
            raise serializers.ValidationError("This username is already taken.")
        return value

    def validate_email(self, value):
        """If an email is given, it must not be used already."""
        value = value.lower()
        if value and User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("This email is already registered.")
        return value or None

    def validate_password(self, value):
        """If a password is given, apply Django's password rules."""
        if value:
            password_validation.validate_password(value)
        return value or None

    
    def validate(self, data):
        """IP is required, and email and password come as a pair."""
        ip = self.context.get("ip")
        if not ip:
            raise serializers.ValidationError("Could not detect your IP address.")
        data["ip_address"] = ip

        if data.get("email") and not data.get("password"):
            raise serializers.ValidationError({"password": "Password is required."})
        if data.get("password") and not data.get("email"):
            raise serializers.ValidationError({"email": "Email is required."})
        return data

    def create(self, validated_data):
        """New user: a guest, or registered if an email was sent."""
        if validated_data.get("email"):
            validated_data["last_login"] = timezone.now()  # registered users only
        return User.objects.create_user(**validated_data)

    def update(self, instance, validated_data):
        """Returning guest: refresh the details; with email + password, upgrade."""
        password = validated_data.pop("password", None)
        for field, value in validated_data.items():
            setattr(instance, field, value)

        if validated_data.get("email"):
            instance.is_guest = False
            instance.set_password(password)  # saved as a hash
            instance.last_login = timezone.now()  # registered users only
        instance.save()
        return instance
    
class UserLoginSerializer(serializers.Serializer):
    """Checks email + password and finds the user."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        """Give one vague error, so nobody can guess which part was wrong."""
        user = User.objects.filter(email__iexact=data["email"], is_guest=False).first()
        if not user or not user.is_active or not user.check_password(data["password"]):
            raise serializers.ValidationError("Invalid email or password.")
        data["user"] = user
        return data