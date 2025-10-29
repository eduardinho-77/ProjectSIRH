# performance/admin.py
from django.contrib import admin, messages
from .models import PerformanceCycle, Goal, Evaluation, PeerNomination, PeerEvaluation
from personnel.models import Employee

@admin.action(description="Lanzar ciclos seleccionados (Crear evaluaciones)")
def launch_cycles(modeladmin, request, queryset):
    """
    Esta action crea un registro de Evaluation para cada empleado activo
    cuando un ciclo se cambia a 'Activo'.
    """
    for cycle in queryset.filter(status=PerformanceCycle.StatusType.DRAFT):
        active_employees = Employee.objects.filter(user__is_active=True)
        evaluations_to_create = [
            Evaluation(employee=employee, cycle=cycle)
            for employee in active_employees
            if not Evaluation.objects.filter(employee=employee, cycle=cycle).exists()
        ]
        Evaluation.objects.bulk_create(evaluations_to_create)
        cycle.status = PerformanceCycle.StatusType.ACTIVE
        cycle.save()
        modeladmin.message_user(request, f"El ciclo '{cycle.name}' ha sido lanzado y se han creado {len(evaluations_to_create)} evaluaciones.", messages.SUCCESS)

@admin.register(PerformanceCycle)
class PerformanceCycleAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date', 'status', 'cycle_type')
    list_filter = ('status', 'cycle_type')  # <-- Añadido para filtrar
    actions = [launch_cycles]

@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ('title', 'employee', 'cycle', 'status')
    list_filter = ('cycle', 'status')

@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ('employee', 'cycle', 'status', 'final_rating')
    list_filter = ('cycle', 'status')

@admin.register(PeerNomination)
class PeerNominationAdmin(admin.ModelAdmin):
    list_display = ('evaluation', 'nominated_peer', 'status')
    list_filter = ('status',)

@admin.register(PeerEvaluation)
class PeerEvaluationAdmin(admin.ModelAdmin):
    list_display = ('nomination', 'submitted_at')