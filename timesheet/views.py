# timesheet/views.py
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import TimeRecord
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView, ListView
from django.urls import reverse_lazy
from .forms import OvertimeRequestForm
from .models import OvertimeRequest
from django.http import HttpResponseForbidden



@login_required
@require_POST
def clock_view(request):
    """
    Gestiona el fichaje de entrada y salida. Es llamada por HTMX.
    """
    employee = request.user.employee
    today = timezone.now().date()

    # Buscamos un fichaje abierto para hoy
    record = TimeRecord.objects.filter(employee=employee, date=today, clock_out__isnull=True).first()

    if record:
        # Si hay un registro abierto, lo cerramos (Fichar Salida)
        record.clock_out = timezone.now()
        record.save()
    else:
        # Si no hay registro abierto, creamos uno nuevo (Fichar Entrada)
        TimeRecord.objects.create(employee=employee, clock_in=timezone.now(), date=today)

    # Devolvemos el widget de fichaje actualizado
    context = {'employee': employee}
    return render(request, 'timesheet/partials/clock_widget.html', context)


class OvertimeRequestCreateView(LoginRequiredMixin, CreateView):
    """Vista para que un empleado cree una solicitud de horas extra."""
    model = OvertimeRequest
    form_class = OvertimeRequestForm
    template_name = 'timesheet/overtime_request_form.html'
    success_url = reverse_lazy('overtime_list')  # Redirige a la lista de solicitudes

    def form_valid(self, form):
        # Asigna al empleado actual a la solicitud antes de guardarla
        form.instance.employee = self.request.user.employee
        return super().form_valid(form)


class OvertimeRequestListView(LoginRequiredMixin, ListView):
    """Muestra el historial de solicitudes de horas extra del empleado."""
    model = OvertimeRequest
    template_name = 'timesheet/overtime_request_list.html'
    context_object_name = 'overtime_requests'

    def get_queryset(self):
        # --- PROTECCIÓN PARA SUPERUSUARIO ---
        if not hasattr(self.request.user, 'employee'):
            # Si no tiene perfil de empleado, devuelve una lista vacía para evitar errores
            return OvertimeRequest.objects.none()

        # Muestra solo las solicitudes del empleado que ha iniciado sesión
        return OvertimeRequest.objects.filter(employee=self.request.user.employee).order_by('-date')



@login_required
@require_POST
def process_overtime_request(request, pk, action):
    """
    Vista para que un manager apruebe o rechace una solicitud de horas extra.
    """
    overtime_request = get_object_or_404(OvertimeRequest, pk=pk)
    manager = request.user.employee

    # Seguridad: Solo el manager del empleado puede procesar la solicitud
    if overtime_request.employee.manager != manager:
        return HttpResponseForbidden("No tienes permiso para realizar esta acción.")

    if action == 'approve':
        overtime_request.status = OvertimeRequest.StatusType.APPROVED
        # ¡LÓGICA CLAVE! Actualizamos el banco de horas del empleado
        employee = overtime_request.employee
        employee.overtime_balance += overtime_request.hours
        employee.save()
    elif action == 'reject':
        overtime_request.status = OvertimeRequest.StatusType.REJECTED

    overtime_request.reviewed_by = request.user
    overtime_request.save()

    # Devolvemos el fragmento HTMX actualizado
    context = {'request': overtime_request}
    return render(request, 'timesheet/partials/overtime_request_row.html', context)