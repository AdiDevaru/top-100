"""One user table for both guest and registered players."""
import secrets

from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models


class UserManager(BaseUserManager):
    """Creates users. No email means the user is a guest."""

    def _temp_username(self, visitor_id):
        """Temporary name 'guestuser_<visitor_id>' (random tail if already taken)."""
        name = f"guestuser_{visitor_id or secrets.token_hex(4)}"
        if self.filter(username=name).exists():
            name = f"{name}_{secrets.token_hex(2)}"
        return name

    
    def create_user(self, username=None, email=None, password=None, **extra_fields):
        """Create a user. No email means a guest. No username gets a temporary one."""
        extra_fields.setdefault("is_guest", not email)
        user = self.model(
            username=username or self._temp_username(extra_fields.get("visitor_id")),
            email=self.normalize_email(email) if email else None,
            **extra_fields,
        )
        user.set_password(password)  # password=None makes an unusable password
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        """Create an admin who can log in to Django admin."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        return self.create_user(username, email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """A guest (is_guest=True) or a registered player (is_guest=False)."""

    # Basic profile
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True, null=True, blank=True)
    google_id = models.CharField(max_length=64, unique=True, null=True, blank=True)
    profile_image = models.URLField(max_length=500, blank=True)

    # Saved for every user (helps spot abuse, never used to log in)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    visitor_id = models.CharField(max_length=128, null=True, blank=True, db_index=True)

    # Status flags
    is_guest = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)  # allows Django admin login

    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]  # asked by createsuperuser

    class Meta:
        db_table = "users"

    def __str__(self):
        return self.username
    
    def to_profile(self):
        """Safe fields to show on a profile"""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "profile_image": self.profile_image,
            "google_id": self.google_id,
            "created_at": self.created_at.isoformat(),
            "last_login": self.last_login.isoformat() if self.last_login else None,
        }