# workflows/forms.py
from django import forms
from .models import ExitInterviewResponse

class ExitInterviewResponseForm(forms.ModelForm):
    class Meta:
        model = ExitInterviewResponse
        # Excluimos 'employee' porque lo asignaremos automáticamente
        exclude = ['employee']
        labels = {
            'reason_for_leaving': '¿Cuál fue el principal motivo para dejar la empresa?',
            'what_liked_most': '¿Qué es lo que más te gustó de trabajar aquí?',
            'what_to_improve': '¿Qué podríamos mejorar como empresa?',
        }