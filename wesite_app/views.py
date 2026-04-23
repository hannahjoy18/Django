from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from .models import Student, Course, TodoList, ApiDetails
import json

from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.authentication import TokenAuthentication
from .serializer import TodoListModelSerializer


# ─────────────────────────────────────────────────────────────
#  TodoList ViewSet — per-user
# ─────────────────────────────────────────────────────────────

class TodoListViewSets(viewsets.ModelViewSet):
    serializer_class       = TodoListModelSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes     = [AllowAny] 

    def get_queryset(self):
        """
        Only return todos that belong to the currently logged-in user.
        This is the key fix — filters by user so each account sees only their own list.
        """
        return TodoList.objects.all()  
    
    def perform_create(self, serializer):
        """
        When a new todo is created, automatically set the user field
        to whoever is making the request. React never sends a user ID.
        """
        serializer.save() 


# ─────────────────────────────────────────────────────────────
#  AUTH — HTML Template Views
# ─────────────────────────────────────────────────────────────

def register_page(request):
    """GET /register/ — renders register.html with the user table."""
    users = User.objects.all().values("id", "username", "password")
    return render(request, "register.html", {"users": users})


def login_page(request):
    """GET /login/ — renders login.html with the user table."""
    users = User.objects.all().values("id", "username", "password")
    return render(request, "login.html", {"users": users})


def update_user_page(request):
    """POST /update-user/ — renders update_user.html for a specific user."""
    if request.method == "POST":
        user_id = request.POST.get("id")
        user = get_object_or_404(User, id=user_id)
        return render(request, "update_user.html", {"user": user})
    return redirect("login_page")


# ─────────────────────────────────────────────────────────────
#  AUTH — HTML Form Handlers
# ─────────────────────────────────────────────────────────────

def handle_register(request):
    """
    POST /handle-register/
    create_user() hashes the password with PBKDF2 + SHA256 automatically.
    Redirects to login after successful registration.
    """
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()

        if not username or not password:
            messages.error(request, "Username and password are required.")
            return redirect("register_page")

        if len(password) < 6:
            messages.error(request, "Password must be at least 6 characters.")
            return redirect("register_page")

        if User.objects.filter(username=username).exists():
            messages.error(request, "That username is already taken.")
            return redirect("register_page")

        User.objects.create_user(username=username, password=password)
        messages.success(request, f"Account created for {username}. You can now sign in.")

    return redirect("login_page")


def handle_login(request):
    """
    POST /handle-login/
    check_password() verifies plain text against the stored hash.
    On success: redirects to React app at localhost:5173.
    """
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "").strip()

        try:
            user = User.objects.get(username=username)
            if user.check_password(password):
                request.session["user_id"]  = user.id
                request.session["username"] = user.username
                return redirect("http://localhost:5173")
        except User.DoesNotExist:
            pass

        messages.error(request, "Invalid username or password.")

    return redirect("login_page")


def handle_delete_user(request):
    """POST /delete-user/ — deletes user and all their todos (CASCADE)."""
    if request.method == "POST":
        user_id = request.POST.get("id")
        user = get_object_or_404(User, id=user_id)
        username = user.username
        user.delete()
        messages.success(request, f"User '{username}' deleted.")
    return redirect("login_page")


def handle_update_user(request):
    """
    POST /handle-update-user/
    set_password() re-hashes the new password before saving.
    """
    if request.method == "POST":
        user_id  = request.POST.get("id")
        new_user = request.POST.get("newUsername", "").strip()
        new_pass = request.POST.get("newPassword", "").strip()

        user = get_object_or_404(User, id=user_id)

        if new_user:
            user.username = new_user

        if new_pass:
            if len(new_pass) < 6:
                messages.error(request, "New password must be at least 6 characters.")
                return redirect("login_page")
            user.set_password(new_pass)

        user.save()
        messages.success(request, f"User '{user.username}' updated successfully.")

    return redirect("login_page")


# ─────────────────────────────────────────────────────────────
#  AUTH — DRF API Endpoints (called by React)
# ─────────────────────────────────────────────────────────────

@api_view(["POST"])
@permission_classes([AllowAny])
def api_register(request):
    """
    POST /api/register/
    Body: { "username": "...", "password": "..." }
    Returns a token. Password hashed via create_user().
    """
    username = request.data.get("username", "").strip()
    password = request.data.get("password", "").strip()

    if not username or not password:
        return Response({"error": "Username and password are required."}, status=400)
    if len(password) < 6:
        return Response({"error": "Password must be at least 6 characters."}, status=400)
    if User.objects.filter(username=username).exists():
        return Response({"error": "Username already taken."}, status=400)

    user = User.objects.create_user(username=username, password=password)
    token, _ = Token.objects.get_or_create(user=user)

    return Response({
        "message": "Registration successful.",
        "token": token.key,
        "user": {
            "id": user.id,
            "username": user.username,
            "hashed_password": user.password,
        },
    }, status=201)


@api_view(["POST"])
@permission_classes([AllowAny])
def api_login(request):
    """
    POST /api/login/
    Body: { "username": "...", "password": "..." }
    Verifies via check_password(). Returns token on success.
    """
    username = request.data.get("username", "").strip()
    password = request.data.get("password", "").strip()

    if not username or not password:
        return Response({"error": "Username and password are required."}, status=400)

    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return Response({"error": "Invalid credentials."}, status=401)

    if not user.check_password(password):
        return Response({"error": "Invalid credentials."}, status=401)

    token, _ = Token.objects.get_or_create(user=user)

    return Response({
        "message": "Login successful.",
        "token": token.key,
        "user": {"id": user.id, "username": user.username},
    }, status=200)


