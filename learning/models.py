# learning/models.py
from django.db import models
from personnel.models import Employee

class Course(models.Model):
    class ModalityType(models.TextChoices):
        ONLINE = 'ONLINE', 'Online'
        IN_PERSON = 'IN_PERSON', 'Presencial'

    title = models.CharField("Título del Curso", max_length=200)
    description = models.TextField("Descripción")
    category = models.CharField("Categoría", max_length=100) # Ej. 'Técnico', 'Habilidades Blandas'
    modality = models.CharField("Modalidad", max_length=10, choices=ModalityType.choices)
    requires_approval = models.BooleanField("Requiere Aprobación del Manager", default=True)
    is_active = models.BooleanField("Activo en Catálogo", default=True)

    def __str__(self):
        return self.title

class Enrollment(models.Model):
    class StatusType(models.TextChoices):
        PENDING = 'PENDING', 'Pendiente de Aprobación'
        APPROVED = 'APPROVED', 'Aprobado (Inscrito)'
        REJECTED = 'REJECTED', 'Rechazado'
        COMPLETED = 'COMPLETED', 'Completado'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    status = models.CharField("Estado", max_length=10, choices=StatusType.choices)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField("Fecha de Finalización", null=True, blank=True)

    class Meta:
        unique_together = ('employee', 'course') # Un empleado solo puede inscribirse una vez por curso

    def __str__(self):
        return f"{self.employee} inscrito en {self.course.title}"

class Certification(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='certifications')
    title = models.CharField("Nombre de la Certificación", max_length=200)
    institution = models.CharField("Institución Emisora", max_length=200)
    date_achieved = models.DateField("Fecha de Obtención")
    certificate_file = models.FileField("Adjuntar Certificado", upload_to='certificates/%Y/', blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Certificación '{self.title}' de {self.employee}"
