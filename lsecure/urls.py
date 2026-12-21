from django.urls import path
from . import views

urlpatterns = [
    path("", views.home),
    path("register/", views.register),
    path("login/", views.insecure_login),
    path("logout/", views.logout_view),
    path("profile/<int:user_id>/", views.profile),
    path("history/<int:user_id>/", views.history),
    path("gamble/", views.gamble),
    path("search/", views.search_users),
    path("recover/", views.recover_password)
]