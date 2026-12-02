from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.views import APIView
from django.utils import timezone
from rest_framework.exceptions import APIException

from app.models import Invoice, Tariff
from app.serializers import InvoiceSerializer, QuoteRequestSerializer, QuoteSerializer, TariffSerializer

class Conflict(APIException):
    status_code = 409
    default_detail = "Conflict."

@extend_schema(exclude=True)
@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})

class TariffListCreate(generics.ListCreateAPIView):
    queryset = Tariff.objects.all()
    serializer_class = TariffSerializer

class TariffDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Tariff.objects.all()
    serializer_class = TariffSerializer
    lookup_field = "category"
    http_method_names = ["get", "put", "delete"]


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

    def create(self, request, *args, **kwargs):
        existing = Invoice.objects.filter(rental_id=request.data.get("rental_id")).first()
        if existing:
            return Response(InvoiceSerializer(existing).data)
        return super().create(request, *args, **kwargs)

class InvoiceDetail(generics.RetrieveDestroyAPIView):
    queryset = Invoice.objects.all()
    serializer_class = InvoiceSerializer

    def perform_destroy(self, instance):
        if instance.status == Invoice.Status.PAID:
            raise Conflict("A paid invoice cannot be deleted.")
        instance.delete()

class InvoicePay(APIView):
    @extend_schema(request=None, responses=InvoiceSerializer)
    def put(self, request, pk):
        invoice = get_object_or_404(Invoice, pk=pk)
        if invoice.status != Invoice.Status.ISSUED:
            raise Conflict(f"Invoice is already {invoice.status}.")
        invoice.status = Invoice.Status.PAID
        invoice.paid_at = timezone.now()
        invoice.save(update_fields=["status", "paid_at", "updated_at"])
        return Response(InvoiceSerializer(invoice).data)

class InvoiceCancel(APIView):
    @extend_schema(request=None, responses=InvoiceSerializer)
    def post(self, request, pk):
        invoice = get_object_or_404(Invoice, pk=pk)
        if invoice.status != Invoice.Status.ISSUED:
            raise Conflict("Only an issued invoice can be cancelled.")
        invoice.status = Invoice.Status.CANCELLED
        invoice.save(update_fields=["status", "updated_at"])
        return Response(InvoiceSerializer(invoice).data)

class CustomerInvoices(generics.ListAPIView):
    serializer_class = InvoiceSerializer

    def get_queryset(self):
        return Invoice.objects.filter(customer_id=self.kwargs["customer_id"])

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
