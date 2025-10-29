"""
URL configuration for talent_core_hub project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
"""
URL configuration for talent_core_hub project.
"""
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static

# Importamos la nueva vista de dashboard que creamos en el Sprint 2
from core.views import dashboard_view

urlpatterns = [
    # 1. URL para el panel de administración de Django
    path('admin/', admin.site.urls),

    # 2. URLs de Autenticación (Login y Logout)
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),

    # 3. URL principal (HOME) - ¡ESTE ES EL CAMBIO MÁS IMPORTANTE!
    # Ahora, la página de inicio ('') ya no es una plantilla estática.
    # Apunta a nuestra nueva 'dashboard_view', que es inteligente y muestra
    # el dashboard correcto para cada tipo de usuario (empleado, manager, etc.).
    path('', dashboard_view, name='home'),

    # 4. Incluimos las URLs de nuestras apps para mantener el código organizado
    # Cada 'include' le dice a Django que busque un archivo 'urls.py' dentro de esa app.
    path('personnel/', include('personnel.urls')), # Para crear, ver, listar empleados (Sprint 1)
    path('timesheet/', include('timesheet.urls')), # Para el fichaje (Sprint 2)
    path('leaves/', include('leaves.urls')),       # Para las solicitudes de ausencia (Sprint 2)
    path('careers/', include('recruitment.urls')),
    path('workflows/', include('workflows.urls')),
    path('performance/', include('performance.urls')),
    path('learning/', include('learning.urls')),
    path('notifications/', include('notifications.urls')),
    path('', include('core.urls')),
    path('__debug__/', include('debug_toolbar.urls')),
    path('reports/', include('reports.urls')),
    path('compensation/', include('compensation.urls')),
    path('identification/', include('identification.urls')),
    path('assets/', include('assets.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
DEFAULT_FROM_EMAIL = 'no-reply@talentcorehub.com'