from django.db import models
from django.contrib.auth.models import User


class Student(models.Model):
    first_name = models.CharField(max_length=100)
    last_name  = models.CharField(max_length=100)
    email      = models.EmailField(unique=True)
    age        = models.IntegerField()

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Course(models.Model):
    course_name = models.CharField(max_length=200)
    description = models.TextField()
    credits     = models.IntegerField()
    fee         = models.FloatField()
    instructor  = models.CharField(max_length=100)
    start_date  = models.DateField()

    def __str__(self):
        return self.course_name


class TodoList(models.Model):
    # Link each todo to the user who created it
    # null=True so existing rows in the database don't break on migration
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,   # when user is deleted, their todos are deleted too
        related_name="todos",
        null=True,
        blank=True,
    )
    title       = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    status      = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class ApiDetails(models.Model):
    name  = models.CharField(max_length=100)
    value = models.TextField()

    def __str__(self):
        return self.name