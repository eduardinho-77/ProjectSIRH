# learning/admin.py
from django.contrib import admin
from .models import Course, Enrollment, Certification

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'modality', 'requires_approval', 'is_active')
    list_filter = ('category', 'modality', 'is_active')
    search_fields = ('title', 'description')

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('employee', 'course', 'status')
    list_filter = ('status', 'course')

@admin.register(Certification)
class CertificationAdmin(admin.ModelAdmin):
    list_display = ('employee', 'title', 'institution', 'date_achieved')