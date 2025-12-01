from django.urls import path
from .views import health, query, upload

urlpatterns = [
    path("health", health),
    path("query", query),
    path("upload", upload),
]
