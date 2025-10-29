# notifications/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # Esta es la ruta que ejecutará la vista que acabamos de crear.
    path('mark-all-as-read/', views.mark_all_as_read, name='mark_all_notifications_as_read'),
]