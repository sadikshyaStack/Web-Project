# admin_panel/models.py
from django.db import models
from django.conf import settings  # <- important for custom user

APPOINTMENT_STATUS = [
    ('pending', 'Pending'),
    ('confirmed', 'Confirmed'),
    ('completed', 'Completed'),
    ('canceled', 'Canceled'),
]

class Appointments(models.Model):  # you can keep plural if you want
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,  # <- correct reference to user model
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    service = models.CharField(max_length=255)
    staff = models.CharField(max_length=255)
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    status = models.CharField(
        max_length=10,
        choices=APPOINTMENT_STATUS,
        default='pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.customer} - {self.service} on {self.appointment_date}"
class Service(models.Model):
    name = models.CharField(max_length=100)
    icon = models.ImageField(upload_to='services/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Staff(models.Model):
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    position = models.CharField(max_length=120, blank=True, default="")
    date_joined = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"