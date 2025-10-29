# compensation/urls.py
from django.urls import path
from .views import SalaryChangeRequestCreateView

urlpatterns = [
    path('request-change/<int:employee_pk>/', SalaryChangeRequestCreateView.as_view(), name='salary_change_request_new'),
]