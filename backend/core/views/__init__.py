"""Expose views for urls.py."""
from .auth import LoginView, RegisterView
from .health import HealthView
from .user import UserUpdateView, UserView

__all__ = ["UserView", "HealthView", "LoginView", "RegisterView", "UserUpdateView"]