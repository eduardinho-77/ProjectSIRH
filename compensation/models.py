from django.db import models
from personnel.models import Employee
from django.contrib.auth.models import User

class Salary(models.Model):
    class ChangeReason(models.TextChoices):
        ANNUAL_REVIEW = 'ANNUAL_REVIEW', 'Revisión Anual'
        PROMOTION = 'PROMOTION', 'Promoción'
        MARKET_ADJUSTMENT = 'MARKET_ADJUSTMENT', 'Ajuste de Mercado'
        INITIAL = 'INITIAL', 'Salario Inicial'
        OTHER = 'OTHER', 'Otro'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='salary_history')
    amount = models.DecimalField("Monto (Salario Mensual Bruto)", max_digits=10, decimal_places=2) # <-- CAMBIO APLICADO
    effective_date = models.DateField("Fecha de Efectividad")
    change_reason = models.CharField("Motivo del Cambio", max_length=20, choices=ChangeReason.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-effective_date']

    def __str__(self):
        return f"Salario de {self.employee} - {self.amount} ({self.get_change_reason_display()})"

class SalaryChangeRequest(models.Model):
    class StatusType(models.TextChoices):
        PENDING = 'PENDING', 'Pendiente'
        APPROVED = 'APPROVED', 'Aprobada'
        REJECTED = 'REJECTED', 'Rechazada'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='salary_change_requests')
    requested_by = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='initiated_salary_requests')
    proposed_amount = models.DecimalField("Monto Mensual Propuesto", max_digits=10, decimal_places=2) # <-- CAMBIO APLICADO
    justification = models.TextField("Justificación")
    status = models.CharField(max_length=10, choices=StatusType.choices, default=StatusType.PENDING)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Propuesta de cambio salarial para {self.employee}"
