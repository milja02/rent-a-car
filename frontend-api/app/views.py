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

from app.jwt_auth import auth_headers
from app.serializers import CustomerOverviewSerializer, DashboardSerializer, VehicleOverviewSerializer

client = httpx.Client(timeout=5)

VEHICLE_STATUSES = ["available", "rented", "in_service", "retired"]


class ServiceError(Exception):
    def __init__(self, service):
        self.service = service


class NotFound(Exception):
    pass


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
                **auth_headers(),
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


def fetch(service, path, params=None):
    try:
        response = client.get(settings.SERVICE_URLS[service] + path, params=params, headers=auth_headers())
    except httpx.RequestError:
        raise ServiceError(service)
    if response.status_code == 404:
        raise NotFound()
    if response.status_code != 200:
        raise ServiceError(service)
    return response.json()


def count(service, path, status):
    return fetch(service, path, {"status": status, "page_size": 1})["count"]


def results(service, path, params=None):
    return fetch(service, path, {"page_size": 100, **(params or {})})["results"]


def aggregate(build):
    try:
        return Response(build())
    except NotFound:
        return Response({"detail": "Not found."}, status=404)
    except ServiceError as error:
        return Response({"detail": f"{error.service} service is unavailable"}, status=503)


@extend_schema(exclude=True)
@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


@extend_schema(responses=DashboardSerializer)
@api_view(["GET"])
def dashboard(request):
    return aggregate(lambda: {
        "vehicles": {status: count("vehicle", "/vehicles", status) for status in VEHICLE_STATUSES},
        "active_rentals": count("rental", "/rentals", "active"),
        "open_maintenance_orders": count("maintenance", "/maintenance-orders", "open"),
    })


@extend_schema(responses=VehicleOverviewSerializer)
@api_view(["GET"])
def vehicle_overview(request, vehicle_id):
    def build():
        vehicle = fetch("vehicle", f"/vehicles/{vehicle_id}")
        rentals = results("rental", f"/vehicles/{vehicle_id}/rentals")
        orders = results("maintenance", f"/vehicles/{vehicle_id}/maintenance-orders")
        return {
            "vehicle": vehicle,
            "current_rental": next((r for r in rentals if r["status"] == "active"), None),
            "open_maintenance_orders": [o for o in orders if o["status"] == "open"],
            "rental_history": rentals,
        }

    return aggregate(build)


@extend_schema(responses=CustomerOverviewSerializer)
@api_view(["GET"])
def customer_overview(request, customer_id):
    def build():
        return {
            "customer": fetch("customer", f"/customers/{customer_id}"),
            "reservations": results("reservation", f"/customers/{customer_id}/reservations"),
            "invoices": results("billing", f"/customers/{customer_id}/invoices"),
        }

    return aggregate(build)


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


class LoginProxy(Proxy):
    http_method_names = ["post"]

    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT, auth=[])
    def post(self, request, **kwargs):
        return forward(self.service, request)


class CustomerProxy(Proxy):
    @extend_schema(request=OpenApiTypes.OBJECT, responses=OpenApiTypes.OBJECT, auth=[])
    def post(self, request, **kwargs):
        return forward(self.service, request)
