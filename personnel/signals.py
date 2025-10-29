# personnel/signals.py.py

# 1. Cambiamos el import de pre_save a post_save
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Employee


# 2. Cambiamos el decorador a post_save y añadimos el argumento 'created'
@receiver(post_save, sender=Employee)
def generate_employee_id_on_save(sender, instance, **kwargs):
    """
    Asegura que un empleado tenga un ID de empleado formateado.
    Se ejecuta después de guardar.
    """
    # Si el campo employee_id está vacío o no sigue nuestro formato, lo generamos/corregimos.
    # El formato esperado es 'TCH-' seguido de números.
    expected_id = f"TCH-{instance.pk:05d}"

    # Comprobamos si el ID actual es diferente al que debería ser.
    if instance.employee_id != expected_id:
        # Usamos ._base_manager.filter(...).update(...) para evitar que la señal se llame a sí misma
        # en un bucle infinito. Esta es una técnica avanzada y muy segura.
        Employee._base_manager.filter(pk=instance.pk).update(employee_id=expected_id)