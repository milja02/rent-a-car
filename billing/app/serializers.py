from rest_framework import serializers

from app.models import Invoice, Tariff

class TariffSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tariff
        fields = [
            "id","category","daily_price","late_fee_per_hour","fuel_price_per_liter","created_at","updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice
        fields = [
            "id", "rental_id", "reservation_id", "category", "days", "late_hours",
            "missing_fuel_liters", "damage_amount", "extra_charges", "total",
            "status", "paid_at", "created_at", "updated_at",
        ]
        read_only_fields = ["total", "status", "paid_at", "created_at", "updated_at"]

        def create(self,validated_data):
            tariff = Tariff.objects.filter(category=validated_data["category"]).first()
            if tariff is None:
                raise serializers.ValidationError({"No tariff for this category."})
            validated_data["total"] = (
            validated_data["days"] * tariff.daily_price
            + validated_data.get("late_hours", 0) * tariff.late_fee_per_hour
            + validated_data.get("missing_fuel_liters", 0) * tariff.fuel_price_per_liter
            + validated_data.get("damage_amount", 0)
            + validated_data.get("extra_charges", 0)
            )
            return super().create(validated_data)

class QuoteRequestSerializer(serializers.Serializer):
    category = serializers.CharField(max_length=10)
    days = serializers.IntegerField(min_value=1)

class QuoteSerializer(serializers.Serializer):
    category = serializers.CharField()
    days = serializers.IntegerField()
    daily_price = serializers.DecimalField(max_digits=8, decimal_places=2)
    total = serializers.DecimalField(max_digits=10, decimal_places=2)