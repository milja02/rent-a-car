from django.db import models

class Vehicle(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available"
        RENTED = "rented"
        IN_SERVICE = "in_service"
        RETIRED = "retired"

    class Category(models.TextChoices):
        ECONOMY = "economy"
        COMPACT = "compact"
        SUV = "suv"
        VAN = "van"

    class FuelType(models.TextChoices):
        PETROL = "petrol"
        DIESEL = "diesel"
        HYBRID = "hybrid"
        ELECTRIC = "electric"

    plate_number = models.CharField(max_length=15, unique=True)
    vin = models.CharField(max_length=17, unique=True)
    make = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    year = models.PositiveIntegerField()
    category = models.CharField(max_length=10, choices=Category.choices)
    fuel_type = models.CharField(max_length=10, choices=FuelType.choices)
    branch = models.CharField(max_length=50)
    status = models.CharField(max_length=15, choices = Status.choices, default= Status.AVAILABLE)
    odometer_km = models.PositiveIntegerField(default = 0)
    fuel_level = models.DecimalField(max_digits = 5, decimal_places = 1, default = 0)
    created_at = models.DateTimeField(auto_now_add = True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]
        indexes = [
            models.Index(fields=["category", "status"], name="vehicle_category_status_idx")
        ]