# timesheet/models.py
from django.db import models
from personnel.models import Employee
from django.utils import timezone
from django.contrib.auth.models import User

class TimeRecord(models.Model):
    """Almacena un registro de fichaje de entrada/salida para un empleado."""
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='time_records')
    clock_in = models.DateTimeField(verbose_name="Fichaje de Entrada")
    clock_out = models.DateTimeField(null=True, blank=True, verbose_name="Fichaje de Salida")
    date = models.DateField(default=timezone.now, db_index=True)

    @property
    def duration(self):
        """Calcula la duración de la jornada en horas y minutos."""
        if self.clock_out:
            delta = self.clock_out - self.clock_in
            hours, remainder = divmod(delta.total_seconds(), 3600)
            minutes, _ = divmod(remainder, 60)
            return f"{int(hours)}h {int(minutes)}m"
        return "En curso"

    def __str__(self):
        return f"Fichaje de {self.employee.user.get_full_name()} el {self.date}"

    class Meta:
        ordering = ['-date', '-clock_in']

class OvertimeRequest(models.Model):
    class StatusType(models.TextChoices):
        PENDING = 'PENDING', 'Pendiente'
        APPROVED = 'APPROVED', 'Aprobada'
        REJECTED = 'REJECTED', 'Rechazada'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='overtime_requests')
    date = models.DateField("Fecha")
    hours = models.DecimalField("Horas", max_digits=4, decimal_places=2)
    reason = models.TextField("Motivo")
    status = models.CharField("Estado", max_length=10, choices=StatusType.choices, default=StatusType.PENDING)
    # Ahora Python sabrá qué es "User" en la siguiente línea
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                    related_name='reviewed_overtime')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Solicitud de {self.hours}h extra de {self.employee} el {self.date}"

class Holiday(models.Model):
    name = models.CharField("Nombre del Feriado", max_length=100)
    date = models.DateField("Fecha", unique=True)

    class Meta:
        ordering = ['date']

    def __str__(self):
        return f"{self.name} ({self.date.strftime('%d/%m/%Y')})"