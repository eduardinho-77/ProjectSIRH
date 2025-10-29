# assets/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('assign/<int:employee_pk>/', views.assign_asset_view, name='assign_asset'),
    path('return/<int:assignment_pk>/', views.return_asset_view, name='return_asset'),
]