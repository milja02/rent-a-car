from decimal import Decimal

from rest_framework import serializers

from app.models import Vehicle


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = [
            "id", "plate_number", "vin", "make", "model", "year", "category",
            "fuel_type", "branch", "status", "odometer_km", "fuel_level", "created_at", "updated_at",
        ]
        read_only_fields = ["status", "created_at", "updated_at"]


class StatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Vehicle.Status.choices)


class OdometerSerializer(serializers.Serializer):
    odometer_km = serializers.IntegerField(min_value=0)
    fuel_level = serializers.DecimalField(
        max_digits=5, decimal_places=1, min_value=Decimal("0"), required=False
    )


class AvailabilitySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    category = serializers.CharField()
    status = serializers.CharField()
    available = serializers.BooleanField()
