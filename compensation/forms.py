# compensation/forms.py
from django import forms
from .models import SalaryChangeRequest

class SalaryChangeRequestForm(forms.ModelForm):
    class Meta:
        model = SalaryChangeRequest
        fields = ['proposed_amount', 'justification']
        labels = {
            'proposed_amount': 'Nuevo Salario Mensual Propuesto',
            'justification': 'Justificación para el cambio',
        }
        widgets = {
            'justification': forms.Textarea(attrs={'rows': 4}),
        }