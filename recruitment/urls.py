# recruitment/urls.py
from django.urls import path
from django.views.generic import TemplateView
from .views import JobOpeningListView, JobOpeningDetailView, ApplicationCreateView, VacancyRequestCreateView

urlpatterns = [
    path('', JobOpeningListView.as_view(), name='job_opening_list'),
    path('<int:pk>/', JobOpeningDetailView.as_view(), name='job_opening_detail'),
    path('<int:pk>/apply/', ApplicationCreateView.as_view(), name='application_create'),
    path('success/', TemplateView.as_view(template_name='recruitment/application_success.html'), name='application_success'),
    path('request-vacancy/', VacancyRequestCreateView.as_view(), name='vacancy_request_new'),
]