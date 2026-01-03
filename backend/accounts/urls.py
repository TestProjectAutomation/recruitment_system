from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from accounts.views import RegisterView, MeView, MyProfileView

urlpatterns = [
    path("register/", RegisterView.as_view()),
    path("login/", TokenObtainPairView.as_view()),
    path("refresh-token/", TokenRefreshView.as_view()),
    path("me/", MeView.as_view()),
    path("profile/", MyProfileView.as_view()),
]
