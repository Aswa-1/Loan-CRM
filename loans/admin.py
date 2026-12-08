
from django.contrib import admin
from .models import Bank, LoanScheme, LoanApplication

admin.site.register(Bank)
admin.site.register(LoanScheme)
admin.site.register(LoanApplication)
