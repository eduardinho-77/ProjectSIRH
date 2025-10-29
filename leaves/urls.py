# leaves/urls.py
from django.urls import path
from .views import leave_request_create_view_func, process_leave_request_view

urlpatterns = [
    # La ruta 'new/' ahora apunta a nuestra nueva función
    path('new/', leave_request_create_view_func, name='leave_request_new'),

    path('<int:pk>/<str:action>/', process_leave_request_view, name='leave_request_process'),
]
