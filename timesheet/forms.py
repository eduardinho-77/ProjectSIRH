# timesheet/forms.py
from django import forms
from .models import OvertimeRequest
from datetime import date

class OvertimeRequestForm(forms.ModelForm):
    class Meta:
        model = OvertimeRequest
        fields = ['date', 'hours', 'reason']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_date(self):
        """Asegura que la fecha no sea futura."""
        request_date = self.cleaned_data.get('date')
        if request_date and request_date > date.today():
            raise forms.ValidationError("No puedes registrar horas extra para una fecha futura.")
        return request_date