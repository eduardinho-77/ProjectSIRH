# identification/admin.py
from django.contrib import admin
from .models import IdCard

@admin.register(IdCard)
class IdCardAdmin(admin.ModelAdmin):
    list_display = ('card_identifier', 'employee', 'issue_date', 'status')
    list_filter = ('status', 'issue_date')
    search_fields = ('card_identifier', 'employee__user__first_name')
    readonly_fields = ('issue_date',)