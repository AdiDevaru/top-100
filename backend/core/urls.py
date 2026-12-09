"""Routes for the core app."""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from core.views import HealthView, LoginView, RegisterView, UserUpdateView, UserView, StartGameView

urlpatterns = [
    
    # HEALTH CHECK
    path("health/", HealthView.as_view()),
    
    # USER AUTH
    path("auth/register/", RegisterView.as_view()),
    path("auth/login/", LoginView.as_view()),
    path("auth/refresh/", TokenRefreshView.as_view()),  # new access token from a refresh token
    
    # USER MANAGEMENT
    path("user/update/", UserUpdateView.as_view()),
    path("user/profile/", UserView.as_view()),
    
    # GAME
    path("game/start/", StartGameView.as_view()),
    
]