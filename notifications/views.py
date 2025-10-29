# notifications/views.py
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST


@login_required
@require_POST
def mark_all_as_read(request):
    """
    Marca todas las notificaciones no leídas del usuario actual como leídas.
    """
    # Esta línea encuentra todas las notificaciones del usuario que no están leídas y las actualiza.
    request.user.notifications.filter(is_read=False).update(is_read=True)

    # Esto redirige al usuario a la página de la que vino, haciendo la experiencia fluida.
    return redirect(request.META.get('HTTP_REFERER', 'home'))