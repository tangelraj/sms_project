from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    path('', views.StudentListView.as_view(), name='student_list'),
    path('student/<int:pk>/', views.StudentDetailView.as_view(), name='student_detail'),

    # student CRUD
    path('student/add/', views.student_create, name='student_add'),
    path('student/<int:pk>/edit/', views.student_update, name='student_edit'),
    path('student/<int:pk>/delete/', views.student_delete, name='student_delete'),

    # courses
    path('courses/', views.course_list, name='course_list'),
    path('course/add/', views.course_create, name='course_add'),
    path('course/<int:pk>/edit/', views.course_update, name='course_edit'),
    path('course/<int:pk>/delete/', views.course_delete, name='course_delete'),

    # enrollment
    path('enroll/', views.enroll_student, name='enroll'),

]
