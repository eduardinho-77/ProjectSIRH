# compensation/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import CreateView
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import HttpResponseForbidden
from personnel.models import Employee
from .forms import SalaryChangeRequestForm
from .models import SalaryChangeRequest


class SalaryChangeRequestCreateView(LoginRequiredMixin, CreateView):
    model = SalaryChangeRequest
    form_class = SalaryChangeRequestForm
    template_name = 'compensation/salary_change_request_form.html'

    def get_success_url(self):
        # Redirige de vuelta al perfil del empleado después de la solicitud
        return reverse_lazy('employee_detail', kwargs={'pk': self.kwargs['employee_pk']})

    def dispatch(self, request, *args, **kwargs):
        # Seguridad: Solo un manager puede proponer cambios para su equipo
        self.employee_to_change = get_object_or_404(Employee, pk=self.kwargs['employee_pk'])
        manager = request.user.employee

        if self.employee_to_change.manager != manager:
            raise HttpResponseForbidden("No tienes permiso para proponer un cambio para este empleado.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['employee_to_change'] = self.employee_to_change
        return context

    def form_valid(self, form):
        form.instance.employee = self.employee_to_change
        form.instance.requested_by = self.request.user.employee
        messages.success(self.request,
                         f"Propuesta de cambio salarial para {self.employee_to_change} enviada para aprobación.")
        return super().form_valid(form)