# recruitment/admin.py
from django.contrib import admin, messages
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
        solicitudes_procesadas = 0
        errores = 0

        # Procesamos solo las que están pendientes
        for vacancy_request in queryset.filter(status=VacancyRequest.StatusType.PENDING):
            try:
                # --- INTENTAMOS LA OPERACIÓN CRÍTICA ---
                JobOpening.objects.create(
                    title=vacancy_request.job_title,
                    department=vacancy_request.department,
                    description=vacancy_request.justification,
                    requirements=vacancy_request.requirements,
                    status=JobOpening.StatusType.DRAFT,
                    created_by=request.user
                )

                # --- SI TIENE ÉXITO, ACTUALIZAMOS LA SOLICITUD ---
                vacancy_request.status = VacancyRequest.StatusType.APPROVED
                vacancy_request.reviewed_by = request.user
                vacancy_request.save()
                solicitudes_procesadas += 1

            except Exception as e:
                # --- SI ALGO FALLA, CAPTURAMOS EL ERROR Y LO MOSTRAMOS ---
                errores += 1
                self.message_user(
                    request,
                    f"ERROR al procesar la solicitud para '{vacancy_request.job_title}': {e}",
                    level=messages.ERROR  # Muestra el mensaje en rojo
                )

        # Mensajes de resumen al final
        if solicitudes_procesadas > 0:
            self.message_user(request, f"{solicitudes_procesadas} solicitud(es) han sido aprobadas exitosamente.",
                              level=messages.SUCCESS)
        if errores == 0 and solicitudes_procesadas == 0:
            self.message_user(request, "No se procesó ninguna solicitud (probablemente ya estaban aprobadas).",
                              level=messages.WARNING)

    actions = [approve_requests]