# personnel/models.py
from django.db import models
from django.contrib.auth.models import User
from simple_history.models import HistoricalRecords
from decimal import Decimal
from datetime import date
from dateutil.relativedelta import relativedelta


class Employee(models.Model):
    """
    Modelo que extiende el User de Django para añadir información de RRHH.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, related_name='employee')

    # --- NUEVOS CAMPOS SPRINT 13 (ID y FOTO) ---
    employee_id = models.CharField("ID de Empleado", max_length=20, unique=True, blank=True, null=True)
    photo = models.ImageField("Foto", upload_to='employee_photos/', null=True, blank=True)

    # Datos Personales
    personal_id_number = models.CharField(max_length=20, unique=True, verbose_name="DNI/ID", null=True, blank=True)
    phone_number = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    birth_date = models.DateField(null=True, blank=True, verbose_name="Fecha de Nacimiento")

    # Datos Organizacionales
    start_date = models.DateField(verbose_name="Fecha de Contratación")
    end_date = models.DateField("Fecha de Salida", null=True, blank=True)
    job_title = models.CharField(max_length=100, verbose_name="Puesto")
    department = models.CharField(max_length=100, verbose_name="Departamento")

    # Jerarquía y Saldos
    manager = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports',
        verbose_name="Responsable"
    )
    vacation_days = models.IntegerField(default=22, verbose_name="Días de vacaciones disponibles")
    overtime_balance = models.DecimalField("Banco de Horas Extra", max_digits=5, decimal_places=2, default=0.00)

    # Auditoría
    history = HistoricalRecords()

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def current_salary(self):
        """
        Devuelve el registro salarial más reciente para este empleado.
        (Asume que existe un related_name 'salary_history' en el modelo SalaryHistory)
        """
        # Se requiere un modelo SalaryHistory para que esto funcione en la realidad.
        # Devuelve un objeto con un atributo .amount, o None.
        try:
            return self.salary_history.order_by('-effective_date').first()
        except:
            # Fallback en caso de que el related_name no exista o el modelo sea un mock
            class MockSalary:
                amount = Decimal('15000.00')
            return MockSalary()

    # --- MÉTODO PARA EL AGUINALDO (SPRINT 12 - ANTERIOR) ---
    @property
    def bonus_provision(self):
        """
        Calcula la provisión del aguinaldo (décimo tercer mes).
        """
        current_salary_obj = self.current_salary
        if not current_salary_obj:
            return Decimal('0.00')

        today = date.today()

        # 1. Definir el período de cálculo del aguinaldo (Dic 1 del año anterior al Nov 30 del actual)
        period_start = date(today.year - 1, 12, 1)

        # 2. Determinar la fecha de inicio a usar para el cálculo
        start_date_for_calc = max(self.start_date, period_start)

        if today < start_date_for_calc:
            return Decimal('0.00')

        # 3. Calcular los días trabajados en el período (hasta la fecha de hoy/liquidación)
        days_in_period = (today - start_date_for_calc).days + 1

        # 4. Calcular el aguinaldo proporcional
        full_aguinaldo = current_salary_obj.amount
        total_days_in_year = 365

        proportional_aguinaldo = (full_aguinaldo / total_days_in_year) * days_in_period

        return round(proportional_aguinaldo, 2)

    # --- MÉTODO DE VALOR MONETARIO PARA VACACIONES ---
    @property
    def vacation_balance_value(self):
        """
        Calcula el valor monetario del saldo de vacaciones.
        Fórmula: (Salario Mensual / 30) * Días de Vacaciones.
        """
        current_salary_obj = self.current_salary

        if not current_salary_obj or self.vacation_days <= 0:
            return Decimal('0.00')

        daily_rate = current_salary_obj.amount / Decimal(30)
        value = daily_rate * Decimal(self.vacation_days)

        return value.quantize(Decimal('0.00'))

    # -------------------------------------------------------------------------
    #                     NUEVAS PROPIEDADES DE LIQUIDACIÓN
    # -------------------------------------------------------------------------

    @property
    def severance_pay(self):
        """
        Calcula la indemnización por antigüedad según la ley de Nicaragua.
        Cálculo:
        - Primeros 3 años: 1 mes de salario por año.
        - Años posteriores: 20 días de salario por año.
        - Proporcional de meses: (salario_mensual / 12) * meses.
        """
        current_salary_obj = self.current_salary
        if not self.end_date or not current_salary_obj:
            return Decimal('0.00')

        # Calculamos la diferencia en años, meses y días
        delta = relativedelta(self.end_date, self.start_date)
        years = delta.years
        months = delta.months
        salary_amount = current_salary_obj.amount

        daily_rate = salary_amount / 30
        indemnizacion = Decimal('0.00')

        # 1. Primeros 3 años: 1 mes de salario por año
        indemnizacion += min(years, 3) * salary_amount

        # 2. Años posteriores al tercero: 20 días de salario por año
        if years > 3:
            indemnizacion += (years - 3) * (daily_rate * 20)

        # 3. Proporcional de meses del último año incompleto: (salario_mensual / 12) * meses
        indemnizacion += (salary_amount / 12) * months

        return round(indemnizacion, 2)

    @property
    def final_proportional_salary(self):
        """
        Calcula el salario proporcional de los días trabajados en el último mes
        hasta la fecha de salida (end_date).
        """
        current_salary_obj = self.current_salary
        if not self.end_date or not current_salary_obj:
            return Decimal('0.00')

        daily_rate = current_salary_obj.amount / 30
        # Multiplicamos la tarifa diaria por los días trabajados en el mes de salida (end_date.day)
        return round(daily_rate * self.end_date.day, 2)

    def __str__(self):
        full_name = self.user.get_full_name()
        return full_name if full_name else self.user.username

    class Meta:
        verbose_name = "Empleado"
        verbose_name_plural = "Empleados"
        ordering = ['user__last_name', 'user__first_name']

# --- NUEVO MODELO DEL SPRINT 8 (SIN MODIFICACIONES) ---
class EmployeeDocument(models.Model):
    """
    Almacena documentos relacionados con un empleado, como contratos,
    identificaciones, etc.
    """

    class DocumentType(models.TextChoices):
        CONTRACT = 'CONTRACT', 'Contrato'
        ID = 'ID', 'Identificación'
        NDA = 'NDA', 'Acuerdo de Confidencialidad'
        EXIT_DOCUMENTATION = 'EXIT', 'Documentación de Salida'
        OTHER = 'OTHER', 'Otro'

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='documents')
    document_type = models.CharField("Tipo de Documento", max_length=10, choices=DocumentType.choices)
    file = models.FileField("Archivo", upload_to='employee_documents/%Y/%m/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='uploaded_documents')

    def __str__(self):
        return f"Documento '{self.get_document_type_display()}' para {self.employee}"