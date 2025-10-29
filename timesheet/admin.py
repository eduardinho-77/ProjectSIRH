# timesheet/admin.py
from django.contrib import admin
# Importa AMBOS modelos de tu app
from .models import TimeRecord, OvertimeRequest, Holiday

# Registra el modelo TimeRecord (probablemente ya lo tenías)
@admin.register(TimeRecord)
class TimeRecordAdmin(admin.ModelAdmin):
    list_display = ('employee', 'date', 'clock_in', 'clock_out', 'duration')
    list_filter = ('date', 'employee')

# --- AÑADE ESTE NUEVO REGISTRO ---
@admin.register(OvertimeRequest)
class OvertimeRequestAdmin(admin.ModelAdmin):
    """
    Configuración del Admin para las solicitudes de horas extra.
    """
    list_display = ('employee', 'date', 'hours', 'status')
    list_filter = ('status', 'date')
    search_fields = ('employee__user__first_name', 'employee__user__last_name', 'reason')

@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ('name', 'date')
    ordering = ('date',)