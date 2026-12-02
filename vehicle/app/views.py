from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models import Vehicle
from app.serializers import (
    AvailabilitySerializer,
    OdometerSerializer,
    StatusSerializer,
    VehicleSerializer,
)

ALLOWED_TRANSITIONS = {
    "available": {"rented", "in_service", "retired"},
    "rented": {"available"},
    "in_service": {"available", "retired"},
    "retired": set(),
}


class Conflict(APIException):
    status_code = 409
    default_detail = "Conflict."


def check_can_delete(vehicle):
    if vehicle.status == Vehicle.Status.RENTED:
        raise Conflict("A rented vehicle cannot be deleted.")


@extend_schema(exclude=True)
@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})


@extend_schema_view(
    get=extend_schema(
        parameters=[
            OpenApiParameter("category", str),
            OpenApiParameter("status", str),
        ]
    )
)
class VehicleListCreate(generics.ListCreateAPIView):
    serializer_class = VehicleSerializer

    def get_queryset(self):
        queryset = Vehicle.objects.all()
        category = self.request.query_params.get("category")
        status = self.request.query_params.get("status")
        if category:
            queryset = queryset.filter(category=category)
        if status:
            queryset = queryset.filter(status=status)
        return queryset


class VehicleDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer
    http_method_names = ["get", "put", "delete"]

    def perform_destroy(self, instance):
        check_can_delete(instance)
        instance.delete()


class VehicleStatus(APIView):
    @extend_schema(request=StatusSerializer, responses=VehicleSerializer)
    def post(self, request, pk):
        vehicle = get_object_or_404(Vehicle, pk=pk)
        serializer = StatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]
        if new_status not in ALLOWED_TRANSITIONS[vehicle.status]:
            raise Conflict(f"Cannot change status from {vehicle.status} to {new_status}.")
        vehicle.status = new_status
        vehicle.save(update_fields=["status", "updated_at"])
        return Response(VehicleSerializer(vehicle).data)


class VehicleOdometer(APIView):
    @extend_schema(request=OdometerSerializer, responses=VehicleSerializer)
    def put(self, request, pk):
        vehicle = get_object_or_404(Vehicle, pk=pk)
        serializer = OdometerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if serializer.validated_data["odometer_km"] < vehicle.odometer_km:
            raise ValidationError({"odometer_km": "Odometer cannot decrease."})
        vehicle.odometer_km = serializer.validated_data["odometer_km"]
        vehicle.fuel_level = serializer.validated_data.get("fuel_level", vehicle.fuel_level)
        vehicle.save(update_fields=["odometer_km", "fuel_level", "updated_at"])
        return Response(VehicleSerializer(vehicle).data)


class VehicleAvailability(APIView):
    @extend_schema(responses=AvailabilitySerializer)
    def get(self, request, pk):
        vehicle = get_object_or_404(Vehicle, pk=pk)
        return Response({
            "id": vehicle.id,
            "category": vehicle.category,
            "status": vehicle.status,
            "available": vehicle.status == Vehicle.Status.AVAILABLE,
        })


class VehicleByPlate(APIView):
    @extend_schema(responses={204: None})
    def delete(self, request, plate_number):
        vehicle = get_object_or_404(Vehicle, plate_number=plate_number)
        check_can_delete(vehicle)
        vehicle.delete()
        return Response(status=204)
