# workflows/admin.py
from django.contrib import admin
from .models import ChecklistTemplate, TaskTemplate, EmployeeChecklist, EmployeeTask, OnboardingResource

class TaskTemplateInline(admin.TabularInline):
    """Permite editar tareas directamente dentro de la plantilla de checklist."""
    model = TaskTemplate
    extra = 1 # Muestra un campo extra para añadir una nueva tarea

@admin.register(ChecklistTemplate)
class ChecklistTemplateAdmin(admin.ModelAdmin):
    list_display = ('name', 'template_type')
    inlines = [TaskTemplateInline]

@admin.register(EmployeeChecklist)
class EmployeeChecklistAdmin(admin.ModelAdmin):
    list_display = ('employee', 'template', 'status', 'due_date')

@admin.register(EmployeeTask)
class EmployeeTaskAdmin(admin.ModelAdmin):
    list_display = ('task_template', 'employee_checklist', 'is_completed')

@admin.register(OnboardingResource)
class OnboardingResourceAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('title', 'description')