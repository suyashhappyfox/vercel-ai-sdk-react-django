from django.urls import path
from . import views

urlpatterns = [
    path("chat", views.handle_chat_data, name="chat"),
    path(
        "csrf-token", views.get_csrf_token, name="csrf-token"
    ),  # Optional: CSRF token endpoint
]
