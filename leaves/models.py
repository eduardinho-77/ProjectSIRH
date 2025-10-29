# leaves/models.py
from django.db import models
from personnel.models import Employee


class LeaveRequest(models.Model):
    """Almacena una solicitud de ausencia de un empleado."""

    class LeaveType(models.TextChoices):
        VACATION = 'VACATION', 'Vacaciones'
        SICK = 'SICK', 'Baja Médica'
        OTHER = 'OTHER', 'Otro'

    class StatusType(models.TextChoices):
        PENDING = 'PENDING', 'Pendiente'
        APPROVED = 'APPROVED', 'Aprobada'
        REJECTED = 'REJECTED', 'Rechazada'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='leave_requests')
    leave_type = models.CharField(max_length=10, choices=LeaveType.choices, default=LeaveType.VACATION)
    start_date = models.DateField("Fecha de Inicio")
    end_date = models.DateField("Fecha de Fin")

    # --- NUEVO CAMPO SOLICITADO (is_paid) ---
    is_paid = models.BooleanField("Es Ausencia Pagada", default=True)

    reason = models.TextField("Motivo", blank=True)
    status = models.CharField(max_length=10, choices=StatusType.choices, default=StatusType.PENDING)
    reviewed_by = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='reviewed_requests')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Solicitud de {self.employee.user.get_full_name()} ({self.get_status_display()})"