# assets/models.py
from django.db import models
from personnel.models import Employee

class Asset(models.Model):
    class AssetType(models.TextChoices):
        LAPTOP = 'LAPTOP', 'Portátil'
        PHONE = 'PHONE', 'Teléfono'
        MONITOR = 'MONITOR', 'Monitor'
        OTHER = 'OTHER', 'Otro'

    class StatusType(models.TextChoices):
        AVAILABLE = 'AVAILABLE', 'Disponible'
        ASSIGNED = 'ASSIGNED', 'Asignado'
        IN_REPAIR = 'IN_REPAIR', 'En Reparación'
        RETIRED = 'RETIRED', 'Retirado'

    asset_type = models.CharField("Tipo de Activo", max_length=10, choices=AssetType.choices)
    serial_number = models.CharField("Número de Serie", max_length=100, unique=True)
    brand = models.CharField("Marca", max_length=50, blank=True)
    model = models.CharField("Modelo", max_length=50, blank=True)
    purchase_date = models.DateField("Fecha de Compra", null=True, blank=True)
    status = models.CharField("Estado", max_length=10, choices=StatusType.choices, default=StatusType.AVAILABLE)

    def __str__(self):
        return f"{self.get_asset_type_display()} ({self.serial_number})"

class AssetAssignment(models.Model):
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='assignments')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='asset_assignments')
    assigned_date = models.DateField("Fecha de Asignación", auto_now_add=True)
    returned_date = models.DateField("Fecha de Devolución", null=True, blank=True)
    notes = models.TextField("Notas", blank=True)

    def __str__(self):
        return f"Asignación de {self.asset} a {self.employee}"