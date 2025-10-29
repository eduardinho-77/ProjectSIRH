# recruitment/views.py
from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView
from django.urls import reverse_lazy
from .models import JobOpening, Candidate, Application, VacancyRequest
from .forms import ApplicationForm, VacancyRequestForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages

class JobOpeningListView(ListView):
    """Muestra la lista de ofertas de empleo publicadas."""
    model = JobOpening
    context_object_name = 'job_openings'
    template_name = 'recruitment/job_opening_list.html'
    queryset = JobOpening.objects.filter(status=JobOpening.StatusType.PUBLISHED)


class JobOpeningDetailView(DetailView):
    """Muestra los detalles de una oferta de empleo específica."""
    model = JobOpening
    context_object_name = 'job_opening'
    template_name = 'recruitment/job_opening_detail.html'
    queryset = JobOpening.objects.filter(status=JobOpening.StatusType.PUBLISHED)


class ApplicationCreateView(CreateView):
    """Permite a un candidato postularse a una oferta."""
    model = Application
    form_class = ApplicationForm
    template_name = 'recruitment/application_form.html'

    def get_success_url(self):
        # Redirige a una página de éxito genérica
        return reverse_lazy('application_success')

    def get_context_data(self, **kwargs):
        # Añade la oferta de empleo al contexto para mostrar su título
        context = super().get_context_data(**kwargs)
        context['job_opening'] = get_object_or_404(JobOpening, pk=self.kwargs['pk'])
        return context

    def form_valid(self, form):
        # Lógica para crear o encontrar al candidato y luego la postulación
        job_opening = get_object_or_404(JobOpening, pk=self.kwargs['pk'])

        email = form.cleaned_data['email']
        # Busca si el candidato ya existe, si no, lo crea.
        candidate, created = Candidate.objects.get_or_create(
            email=email,
            defaults={
                'first_name': form.cleaned_data['first_name'],
                'last_name': form.cleaned_data['last_name'],
            }
        )

        # Crea la postulación
        application = form.save(commit=False)
        application.candidate = candidate
        application.job_opening = job_opening
        application.save()

        return super().form_valid(form)

class VacancyRequestCreateView(LoginRequiredMixin, CreateView):
    model = VacancyRequest
    form_class = VacancyRequestForm
    template_name = 'recruitment/vacancy_request_form.html'
    success_url = reverse_lazy('home')

    def form_valid(self, form):
        form.instance.requested_by = self.request.user.employee
        # Ahora Python sabrá qué es 'messages'
        messages.success(self.request, "Tu solicitud de vacante ha sido enviada a RRHH para su aprobación.")
        return super().form_valid(form)