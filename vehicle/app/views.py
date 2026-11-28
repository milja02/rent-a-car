from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.views import APIView

from app.models import Vehicle
from app.serializers import StatusSerializer, VehicleSerializer


@extend_schema(exclude=True)
@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})

@extend_schema_view(
    get=extend_schema(
        parameters=[
            OpenApiParameter("category",str),
            OpenApiParameter("status",str),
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
            status = queryset.filter(status=status)
        return queryset

class VehicleDetail(generics.RetrieveAPIView):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer

class VehicleStatus(APIView):
    @extend_schema(request=StatusSerializer, responses=Vehicle)
    def post(self,request,pk):
        vehicle = get_object_or_404(Vehicle, pk=pk)
        serializer = StatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vehicle.status = serializer.validated_data["status"]
        vehicle.save(update_fields=["status", "updated_at"])
        return Response(VehicleSerializer(vehicle).data)
    