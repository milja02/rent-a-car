import re

import httpx
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from drf_spectacular.openapi import AutoSchema
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from app.serializers import DashboardSerializer

client = httpx.Client(timeout=5)

VEHICLE_STATUSES = ["available", "rented", "in_service", "retired"]


class ServiceError(Exception):
    def __init__(self, service):
        self.service = service


def forward(service, request):
    try:
        upstream = client.request(
            request.method,
            settings.SERVICE_URLS[service] + request.path,
            params=request.META.get("QUERY_STRING", ""),
            content=request.body,
            headers={
                "Content-Type": request.content_type or "application/json",
                "Host": request.get_host(),
            },
        )
    except httpx.RequestError:
        return JsonResponse({"detail": f"{service} service is unavailable"}, status=503)
    if upstream.status_code >= 500 and upstream.status_code not in (502, 503):
        return JsonResponse({"detail": f"{service} service returned an error"}, status=502)
    return HttpResponse(
        upstream.content,
        status=upstream.status_code,
        content_type=upstream.headers.get("content-type"),
    )


def count(service, path, status):
    try:
        response = client.get(
            settings.SERVICE_URLS[service] + path, params={"status": status, "page_size": 1}
        )
        response.raise_for_status()
    except httpx.HTTPError:
        raise ServiceError(service)
    return response.json()["count"]


@extend_schema(exclude=True)
@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


@extend_schema(responses=DashboardSerializer)
@api_view(["GET"])
def dashboard(request):
    try:
        vehicles = {status: count("vehicle", "/vehicles", status) for status in VEHICLE_STATUSES}
        active_rentals = count("rental", "/rentals", "active")
        open_orders = count("maintenance", "/maintenance-orders", "open")
    except ServiceError as error:
        return Response({"detail": f"{error.service} service is unavailable"}, status=503)
    return Response({
        "vehicles": vehicles,
        "active_rentals": active_rentals,
        "open_maintenance_orders": open_orders,
    })


class ProxySchema(AutoSchema):
    def get_operation_id(self):
        return self.method.lower() + "_" + re.sub(r"\W+", "_", self.path).strip("_")


class Proxy(APIView):
    service = None
    schema = ProxySchema()

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request, **kwargs):
        return forward(self.service, request)

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def post(self, request, **kwargs):
        return forward(self.service, request)

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def put(self, request, **kwargs):
        return forward(self.service, request)

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT)
    def patch(self, request, **kwargs):
        return forward(self.service, request)

    @extend_schema(responses=OpenApiTypes.OBJECT)
    def delete(self, request, **kwargs):
        return forward(self.service, request)
