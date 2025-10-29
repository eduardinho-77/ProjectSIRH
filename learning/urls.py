# learning/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.CourseListView.as_view(), name='course_list'),
    path('<int:pk>/', views.CourseDetailView.as_view(), name='course_detail'),
    path('<int:course_pk>/enroll/', views.enroll_in_course, name='enroll_in_course'),
    path('enrollment/<int:enrollment_pk>/<str:action>/', views.process_enrollment, name='process_enrollment'),
]