# timesheet/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse
from notifications.models import Notification
from .models import OvertimeRequest

@receiver(post_save, sender=OvertimeRequest)
def create_overtime_request_notification(sender, instance, created, **kwargs):
    # Notificar al manager cuando se crea una nueva solicitud
    if created and instance.employee.manager:
        manager_user = instance.employee.manager.user
        message = f"{instance.employee.user.get_full_name()} ha registrado {instance.hours} horas extra."
        related_url = reverse('home')
        Notification.objects.create(recipient=manager_user, message=message, related_url=related_url)

    # Notificar al empleado cuando su solicitud es procesada
    if not created and instance.status in [OvertimeRequest.StatusType.APPROVED, OvertimeRequest.StatusType.REJECTED]:
        employee_user = instance.employee.user
        status_display = instance.get_status_display().lower()
        message = f"Tu solicitud de horas extra del {instance.date.strftime('%d/%m')} ha sido {status_display}."
        related_url = reverse('overtime_list')
        Notification.objects.create(recipient=employee_user, message=message, related_url=related_url)