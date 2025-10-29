# workflows/models.py
from django.db import models
from personnel.models import Employee
from django.utils import timezone

class ChecklistTemplate(models.Model):
    class TemplateType(models.TextChoices):
        ONBOARDING = 'ONBOARDING', 'Onboarding'
        OFFBOARDING = 'OFFBOARDING', 'Offboarding'

    name = models.CharField("Nombre de la Plantilla", max_length=200)
    template_type = models.CharField("Tipo", max_length=15, choices=TemplateType.choices)

    def __str__(self):
        return f"{self.name} ({self.get_template_type_display()})"

class TaskTemplate(models.Model):
    class AssignedToRole(models.TextChoices):
        EMPLOYEE = 'EMPLOYEE', 'Empleado'
        MANAGER = 'MANAGER', 'Manager'
        HR = 'HR', 'RRHH'

    template = models.ForeignKey(ChecklistTemplate, on_delete=models.CASCADE, related_name="tasks")
    title = models.CharField("Título de la Tarea", max_length=200)
    description = models.TextField("Descripción", blank=True)
    assigned_to_role = models.CharField("Asignado a", max_length=10, choices=AssignedToRole.choices)

    def __str__(self):
        return self.title

class EmployeeChecklist(models.Model):
    class StatusType(models.TextChoices):
        PENDING = 'PENDING', 'Pendiente'
        COMPLETED = 'COMPLETED', 'Completado'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="checklists")
    template = models.ForeignKey(ChecklistTemplate, on_delete=models.PROTECT)
    status = models.CharField(max_length=10, choices=StatusType.choices, default=StatusType.PENDING)
    due_date = models.DateField("Fecha Límite", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Checklist de {self.employee} ({self.template.name})"

class EmployeeTask(models.Model):
    employee_checklist = models.ForeignKey(EmployeeChecklist, on_delete=models.CASCADE, related_name="tasks")
    task_template = models.ForeignKey(TaskTemplate, on_delete=models.PROTECT)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        # Actualiza la fecha de completado automáticamente
        if self.is_completed and not self.completed_at:
            self.completed_at = timezone.now()
        elif not self.is_completed:
            self.completed_at = None
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.task_template.title} para {self.employee_checklist.employee}"

class OnboardingResource(models.Model):
    title = models.CharField("Título", max_length=200)
    description = models.TextField("Descripción", blank=True)
    file = models.FileField("Archivo (opcional)", upload_to='onboarding_resources/', blank=True, null=True)
    link = models.URLField("Enlace (opcional)", blank=True, null=True)
    is_active = models.BooleanField("Activo", default=True)

    def __str__(self):
        return self.title

# --- NUEVO MODELO SPRINT 9: Entrevista de Salida ---
class ExitInterviewResponse(models.Model):
    # Usamos OneToOneField para asegurar una sola entrevista por empleado
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE, related_name="exit_interview")
    reason_for_leaving = models.TextField("Principal motivo para dejar la empresa")
    what_liked_most = models.TextField("¿Qué es lo que más te gustó de trabajar aquí?")
    what_to_improve = models.TextField("¿Qué podríamos mejorar como empresa?")
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Entrevista de Salida de {self.employee}"