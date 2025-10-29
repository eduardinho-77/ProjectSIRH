# performance/forms.py
from django import forms
from .models import PeerNomination
from personnel.models import Employee
from .models import PeerEvaluation

class PeerNominationForm(forms.Form):
    # Usamos un ModelMultipleChoiceField para permitir seleccionar varios empleados
    peers = forms.ModelMultipleChoiceField(
        queryset=Employee.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        label="Selecciona a tus pares para que te evalúen"
    )

    def __init__(self, *args, **kwargs):
        # Excluimos al propio empleado de la lista de nominables
        user_employee = kwargs.pop('employee')
        super().__init__(*args, **kwargs)
        self.fields['peers'].queryset = Employee.objects.filter(user__is_active=True).exclude(pk=user_employee.pk)

class PeerEvaluationForm(forms.ModelForm):
    class Meta:
        model = PeerEvaluation
        fields = ['feedback']
        widgets = {
            'feedback': forms.Textarea(attrs={'rows': 5}),
        }