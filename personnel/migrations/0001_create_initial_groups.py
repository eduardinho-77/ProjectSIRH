# personnel/migrations/0001_create_initial_groups.py
from django.db import migrations


def create_groups(apps, schema_editor):
    """Crea los grupos de roles iniciales en la base de datos."""
    Group = apps.get_model('auth', 'Group')

    # Lista de roles a crear
    roles = ["Admin RRHH", "Manager", "Empleado"]

    for role_name in roles:
        Group.objects.create(name=role_name)


class Migration(migrations.Migration):
    # Django generó la dependencia automáticamente, podría ser diferente
    # si ya tenías un '0001_initial.py'. NO cambies esta línea.
    dependencies = [
        # o lo que sea que diga aquí
        # O puede que no haya ninguna dependencia si 'personnel' no tiene modelos.
        # En cualquier caso, no la toques.
    ]

    operations = [
        migrations.RunPython(create_groups),
    ]