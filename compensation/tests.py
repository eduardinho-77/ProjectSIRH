# compensation/tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from personnel.models import Employee
from .models import Salary, SalaryChangeRequest
from decimal import Decimal


class SalarySignalTestCase(TestCase):
    """
    Prueba para la señal que crea un registro de Salario
    cuando se aprueba una SalaryChangeRequest.
    """

    def setUp(self):
        """
        Método de preparación. Se ejecuta ANTES de cada test.
        Aquí creamos los objetos base que necesitaremos.
        """
        # 1. ARRANGE (Preparar)
        # Creamos los usuarios
        self.manager_user = User.objects.create_user('manager_user', 'manager@test.com', 'password')
        self.employee_user = User.objects.create_user('employee_user', 'employee@test.com', 'password')

        # Creamos los perfiles de Empleado y establecemos la jerarquía
        self.manager_employee = Employee.objects.create(
            user=self.manager_user,
            personal_id_number='MGR01',
            job_title='Manager',
            start_date='2024-01-01'
        )
        self.employee = Employee.objects.create(
            user=self.employee_user,
            personal_id_number='EMP01',
            job_title='Developer',
            start_date='2024-01-01',
            manager=self.manager_employee
        )

        # Creamos un salario inicial para el empleado
        Salary.objects.create(
            employee=self.employee,
            amount=Decimal('40000.00'),
            effective_date='2024-01-01',
            change_reason=Salary.ChangeReason.INITIAL
        )

    def test_salary_record_created_on_request_approval(self):
        """
        Verifica que un nuevo objeto Salary se crea automáticamente
        cuando una SalaryChangeRequest cambia su estado a 'APPROVED'.
        """
        # 1. ARRANGE (continuación)
        # Creamos la solicitud de cambio salarial
        change_request = SalaryChangeRequest.objects.create(
            employee=self.employee,
            requested_by=self.manager_employee,
            proposed_amount=Decimal('50000.00'),
            justification="Excelente desempeño"
        )

        # Verificación inicial: nos aseguramos de que solo hay 1 registro salarial
        self.assertEqual(self.employee.salary_history.count(), 1)
        self.assertEqual(self.employee.current_salary.amount, Decimal('40000.00'))

        # 2. ACT (Actuar)
        # Simulamos la aprobación por parte de RRHH
        change_request.status = SalaryChangeRequest.StatusType.APPROVED
        change_request.reviewed_by = self.manager_user  # Asumimos que el manager es admin para el test
        change_request.save()  # ¡Esto debería disparar la señal!

        # 3. ASSERT (Afirmar)
        # Volvemos a cargar el empleado desde la BD para asegurar que tenemos los datos actualizados
        self.employee.refresh_from_db()

        # Afirmación 1: Ahora debería haber 2 registros en el historial salarial
        self.assertEqual(self.employee.salary_history.count(), 2,
                         "El historial salarial no se actualizó a 2 registros.")

        # Afirmación 2: El nuevo salario actual del empleado debe ser 50,000
        self.assertEqual(self.employee.current_salary.amount, Decimal('50000.00'),
                         "El salario actual del empleado no se actualizó correctamente.")