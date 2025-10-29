# personnel/forms.py
from django import forms
from django.contrib.auth.models import User
from .models import Employee

class EmployeeCreateForm(forms.ModelForm):
    """
    Formulario para crear un nuevo empleado. Incluye campos del modelo User
    y del modelo Employee.
    """
    # Campos del modelo User que queremos en el formulario
    first_name = forms.CharField(max_length=30, required=True, label="Nombre")
    last_name = forms.CharField(max_length=150, required=True, label="Apellidos")
    email = forms.EmailField(required=True, label="Email")

    class Meta:
        model = Employee
        # Campos del modelo Employee que queremos en el formulario
        fields = [
            'first_name', 'last_name', 'email', 'personal_id_number', 'phone_number',
            'address', 'birth_date', 'start_date', 'job_title', 'department'
        ]
        # Usamos un widget para el campo de fecha para que muestre un calendario
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
            'start_date': forms.DateInput(attrs={'type': 'date'}),
        }