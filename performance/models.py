# performance/models.py
from django.db import models
from personnel.models import Employee


class PerformanceCycle(models.Model):
    # Clase anidada para el estado (Status)
    class StatusType(models.TextChoices):
        DRAFT = 'DRAFT', 'Borrador'
        ACTIVE = 'ACTIVE', 'Activo'
        CLOSED = 'CLOSED', 'Cerrado'

    # Clase anidada para el tipo de ciclo (CycleType)
    class CycleType(models.TextChoices):
        STANDARD = 'STANDARD', 'Estándar'
        DEG_360 = 'DEG_360', '360 Grados'  # <-- Nombre de variable corregido

    # Definición de los campos del modelo
    name = models.CharField("Nombre del Ciclo", max_length=200)
    start_date = models.DateField("Fecha de Inicio")
    end_date = models.DateField("Fecha de Fin")
    status = models.CharField("Estado", max_length=10, choices=StatusType.choices, default=StatusType.DRAFT)

    # Nuevo campo del Sprint 10, con su 'default' correcto
    cycle_type = models.CharField(
        "Tipo de Ciclo",
        max_length=10,
        choices=CycleType.choices,
        default=CycleType.STANDARD
    )

    # Método __str__ corregido
    def __str__(self):
        return f"{self.name} ({self.get_cycle_type_display()})"

class Goal(models.Model):
    class StatusType(models.TextChoices):
        ON_TRACK = 'ON_TRACK', 'En Curso'
        ACHIEVED = 'ACHIEVED', 'Logrado'
        AT_RISK = 'AT_RISK', 'En Riesgo'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='goals')
    cycle = models.ForeignKey(PerformanceCycle, on_delete=models.CASCADE, related_name='goals')
    title = models.CharField("Título", max_length=255)
    description = models.TextField("Descripción", blank=True)
    status = models.CharField("Estado", max_length=10, choices=StatusType.choices, default=StatusType.ON_TRACK)

    def __str__(self):
        return self.title

class Evaluation(models.Model):
    class StatusType(models.TextChoices):
        PENDING_SELF = 'PENDING_SELF', 'Pend. Auto-evaluación'
        PENDING_MANAGER = 'PENDING_MANAGER', 'Pend. Evaluación del Manager'
        COMPLETED = 'COMPLETED', 'Completada'

    class Rating(models.IntegerChoices):
        LOW = 1, 'Bajo'
        IMPROVABLE = 2, 'Mejorable'
        EXPECTED = 3, 'Esperado'
        OUTSTANDING = 4, 'Destacado'
        EXCEPTIONAL = 5, 'Excepcional'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='evaluations')
    cycle = models.ForeignKey(PerformanceCycle, on_delete=models.CASCADE, related_name='evaluations')
    status = models.CharField("Estado", max_length=20, choices=StatusType.choices, default=StatusType.PENDING_SELF)
    self_evaluation_comments = models.TextField("Comentarios de Auto-evaluación", blank=True)
    manager_evaluation_comments = models.TextField("Comentarios del Manager", blank=True)
    final_rating = models.IntegerField("Calificación Final", choices=Rating.choices, null=True, blank=True)
    submitted_at = models.DateTimeField("Fecha de Envío", null=True, blank=True)

    class Meta:
        # Asegura que solo haya una evaluación por empleado y ciclo
        unique_together = ('employee', 'cycle')

    def __str__(self):
        return f"Evaluación de {self.employee} para {self.cycle.name}"

class PeerNomination(models.Model):
    class StatusType(models.TextChoices):
        PENDING = 'PENDING', 'Pendiente'
        APPROVED = 'APPROVED', 'Aprobada'
        REJECTED = 'REJECTED', 'Rechazada'

    evaluation = models.ForeignKey(Evaluation, on_delete=models.CASCADE, related_name='peer_nominations')
    nominated_peer = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='peer_evaluation_requests')
    status = models.CharField(max_length=10, choices=StatusType.choices, default=StatusType.PENDING)

    class Meta:
        unique_together = ('evaluation', 'nominated_peer') # Evita nominar a la misma persona dos veces

class PeerEvaluation(models.Model):
    nomination = models.OneToOneField(PeerNomination, on_delete=models.CASCADE, related_name='peer_evaluation')
    feedback = models.TextField("Feedback constructivo")
    # Aquí irían más campos como ratings si quisiéramos
    submitted_at = models.DateTimeField(auto_now_add=True)