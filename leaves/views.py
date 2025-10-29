# leaves/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import CreateView, ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages

# --- IMPORTACIONES ABSOLUTAS ---
from leaves.models import LeaveRequest
from leaves.forms import LeaveRequestForm


class LeaveRequestListView(LoginRequiredMixin, ListView):
    """Muestra el historial de solicitudes de ausencia del empleado actual."""
    model = LeaveRequest
    template_name = 'leaves/leaverequest_list.html'
    context_object_name = 'requests'

    def get_queryset(self):
        # Muestra solo las solicitudes del empleado que ha iniciado sesión
        # Los managers deberían usar la vista de detalle del empleado para ver las solicitudes del equipo
        return LeaveRequest.objects.filter(employee=self.request.user.employee).order_by('-start_date')


@login_required
def leave_request_create_view_func(request):
    if request.method == 'POST':
        form = LeaveRequestForm(request.POST)
        if form.is_valid():
            leave_request = form.save(commit=False)
            leave_request.employee = request.user.employee
            leave_request.save()
            messages.success(request, "Tu solicitud de ausencia ha sido enviada.")
            # REDIRECCIÓN DIRECTA Y SIN AMBIGÜEDAD
            return redirect('home')
    else:
        form = LeaveRequestForm()

    return render(request, 'leaves/leaverequest_form.html', {'form': form})

@login_required
def process_leave_request_view(request, pk, action):
    """Vista para que un manager apruebe o rechace una solicitud. Llamada por HTMX."""
    leave_request = get_object_or_404(LeaveRequest, pk=pk)
    manager = request.user.employee

    # --- Verificación de seguridad clave ---
    if leave_request.employee.manager != manager:
        return HttpResponseForbidden("No tienes permiso para realizar esta acción.")

    if action == 'approve':
        leave_request.status = LeaveRequest.StatusType.APPROVED
        # Aquí iría la lógica para descontar los días de vacaciones del empleado
    elif action == 'reject':
        leave_request.status = LeaveRequest.StatusType.REJECTED

    leave_request.reviewed_by = manager
    leave_request.save()

    # Devolvemos el fragmento de HTML actualizado
    context = {'request': leave_request}
    return render(request, 'leaves/partials/request_row.html', context)