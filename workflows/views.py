# workflows/views.py
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import HttpResponseForbidden
from .models import EmployeeTask, ExitInterviewResponse
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from .forms import ExitInterviewResponseForm
from django.contrib.auth.mixins import LoginRequiredMixin

@login_required
@require_POST
def toggle_task_completion(request, task_pk):
    """Marca o desmarca una tarea como completada. Llamada por HTMX."""
    task = get_object_or_404(EmployeeTask, pk=task_pk)

    # Seguridad: Asegurarse de que el usuario solo puede modificar sus propias tareas
    # o las de su equipo si es manager, etc. (Simplificado por ahora)
    if task.employee_checklist.employee != request.user.employee:
        return HttpResponseForbidden("No tienes permiso para modificar esta tarea.")

    task.is_completed = not task.is_completed
    task.save()

    # Devolver el fragmento de la tarea actualizada
    return render(request, 'workflows/partials/task_item.html', {'task': task})


class ExitInterviewCreateView(LoginRequiredMixin, CreateView):
    model = ExitInterviewResponse
    form_class = ExitInterviewResponseForm
    template_name = 'workflows/exit_interview_form.html'
    success_url = reverse_lazy('home')

    def dispatch(self, request, *args, **kwargs):
        if ExitInterviewResponse.objects.filter(employee=request.user.employee).exists():
            # CORRECCIÓN: Quitamos 'message=' para seguir la convención
            messages.warning(request, "Ya has completado tu entrevista de salida.")
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.employee = self.request.user.employee

        EmployeeTask.objects.filter(
            employee_checklist__employee=self.request.user.employee,
            task_template__title='Completar Entrevista de Salida',
            is_completed=False
        ).update(is_completed=True)

        # CORRECCIONES: Añadimos 'self.' y quitamos 'message='
        messages.success(self.request, "Gracias por tu feedback. Tu entrevista de salida ha sido enviada.")

        return super().form_valid(form)