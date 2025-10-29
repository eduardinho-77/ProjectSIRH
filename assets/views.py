# assets/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import user_passes_test
from django.contrib import messages
from .models import Asset, AssetAssignment
from personnel.models import Employee
from .forms import AssetAssignmentForm, AssetReturnForm
from datetime import date


def is_staff_user(user):
    return user.is_staff


@user_passes_test(is_staff_user)
def assign_asset_view(request, employee_pk):
    employee = get_object_or_404(Employee, pk=employee_pk)
    if request.method == 'POST':
        form = AssetAssignmentForm(request.POST)
        if form.is_valid():
            asset = form.cleaned_data['asset']
            # Creamos la asignación
            AssetAssignment.objects.create(employee=employee, asset=asset)
            # Actualizamos el estado del activo
            asset.status = Asset.StatusType.ASSIGNED
            asset.save()
            messages.success(request, f"Activo '{asset}' asignado a {employee} exitosamente.")
            return redirect('employee_detail', pk=employee_pk)
    else:
        form = AssetAssignmentForm()

    context = {'form': form, 'employee': employee}
    return render(request, 'assets/assign_asset_form.html', context)


@user_passes_test(is_staff_user)
def return_asset_view(request, assignment_pk):
    assignment = get_object_or_404(AssetAssignment, pk=assignment_pk, returned_date__isnull=True)
    if request.method == 'POST':
        form = AssetReturnForm(request.POST)
        if form.is_valid():
            # Actualizamos el registro de asignación
            assignment.returned_date = date.today()
            assignment.notes = form.cleaned_data['notes']
            assignment.save()
            # Actualizamos el estado del activo
            asset = assignment.asset
            asset.status = Asset.StatusType.AVAILABLE
            asset.save()
            messages.success(request, f"Activo '{asset}' devuelto exitosamente.")
            return redirect('employee_detail', pk=assignment.employee.pk)
    else:
        form = AssetReturnForm()

    context = {'form': form, 'assignment': assignment}
    return render(request, 'assets/return_asset_form.html', context)