from django.db import models
from django.contrib.auth.models import User
from catalog.models import Service, ServicePackage


class Booking(models.Model):
    TYPE_CHOICES = [("General","General"),("Package","Package"),("Specific","Specific")]
    STATUS_CHOICES = [("Draft","Draft"),("Pending","Pending"),("Confirmed","Confirmed"),
                      ("InProgress","InProgress"),("Done","Done"),("Cancelled","Cancelled")]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="bookings")
    type = models.CharField(max_length=16, choices=TYPE_CHOICES)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="Draft")
    preferred_date = models.DateField(null=True, blank=True)
    duration_hours = models.DecimalField(max_digits=5, decimal_places=1, null=True, blank=True)
    quoted_price_cents = models.IntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)
    address = models.CharField(max_length=510, null=True, blank=True)
    package = models.ForeignKey(ServicePackage, null=True, blank=True, on_delete=models.SET_NULL)
    service = models.ForeignKey(Service, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Booking({self.id}, {self.user.username}, {self.type}, {self.status})"
