# leaves/forms.py
from django import forms
from .models import LeaveRequest
from datetime import date


class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        # --- AÑADIR 'is_paid' A LA LISTA DE CAMPOS ---
        fields = ['leave_type', 'start_date', 'end_date', 'reason', 'is_paid']

        # --- AÑADIR ETIQUETA PERSONALIZADA ---
        labels = {
            'is_paid': '¿Es una ausencia pagada?'
        }

        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            # Añadir Textarea al 'reason' para mejorar la UI (opcional, pero buena práctica)
            'reason': forms.Textarea(attrs={'rows': 3}),
        }

    def clean(self):
        """Añade validaciones personalizadas al formulario."""
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")

        if start_date and end_date:
            if end_date < start_date:
                raise forms.ValidationError("La fecha de fin no puede ser anterior a la fecha de inicio.")
            if start_date < date.today():
                raise forms.ValidationError("No puedes solicitar ausencias en fechas pasadas.")

        # Aquí iría la validación contra el saldo de días, que es más compleja
        # y la dejaremos para un futuro sprint para mantenerlo simple.

        return cleaned_data