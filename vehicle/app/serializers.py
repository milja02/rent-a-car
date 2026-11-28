from rest_framework import serializers
from app.models import Vehicle
from decimal import Decimal

class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehiclefields = [
            "id","plate_number","make","model","year","category","status","odometar_km","fuel_level","created_at","updated_at"
        ]
        read_only_fields = ["status", "created_at","updatet_at"]

class StatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Vehicle.Status.choices)

class OdometarSerializer(serializers.Serializer):
    odometar_km = serializers.IntegerField(min_value=0)
    fuel_level = serializers.DecimalField(max_digits=5, decimal_places=-1, min_value=Decimal("0"))

class AvailabilitySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    category = serializers.CharField()
    status = serializers.CharField()
    avialable = serializers.BooleanField()