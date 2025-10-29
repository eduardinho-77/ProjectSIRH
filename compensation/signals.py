# compensation/signals.py.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import SalaryChangeRequest, Salary

@receiver(post_save, sender=SalaryChangeRequest)
def create_salary_record_on_approval(sender, instance, created, **kwargs):
    """
    Cuando una SalaryChangeRequest se aprueba, crea un nuevo registro Salary.
    """
    # Se ejecuta solo si el estado es APPROVED y si es una actualización (no en la creación)
    if not created and instance.status == SalaryChangeRequest.StatusType.APPROVED:
        # Evita crear duplicados si se guarda varias veces en estado APROBADO
        if not Salary.objects.filter(employee=instance.employee, amount=instance.proposed_amount).exists():
            Salary.objects.create(
                employee=instance.employee,
                amount=instance.proposed_amount,
                effective_date=instance.created_at.date(), # Usamos la fecha de la solicitud como fecha efectiva (se puede mejorar)
                change_reason=Salary.ChangeReason.OTHER # O deducirlo de la justificación
            )