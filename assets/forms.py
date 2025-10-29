# assets/forms.py
from django import forms
from .models import Asset, AssetAssignment

class AssetAssignmentForm(forms.Form):
    # Filtramos para mostrar solo los activos que están disponibles
    asset = forms.ModelChoiceField(
        queryset=Asset.objects.filter(status=Asset.StatusType.AVAILABLE),
        label="Seleccionar Activo Disponible"
    )

class AssetReturnForm(forms.Form):
    # Un campo opcional para añadir notas en la devolución
    notes = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)