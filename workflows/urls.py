# workflows/urls.py
from django.urls import path
from .views import toggle_task_completion, ExitInterviewCreateView

urlpatterns = [
    path('task/<int:task_pk>/toggle/', toggle_task_completion, name='toggle_task'),
    path('exit-interview/', ExitInterviewCreateView.as_view(), name='exit_interview_new'),
]