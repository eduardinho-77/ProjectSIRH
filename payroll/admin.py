# payroll/admin.py
from django.contrib import admin
from .models import Payslip

@admin.register(Payslip)
class PayslipAdmin(admin.ModelAdmin):
    list_display = ('employee', 'month', 'year', 'uploaded_at')
    list_filter = ('year', 'month')