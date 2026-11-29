from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.views import APIView

from app.models import Invoice, Tariff
from app.serializers import InvoiceSerializer, QuoteRequestSerializer, QuoteSerializer, TariffSerializer


@extend_schema(exclude=True)
@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})

class TariffListCreate(generics.ListCreateAPIView):
    queryset = Tariff.objects.all()
    serializer_class = TariffSerializer

@extend_schema_view(
    get=extend_schema(
        parameters=[
            OpenApiParameter("status",str),
        ]
    )
)
class InvoiceListCreate(generics.ListCreateAPIView):
    serializer_class = InvoiceSerializer

    def get_queryset(self):
        queryset = Invoice.objects.all()
        status = self.request.query_params.get("status")
        if status:
            queryset = queryset.filter(status = status)
        return queryset

class InvoiceDetail(generics.RetrieveAPIView):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer

class QuoteCreate(APIView):
    @extend_schema(request=QuoteRequestSerializer, responses=QuoteSerializer)
    def post(self, request):
        serializer = QuoteRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        category = serializer.validated_data["category"]
        days = serializer.validated_data["days"]
        tariff = get_object_or_404(Tariff, category=category)
        return Response({
        "category": category,
        "days": days,
        "daily_price": tariff.daily_price,
        "total": tariff.daily_price * days,
        })
