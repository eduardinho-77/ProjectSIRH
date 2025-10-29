# recruitment/models.py
from django.db import models
from django.contrib.auth.models import User
from personnel.models import Employee

class JobOpening(models.Model):
    class StatusType(models.TextChoices):
        DRAFT = 'DRAFT', 'Borrador'
        PUBLISHED = 'PUBLISHED', 'Publicada'
        CLOSED = 'CLOSED', 'Cerrada'

    title = models.CharField("Título del Puesto", max_length=200)
    department = models.CharField("Departamento", max_length=100)
    description = models.TextField("Descripción")
    requirements = models.TextField("Requisitos")
    status = models.CharField("Estado", max_length=10, choices=StatusType.choices, default=StatusType.DRAFT)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="job_openings")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"

class Candidate(models.Model):
    first_name = models.CharField("Nombre", max_length=100)
    last_name = models.CharField("Apellido", max_length=100)
    email = models.EmailField("Email", unique=True)
    phone = models.CharField("Teléfono", max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class Application(models.Model):
    class StatusType(models.TextChoices):
        NEW = 'NEW', 'Nuevo'
        REVIEW = 'REVIEW', 'En Revisión'
        INTERVIEW = 'INTERVIEW', 'Entrevista'
        HIRED = 'HIRED', 'Contratado'
        REJECTED = 'REJECTED', 'Rechazado'

    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE, related_name="applications")
    job_opening = models.ForeignKey(JobOpening, on_delete=models.CASCADE, related_name="applications")
    resume = models.FileField("CV", upload_to='resumes/%Y/%m/') # Organiza los CVs en carpetas por año/mes
    status = models.CharField("Estado", max_length=10, choices=StatusType.choices, default=StatusType.NEW)
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Postulación de {self.candidate} para {self.job_opening.title}"

class VacancyRequest(models.Model):
    class StatusType(models.TextChoices):
        PENDING = 'PENDING', 'Pendiente'
        APPROVED = 'APPROVED', 'Aprobada'
        REJECTED = 'REJECTED', 'Rechazada'

    requested_by = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="vacancy_requests")
    job_title = models.CharField("Título del Puesto", max_length=200)
    department = models.CharField("Departamento", max_length=100)
    justification = models.TextField("Justificación (¿Por qué se necesita?)")
    requirements = models.TextField("Requisitos Clave")
    status = models.CharField("Estado", max_length=10, choices=StatusType.choices, default=StatusType.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_vacancies')

    def __str__(self):
        return f"Solicitud para '{self.job_title}' por {self.requested_by}"