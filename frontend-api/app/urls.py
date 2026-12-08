from django.urls import path
from drf_spectacular.views import SpectacularJSONAPIView, SpectacularSwaggerView

from app.views import (
    CustomerProxy,
    LoginProxy,
    Proxy,
    customer_overview,
    dashboard,
    health,
    vehicle_overview,
)

NESTED_ROUTES = [
    ("customers/<str:customer_id>/invoices", "billing"),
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
    path("api/vehicles/<int:vehicle_id>/overview", vehicle_overview),
    path("api/customers/<int:customer_id>/overview", customer_overview),
    path("openapi.json", SpectacularJSONAPIView.as_view(), name="openapi"),
    path("docs", SpectacularSwaggerView.as_view(url_name="openapi")),
    path("login", LoginProxy.as_view(service="customer")),
]

for route, service in NESTED_ROUTES:
    urlpatterns.append(path(route, Proxy.as_view(service=service)))

for prefix, service in PREFIXES:
    view = CustomerProxy if prefix == "customers" else Proxy
    urlpatterns.append(path(prefix, view.as_view(service=service)))
    urlpatterns.append(path(f"{prefix}/<path:path>", Proxy.as_view(service=service)))
