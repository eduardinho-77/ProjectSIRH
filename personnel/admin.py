# personnel/admin.py
from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin  # Importar para el historial
from .models import Employee, EmployeeDocument  # Importar AMBOS modelos


# Registro del modelo Employee con funcionalidad de historial
# El decorador @admin.register() es la forma moderna de registrar modelos.
@admin.register(Employee)
class EmployeeAdmin(SimpleHistoryAdmin):
    """
    Configuración del Admin para el modelo Employee.
    Usamos SimpleHistoryAdmin para que el botón 'HISTORY' aparezca.
    """
    list_display = ('user', 'job_title', 'department', 'start_date')
    list_filter = ('department',)
    search_fields = ('user__first_name', 'user__last_name', 'job_title')


# Registro del modelo EmployeeDocument
@admin.register(EmployeeDocument)
class EmployeeDocumentAdmin(admin.ModelAdmin):
    """
    Configuración del Admin para los documentos de los empleados.
    """
    list_display = ('employee', 'document_type', 'uploaded_at')
    list_filter = ('document_type',)
    search_fields = ('employee__user__first_name', 'employee__user__last_name')

    # Asigna automáticamente el usuario logueado al subir un documento
    def save_model(self, request, obj, form, change):
        if not obj.pk:  # Solo al crear, no al editar
            obj.uploaded_by = request.user
        super().save_model(request, obj, form, change)