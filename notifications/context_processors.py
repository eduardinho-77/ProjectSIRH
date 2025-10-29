# notifications/context_processors.py

def unread_notifications(request):
    # La importación del modelo se mueve DENTRO de la función.
    from .models import Notification

    if request.user.is_authenticated:
        # Ahora, cuando se llama a esta función, las apps de Django ya están listas.
        return {
            'unread_notifications': request.user.notifications.filter(is_read=False)
        }
    return {}