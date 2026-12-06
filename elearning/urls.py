from django.contrib.auth import views as auth_views
from django.urls import path
from . import views as v

urlpatterns = [
    path("", v.home, name="home"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),   # POST only
    path("register/", v.register, name="register"),
    path("dashboard/", v.dashboard, name="dashboard"),
    path("notifications/", v.notifications, name="notifications"),
    # administrator
    path("manage/users/", v.admin_users, name="admin_users"),
    path("manage/users/new/", v.admin_user_create, name="admin_user_create"),
    path("manage/users/<int:pk>/edit/", v.admin_user_edit, name="admin_user_edit"),
    path("manage/courses/", v.admin_courses, name="admin_courses"),
    # teacher
    path("teach/courses/new/", v.course_create, name="course_create"),
    path("teach/courses/<int:pk>/edit/", v.course_edit, name="course_edit"),
    path("teach/courses/<int:pk>/toggle/", v.course_toggle_publish, name="course_toggle"),
    path("teach/courses/<int:pk>/students/", v.course_students, name="course_students"),
    path("teach/courses/<int:pk>/materials/new/", v.material_create, name="material_create"),
    path("teach/materials/<int:pk>/delete/", v.material_delete, name="material_delete"),
    path("teach/courses/<int:pk>/assignments/new/", v.assignment_create, name="assignment_create"),
    path("teach/assignments/<int:pk>/", v.assignment_submissions, name="assignment_submissions"),
    path("teach/assignments/<int:pk>/delete/", v.assignment_delete, name="assignment_delete"),
    path("teach/submissions/<int:pk>/grade/", v.grade_submission, name="grade_submission"),
    path("teach/courses/<int:pk>/announce/", v.announcement_create, name="announcement_create"),
    # student
    path("catalog/", v.catalog, name="catalog"),
    path("courses/<int:pk>/enroll/", v.enroll, name="enroll"),
    path("courses/<int:pk>/unenroll/", v.unenroll, name="unenroll"),
    path("grades/", v.my_grades, name="my_grades"),
    path("materials/<int:pk>/complete/", v.material_complete, name="material_complete"),
    path("assignments/<int:pk>/submit/", v.submit_assignment, name="submit_assignment"),
    # shared
    path("courses/<int:pk>/", v.course_detail, name="course_detail"),
    path("files/material/<int:pk>/", v.download_material, name="download_material"),
    path("files/submission/<int:pk>/", v.download_submission, name="download_submission"),
]
