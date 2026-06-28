from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('resident', 'Resident'),
        ('admin',    'Admin / Staff'),
    ]
    role  = models.CharField(max_length=20, choices=ROLE_CHOICES, default='resident')
    phone = models.CharField(max_length=20, blank=True)
    area  = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.username} ({self.role})"


class WasteReport(models.Model):
    TYPE_CHOICES = [
        ('plastic',    'Plastic / Packaging'),
        ('organic',    'Organic Waste'),
        ('hazardous',  'Hazardous / Chemical'),
        ('industrial', 'Industrial / Construction'),
        ('bulk',       'Bulk / Large Items'),
    ]
    STATUS_CHOICES = [
        ('pending',    'Pending'),
        ('dispatched', 'Dispatched'),
        ('resolved',   'Resolved'),
    ]

    reporter    = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    waste_type  = models.CharField(max_length=20, choices=TYPE_CHOICES)
    location    = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    photo       = models.ImageField(upload_to='reports/', blank=True, null=True)
    latitude    = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude   = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.waste_type} — {self.location} ({self.status})"

    class Meta:
        ordering = ['-created_at']