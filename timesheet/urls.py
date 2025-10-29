# timesheet/urls.py
from django.urls import path
from .views import clock_view
from .views import clock_view, OvertimeRequestCreateView, OvertimeRequestListView, process_overtime_request

urlpatterns = [
    path('clock/', clock_view, name='clock'),
    path('overtime/', OvertimeRequestListView.as_view(), name='overtime_list'),
    path('overtime/new/', OvertimeRequestCreateView.as_view(), name='overtime_new'),
    path('overtime/<int:pk>/<str:action>/', process_overtime_request, name='overtime_process'),
]