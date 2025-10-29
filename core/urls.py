# core/urls.py
from django.urls import path
from . import views

# Este urlpatterns define las rutas específicas de la app 'core'
urlpatterns = [
    # Esta es la línea clave que define la URL para el dashboard de analítica
    path('analytics/', views.analytics_dashboard, name='analytics_dashboard'),
]