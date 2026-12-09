"""Expose views for urls.py."""
from .auth import LoginView, RegisterView
from .health import HealthView
from .user import UserUpdateView, UserView
from .game import StartGameView

__all__ = [
    "UserView",
    "HealthView",
    "LoginView",
    "RegisterView",
    "UserUpdateView",
    "StartGameView"
]