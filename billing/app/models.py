from django.db import models

class Tariff(models.Model):
    category = models.CharField(max_length=10, unique=True)
    daily_price = models.DecimalField(max_digits=8, decimal_places=2)
    late_fee_per_hour = models.DecimalField(max_digits=8, decimal_places=2)
    fuel_price_per_liter = models.DecimalField(max_digits=6, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["category"]

class Invoice(models.Model):
    class Status(models.TextChoices):
        ISSUED = "issued"
        PAID = "paid"
        CANCELLED = "cancelled"

    rental_id = models.PositiveBigIntegerField(unique=True)
    reservation_id = models.PositiveBigIntegerField(db_index=True)
    customer_id = models.PositiveBigIntegerField(null=True, blank=True, db_index=True)
    category = models.CharField(max_length=10)
    days = models.PositiveIntegerField()
    late_hours = models.PositiveIntegerField(default = 0)
    missing_fuel_liters = models.DecimalField(max_digits=5, decimal_places=1, default=0)
    damage_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    extra_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices = Status.choices, default = Status.ISSUED)
    paid_at = models.DateTimeField(null = True, blank = True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-id"]
