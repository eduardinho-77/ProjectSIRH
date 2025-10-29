# recruitment/forms.py
from django import forms
from .models import Application, VacancyRequest

class ApplicationForm(forms.ModelForm):
    # Campos del candidato que pediremos en el mismo formulario
    first_name = forms.CharField(max_length=100, label="Nombre")
    last_name = forms.CharField(max_length=100, label="Apellido")
    email = forms.EmailField(label="Email")

    class Meta:
        model = Application
        fields = ['first_name', 'last_name', 'email', 'resume']
        labels = {
            'resume': 'Adjuntar CV (PDF, DOC, DOCX)',
        }

class VacancyRequestForm(forms.ModelForm):
    class Meta:
        model = VacancyRequest
        fields = ['job_title', 'department', 'justification', 'requirements']