# compensation/admin.py
from django.contrib import admin
from .models import Salary, SalaryChangeRequest

@admin.register(Salary)
class SalaryAdmin(admin.ModelAdmin):
    list_display = ('employee', 'amount', 'effective_date', 'change_reason')
    list_filter = ('change_reason',)
    search_fields = ('employee__user__first_name', 'employee__user__last_name')

@admin.register(SalaryChangeRequest)
class SalaryChangeRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'requested_by', 'proposed_amount', 'status')
    list_filter = ('status',)