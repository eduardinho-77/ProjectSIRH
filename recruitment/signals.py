# recruitment/signals.py.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from recruitment.models import Application
from personnel.models import Employee
from workflows.models import ChecklistTemplate, EmployeeChecklist, EmployeeTask
from django.utils import timezone
from .models import VacancyRequest
from notifications.models import Notification
from django.urls import reverse


@receiver(post_save, sender=Application)
def trigger_onboarding_on_hire(sender, instance, created, **kwargs):
    """
    Cuando una postulación se actualiza a 'Contratado', inicia el onboarding.
    """
    # Se ejecuta solo si la postulación se está actualizando (no creando)
    # y si el nuevo estado es 'Contratado'
    if not created and instance.status == Application.StatusType.HIRED:
        candidate = instance.candidate

        # 1. Prevenir ejecuciones múltiples: si ya existe un empleado con ese email, no hacer nada.
        if Employee.objects.filter(user__email=candidate.email).exists():
            print(f"Onboarding ya iniciado o empleado ya existe para {candidate.email}")
            return

        print(f"Iniciando onboarding para {candidate.email}...")

        # 2. Crear la cuenta de usuario (con contraseña inutilizable por ahora)
        user, user_created = User.objects.get_or_create(
            username=candidate.email,
            defaults={
                'first_name': candidate.first_name,
                'last_name': candidate.last_name,
                'email': candidate.email,
                'is_active': True  # Activamos al usuario
            }
        )
        user.set_unusable_password()
        user.save()

        # 3. Crear el registro de Empleado
        # Supuesto: El puesto y departamento se rellenan más tarde por RRHH.
        employee = Employee.objects.create(
            user=user,
            personal_id_number="PENDIENTE",  # RRHH deberá completar esto
            start_date=timezone.now().date(),  # O una fecha futura
            job_title=instance.job_opening.title,
            department=instance.job_opening.department
        )

        # 4. Asignar el checklist de Onboarding
        try:
            onboarding_template = ChecklistTemplate.objects.get(template_type=ChecklistTemplate.TemplateType.ONBOARDING,
                                                                name="Onboarding General")

            employee_checklist = EmployeeChecklist.objects.create(
                employee=employee,
                template=onboarding_template
            )

            # Crear las tareas individuales para este empleado
            for task_template in onboarding_template.tasks.all():
                EmployeeTask.objects.create(
                    employee_checklist=employee_checklist,
                    task_template=task_template
                )
            print(f"Checklist de onboarding asignado a {employee.user.email}")
        except ChecklistTemplate.DoesNotExist:
            print("ERROR: No se encontró la plantilla 'Onboarding General'. Proceso detenido.")

        # 5. Enviar email de bienvenida (simulado)
        # En un proyecto real, aquí usarías el sistema de email de Django
        # para enviar un enlace de reseteo de contraseña.
        print(f"SIMULACIÓN: Enviar email de bienvenida y configuración de cuenta a {employee.user.email}")

@receiver(post_save, sender=VacancyRequest)
def create_vacancy_request_notification(sender, instance, created, **kwargs):
    if created:
        hr_users = User.objects.filter(is_staff=True, is_active=True)
        manager_name = instance.requested_by.user.get_full_name()
        message = f"Nueva solicitud de vacante de {manager_name} para el puesto de '{instance.job_title}'."
        related_url = reverse('admin:recruitment_vacancyrequest_changelist')

        for user in hr_users:
            # Evita notificar al manager que creó la solicitud si también es staff
            if user != instance.requested_by.user:
                Notification.objects.create(recipient=user, message=message, related_url=related_url)