from django.urls import path
from drf_spectacular.views import SpectacularJSONAPIView

from app.views import health

urlpatterns = [
    path("health", health),
    path("openapi.json", SpectacularJSONAPIView.as_view(), name="openapi"),
    path("docs", SpectacularJSONAPIView.as_view(url_name="openapi")),
]
