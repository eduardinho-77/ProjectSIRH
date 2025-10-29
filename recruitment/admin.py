# recruitment/admin.py
from django.contrib import admin
from .models import JobOpening, Candidate, Application, VacancyRequest

@admin.register(JobOpening)
class JobOpeningAdmin(admin.ModelAdmin):
    list_display = ('title', 'department', 'status', 'created_at')
    list_filter = ('status', 'department')
    search_fields = ('title', 'description')
    # Asigna automáticamente el usuario logueado al crear una oferta
    def save_model(self, request, obj, form, change):
        if not obj.pk:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'phone')
    search_fields = ('first_name', 'last_name', 'email')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'job_opening', 'status', 'applied_at')
    list_filter = ('status', 'job_opening')


@admin.register(VacancyRequest)
class VacancyRequestAdmin(admin.ModelAdmin):
    list_display = ('job_title', 'department', 'requested_by', 'status', 'created_at')
    list_filter = ('status', 'department')

    # Acción para aprobar solicitudes
    @admin.action(description='Aprobar solicitudes y crear borrador de oferta')
    def approve_requests(self, request, queryset):
        for vacancy_request in queryset.filter(status=VacancyRequest.StatusType.PENDING):
            # 1. Crear el JobOpening
            JobOpening.objects.create(
                title=vacancy_request.job_title,
                department=vacancy_request.department,
                description=vacancy_request.justification,  # Usamos la justificación como descripción inicial
                requirements=vacancy_request.requirements,
                status=JobOpening.StatusType.DRAFT,  # Se crea como borrador
                created_by=request.user
            )
            # 2. Actualizar la solicitud
            vacancy_request.status = VacancyRequest.StatusType.APPROVED
            vacancy_request.reviewed_by = request.user
            vacancy_request.save()
        self.message_user(request, "Las solicitudes seleccionadas han sido aprobadas.")

    actions = [approve_requests]