from django.urls import path
from drf_spectacular.views import SpectacularJSONAPIView, SpectacularSwaggerView

from app import views

urlpatterns = [
    path("health", views.health),
    path("openapi.json", SpectacularJSONAPIView.as_view(), name="openapi"),
    path("docs", SpectacularSwaggerView.as_view(url_name="openapi")),
    path("tarrifs", views.TariffListCreate.as_view()),
    path("invoices", views.InvoiceListCreate.as_view()),
    path("invoices/<inth:pk>", views.InvoiceDetail.as_view()),
    path("quotes", views.QuoteCreate.as_view()),
]
