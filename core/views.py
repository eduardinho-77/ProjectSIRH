# core/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required, user_passes_test
from learning.models import Enrollment
from leaves.models import LeaveRequest
from workflows.models import EmployeeChecklist, ChecklistTemplate, OnboardingResource
from personnel.models import Employee
from django.db.models import Count, Sum, Avg, OuterRef, Subquery
import json
from timesheet.models import OvertimeRequest
from performance.models import PeerNomination
from compensation.models import Salary


@login_required
def dashboard_view(request):
    """
    Muestra el dashboard correcto según el rol del usuario.
    Esta vista unifica la lógica para:
    - Superusuarios (sin perfil de empleado).
    - Empleados (onboarding, fichaje, ausencias, evaluaciones 360° pendientes).
    - Managers (solicitudes pendientes de ausencias, formación, horas extra y nominaciones 360°).
    """
    # 1. Caso especial para superusuarios sin perfil de empleado.
    if not hasattr(request.user, 'employee'):
        return render(request, 'dashboard_admin.html')

    # Obtenemos el perfil del empleado logueado.
    employee = request.user.employee
    is_manager = employee.reports.exists()

    # 2. Preparamos el contexto base.
    context = {
        'employee': employee,
        'is_manager': is_manager,
    }

    # 3. Lógica de Onboarding y Offboarding para el empleado.
    # Onboarding
    active_onboarding = EmployeeChecklist.objects.filter(
        employee=employee,
        template__template_type=ChecklistTemplate.TemplateType.ONBOARDING,
        status=EmployeeChecklist.StatusType.PENDING
    ).first()
    context['active_onboarding'] = active_onboarding

    if active_onboarding:
        context['onboarding_resources'] = OnboardingResource.objects.filter(is_active=True)

    # Offboarding
    active_offboarding = EmployeeChecklist.objects.filter(
        employee=employee,
        template__template_type=ChecklistTemplate.TemplateType.OFFBOARDING,
        status=EmployeeChecklist.StatusType.PENDING
    ).first()
    context['active_offboarding'] = active_offboarding

    # --- LÓGICA NUEVA SPRINT 10 (Evaluaciones 360° pendientes para MÍ) ---
    # Buscamos nominaciones donde YO soy el evaluador (nominated_peer), están aprobadas
    # (APPROVED) y AÚN NO he completado la evaluación (peer_evaluation__isnull=True).
    pending_peer_evaluations = PeerNomination.objects.filter(
        nominated_peer=employee,
        status=PeerNomination.StatusType.APPROVED,
        peer_evaluation__isnull=True
    ).select_related('evaluation__employee__user')  # Optimizamos precargando a quién vamos a evaluar
    context['pending_peer_evaluations'] = pending_peer_evaluations
    # ----------------------------------------------------------------------

    # 4. Lógica específica para Managers: recopilar todas las solicitudes pendientes.
    if is_manager:
        # Solicitudes de Ausencia (Sprint 2) - ¡OPTIMIZADO!
        pending_leave_requests = LeaveRequest.objects.filter(
            employee__manager=employee,
            status=LeaveRequest.StatusType.PENDING
        ).select_related('employee__user')
        context['pending_leave_requests'] = pending_leave_requests

        # Solicitudes de Formación (Sprint 6) - ¡OPTIMIZADO!
        pending_enrollment_requests = Enrollment.objects.filter(
            employee__manager=employee,
            status=Enrollment.StatusType.PENDING
        ).select_related('employee__user', 'course')
        context['pending_enrollment_requests'] = pending_enrollment_requests

        # Solicitudes de Horas Extra (Sprint 8) - ¡OPTIMIZADO!
        pending_overtime_requests = OvertimeRequest.objects.filter(
            employee__manager=employee,
            status=OvertimeRequest.StatusType.PENDING
        ).select_related('employee__user')
        context['pending_overtime_requests'] = pending_overtime_requests

        # Nominaciones 360° pendientes de APROBACIÓN del Manager (Sprint 10)
        pending_nominations = PeerNomination.objects.filter(
            evaluation__employee__manager=employee,  # Nominaciones hechas por empleados de este manager
            status=PeerNomination.StatusType.PENDING
        ).select_related('evaluation__employee__user', 'nominated_peer__user')
        context['pending_nominations'] = pending_nominations

    # 5. Renderizamos la plantilla con el contexto completo.
    return render(request, 'dashboard.html', context)


def is_director(user):
    """
    Comprueba si un usuario pertenece al grupo 'Dirección'.
    Es una buena práctica de seguridad.
    """
    if user.is_authenticated:
        return user.groups.filter(name='Dirección').exists()
    return False


# Este decorador protege la vista. Si el usuario no pasa el test, lo redirige.
@user_passes_test(is_director, login_url='home')
def analytics_dashboard(request):
    active_employees = Employee.objects.filter(user__is_active=True)

    # --- KPI 1: Headcount (ya lo teníamos) ---
    headcount = active_employees.count()

    # --- KPI 2: Distribución por Departamento (ya lo teníamos) ---
    dept_distribution_data = active_employees.values('department').annotate(count=Count('department')).order_by(
        '-count')
    dept_labels = [item['department'] for item in dept_distribution_data]
    dept_counts = [item['count'] for item in dept_distribution_data]

    # --- LÓGICA NUEVA SPRINT 10 (Cálculos Salariales) ---

    # Subconsulta para obtener el 'amount' del salario más reciente de cada empleado
    # Usamos OuterRef para referenciar al empleado en la consulta principal
    latest_salary = Salary.objects.filter(
        employee=OuterRef('pk')
    ).order_by('-effective_date')

    # Anotamos el salario más reciente a cada empleado y luego filtramos
    employees_with_salary = active_employees.annotate(
        current_salary_amount=Subquery(latest_salary.values('amount')[:1])
    ).filter(current_salary_amount__isnull=False)  # Excluimos empleados sin salario registrado

    # KPI 3: Masa Salarial Anual
    total_monthly_payroll = employees_with_salary.aggregate(total=Sum('current_salary_amount'))['total'] or 0
    total_annual_payroll = total_monthly_payroll * 12  # Multiplicar por 12 para obtener el total anual

    # KPI 4: Salario Promedio por Departamento
    avg_salary_by_dept = (
        employees_with_salary.values('department')
        .annotate(average_salary=Avg('current_salary_amount'))
        .order_by('-average_salary')
    )

    avg_salary_dept_labels = [item['department'] for item in avg_salary_by_dept]
    # Usamos float() para asegurar la serialización correcta a JSON
    avg_salary_dept_values = [round(float(item['average_salary']), 2) for item in avg_salary_by_dept]

    context = {
        'headcount': headcount,
        'dept_labels': json.dumps(dept_labels),
        'dept_counts': json.dumps(dept_counts),

        # --- NUEVOS DATOS PARA LA PLANTILLA ---
        'total_annual_payroll': total_annual_payroll,
        'avg_salary_dept_labels': json.dumps(avg_salary_dept_labels),
        'avg_salary_dept_values': json.dumps(avg_salary_dept_values),
    }
    return render(request, 'analytics/dashboard.html', context)