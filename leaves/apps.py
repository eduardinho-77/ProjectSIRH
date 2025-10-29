from django.apps import AppConfig

class LeavesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'leaves'

    # AÑADE ESTE MÉTODO COMPLETO
    def ready(self):
        """
        Esta función se ejecuta cuando Django termina de cargar la aplicación.
        Es el lugar correcto y oficial para importar y conectar las señales.
        """
        import leaves.signals