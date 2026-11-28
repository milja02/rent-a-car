from rest_framework import serializers
from app.models import Vehicle

class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehiclefields = [
            "id","plate_number","make","model","year","category","status","odometar_km","fuel_level","created_at","updated_at"
        ]
        read_only_fields = ["status", "created_at","updatet_at"]

class StatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Vehicle.Status.choices)