
from django.db import models
from django.contrib.auth.models import User


class EmployeeProfile(models.Model):

    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('STAFF', 'Staff'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='STAFF'
    )

    phone = models.CharField(
        max_length=15,
        blank=True
    )

    daily_target = models.PositiveIntegerField(default=100)

    joined_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.user.username
