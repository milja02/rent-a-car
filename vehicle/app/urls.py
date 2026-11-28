from django.urls import path
from drf_spectacular.views import SpectacularJSONAPIView, SpectacularSwaggerView

from app.views import views, health

urlpatterns = [
    path("health", health),
    path("openapi.json", SpectacularJSONAPIView.as_view(), name="openapi"),
    path("docs", SpectacularSwaggerView.as_view(url_name="openapi")),
    path("vehicles", views.VehicleListCreate.as_view()),
    path("vehicles/<int:pk>", views.VehicleDetail.as_view()),
    path("vehicles/<int:pk>/status",views.VehicleStatus.as_view()),
    path("vehicles/<int:pk>/odometer", views.VehicleOdometer.as_view()),
    path("vehicles/<int:pk>/availability", views.VehicleAvailability.as_view()),
    path("vehicles/by-plate/<str:plate_number>", views.VehicleByPlate.as_view()),
]
