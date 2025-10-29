# assets/admin.py
from django.contrib import admin
from .models import Asset, AssetAssignment

@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('asset_type', 'serial_number', 'brand', 'model', 'status')
    list_filter = ('asset_type', 'status', 'brand')
    search_fields = ('serial_number', 'model')

@admin.register(AssetAssignment)
class AssetAssignmentAdmin(admin.ModelAdmin):
    list_display = ('asset', 'employee', 'assigned_date', 'returned_date')
    list_filter = ('employee',)
    search_fields = ('asset__serial_number', 'employee__user__first_name')