from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TodoListViewSets
from . import views

# DRF router — auto-generates /todolists/ and /todolists/<id>/ endpoints
router = DefaultRouter()
router.register("todolists", TodoListViewSets, basename="todolist")

urlpatterns = [

    # ── DRF ViewSet (used by React for todo CRUD) ──────────────
    path("", include(router.urls)),


    # ── Auth API endpoints (called by React) ───────────────────
    path("api/register/", views.api_register, name="api_register"),
    path("api/login/",    views.api_login,    name="api_login"),
    path("api/logout/",   views.api_logout,   name="api_logout"),
    path("api/users/",    views.api_users,    name="api_users"),


    # ── Auth HTML pages (Django-rendered) ──────────────────────
    path("register/",          views.register_page,      name="register_page"),
    path("login/",             views.login_page,         name="login_page"),
    path("handle-register/",   views.handle_register,    name="handle_register"),
    path("handle-login/",      views.handle_login,       name="handle_login"),
    path("update-user/",       views.update_user_page,   name="update_user_page"),
    path("handle-update-user/",views.handle_update_user, name="handle_update_user"),
    path("delete-user/",       views.handle_delete_user, name="handle_delete_user"),


    # ── Student / Course pages (your existing routes) ──────────
    path("students/",                        views.index,          name="index"),
    path("student/<int:student_id>/",        views.student_detail, name="student_detail"),
    path("add-student/",                     views.add_student,    name="add_student"),
    path("update-student/<int:student_id>/", views.update_student, name="update_student"),
    path("delete-student/<int:student_id>/", views.delete_student, name="delete_student"),
    path("add-course/",                      views.add_course,     name="add_course"),
    path("update-course/<int:course_id>/",   views.update_course,  name="update_course"),
    path("delete-course/<int:course_id>/",   views.delete_course,  name="delete_course"),


    # ── Legacy JSON endpoints (your existing routes) ────────────
    path("addTodo",             views.addTodo,       name="addTodo"),
    path("getTodo",             views.readTodo,      name="getTodo"),
    path("updateTodo/<int:id>", views.updateTodo,    name="updateTodo"),
    path("deleteTodo/<int:id>", views.deleteTodo,    name="deleteTodo"),
    path("fetchFromForm",       views.fetchFromForm, name="fetchFromForm"),
    path("renderIndex",         views.renderIndex,   name="renderIndex"),
]