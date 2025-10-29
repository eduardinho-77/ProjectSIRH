# identification/urls.py
from django.urls import path
from .views import generate_id_card_pdf, manage_id_card_view, report_card_lost_view


urlpatterns = [
    path('generate-card/<int:employee_pk>/', generate_id_card_pdf, name='generate_id_card'),
    path('my-card/', manage_id_card_view, name='manage_id_card'),
    path('report-lost/<int:card_pk>/', report_card_lost_view, name='report_card_lost'),
]