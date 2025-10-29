# learning/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.generic import ListView, DetailView
from django.contrib import messages
from django.http import HttpResponseForbidden
from .models import Course, Enrollment



class CourseListView(ListView):
    model = Course
    template_name = 'learning/course_list.html'
    context_object_name = 'courses'

    def get_queryset(self):
        queryset = Course.objects.filter(is_active=True)
        category = self.request.GET.get('category')
        modality = self.request.GET.get('modality')
        if category:
            queryset = queryset.filter(category=category)
        if modality:
            queryset = queryset.filter(modality=modality)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Course.objects.values_list('category', flat=True).distinct()
        context['modalities'] = Course.ModalityType.choices
        return context


class CourseDetailView(DetailView):
    model = Course
    template_name = 'learning/course_detail.html'
    context_object_name = 'course'

    def get_context_data(self, **kwargs):
        """
        Sobrescribimos este método para añadir información extra a la plantilla.
        En lugar de pasar un simple 'is_enrolled', pasamos el objeto 'enrollment' completo.
        """
        context = super().get_context_data(**kwargs)

        # Intentamos obtener el registro de inscripción para el usuario actual y este curso.
        # .first() devolverá el objeto si lo encuentra, o None si no existe.
        enrollment = Enrollment.objects.filter(
            employee=self.request.user.employee,
            course=self.object
        ).first()

        # Pasamos este objeto (o None) al contexto de la plantilla.
        context['enrollment'] = enrollment

        return context

@login_required
def enroll_in_course(request, course_pk):
    course = get_object_or_404(Course, pk=course_pk)
    employee = request.user.employee

    # Prevenir doble inscripción
    if Enrollment.objects.filter(employee=employee, course=course).exists():
        messages.warning(request, "Ya estás inscrito en este curso.")
        return redirect('course_detail', pk=course.pk)

    # Lógica de aprobación
    if course.requires_approval:
        status = Enrollment.StatusType.PENDING
        messages.success(request, "Tu solicitud de inscripción ha sido enviada para aprobación.")
    else:
        status = Enrollment.StatusType.APPROVED
        messages.success(request, "¡Te has inscrito en el curso exitosamente!")

    Enrollment.objects.create(employee=employee, course=course, status=status)
    return redirect('course_detail', pk=course.pk)


# Vista para manager (HTMX) - similar a la de ausencias
@login_required
def process_enrollment(request, enrollment_pk, action):
    enrollment = get_object_or_404(Enrollment, pk=enrollment_pk)
    manager = request.user.employee

    if enrollment.employee.manager != manager:
        return HttpResponseForbidden("No tienes permiso para gestionar esta solicitud.")

    if action == 'approve':
        enrollment.status = Enrollment.StatusType.APPROVED
    elif action == 'reject':
        enrollment.status = Enrollment.StatusType.REJECTED
    enrollment.save()

    # Devolver el parcial actualizado
    return render(request, 'learning/partials/enrollment_request_row.html', {'request': enrollment})