# payroll/models.py
from django.db import models
from personnel.models import Employee

class Payslip(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='payslips')
    file = models.FileField("Archivo PDF", upload_to='payslips/%Y/%m/')
    month = models.IntegerField("Mes")
    year = models.IntegerField("Año")
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-year', '-month']

    def __str__(self):
        return f"Nómina de {self.employee} - {self.month}/{self.year}"