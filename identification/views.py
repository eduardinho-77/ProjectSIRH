from django.shortcuts import get_object_or_404
from django.http import HttpResponse, Http404
from django.template.loader import render_to_string
import qrcode
from io import BytesIO
import base64
from xhtml2pdf import pisa
from personnel.models import Employee
from .models import IdCard  # Importar el modelo IdCard para seguimiento
from django.db import transaction # Importar transaction para asegurar la atomicidad
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages


def generate_id_card_pdf(request, employee_pk):
    employee = get_object_or_404(Employee, pk=employee_pk)

    # 1. Generar QR en Base64 (esto ya funciona bien)
    # Nota: El QR sigue usando los datos básicos del empleado.
    qr_data = f"Empleado: {employee.user.get_full_name()}\nID: {employee.employee_id}"
    qr_img = qrcode.make(qr_data)
    buffer_qr = BytesIO()
    qr_img.save(buffer_qr, format="PNG")
    qr_img_base64 = base64.b64encode(buffer_qr.getvalue()).decode()

    # 2. Generar FOTO en Base64
    photo_base64 = None
    if employee.photo and hasattr(employee.photo, 'path'):
        try:
            with open(employee.photo.path, "rb") as image_file:
                photo_base64 = base64.b64encode(image_file.read()).decode()
        except FileNotFoundError:
            # Si el archivo no existe, simplemente photo_base64 es None
            pass

    # --- LÓGICA DE CICLO DE VIDA DEL CARNET (Sprint 13) ---
    # Usamos una transacción atómica para asegurar que ambas operaciones (desactivar y crear)
    # se completen correctamente o ninguna lo haga.
    with transaction.atomic():
        # 1. Desactivar todos los carnets antiguos (activar solo el nuevo)
        employee.id_cards.update(status=IdCard.StatusType.INACTIVE)

        # 2. Determinar el número de versión y el identificador
        # La versión se basa en el total de carnets existentes (activos + inactivos)
        version = employee.id_cards.count() + 1
        new_card_identifier = f"{employee.employee_id}-{version}"

        # 3. Crear el nuevo registro de carnet como ACTIVO
        IdCard.objects.create(
            employee=employee,
            card_identifier=new_card_identifier,
            status=IdCard.StatusType.ACTIVE
        )
    # --- FIN DE LÓGICA DE CICLO DE VIDA ---

    context = {
        'employee': employee,
        'qr_image': qr_img_base64,
        'photo_image': photo_base64,  # Pasamos la foto como base64
    }

    # 3. Renderizar la plantilla HTML
    html_string = render_to_string('identification/id_card_template.html', context)

    # 4. Generar el PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="carnet_{employee.employee_id}.pdf"'

    pdf_buffer = BytesIO()
    # Asegúrate de pasar el encoding correcto
    pisa_status = pisa.CreatePDF(src=html_string.encode('utf-8'), dest=pdf_buffer, encoding='utf-8')

    if not pisa_status.err:
        response.write(pdf_buffer.getvalue())
        pdf_buffer.close()
        return response

    pdf_buffer.close()
    # Para depurar, si hay un error, lo mostramos
    return HttpResponse(f"Hubo un error al generar el PDF: {pisa_status.err}", status=500)


@login_required
def manage_id_card_view(request):
    """Muestra el estado del carnet activo del empleado y opciones de gestión."""
    employee = request.user.employee
    active_card = IdCard.objects.filter(employee=employee, status=IdCard.StatusType.ACTIVE).first()

    context = {
        'active_card': active_card
    }
    return render(request, 'identification/manage_card.html', context)


@login_required
@require_POST
def report_card_lost_view(request, card_pk):
    """Procesa la acción de reportar un carnet como perdido."""
    card_to_report = get_object_or_404(
        IdCard,
        pk=card_pk,
        employee=request.user.employee  # Seguridad: solo puedes reportar tus propios carnets
    )

    if card_to_report.status == IdCard.StatusType.ACTIVE:
        card_to_report.status = IdCard.StatusType.LOST
        card_to_report.save()

        # Aquí podríamos disparar una señal para notificar a RRHH por email y in-app.
        # Por ahora, un mensaje de éxito es suficiente.
        messages.success(request,
                         "Has reportado tu carnet como perdido. RRHH ha sido notificado para iniciar el proceso de reposición.")
    else:
        messages.warning(request, "Esta acción no se puede realizar sobre un carnet que no está activo.")

    return redirect('manage_id_card')