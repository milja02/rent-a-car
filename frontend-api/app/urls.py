from django.urls import path
from drf_spectacular.views import SpectacularJSONAPIView, SpectacularSwaggerView

from app.views import Proxy, dashboard, health

NESTED_ROUTES = [
    ("vehicles/<str:vehicle_id>/rentals", "rental"),
    ("vehicles/<str:vehicle_id>/maintenance-orders", "maintenance"),
    ("customers/<str:customer_id>/reservations", "reservation"),
]

PREFIXES = [
    ("customers", "customer"),
    ("vehicles", "vehicle"),
    ("reservations", "reservation"),
    ("rentals", "rental"),
    ("maintenance-orders", "maintenance"),
    ("tariffs", "billing"),
    ("invoices", "billing"),
    ("quotes", "billing"),
]

urlpatterns = [
    path("health", health),
    path("api/dashboard", dashboard),
    path("openapi.json", SpectacularJSONAPIView.as_view(), name="openapi"),
    path("docs", SpectacularSwaggerView.as_view(url_name="openapi")),
]

for route, service in NESTED_ROUTES:
    urlpatterns.append(path(route, Proxy.as_view(service=service)))

for prefix, service in PREFIXES:
    urlpatterns.append(path(prefix, Proxy.as_view(service=service)))
    urlpatterns.append(path(f"{prefix}/<path:path>", Proxy.as_view(service=service)))
