from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse
from notifications.models import Notification

# --- IMPORTS NUEVOS SPRINT 11 ---
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings

from .models import LeaveRequest
from .utils import count_working_days


@receiver(post_save, sender=LeaveRequest)
def create_leave_request_notification(sender, instance, created, **kwargs):
    # Notificar al manager cuando se crea una nueva solicitud
    if created:
        if instance.employee.manager:
            manager_user = instance.employee.manager.user
            message = f"{instance.employee.user.get_full_name()} ha solicitado una ausencia."

            related_url = reverse('home')
            Notification.objects.create(recipient=manager_user, message=message, related_url=related_url)
        return  # Salir temprano si solo se creó

    # --- LÓGICA DE PROCESAMIENTO (Aprobado/Rechazado) ---

    # 1. PEQUEÑA MEJORA: Refrescar la instancia para asegurar que tenemos los datos finales
    # (Especialmente útil si el status se cambió en la vista justo antes de guardar)
    instance.refresh_from_db()

    # --- LÓGICA DE DESCUENTO DE VACACIONES MEJORADA ---
    if instance.status == LeaveRequest.StatusType.APPROVED:
        # La lógica ya es correcta: SOLO se descuenta si es Pagada Y es de tipo Vacaciones.
        # Esto excluye 'Baja Médica' y 'Otro'.
        if instance.is_paid and instance.leave_type == LeaveRequest.LeaveType.VACATION:
            employee = instance.employee

            # Usar la función para contar solo días laborables
            days_to_deduct = count_working_days(instance.start_date, instance.end_date)

            employee.vacation_days -= days_to_deduct
            employee.save(update_fields=['vacation_days'])  # Guardar solo el campo modificado

    # Lógica que se ejecuta al APROBAR/RECHAZAR una solicitud para Notificación/Email
    if instance.status in [LeaveRequest.StatusType.APPROVED, LeaveRequest.StatusType.REJECTED]:
        # Notificar al empleado por in-app y EMAIL
        employee_user = instance.employee.user
        status_display = instance.get_status_display().lower()
        related_url = reverse('home')

        # 1. Lógica de notificación in-app (existente)
        message = f"Tu solicitud de ausencia del {instance.start_date.strftime('%d/%m')} ha sido {status_display}."
        Notification.objects.create(recipient=employee_user, message=message, related_url=related_url)

        # 2. Lógica de EMAIL SPRINT 11
        subject = f"Actualización de tu solicitud de ausencia: {instance.get_status_display()}"

        context = {
            'employee_name': instance.employee.user.first_name,
            'start_date': instance.start_date.strftime('%d/%m/%Y'),
            'end_date': instance.end_date.strftime('%d/%m/%Y'),
            'status': status_display,
        }

        # Renderiza el contenido del email
        body = render_to_string('emails/leave_request_processed.txt', context)

        # Envía el email al empleado
        send_mail(
            subject,
            body,
            settings.DEFAULT_FROM_EMAIL,
            [instance.employee.user.email],
            fail_silently=False,
        )