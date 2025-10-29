# identification/models.py
from django.db import models
from personnel.models import Employee

class IdCard(models.Model):
    class StatusType(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Activo'
        INACTIVE = 'INACTIVE', 'Inactivo'
        LOST = 'LOST', 'Perdido'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='id_cards')
    card_identifier = models.CharField("Identificador del Carnet", max_length=30, unique=True)
    issue_date = models.DateField("Fecha de Emisión", auto_now_add=True)
    status = models.CharField(max_length=10, choices=StatusType.choices, default=StatusType.ACTIVE)

    def __str__(self):
        return f"Carnet {self.card_identifier} para {self.employee}"