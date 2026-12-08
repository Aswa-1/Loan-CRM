
from django.db import models
from crm.models import Customer


class Bank(models.Model):
    bank_name = models.CharField(max_length=150)
    branch = models.CharField(max_length=150, blank=True)
    contact_number = models.CharField(max_length=15, blank=True)
    email = models.EmailField(blank=True)

    def __str__(self):
        return self.bank_name


class LoanScheme(models.Model):

    LOAN_TYPES = [
        ('PERSONAL', 'Personal Loan'),
        ('HOME', 'Home Loan'),
        ('BUSINESS', 'Business Loan'),
        ('VEHICLE', 'Vehicle Loan'),
        ('EDUCATION', 'Education Loan'),
    ]

    bank = models.ForeignKey(
        Bank,
        on_delete=models.CASCADE,
        related_name='schemes'
    )

    scheme_name = models.CharField(max_length=150)
    loan_type = models.CharField(
        max_length=20,
        choices=LOAN_TYPES
    )
    interest_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )
    minimum_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    maximum_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    def __str__(self):
        return self.scheme_name


class LoanApplication(models.Model):

    STATUS_CHOICES = [
        ('APPLIED', 'Applied'),
        ('PROCESSING', 'Processing'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('DISBURSED', 'Disbursed'),
        ('CLOSED', 'Closed'),
    ]

    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='loan_applications'
    )

    bank = models.ForeignKey(
        Bank,
        on_delete=models.PROTECT
    )

    scheme = models.ForeignKey(
        LoanScheme,
        on_delete=models.PROTECT
    )

    loan_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='APPLIED'
    )

    remarks = models.TextField(blank=True)

    applied_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.customer.name} - {self.scheme.scheme_name}"
