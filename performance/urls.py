# performance/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.performance_dashboard, name='performance_dashboard'),
    path('<int:pk>/', views.performance_dashboard, name='employee_performance_dashboard'),
    path('evaluation/<int:evaluation_pk>/submit/', views.submit_self_evaluation, name='submit_self_evaluation'),
    path('evaluation/<int:evaluation_pk>/nominate/', views.nominate_peers, name='nominate_peers'),
    path('nomination/<int:nomination_pk>/<str:action>/', views.process_peer_nomination, name='process_peer_nomination'),
    path('peer-evaluation/<int:nomination_pk>/', views.complete_peer_evaluation, name='complete_peer_evaluation'),
    path('team/', views.manager_performance_dashboard, name='manager_performance_dashboard'),
]