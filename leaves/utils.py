# leaves/utils.py
from datetime import date, timedelta
from timesheet.models import Holiday


def count_working_days(start_date, end_date):
    # Obtiene los feriados en el rango de fechas para optimizar
    holidays = set(Holiday.objects.filter(date__range=(start_date, end_date)).values_list('date', flat=True))

    working_days = 0
    current_date = start_date

    while current_date <= end_date:
        # weekday() devuelve 0 para lunes y 6 para domingo
        if current_date.weekday() < 5 and current_date not in holidays:
            working_days += 1
        current_date += timedelta(days=1)

    return working_days