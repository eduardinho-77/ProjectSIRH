from django.apps import AppConfig


class PersonnelConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'

    # --- LÍNEA OBLIGATORIA QUE FALTA ---
    name = 'personnel'

    def ready(self):
        """
        Se ejecuta cuando la app está lista.
        Importamos las señales aquí para que se conecten.
        """
        import personnel.signals