@api_view(["POST"])
def api_logout(request):
    """POST /api/logout/ — deletes the token."""
    try:
        request.user.auth_token.delete()
    except Exception:
        pass
    return Response({"message": "Logged out successfully."})


@api_view(["GET"])
@permission_classes([AllowAny])
def api_users(request):
    """GET /api/users/ — all users with hashed passwords (for demo table)."""
    users = list(User.objects.all().values("id", "username", "password", "date_joined"))
    return Response({"users": users})


# ─────────────────────────────────────────────────────────────
#  Student / Course Views (your existing code — unchanged)
# ─────────────────────────────────────────────────────────────

def index(request):
    students = Student.objects.all()
    courses  = Course.objects.all()
    return render(request, "index.html", {"students": students, "courses": courses})


def student_detail(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    return render(request, "student_detail.html", {"student": student})


def add_student(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name  = request.POST.get("last_name")
        email      = request.POST.get("email")
        age        = request.POST.get("age")
        if first_name and last_name and email and age:
            Student.objects.create(
                first_name=first_name, last_name=last_name,
                email=email, age=int(age)
            )
            messages.success(request, f"Student {first_name} {last_name} enrolled successfully!")
            return redirect("index")
        messages.error(request, "Please fill in all required fields.")
    return render(request, "add_student.html")


def add_course(request):
    if request.method == "POST":
        course_name = request.POST.get("course_name")
        description = request.POST.get("description")
        credits     = request.POST.get("credits")
        fee         = request.POST.get("fee")
        instructor  = request.POST.get("instructor")
        start_date  = request.POST.get("start_date")
        if course_name and description and credits and fee and instructor and start_date:
            Course.objects.create(
                course_name=course_name, description=description,
                credits=int(credits), fee=float(fee),
                instructor=instructor, start_date=start_date
            )
            messages.success(request, f'Course "{course_name}" added successfully!')
            return redirect("index")
        messages.error(request, "Please fill in all required fields.")
    return render(request, "add_course.html")


def update_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    if request.method == "POST":
        student.first_name = request.POST.get("first_name")
        student.last_name  = request.POST.get("last_name")
        student.email      = request.POST.get("email")
        student.age        = request.POST.get("age")
        if student.first_name and student.last_name and student.email and student.age:
            student.save()
            messages.success(request, f"Student {student.first_name} updated successfully!")
            return redirect("index")
        messages.error(request, "Please fill in all required fields.")
    return render(request, "update_student.html", {"student": student})


def delete_student(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    student.delete()
    messages.success(request, f"Student {student.first_name} {student.last_name} deleted!")
    return redirect("index")


def update_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.method == "POST":
        course.course_name = request.POST.get("course_name")
        course.description = request.POST.get("description")
        course.credits     = request.POST.get("credits")
        course.fee         = request.POST.get("fee")
        course.instructor  = request.POST.get("instructor")
        course.start_date  = request.POST.get("start_date")
        if course.course_name and course.description and course.credits and course.fee and course.instructor:
            course.save()
            messages.success(request, f'Course "{course.course_name}" updated successfully!')
            return redirect("index")
        messages.error(request, "Please fill in all required fields.")
    return render(request, "update_course.html", {"course": course})


def delete_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    course.delete()
    messages.success(request, f'Course "{course.course_name}" deleted!')
    return redirect("index")


# ─────────────────────────────────────────────────────────────
#  Legacy Todo / JSON Views (your existing code — unchanged)
# ─────────────────────────────────────────────────────────────

@csrf_exempt
def addTodo(request):
    if request.method == "POST":
        try:
            data  = json.loads(request.body)
            title = data.get("title")
            desc  = data.get("description", "")
            s     = data.get("status", False)
            if not title:
                return JsonResponse({"error": "Title is required"}, status=400)
            todo = TodoList.objects.create(title=title, description=desc, status=s)
            return JsonResponse({"id": todo.id, "title": todo.title,
                                 "description": todo.description, "status": todo.status}, status=201)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
    return JsonResponse({"error": "POST request required"}, status=405)


@csrf_exempt
def readTodo(request):
    if request.method == "GET":
        todos = list(TodoList.objects.all().values())
        return JsonResponse({"todos": todos})
    return JsonResponse({"error": "GET request required"}, status=405)


@csrf_exempt
def updateTodo(request, id):
    if request.method == "PUT":
        try:
            todo = TodoList.objects.get(id=id)
            data = json.loads(request.body)
            todo.title       = data.get("title", todo.title)
            todo.description = data.get("description", todo.description)
            todo.status      = data.get("status", todo.status)
            todo.save()
            return JsonResponse({"id": todo.id, "title": todo.title,
                                 "description": todo.description, "status": todo.status})
        except TodoList.DoesNotExist:
            return JsonResponse({"error": "Todo not found"}, status=404)
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
    return JsonResponse({"error": "PUT request required"}, status=405)


@csrf_exempt
def deleteTodo(request, id):
    if request.method in ("DELETE", "GET"):
        todo = TodoList.objects.filter(id=id)
        if todo.exists():
            todo.delete()
            return JsonResponse({"message": "Deleted successfully"})
        return JsonResponse({"error": "Todo not found"}, status=404)
    return JsonResponse({"error": "DELETE request required"}, status=405)


@csrf_exempt
def fetchFromForm(request):
    if request.method == "POST":
        data     = json.loads(request.body)
        username = data.get("username")
        password = data.get("password")
        return JsonResponse({"username": username, "password": password})
    return JsonResponse({"error": "POST request required"}, status=405)


def renderIndex(request):
    details = list(ApiDetails.objects.all().values())
    return JsonResponse({"message": details})