# personnel/urls.py
from django.urls import path
# Quitamos DetailView e importamos la nueva vista
from .views import EmployeeListView, EmployeeCreateView, employee_profile

urlpatterns = [
    path('', EmployeeListView.as_view(), name='employee_list'),
    path('add/', EmployeeCreateView.as_view(), name='employee_add'),
    # La URL de detalle ahora apunta a nuestra vista funcional
    path('<int:pk>/', employee_profile, name='employee_detail'),
]