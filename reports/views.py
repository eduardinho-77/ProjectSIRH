import csv
from django.http import HttpResponse
from django.contrib.auth.decorators import user_passes_test
from personnel.models import Employee


def is_staff_user(user):
    return user.is_staff


@user_passes_test(is_staff_user)
def download_employee_report(request):
    response = HttpResponse(
        content_type='text/csv',
        headers={'Content-Disposition': 'attachment; filename="reporte_empleados.csv"'},
    )
    response.write(u'\ufeff'.encode('utf8'))

    # --- CORRECCIÓN CLAVE ---
    # Añadimos delimiter=';' para usar punto y coma como separador.
    writer = csv.writer(response, delimiter=';')

    # Escribe la fila de la cabecera
    writer.writerow(['ID', 'Nombre', 'Apellido', 'Email', 'Puesto', 'Departamento', 'Fecha de Contratación'])

    # Obtiene los datos de los empleados
    employees = Employee.objects.filter(user__is_active=True).select_related('user')
    for employee in employees:
        writer.writerow([
            employee.user.pk,
            employee.user.first_name,
            employee.user.last_name,
            employee.user.email,
            employee.job_title,
            employee.department,
            employee.start_date,
        ])

    return response