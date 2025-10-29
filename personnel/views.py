from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User, Group
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView
from django.http import HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from .models import Employee, EmployeeDocument
from .forms import EmployeeCreateForm
from django.contrib.auth.decorators import login_required
from payroll.models import Payslip
from django.http import HttpResponseForbidden
from compensation.models import Salary
from workflows.models import EmployeeChecklist, ChecklistTemplate
from identification.models import IdCard
from assets.models import AssetAssignment

class EmployeeListView(LoginRequiredMixin, ListView):
    """
    Vista para listar todos los empleados. Requiere que el usuario esté logueado.
    """
    model = Employee
    context_object_name = 'employees'  # Nombre de la variable en la plantilla
    template_name = 'personnel/employee_list.html'

    # --- LÍNEA NUEVA SPRINT 11 ---
    # Le decimos a la vista que muestre 10 empleados por página
    paginate_by = 10  # <-- Esto activa la paginación de Django


class EmployeeDetailView(LoginRequiredMixin, DetailView):
    """
    Vista para ver el detalle de un empleado.
    """
    model = Employee
    context_object_name = 'employee'
    template_name = 'personnel/employee_detail.html'


class EmployeeCreateView(LoginRequiredMixin, CreateView):
    model = Employee
    form_class = EmployeeCreateForm
    template_name = 'personnel/employee_form.html'
    success_url = reverse_lazy('employee_list')

    def form_valid(self, form):
        """
        Este método se llama cuando el formulario es válido.
        Aquí creamos el User y el Employee asociado.
        """
        # 1. Crear el objeto User con los datos del formulario
        user = User.objects.create_user(
            username=form.cleaned_data['email'],
            email=form.cleaned_data['email'],
            first_name=form.cleaned_data['first_name'],
            last_name=form.cleaned_data['last_name'],
            is_active=False
        )

        # 2. Asignar el usuario al grupo 'Empleado'
        employee_group = Group.objects.get(name='Empleado')
        user.groups.add(employee_group)

        # 3. Guardar el objeto Employee, asociándolo al User recién creado
        employee = form.save(commit=False)
        employee.user = user
        employee.save()

        # --- LA CORRECCIÓN ESTÁ AQUÍ ---
        # Antes, llamábamos a super() de una forma incorrecta.
        # La forma correcta y más explícita es:
        # 1. Asignar el objeto recién creado a self.object.
        # 2. Devolver una redirección a la URL de éxito.
        self.object = employee
        return HttpResponseRedirect(self.get_success_url())


@login_required
def employee_profile(request, pk):
    employee_profile_to_view = get_object_or_404(Employee, pk=pk)

    # --- LÓGICA DE PERMISOS FINAL Y ROBUSTA ---
    has_permission = False

    # Caso 1: El que ve es RRHH/Admin (siempre tiene permiso)
    if request.user.is_staff:
        has_permission = True

    # Caso 2: El que ve es un empleado normal (no es staff)
    elif hasattr(request.user, 'employee'):
        viewer_employee = request.user.employee

        # Subcaso 2a: Es el dueño de su propio perfil
        is_owner = viewer_employee == employee_profile_to_view

        # Subcaso 2b: Es el manager del empleado del perfil
        is_manager_of_profile = viewer_employee == employee_profile_to_view.manager

        # Tiene permiso si es el dueño O el manager
        if is_owner or is_manager_of_profile:
            has_permission = True

    # --- FIN DE LA LÓGICA ---

    if not has_permission:
        return HttpResponseForbidden("No tienes permiso para ver este perfil.")

    # Si llegamos aquí, el usuario tiene permiso.
    documents = EmployeeDocument.objects.filter(employee=employee_profile_to_view)
    payslips = Payslip.objects.filter(employee=employee_profile_to_view)
    salary_history = Salary.objects.filter(employee=employee_profile_to_view)

    # --- LÓGICA SPRINT 12: Verificar Offboarding Activo ---
    active_offboarding = EmployeeChecklist.objects.filter(
        employee=employee_profile_to_view,
        # Filtra por el tipo de plantilla de Offboarding
        template__template_type=ChecklistTemplate.TemplateType.OFFBOARDING,
        # Filtra por estado Pendiente (en curso)
        status=EmployeeChecklist.StatusType.PENDING
    ).exists()

    # --- NUEVA LÓGICA SPRINT 13: Obtener Historial de Carnets ---
    id_card_history = IdCard.objects.filter(employee=employee_profile_to_view).order_by('-issue_date')

    # --- NUEVA LÓGICA SPRINT 14: Obtener Activos Asignados ---
    # Obtenemos los activos que están actualmente asignados al empleado (returned_date es NULL)
    assigned_assets = AssetAssignment.objects.filter(
        employee=employee_profile_to_view,
        returned_date__isnull=True  # Solo los activos actualmente asignados
    ).select_related('asset') # Opcional: optimizar la consulta para cargar la información del activo

    context = {
        'employee': employee_profile_to_view,
        'documents': documents,
        'payslips': payslips,
        'salary_history': salary_history,
        'active_offboarding': active_offboarding,
        'id_card_history': id_card_history,
        # --- Añadir los activos asignados al contexto ---
        'assigned_assets': assigned_assets, # <-- ¡NUEVO!
    }
    return render(request, 'personnel/employee_detail.html', context)