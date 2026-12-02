from django.urls import path
from drf_spectacular.views import SpectacularJSONAPIView, SpectacularSwaggerView

from app import views

urlpatterns = [
    path("health", views.health),
    path("openapi.json", SpectacularJSONAPIView.as_view(), name="openapi"),
    path("docs", SpectacularSwaggerView.as_view(url_name="openapi")),
    path("tariffs", views.TariffListCreate.as_view()),
    path("tariffs/<str:category>", views.TariffDetail.as_view()),
    path("invoices", views.InvoiceListCreate.as_view()),
    path("invoices/<int:pk>", views.InvoiceDetail.as_view()),
    path("invoices/<int:pk>/pay", views.InvoicePay.as_view()),
    path("invoices/<int:pk>/cancel", views.InvoiceCancel.as_view()),
    path("customers/<int:customer_id>/invoices", views.CustomerInvoices.as_view()),
    path("quotes", views.QuoteCreate.as_view()),
]
