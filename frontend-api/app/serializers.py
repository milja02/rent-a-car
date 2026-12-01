from rest_framework import serializers


class VehicleCountsSerializer(serializers.Serializer):
    available = serializers.IntegerField()
    rented = serializers.IntegerField()
    in_service = serializers.IntegerField()
    retired = serializers.IntegerField()


class DashboardSerializer(serializers.Serializer):
    vehicles = VehicleCountsSerializer()
    active_rentals = serializers.IntegerField()
    open_maintenance_orders = serializers.IntegerField()
