# reports/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('employees/download/', views.download_employee_report, name='download_employee_report'),
]