# personnel/tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from .models import Employee
from django.urls import reverse


class EmployeeModelTest(TestCase):

    def test_employee_creation(self):
        """
        Prueba que un empleado puede ser creado correctamente con su usuario asociado.
        """
        user = User.objects.create_user(
            username='jdoe',
            first_name='John',
            last_name='Doe'
        )
        employee = Employee.objects.create(
            user=user,
            personal_id_number='12345678A',
            job_title='Developer',
            department='IT',
            start_date='2023-01-01'
        )
        self.assertEqual(str(employee), "John Doe")
        self.assertEqual(employee.job_title, "Developer")


class EmployeeViewTest(TestCase):

    def setUp(self):
        # Creamos un usuario para las pruebas de vistas
        self.user = User.objects.create_user(username='testuser', password='password123')

    def test_employee_list_view_requires_login(self):
        """
        Verifica que un usuario no autenticado es redirigido a la página de login.
        """
        response = self.client.get(reverse('employee_list'))
        # El código 302 indica una redirección
        self.assertEqual(response.status_code, 302)
        # Verificamos que redirige a la URL de login
        self.assertRedirects(response, '/accounts/login/?next=/personnel/')

    def test_employee_list_view_for_logged_in_user(self):
        """
        Verifica que un usuario autenticado puede ver la lista de empleados.
        """
        self.client.login(username='testuser', password='password123')
        response = self.client.get(reverse('employee_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'personnel/employee_list.html')


class EmployeePermissionsTestCase(TestCase):
    def setUp(self):
        # Creamos dos usuarios y empleados diferentes
        self.user1 = User.objects.create_user('user1', password='password')
        self.employee1 = Employee.objects.create(user=self.user1, personal_id_number='E1', start_date='2024-01-01')

        self.user2 = User.objects.create_user('user2', password='password')
        self.employee2 = Employee.objects.create(user=self.user2, personal_id_number='E2', start_date='2024-01-01')

    def test_employee_cannot_view_other_employee_profile(self):
        """
        Verifica que un empleado logueado recibe un 403 Forbidden
        al intentar acceder al perfil de otro empleado.
        """
        self.client.login(username='user1', password='password')
        url = reverse('employee_detail', kwargs={'pk': self.employee2.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403, "El empleado pudo acceder a un perfil ajeno.")

    def test_employee_can_view_own_profile(self):
        """
        Verifica que un empleado puede ver su propio perfil (status code 200 OK).
        """
        self.client.login(username='user1', password='password')
        url = reverse('employee_detail', kwargs={'pk': self.employee1.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200, "El empleado no pudo acceder a su propio perfil.")
