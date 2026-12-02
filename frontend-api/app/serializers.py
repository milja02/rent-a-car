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


class VehicleOverviewSerializer(serializers.Serializer):
    vehicle = serializers.DictField()
    current_rental = serializers.DictField(allow_null=True)
    open_maintenance_orders = serializers.ListField(child=serializers.DictField())
    rental_history = serializers.ListField(child=serializers.DictField())


class CustomerOverviewSerializer(serializers.Serializer):
    customer = serializers.DictField()
    reservations = serializers.ListField(child=serializers.DictField())
    invoices = serializers.ListField(child=serializers.DictField())
